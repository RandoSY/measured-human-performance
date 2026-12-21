from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from math import *
for n,t in [('r','400Regular'),('b','700Bold'),('s','700Bold')]:
 fm.registerFont(TTFont(n,'fonts/IBMPlexSans_'+t+'.ttf'))
fm.registerFont(TTFont('m','fonts/DejaVuSansMono.ttf'))
file='../downloads/FFT_User_and_Programmers_Guide_v0.7.2.pdf'
c=canvas.Canvas(file,pagesize=(612,792),invariant=1);c.setCreator('Project ATLAS • FFT documentation');c.setTitle("Fair Fitness Testing | User and Programmer’s Guide • v0.7.2");c.setAuthor("Randall S. Young, Ed.S. • Project ATLAS");c.setSubject("Android and iPhone • Demo, Live, software design and bench verification")
N='#0A2034';T='#006E73';A='#44E3DC';R='#B33745';C='#FF8F8D';M='#435C70';G='#D7E3E8';L='#F0F6F8';W='#FFFFFF';K='#DCF5F2'
def box(x,y,w,h,col,rad=0):
 c.setFillColor(HexColor(col));c.roundRect(x,792-y-h,w,h,rad,stroke=0,fill=1)
def line(x,y,x2,y2,col=G,l=1):
 c.setStrokeColor(HexColor(col));c.setLineWidth(l);c.line(x,792-y,x2,792-y2)
def txt(x,y,t,z=11,f='r',col=N,al='l',limit=None):
 w=fm.stringWidth(t,f,z)
 if limit and w>limit+.1:print('WIDE',p,t,w,limit)
 c.setFont(f,z);c.setFillColor(HexColor(col));{'l':c.drawString,'c':c.drawCentredString,'r':c.drawRightString}[al](x,792-y,t)
def para(x,y,t,w=516,z=11.5,ld=16,f='r',col=N):
 for s in simpleSplit(t,f,z,w):
  txt(x,y+z,s,z,f,col,limit=w);y+=ld
 return y
def link(rect,to):
 x,y,w,h=rect;area=(x,792-y-h,x+w,792-y)
 if type(to)==int:c.linkRect('',str(to),area,relative=0,thickness=0)
 else:c.linkURL(to,area,relative=0,thickness=0)
def start(i,title,group=''):
 global p,y
 p=i;c.bookmarkPage(str(i));c.addOutlineEntry(title,str(i))
 if i==1:return
 box(0,0,612,6,T);txt(48,35,'FFT   /   0.7.2    •    PREVIEW',10,'b',T);txt(564,35,group.upper(),9,'s',M,'r');line(48,46,564,46)
 txt(48,89,title,27,'b',N,limit=520);y=110
def end():
 print(p,round(y))
 if p>1:
  line(48,750,564,750);txt(48,770,'PROJECT ATLAS    /    MEASURED HUMAN PERFORMANCE',8,'s',M)
  txt(490,770,'Start',9,'b',T,'r');link((437,754,60,22),1)
  txt(564,770,'%02d   /   08'%p,9,'b',N,'r')
 c.showPage()
def body(t):
 global y
 y=para(48,y,t)+10
def lead(t):
 global y
 y=para(48,y,t,516,13,18,'s',M)+15
def h(t):
 global y
 txt(48,y+16,t,15,'b',T);y+=26
def note(title,t,red=False):
 global y
 col=R if red else T;hh=42+len(simpleSplit(t,'r',11,484))*15
 box(48,y,516,hh,'#FFF0EB' if red else K,6);box(48,y,3,hh,col)
 txt(63,y+19,title,11,'b',col);para(63,y+26,t,484,11,15);y+=hh+13
def step(i,title,t):
 global y
 box(48,y,28,28,N,7);txt(62,y+19,str(i),12,'b',A,'c');txt(88,y+12,title,12.5,'b');y=para(88,y+18,t,476,11.2,15.2)+13
def table(labels,rows,widths,z=10.6,ld=14,pad=8):
 global y
 box(48,y,516,26,N,3);x=48
 for t,w in zip(labels,widths):txt(x+9,y+17,t,9.5,'s',W,limit=w-15);x+=w
 y+=26
 for j,row in enumerate(rows):
  ht=2*pad+max(len(simpleSplit(t,'s' if k==0 else 'r',z,widths[k]-17)) for k,t in enumerate(row))*ld
  box(48,y,516,ht,L if j%2==0 else W);x=48
  for k,(t,w) in enumerate(zip(row,widths)):
   para(x+9,y+pad-1,t,w-17,z,ld,'s' if k==0 else 'r',T if not k else N);x+=w
  y+=ht;line(48,y,564,y,G,.5)
 y+=15
start(1,'Choose an exercise')
box(0,0,612,290,N)
c.drawImage('../source/FFT_Android/app/src/main/res/mipmap-xxxhdpi/ic_launcher.png',459,617,105,105)
txt(48,52,'PROJECT ATLAS     /     ANDROID + iPHONE     /     0.7.2 PREVIEW',11,'b',A)
txt(48,123,'Fair Fitness Testing',42,'b',W)
txt(48,162,'User and Programmer’s Guide',23,'r',W)
txt(48,223,'What changes when you march a little faster?',17,'b',A)
txt(48,251,'Try Seated March in Demo. Leave the phone on a table and watch.',12,'r',W)
y=316
lead('Start with Participant setup, then Save & choose exercise. Every exercise has a silent Demo and a Live option.')
table(['EXERCISE','WHAT SETS THE PACE','WHAT FFT CAN CHECK'],[
('Seated March','Choose a target cadence. Alternate feet from a stable chair.','Record a manual count and your heart rate response.'),
('Standing March','Choose a target cadence. March in place on level ground.','Review this history separately from seated sessions.'),
('Step-Up','Enter mass, step rise and power to calculate a cadence.','Compare phone motion with four intended steps per ascent cycle.')],[127,192,197],11,15,10)
note('One sound, one intended step','A cadence prompt tells you when to place one foot. Cadence uses steps per minute (SPM). Heart rate uses beats per minute (BPM). A prompt alone cannot verify a step.')
for i,t in enumerate(['Try the demo','Run Live','Install & test','Code & limits']):
 x=48+i*131;box(x,668,122,38,T,6);txt(x+61,692,str(i+2)+'   '+t,10,'b',W,'c');link((x,668,122,38),i+2)
txt(48,730,'6   BCC research →',10,'b',T);link((48,711,150,24),6)
txt(225,730,'7   Step-Up preflight →',10,'b',T);link((225,711,165,24),7)
txt(405,730,'8   Participant setup →',10,'b',T);link((405,711,160,24),8)
txt(48,755,'Randall S. Young, Ed.S.    /    Project ATLAS',10,'b',M)
txt(564,755,'20 DEC 2026',10,'b',M,'r')
end()
start(2,'Try Seated March','01   /   Demo')
lead('On Participant setup, leave fields blank or review saved values. Save & choose exercise → Seated March → Demo. Start the silent demo at the example settings. No movement, monitor or Bluetooth permission is needed.')
box(48,y,516,156,N,10)
txt(68,y+27,'SIMULATED EXAMPLE     /     30 SECONDS',10,'b',W)
for j,(title,val,caption,col) in enumerate([('Target cadence','60 SPM','one prompt per second',A),('Heart rate','90 BPM','start 72 BPM',C),('Change','+18 BPM','current minus start',W)]):
 x=68+164*j;txt(x,y+60,title,11,'b',W);txt(x,y+96,val,23,'b',col);txt(x,y+126,caption,10,'r',W)
y+=177
step(1,'Watch the two numbers','Target cadence controls the prompt timer. The simulated heart rate responds gradually. In Live, the monitor supplies that reading independently.')
step(2,'Change one thing','Try Faster once. The target increases by 5 SPM. Slower reverses the change. At 60 SPM the interval is one second. At 65 SPM it is about 0.92 seconds.')
step(3,'Pause, then resume','The active clock and prompts pause together. Resume restarts pacing. In Live, heart rate monitoring continues throughout the pause.')
step(4,'Watch recovery','Stop and recover ends pacing. The demo shows a simulated return toward the starting value over 60 seconds. End recovery skips the remaining interval.')
note('A useful question for a real comparison','If cadence increases, does the person lift each foot as far? Keep chair height, lift range, arm movement and duration consistent. A shorter lift can change effort even at the same pace.')
body('Step-Up has a separate, fixed 45-second demo. Its 30-second stepping sequence and 15-second recovery use scripted data.')
end()
start(3,'March with a monitor','02   /   Live')
lead('Begin with a bench test. Use a clinician-approved plan and heart rate limit for physical exercise. FFT cannot establish a safe intensity or physically stop movement.')
step(1,'Prepare the movement','For seated marching, use a stable chair without wheels. Keep the phone within reach. Alternate left and right feet. Each return to the floor counts as one step. A left–right pair counts as two.')
step(2,'Set pace and duration','Review saved participant context. Choose Seated March or Standing March → Live. Set agreed cadence and duration. Enter your personal heart rate stop limit. The app supplies no default limit.')
step(3,'Connect the sensor','Activate your Polar H9/H10 or compatible Bluetooth monitor. Allow Bluetooth access, tap Scan for Polar / BLE, then select the device. Check that a current reading appears below your limit.')
step(4,'Start and observe','Check media volume. Tap Start marching. Follow one cadence prompt per intended step. Have an observer count both feet during active time only. Stop if unwell, regardless of the display.')
step(5,'End the session','Tap Stop and recover or let the timer expire. Remain at rest with the monitor connected. Keep FFT visible for the one-minute sample. A dash means the value is unavailable.')
step(6,'Save only if wanted','Enter counted steps and effort from 0 (none) to 10 (maximal), or leave them blank. Tap Save on phone to store the optional participant context and result. Return to that Live exercise to see or clear the latest ten summaries.')
note('Read the result in context','Start is the reading at launch, which may differ from resting heart rate. Change is current minus start. Recovery drop is end minus the one-minute reading. A negative drop means the later reading was higher. FFT assigns no clinical score.',True)
end()
start(4,'Install and check the preview','03   /   Checkout')
h('Android 8 or later')
body('Use the GitHub release link below to download FFT_0.7.2_preview.apk and install it on Android 8 or later. This debug package installs alongside 0.7.1 and earlier previews; re-enter your profile. Developers can build source/FFT_Android with JDK 17 and SDK 36.')
h('Mac mini and iPhone SE')
step(1,'Open the Xcode project','Open source/FFT_iOS/FFT_iOS.xcodeproj on the Mac. Select FFT and an iOS 17 or later simulator. Press Command-R. Save the blank participant form; try the three Demo buttons.')
step(2,'Set up signing','Use an iPhone SE running iOS 17 or later. In Xcode Settings, add your Apple account. Select the FFT target → Signing & Capabilities. Choose automatic signing, your team and a unique test bundle identifier.')
step(3,'Install on the iPhone','Connect the unlocked phone by data cable. Trust the Mac. If prompted, enable Developer Mode under Privacy & Security and follow the restart prompts. Select the phone in Xcode and press Command-R.')
h('Bench checks before physical use')
table(['TEST','EXPECTED RESULT'],[
('March Demo at 60 SPM','30 prompts in 30 uninterrupted seconds under normal timing. No audio or sensor data.'),
('Live with BLE simulator','Use synthetic readings. Confirm audio, pause, resume, manual stop and a one-minute reading.'),
('Interrupt a run','Test the limit, disconnect, signal loss and backgrounding separately. Confirm prompts stop and the reason appears.'),
('Small display','Check that Stop and recover remains visible. Compare prompt timing with a stopwatch.')],[163,353])
txt(48,y+18,'Download the verified APK and checksum  →',12,'b',T);link((48,y,380,30),'https://github.com/RandoSY/measured-human-performance/releases/tag/fft-v0.7.2-preview')
end()
start(5,'How the software works','04   /   Programmer')
lead('The Live protocols share a locally saved participant profile. Marching uses a separate timing engine and manual cadence; it does not compute mechanical power.')
h('Timing and measurement')
body('Marching uses a monotonic clock. Prompt interval in seconds = 60 ÷ target SPM. The control range is 20–160 SPM in steps of 5. Active duration is 15–600 seconds in steps of 15. These are software bounds only. Heart rate never increases the target automatically.')
body('Manual cadence = counted footfalls × 60 ÷ active seconds. For example, 28 counted steps in 30 seconds gives 56 SPM even if FFT scheduled 30 prompts. A missing count stays unverified. Step-Up separately models one ascent for every four footfalls.')
h('Live signal handling')
body('March Live requires a reading less than five seconds old below the entered limit. Eight seconds without an accepted sample ends the session. Disconnection, reaching the limit or leaving the foreground also ends it. Recovery uses the first accepted sample 60–63 seconds after stopping. An early exit leaves the drop blank.')
table(['PLATFORM','SOURCE AND CHECKS'],[
('Android','March.kt and ui/MarchScreen.kt. Use JDK 17, SDK 36 and ./gradlew testDebugUnitTest assembleDebug in FFT_Android.'),
('iPhone','Models.swift and ContentView.swift. In FFT_iOS run bash CheckMarch.command and bash CheckDemo.command. Build the app itself with Xcode.'),
('Bluetooth','Heart Rate Service 180D and Measurement 2A37. A BLE simulator appears as Live. Label simulator records separately.')],[115,401])
note('Verification boundary','Profile validation and round-trip checks complement the existing cadence, BCC, Demo and March model tests. See the release evidence for verified build results. Physical-phone and participant testing remain open.')
end()
start(6,'Compare composition models','05   /   BCC research')
lead('A separate, optional calculator asks whether accounting for assumed lean mass could improve workload fairness. It is not a validated exercise prescription.')
step(1,'Choose the research option','On either phone, choose Step-Up · BCC research. Select a fictional case, then set baseline mechanical watts and step rise. No personal measurements are accepted.')
step(2,'Compare and export','Toggle Apply BCC to highlight the selected model; both results stay visible. Share synthetic CSV exports both workloads and cadences, the assumed masses, WHtR, factor and selected model as text.')
h('A model, not an established optimum')
body('C = min(1, (lean mass ÷ actual mass) ÷ 0.8). Corrected watts = baseline watts × C. Footfalls/min = 240 × watts ÷ (actual mass × 9.80665 × rise in metres). Actual mass stays in the physics. The 0.8 reference is arbitrary; the cap precludes increasing workload.')
table(['CASE B (FICTIONAL)','STANDARD','WITH BCC'],[
('90 kg actual / 54 kg lean','30.0 W','22.5 W'),
('175 cm height / 110 cm waist','WHtR = 0.629','C = 0.750'),
('15 cm step rise','54.4 SPM','40.8 SPM')],[230,143,143])
note('Two independent measurements','WHtR = waist ÷ height. It is context, not a body-fat or lean-mass estimate. No threshold triggers the correction. The comparison deliberately changes watts; it does not make the same watts easier.')
note('Research-only boundary','No prompts, timers, Bluetooth, movement, participant history or personal measurements. BCC does not change the standard Live calculation. Validate physiological effort independently before any supervised real-world study.',True)
end()
start(7,'Step-Up: power first, cadence second','06   /   Preflight')
lead('FFT selects the stepping cadence from the prescribed external mechanical power, actual mass and platform rise. The operator never sets cadence independently in standard Step-Up Live.')
step(1,'Enter the prescribed test settings','Choose Step-Up → Live → Setup. Confirm shared actual mass (kg). Enter rise (cm) and target external mechanical power (W) from your approved protocol. Save Setup. The calculated cycle rate and footfalls/min update automatically.')
step(2,'Check the calculated cadence','The Home screen displays target watts, rise and calculated SPM. Calculated cadence valid is checked only for the unrounded 40–240 SPM inclusive range.')
h('Bench examples only — no physical exercise')
table(['MASS / RISE','POWER','RESULT','PREFLIGHT'],[
('90 kg / 15 cm','10 W','18.1 SPM','Blocked: below'),
('90 kg / 15 cm','30 W','54.4 SPM','Cadence valid'),
('90 kg / 15 cm','200 W','362.6 SPM','Blocked: above')],[152,91,117,156])
step(3,'Complete the rest of preflight','Connect a fresh standard BLE heart-rate signal, set the approved HR stop limit, and meet motion/sensor permissions. START FFT remains disabled if any requirement fails. Correct the prescribed setup instead of manually overriding or clamping cadence.')
note('One source of truth','Target SPM = 240 × P ÷ (m × 9.80665 × h), where h is in metres. Setup, Home and Start use the same equivalent power-boundary check. Software entry bounds: mass 20–350 kg, rise 5–50 cm and power 5–500 W.')
note('Software bounds, not exercise clearance','The 40–240 SPM gate is a technical range only. It does not establish safe physiological intensity. Seated/standing March use manual cadence; Demo and BCC remain separate simulations.',True)
end()
start(8,'One shared participant setup','07   /   Participant')
lead('A single participant profile is now available before exercise selection on both Android and iPhone. Enter details once and reuse them.')
step(1,'Enter or review your profile','At launch, the participant form shows any saved name/ID, age, sex, height (cm) and actual mass (kg). All fields may be left blank for demos. Check units. Use an optional pseudonymous ID.')
step(2,'Save and choose exercise','Tap SAVE & CHOOSE EXERCISE. The chooser shows the profile and an Edit participant setup button. On reopening the app, saved fields reappear. Editing only the profile does not overwrite test settings.')
table(['EXERCISE','HOW THE PROFILE IS USED'],[
('Step-Up Live','The original Setup tab is prefilled. Edits saved there update the same profile. Mass enters the power-to-cadence model.'),
('March Live','Shows the same participant. Manually set cadence, duration and approved HR limit. Saved summaries include a profile snapshot.'),
('Demo / BCC','Anonymous simulated values only; no participant measurements affect these modes.')],[133,383],10.4,14,7)
note('Bench checkout','With synthetic ID Case A, mass 90 kg, height 175 cm, save the form. Enter Step-Up Live Setup; use 15 cm and 30 W: 54.4 SPM. Change mass to 180 kg, save, and verify 27.2 SPM is blocked. Return to chooser; March Live displays the new mass; it still has manual cadence.')
note('Privacy and installation','The profile and optional March history are local; iOS backup settings may apply. Use a pseudonym, clear histories when sharing a phone, and edit or blank fields as needed. Android 0.7.2 is installed separately from 0.7.1. These are synthetic software checks, not exercise instructions.',True)
end()
c.save()
