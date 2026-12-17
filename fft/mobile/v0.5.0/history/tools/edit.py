from pathlib import Path
import difflib,zipfile,hashlib,re
from tree_sitter import Parser, Language
import tree_sitter_swift,tree_sitter_kotlin
for folder,names,lang in [('android',['FftApp.kt','FftController.kt'],tree_sitter_kotlin),('ios',['ContentView.swift','FFTController.swift'],tree_sitter_swift)]:
 root=next(Path(folder).iterdir())
 parser=Parser(Language(lang.language()))
 patch=[]
 for name in names:
  p=next(root.rglob(name))
  orig=p.read_text()
  out=[]
  for l in orig.splitlines(True):
   if '"' in l:
    cue=any(x in l for x in ['"RATE"','4-BEAT CUE','detected cadence','Motion cadence check','Calculated cue rate','Calculated metronome rate'])
    if cue:
     l=l.replace(' bpm',' SPM').replace('"RATE"','"TARGET"').replace('4-BEAT CUE','TARGET SPM').replace('Calculated cue rate','Target cadence').replace('Calculated metronome rate','Target cadence')
    elif any(x in l for x in ['heartRateBpm','Heart rate avg','HR hard','heart rate reached','current HR']):
     l=l.replace(' bpm',' BPM').replace('(bpm)"','(BPM)"').replace('$ceiling)',' $ceiling BPM)').replace(r'\(ceiling))"',r'\(ceiling) BPM)"')
    l=l.replace('BEATS / MIN','TARGET · SPM').replace('4-beat step cycle','steps per minute')
    if 'Text(bpm?.toString()' in l:l=l.replace('fontSize=58.sp','color=MaterialTheme.colorScheme.primary, fontSize=58.sp')
    if 'Text(bpm.map' in l or 'detected cadence' in l:l=l.replace('FFTColor.ice','FFTColor.cyan').replace('learning…"}")','learning…"}", color=MaterialTheme.colorScheme.primary)')
    if 'Text("TARGET · SPM"' in l:l=l.replace('onSurfaceVariant','primary')
    if 'Text("♥ $it")' in l:l=l.replace('Text("♥ $it")','Text("$it BPM", color=Color(0xFFFF9191))').replace('Favorite, null','Favorite, null, tint=Color(0xFFFF9191)')
    if 's.heartRateBpm != null) MaterialTheme' in l:l=l.replace('MaterialTheme.colorScheme.primary','Color(0xFFFF9191)')
    if 'Text("Heart rate avg' in l and folder=='android':
     out.append('            if (s.elapsedSec > 0) Text("Average cadence %.1f SPM".format(s.detectedSteps * 60.0 / s.elapsedSec), color=MaterialTheme.colorScheme.primary)\n')
     l=l.replace(' BPM")',' BPM", color=Color(0xFFFF9191))')
    if 'Text("Heart rate avg' in l and folder=='ios':
     out.append('            if summary.elapsedSec > 0 { Text(String(format: "Average cadence %.1f SPM", Double(summary.detectedSteps) * 60.0 / Double(summary.elapsedSec))).foregroundStyle(FFTColor.cyan) }\n')
     l=l.replace('FFTColor.ice','FFTColor.pulse')
    if 'heart.fill' in l or 'controller.heartRateBpm == nil ?' in l:l=l.replace('FFTColor.cyan','FFTColor.pulse').replace(r'Label("\(hr)"',r'Label("\(hr) BPM"')
    l=l.replace('FFT cues four beats per cycle.', 'Each cue calls for one step. SPM measures steps per minute and BPM measures heartbeats per minute.').replace('The cue is four beats per cycle, so the metronome rate is 4 × cycle rate.', 'Each cue calls for one step. Target cadence in steps per minute (SPM) is four times the cycle rate. BPM measures heartbeats per minute.')
   if 'static let danger =' in l:out.append('    static let pulse = Color(red: 1, green: 145/255, blue: 145/255)\n')
   l=l.replace('danger ? FFTColor.danger : FFTColor.ice','danger ? FFTColor.danger : (title == "HEART" ? FFTColor.pulse : (title == "TARGET" ? FFTColor.cyan : FFTColor.ice))')
   l=l.replace('if(danger) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.onSurface)', 'if(danger) MaterialTheme.colorScheme.error else when(label) { "HEART" -> Color(0xFFFF9191); "TARGET" -> MaterialTheme.colorScheme.primary; else -> MaterialTheme.colorScheme.onSurface })')
   out.append(l)
  data=''.join(out)
  p.write_text(data)
  rel=str(p.relative_to(root))
  patch.extend(difflib.unified_diff(orig.splitlines(True),out,'a/'+rel,'b/'+rel))
  def errors(n):
   if n.is_error or n.is_missing: yield (n.start_point.row+1,n.type)
   for c in n.children:
    if c.has_error:yield from errors(c)
  for src in [orig,data]:print(name,list(errors(parser.parse(src.encode()).root_node))[:10])
 (root/'FFT_display.patch').write_text(''.join(patch))
