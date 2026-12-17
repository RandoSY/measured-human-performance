"""Run with Python 3 from any directory. Offline and read only."""
from pathlib import Path
from hashlib import sha256
import zipfile
root=Path(__file__).resolve().parent
files=(root/'SHA256SUMS').read_text().splitlines()
for line in files:
    digest,path=line.split('  ',1)
    if sha256((root/path).read_bytes()).hexdigest()!=digest:
        raise SystemExit('Mismatch: '+path)
for path in sorted((root/'downloads').glob('*.zip')):
    with zipfile.ZipFile(path) as archive:
        for entry in archive.infolist():
            if entry.is_dir(): continue
            if archive.read(entry)!=(root/'source'/entry.filename).read_bytes():
                raise SystemExit('Source mismatch: '+entry.filename)
print('Verified',len(files),'SHA-256 hashes and both expanded source projects.')
