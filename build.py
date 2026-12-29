"""Build a relocatable development tree from the verified Portable v1.0.0 ZIP."""
import hashlib, io, shutil, subprocess, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / 'manimgl-selfcontained-win64.zip'
DIGEST = '7a684cdcbe906c4fc55a1f4b0611f4cbf3d18c2a414bede5736d70ced11dffbe'

def build(src, dst):
    with src.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != DIGEST:
            raise ValueError('Expected the original Portable 1.0.0 ZIP')
        dst.mkdir(parents=True, exist_ok=False)
        with zipfile.ZipFile(stream) as z:
            z.extract('python/libs/python312.lib', ROOT/'lab')
            for info in z.infolist():
                if info.is_dir():
                    continue
                name = info.filename
                if name.startswith('python/'):
                    rel = name[7:]
                    if rel.startswith(('include/', 'libs/', 'Scripts/', 'Lib/site-packages/','python.exe','pythonw.exe')):
                        continue
                elif name.startswith('manim-env/Lib/site-packages/'):
                    rel = name[len('manim-env/'):]
                    if Path(rel).name in ('_virtualenv.pth', '_virtualenv.py'):
                        continue
                elif name.startswith('manim-env/Scripts/'):
                    rel = name[len('manim-env/Scripts/'):]
                    if not (rel.startswith('texmf/') or rel in ('ffmpeg.exe','tectonic.exe','dvisvgm.exe')):
                        continue
                elif name == 'tectonic-cache.zip':
                    with zipfile.ZipFile(io.BytesIO(z.read(info))) as cache:
                        cache.extractall(dst)
                    continue
                elif name.startswith('LICENSES/') or name in ('THIRD-PARTY.md','demo.py','LICENSE','showcase.py'):
                    rel = name
                else:
                    continue
                target = dst / rel
                target.parent.mkdir(parents=True,exist_ok=True)
                with z.open(info) as source, target.open('wb') as out:
                    shutil.copyfileobj(source, out)
    patch_tex(dst / 'Lib/site-packages')
    subprocess.run(['cmd.exe','/d','/c','compile.cmd'],cwd=ROOT,check=True)

def patch_tex(packages):
    f = packages/'manimlib/utils/tex_file_writing.py'
    body = f.read_text(encoding='utf8')
    key = '_find_tectonic(),'
    if body.count(key) != 1:
        raise ValueError('Unexpected Tectonic command')
    f.write_text(body.replace(key, key+' "--only-cached",'), encoding='utf8')

if __name__ == '__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else ARCHIVE, ROOT/'runtime')
