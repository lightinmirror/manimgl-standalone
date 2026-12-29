"""Run with the exact same 3.12 interpreter as the embedded runtime."""
from pathlib import Path
import os, sys, zipfile, marshal, warnings

if sys.version_info[:3] != (3,12,10):
    raise RuntimeError('Use the release archive CPython 3.12.10')
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lean import adjust
hot=set(Path('hot-modules.txt').read_text().splitlines())
warnings.simplefilter('ignore', SyntaxWarning)

def replace(src,needle,value):
    if src.count(needle)!=1: raise ValueError(needle)
    return src.replace(needle,value)

def patch(key,data):
    if key=='modules/manimlib/utils/tex_file_writing.py':
        data=replace(data, b'defined = set(_DEFINED_GLYPH_RE.findall(svg))',
            b'defined = __import__("mgl_boot").defined_glyphs(svg, _DEFINED_GLYPH_RE)')
        return replace(data,b'_find_tectonic(), "--only-cached",',
            b'_find_tectonic(), "--only-cached", "--bundle", __import__("mgl_boot").tex_bundle(),')
    if key!='modules/manimlib/scene/scene_file_writer.py':return data
    src=replace(data.decode(),'self.ffmpeg_bin = _resolve_ffmpeg_bin(ffmpeg_bin)',
        'self.ffmpeg_bin = ffmpeg_bin')
    src=replace(src,'self.writing_process = sp.Popen(command, stdin=sp.PIPE)',
        '''self.writing_process = None
        if (os.getenv("MGL_ENCODER") == "mf" and ext.lower()==".mp4"
                and self.video_codec=="libx264" and self.pixel_format=="yuv420p"
                and self.gamma==self.saturation==1 and not getattr(self,"includes_sound",False)):
            from mgl_boot import native_pipe
            self.writing_process = native_pipe(self.temp_file_path,width,height,fps)
        if self.writing_process is None:
            command[0] = _resolve_ffmpeg_bin(self.ffmpeg_bin)
            self.writing_process = sp.Popen(command, stdin=sp.PIPE)''')
    src=replace(src,'self.writing_process.wait()\n        self.writing_process.terminate()',
        'if self.writing_process.wait():\n            raise RuntimeError("Video encoding failed")')
    src=replace(src,'self.ffmpeg_bin,\n            "-i",','_resolve_ffmpeg_bin(self.ffmpeg_bin),\n            "-i",')
    return src.encode()

assets=[]
with zipfile.ZipFile('lab/dependencies.zip') as source, zipfile.ZipFile('lab/optimized.tmp','w',zipfile.ZIP_DEFLATED,compresslevel=3) as out:
    for key in source.namelist():
        if '/bundles/' in key and key.startswith('tex/'):
            parts=key.split('/')
            if len(parts[-2])==64 and '/data/' in key:
                digest=parts[-2]
                assets.append(parts[-1])
                out.writestr(parts[-1],source.read(key))
            continue
        if key.startswith(('native/Lib/site-packages/scipy/','modules/scipy/',
                           'native/Lib/site-packages/numpy/','modules/numpy/')):
            if '/tests/' in key or key.endswith('.dll.a'): continue
        data=patch(key,adjust(key,source.read(key)))
        out.writestr(key,data)
        if key in hot:
            code=compile(data,key,'exec',dont_inherit=True)
            out.writestr('bytecode/'+key,marshal.dumps(code))
            hot.remove(key)
    if hot or len(set(assets))!=909: raise RuntimeError((hot,len(assets)))
    out.writestr('SHA256SUM',digest+'\n')
    out.writestr('bundle-list.txt','\n'.join(assets+['SHA256SUM']))
Path('lab/optimized.tmp').replace('lab/optimized.zip')
