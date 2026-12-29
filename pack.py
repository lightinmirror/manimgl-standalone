"""Build from runtime/. Reuse the packed dependencies with --relink after boot edits."""
from pathlib import Path
import hashlib, os, shutil, subprocess, sys, zipfile

root=Path(__file__).resolve().parent
os.chdir(root)
lab=Path('lab')
lab.mkdir(exist_ok=True)
out=Path('out')
out.mkdir(exist_ok=True)
core=['vcruntime140.dll','vcruntime140_1.dll','python3.dll','python312.dll']
bundle=lab/'dependencies.zip'

def classify(rel):
    parts=rel.parts
    name=rel.as_posix()
    if name in core+['manimgl.exe','demo.py','showcase.py'] or '__pycache__' in parts or rel.suffix in ('.pyc','.whl'):
        return
    if parts[0]=='Lib' and len(parts)>1:
        if parts[1]=='site-packages':
            if rel.suffix=='.py':
                return 'modules/'+name[18:]
        elif rel.suffix=='.py':
            return name[4:]
    if parts[0] in ('TectonicProject','texmf','tectonic.exe','dvisvgm.exe'):
        return 'tex/'+name
    if name=='ffmpeg.exe':
        return 'video/'+name
    if parts[0] in ('LICENSES','LICENSE.txt','THIRD-PARTY.md'):
        return 'notices/'+name
    return 'native/'+name

def pack():
    with zipfile.ZipFile(lab/'deps.tmp','w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        for f in sorted(Path('runtime').rglob('*')):
            key=classify(f.relative_to('runtime'))
            if not key or not f.is_file(): continue
            if key in ('modules/manimlib/utils/tex_file_writing.py','modules/manimlib/scene/scene_file_writer.py'):
                src=f.read_text(encoding='utf8')
                if 'tex_file' in key:
                    src=src.replace('Path(sys.executable).parent','__import__("mgl_boot").ensure("tex")')
                else:
                    src=src.replace('Path(sys.executable).parent / name','__import__("mgl_boot").ensure("video") / name')
                z.writestr(key,src)
            else:
                z.write(f,key)
    (lab/'deps.tmp').replace(bundle)

def compiler():
    from build import ARCHIVE,DIGEST
    required=('python.exe','python312.dll','python3.dll','vcruntime140.dll',
              'vcruntime140_1.dll','Lib/encodings/__init__.py','Lib/zipfile/__init__.py',
              'DLLs/_lzma.pyd','DLLs/_bz2.pyd')
    def ready(folder):
        return all((folder/name).is_file() and (folder/name).stat().st_size for name in required)
    folder=lab/'base/python'
    if not ready(folder):
        folder=lab/'compiler/python'
        if not ready(folder):
            with ARCHIVE.open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=DIGEST:
                    raise ValueError('Wrong release ZIP')
                with zipfile.ZipFile(f) as z:
                    z.extractall(lab/'compiler',[n for n in z.namelist() if n.startswith('python/')])
    if not ready(folder): raise RuntimeError('Incomplete build interpreter')
    return (folder/'python.exe').resolve()

if '--relink' not in sys.argv:
    runner=compiler()
    if '--check-compiler' in sys.argv:
        subprocess.run([runner,'-I','-S','-B','-c','import sys,zipfile,marshal;assert sys.version_info[:3]==(3,12,10);print(sys.executable,sys.version)'],check=True)
        sys.exit()
    if '--reoptimize' not in sys.argv: pack()
    subprocess.run([runner,'-I','-S','-B','optimize.py'],check=True)
bundle=lab/'optimized.zip'
digest=hashlib.sha256()
for path in [bundle,Path('mgl_boot.py'),Path('onefile.c'),Path('mf.cpp')]+[Path('runtime')/n for n in core]:
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):digest.update(block)
version=digest.hexdigest()[:16]
(lab/'version.h').write_text(f'#define BUILD_ID L"{version}"\n')
(lab/'core.rc').write_text(''.join(f'{i} RCDATA "runtime\\\\{name}"\n' for i,name in enumerate(core,101)))
subprocess.run(['cmd','/d','/c','onefile.cmd'],check=True)
tmp=out/'manimgl.tmp'
shutil.copyfile(bundle,tmp)
with zipfile.ZipFile(tmp,'a',zipfile.ZIP_DEFLATED) as z:
    z.write('mgl_boot.py')
with (out/'stage.exe').open('wb') as f:
    for p in (lab/'stub.exe',tmp):
        with p.open('rb') as src:shutil.copyfileobj(src,f)
tmp.unlink()
(out/'stage.exe').replace(out/'manimgl.exe')
print(version,(out/'manimgl.exe').stat().st_size)
