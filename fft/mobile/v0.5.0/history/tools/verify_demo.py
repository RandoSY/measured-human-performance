from pathlib import Path
import hashlib, zipfile, plistlib, xml.etree.ElementTree as ET
from tree_sitter import Parser,Language
import tree_sitter_swift,tree_sitter_kotlin
for platform,ext,lang in [('Android','kt',tree_sitter_kotlin),('iOS','swift',tree_sitter_swift)]:
 root=Path('demo/FFT_'+platform)
 manifest=root/'SOURCE_SHA256.txt'
 files=[p for p in sorted(root.rglob('*')) if p.is_file() and p!=manifest and not set(p.relative_to(root).parts)&{'build','.gradle','.kotlin','local.properties','.DS_Store'}]
 parser=Parser(Language(lang.language()))
 for p in files:
  assert not p.name.endswith(('.keystore','.jks','.p12'))
  if p.suffix=='.'+ext:
   assert not parser.parse(p.read_bytes()).root_node.has_error,p
  if p.suffix=='.xcscheme':ET.parse(p)
  if p.suffix=='.plist':plistlib.loads(p.read_bytes())
 if platform=='iOS':
  proj=next(root.rglob('project.pbxproj')).read_text()
  for p in root.rglob('*.swift'):assert p.name+' in Sources' in proj
  data=(root/'FFT/ContentView.swift').read_text().split('private struct DemoFrame')[1]
 else:data=next(root.rglob('DemoScreen.kt')).read_text()
 for token in ['FFTController','FftController','ProfileStore','HeartRateManager','saveSettings','connectHeartRate']:assert token not in data
 assert 'SIMULATED DATA' in data
 manifest.write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(root))+'\n' for p in files))
 name='FFT_'+platform+'_Demo_Live_0.5.0.zip'
 with zipfile.ZipFile(name,'w',zipfile.ZIP_DEFLATED) as z:
  for p in files+[manifest]:z.write(p,p.relative_to(root.parent))
 with zipfile.ZipFile(name) as z:
  assert z.testzip()==None
  print(name,len(z.namelist()),'verified')
