"""Embedded bootstrap. Keep source in the EXE, expose native files via package paths."""
import sys, os, zipfile, shutil, time, marshal, _imp, functools
from pathlib import Path
from importlib.machinery import SourceFileLoader, PathFinder, ModuleSpec
from importlib.util import spec_from_file_location

root=Path(os.environ.pop('MGL_ROOT'))
archive=zipfile.ZipFile(sys.executable)
entries=set(archive.namelist())
class _RotationType(type):
    def __getattr__(cls, name):
        from scipy.spatial.transform import Rotation
        return getattr(Rotation,name)
    def __instancecheck__(cls,value):
        from scipy.spatial.transform import Rotation
        return isinstance(value,Rotation)

class LazyRotation(metaclass=_RotationType):
    def __new__(cls,*args,**kwargs):
        from scipy.spatial.transform import Rotation
        return Rotation(*args,**kwargs)

@functools.lru_cache(128)
def math_svg(expression):
    """Opt-in math subset only. Keep one SVG path per glyph and filled fractions."""
    if os.getenv('MGL_MATH')!='mathtext' or not expression.isascii() or '$' in expression:
        return None
    try:
        from matplotlib.textpath import TextToPath
        from matplotlib.path import Path as MplPath
        from matplotlib.font_manager import FontProperties
        prop=FontProperties(math_fontfamily='cm')
        glyphs,shapes,rules=TextToPath().get_glyphs_mathtext(prop,'$'+expression+'$')
        def svg_path(shape,x=0,y=0,scale=1):
            segments=[]
            for pts,op in MplPath(*shape).iter_segments(simplify=False,curves=True):
                if op==79:
                    segments.append('Z')
                    continue
                segments.append({1:'M',2:'L',3:'Q',4:'C'}[op])
                for a,b in zip(pts[::2],pts[1::2]):
                    segments.append(f'{(a*scale+x)*0.0996264:.6f} {-(b*scale+y)*0.0996264:.6f}')
            return '<path fill="#000000" d="'+' '.join(segments)+'"/>' if segments else ''
        paths=[svg_path(shapes[g],x,y,s) for g,x,y,s in glyphs]
        paths.extend(svg_path(rule) for rule in rules)
        if not any(paths): return None
        print('MathText: in-process SVG',file=sys.stderr)
        return '<svg xmlns="http://www.w3.org/2000/svg">'+''.join(paths)+'</svg>'
    except (ImportError,KeyError,ValueError,RuntimeError,NotImplementedError) as exc:
        print('MathText fallback:',exc,file=sys.stderr)
        return None
def defined_glyphs(svg, path_pattern):
    """Accept scaled dvisvgm glyphs only if they resolve to an actual path."""
    defined = set(path_pattern.findall(svg))
    if '<use id=' not in svg:
        return defined
    from xml.etree import ElementTree
    aliases = {}
    for node in ElementTree.fromstring(svg).iter():
        if node.tag.rsplit('}', 1)[-1] != 'use' or 'id' not in node.attrib:
            continue
        ref = node.get('{http://www.w3.org/1999/xlink}href', node.get('href', ''))
        if ref.startswith('#'):
            aliases.setdefault(ref[1:], []).append(node.get('id'))
    pending = list(defined)
    while pending:
        for alias in aliases.get(pending.pop(), ()):
            if alias not in defined:
                defined.add(alias)
                pending.append(alias)
    return defined


bundle_path=None
def tex_bundle():
    global bundle_path
    if bundle_path is not None: return bundle_path
    # A running Windows image may not allow deletion of *any* of its
    # hard links. Publish a normal bundle once per build, never link the EXE.
    link = root / 'resources.zip'
    if not link.exists():
        tmp = link.with_suffix(f'.{os.getpid()}.{time.time_ns()}.part')
        try:
            with zipfile.ZipFile(tmp, 'x', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
                for name in archive.read('bundle-list.txt').decode().splitlines():
                    z.writestr(name, archive.read(name))
            try:
                tmp.rename(link)
            except FileExistsError:
                pass  # Another renderer published its complete ZIP first.
        finally:
            tmp.unlink(missing_ok=True)
    bundle_path=link.as_uri()
    return bundle_path

def native_pipe(path,width,height,fps):
    import ctypes as c
    try:
        for dll in ('mfplat.dll','mfreadwrite.dll'): c.WinDLL(dll,winmode=0x800)
        get=c.windll.kernel32.GetModuleHandleW
        get.restype=c.c_void_p
        api=c.CDLL(sys.executable,handle=get(None))
        handle=c.c_void_p()
        api.mgl_open.argtypes=[c.c_wchar_p,c.c_uint,c.c_uint,c.c_uint,c.POINTER(c.c_void_p)]
        api.mgl_write.argtypes=[c.c_void_p,c.c_char_p,c.c_uint]
        api.mgl_close.argtypes=[c.c_void_p]
        hr=api.mgl_open(os.path.abspath(path),width,height,round(fps*1000),c.byref(handle))
        if hr<0:raise OSError(f'MF startup 0x{hr&0xffffffff:08x}')
    except OSError as exc:
        print('Media Foundation unavailable, using FFmpeg:',exc,file=sys.stderr)
        return None
    print('Encoder: Windows Media Foundation',file=sys.stderr)
    class Pipe:
        @property
        def stdin(self):return self
        def write(self,data):
            hr=api.mgl_write(handle,data,len(data))
            if hr<0:
                self.close()
                raise OSError(f'MF frame 0x{hr&0xffffffff:08x}')
        def close(self):
            if handle.value:
                self.result=api.mgl_close(handle)
                handle.value=None
        def wait(self):return self.result
    return Pipe()
if sys.argv[1:]==['--version']:
    metadata=next(n for n in entries if n.startswith('native/Lib/site-packages/manimgl-') and n.endswith('.dist-info/METADATA'))
    version=next(s for s in archive.read(metadata).decode().splitlines() if s.startswith('Version: '))
    print('ManimGL v'+version[9:])
    sys.exit()

# Load large compiled extension modules only on an actual import.
extensions={}
for key in entries:
    if key.startswith('native/Lib/site-packages/') and key.endswith('.pyd'):
        rel=key[25:]
        if rel.startswith(('scipy/','numpy/','PIL/','fontTools/')):
            extensions[rel.split('.')[0].replace('/','.')]=key
deferred=set(extensions.values())
science={k for k in entries if k.startswith('native/Lib/site-packages/scipy.libs/')}
deferred.update(science)

def write_member(key,dest):
    dest.parent.mkdir(exist_ok=True,parents=True)
    with archive.open(key) as src,dest.open('xb') as dst:
        shutil.copyfileobj(src,dst)

def ensure(group):
    target=root/group
    if (target/'.complete').exists():
        return target
    parent=Path('\\\\?\\'+str(root)) if root.drive.endswith(':') else root
    stage=parent/f'.{group[0]}{os.getpid():x}{time.time_ns():x}'
    stage.mkdir()
    try:
        for info in archive.infolist():
            if not info.filename.startswith(group+'/') or info.filename in deferred: continue
            rel=Path(info.filename.split('/',1)[1])
            if rel.anchor or '..' in rel.parts: raise ValueError(rel)
            write_member(info.filename,stage/rel)
        (stage/'.complete').touch()
        try: stage.rename(parent/group)
        except OSError:
            if not (target/'.complete').exists():raise
    finally:
        if stage.exists():shutil.rmtree(stage)
    return target

native=ensure('native')
site=native/'Lib/site-packages'
sys.path.extend([str(native/'DLLs'),str(native),str(site)])
os.environ['TECTONIC_CACHE_DIR']=str(root/'tex/TectonicProject/Tectonic/cache')
os.environ['PATH']=str(root/'video')+os.pathsep+os.environ.get('PATH','')

class Embedded(SourceFileLoader):
    def get_data(self,path):
        if path==self.path:
            return archive.read(self.key)
        return super().get_data(path)
    def get_code(self,fullname):
        key='bytecode/'+self.key
        if key in entries and os.getenv('MGL_SOURCE')!='1':
            code=marshal.loads(archive.read(key))
            _imp._fix_co_filename(code,self.path)
            return code
        return self.source_to_code(self.get_data(self.path),self.path)

class Finder:
    @staticmethod
    def find_spec(fullname,path=None,target=None):
        if fullname=='scipy':
            for key in science:
                dest=root/key
                if not dest.exists():
                    temp=dest.with_suffix(f'.{os.getpid()}.{time.time_ns()}.part')
                    try:
                        write_member(key,temp)
                        try:temp.rename(dest)
                        except FileExistsError:pass
                    finally:temp.unlink(missing_ok=True)
        if fullname=='mpl_toolkits':
            spec=ModuleSpec(fullname,None,is_package=True)
            spec.submodule_search_locations=[str(site/'mpl_toolkits')]
            return spec
        if fullname in extensions:
            key=extensions[fullname]
            dest=root/key
            if not dest.exists():
                temp=dest.with_suffix(f'.{os.getpid()}.{time.time_ns()}.part')
                try:
                    write_member(key,temp)
                    try: temp.rename(dest)
                    except FileExistsError: pass
                finally: temp.unlink(missing_ok=True)
            return spec_from_file_location(fullname,str(dest))
        for base in ('','setuptools/_vendor/'):
          stem=base+fullname.replace('.','/')
          for suffix in ('/__init__.py','.py'):
            key='modules/'+stem+suffix
            if key in entries:
                filename=str(site/(stem+suffix))
                loader=Embedded(fullname,filename)
                loader.key=key
                return spec_from_file_location(fullname,filename,loader=loader)

sys.meta_path.insert(sys.meta_path.index(PathFinder),Finder)
sys.path.append(os.getcwd())
import runpy
runpy.run_module('manimlib',run_name='__main__',alter_sys=True)
