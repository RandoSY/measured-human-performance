from pathlib import Path
import hashlib,zipfile,subprocess,tempfile
from tree_sitter import Parser,Language
import tree_sitter_kotlin,tree_sitter_swift
for folder,platform,baseline,source,lang,ext in [('android','Android','v0.4.1','*1.zip',tree_sitter_kotlin,'kt'),('ios','iOS','v0.4','*iOS*.zip',tree_sitter_swift,'swift')]:
 root=next(Path(folder).iterdir())
 parser=Parser(Language(lang.language()))
 with tempfile.TemporaryDirectory() as d:
  with zipfile.ZipFile(next(Path('src').glob(source))) as z:z.extractall(d)
  base=Path(d)/root.name
  subprocess.run(['git','apply','--check',str((root/'FFT_display.patch').resolve())],cwd=base,check=True)
  subprocess.run(['git','apply',str((root/'FFT_display.patch').resolve())],cwd=base,check=True)
  for p in root.rglob('*.'+ext):
   assert (base/p.relative_to(root)).read_bytes()==p.read_bytes()
   if p.name in ['FftApp.kt','FftController.kt','ContentView.swift','FFTController.swift']:
    assert not parser.parse(p.read_bytes()).root_node.has_error
    assert 'BEATS / MIN' not in p.read_text()
 readme=root/'README.md'
 intro=f"""# FFT {platform} display revision • 17 December 2026

Based on the {baseline} source archive. The original build identifiers are unchanged. This is an unsigned source project. The original README follows as historical documentation.

Open this folder in Android Studio for Android or open FFT_iOS.xcodeproj in Xcode for iOS. To review or port just the changes, see FFT_display.patch. The patch is already applied to this copy. For a separate checkout of the original baseline, run `git apply --check FFT_display.patch` from the project root before applying it.

## Display checks

1. Confirm Home, Setup and Test show the prescribed footfall rate in turquoise SPM. Four footfalls make one complete up/up/down/down cycle.
2. Use simulated Bluetooth heart-rate input for bench testing. Verify the red heart display uses BPM. Check that disconnect and limit warnings remain visible.
3. Confirm target cadence and detected cadence are distinct. At completion, average cadence equals detected steps times 60 divided by elapsed seconds. A zero-second stop omits the average.
4. For a 180-second reference run with 253 steps, expect 84.3 SPM. The archived demonstration had a target of 87 SPM and simulated heart rate of 94 BPM average and 119 BPM peak. These numbers are examples, never defaults.
5. Verify on a small phone with larger text before release. Confirm the stop button remains accessible. Native build, signing and device testing remain outstanding.

No changes to timing, Bluetooth handling, scoring or stop thresholds. Internal metronome identifiers retain their original names for compatibility.

---

"""
 if not readme.read_text().startswith('# FFT '+platform+' display revision'):readme.write_text(intro+readme.read_text())
 manifest=root/'SOURCE_SHA256.txt'
 manifest.write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(root))+'\n' for p in sorted(root.rglob('*')) if p.is_file() and p!=manifest))
 dest=f'FFT_{platform}_Cadence_HR_Source.zip'
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
  for p in sorted(root.rglob('*')):
   if p.is_file():z.write(p,p.relative_to(root.parent))
 with zipfile.ZipFile(dest) as z:
  assert z.testzip()==None
  print(dest,len(z.namelist()),'files verified')
