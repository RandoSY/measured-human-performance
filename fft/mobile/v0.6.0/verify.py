from pathlib import Path
import hashlib,zipfile
root=Path(__file__).resolve().parent
for line in (root/'SHA256SUMS').read_text().splitlines():
    digest,path=line.split('  ',1)
    if hashlib.sha256((root/path).read_bytes()).hexdigest()!=digest: raise ValueError(path)
for platform in ['Android','iOS']:
    with zipfile.ZipFile(root/f'downloads/FFT_{platform}_0.6.0.zip') as z:
        files={str(p.relative_to(root/'source')):p for p in (root/f'source/FFT_{platform}').rglob('*') if p.is_file()}
        if set(files)!=set(z.namelist()): raise ValueError('Unexpected file list')
        for name,p in files.items():
            if p.read_bytes()!=z.read(name): raise ValueError(name)
print('All SHA-256 checks and expanded project comparisons passed.')
