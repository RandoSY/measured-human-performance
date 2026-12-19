from pathlib import Path
import hashlib,zipfile
root=Path(__file__).resolve().parent
for line in (root/'SHA256SUMS').read_text().splitlines():
    digest,path=line.split('  ',1)
    if hashlib.sha256((root/path).read_bytes()).hexdigest()!=digest: raise ValueError(path)
print('All SHA-256 checks passed.')
