from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from math import *
for n,t in [('r','400Regular'),('b','700Bold'),('s','700Bold')]:
 fm.registerFont(TTFont(n,'../../mobile/v0.5.0/guide/fonts/IBMPlexSans_'+t+'.ttf'))
fm.registerFont(TTFont('m','../../mobile/v0.5.0/guide/fonts/DejaVuSansMono.ttf'))
file='FFT_User_and_Programmers_Guide_v0.5.0_R1.pdf'
c=canvas.Canvas(file,pagesize=(612,792),invariant=1);c.setCreator('Project ATLAS • FFT documentation');c.setTitle("Fair Fitness Testing | User and Programmer’s Guide • v0.5.0");c.setAuthor("Randall S. Young, Ed.S. • Project ATLAS");c.setSubject("Android and iPhone • Demo, Live, software design and bench verification")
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
 box(0,0,612,6,T);txt(48,35,'FFT   /   0.5.0    •    GUIDE R1',10,'b',T);txt(564,35,group.upper(),9,'s',M,'r');line(48,46,564,46)
 txt(48,89,title,27,'b',N,limit=520);y=110
def end():
 print(p,round(y))
 if p>1:
  line(48,750,564,750);txt(48,770,'PROJECT ATLAS    /    MEASURED HUMAN PERFORMANCE',8,'s',M)
  txt(490,770,'Contents',9,'b',T,'r');link((437,754,60,22),2)
  txt(564,770,'%02d   /   16'%p,9,'b',N,'r')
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
def plot(t,dark=False):
 fg=W if dark else N;mute='#AEC9DC' if dark else M;grid='#264056' if dark else G;red=C if dark else R
 def xy(s,b):return (88+s*10,t+132-(b-70)*2.1)
 for b in (70,90,110,120):
  xx,yy=xy(0,b);line(88,yy,538,yy,grid,.65);txt(78,yy+3,str(b),9,'s',mute,'r')
 line(388,t+17,388,t+132,A if dark else T,1)
 for s in [0,10,20,30,45]:
  x,_=xy(s,70);txt(x,t+149,str(s)+' s',9,'s',mute,'c')
 txt(88,t+6,'STEPPING    /    90 SPM',9,'b',A if dark else T);txt(398,t+6,'RECOVERY',9,'b',A if dark else T)
 def hr(s):return 72+s*3//2 if s<30 else 117-2*(s-30)
 for s in range(45):line(*xy(s,hr(s)),*xy(s+1,hr(s+1)),red,2.5)
 for s,dx,dy in [(0,7,-9),(30,-54,-9),(45,-48,19)]:
  x,u=xy(s,hr(s));c.setFillColor(HexColor(red));c.circle(x,792-u,4,fill=1,stroke=0);txt(x+dx,u+dy,str(hr(s))+' BPM',10,'b',fg)
start(1,'Fair Fitness Testing')
box(0,0,612,792,N);box(48,48,52,4,A)
txt(48,81,'PROJECT ATLAS     /     MEASURED HUMAN PERFORMANCE',10,'s',A)
txt(48,168,'Fair Fitness',48,'b',W);txt(48,221,'Testing',48,'b',W)
c.drawImage('../../mobile/v0.5.0/source/FFT_iOS/FFT/Assets.xcassets/AppIcon.appiconset/Icon-1024.png',437,792-233,126,126,mask='auto')
txt(48,272,'User and Programmer’s Guide',25,'s',W)
txt(48,305,'Android  •  iPhone  /  Version 0.5.0  /  Guide revision 1',14,'r','#BBD0DF')
line(48,351,564,351,'#355064')
txt(48,387,'A 45-SECOND DEMONSTRATION',10,'b',W)
plot(430,True)
txt(48,612,'Simulated heart rate   /   43 steps in 30 seconds   /   15 seconds of recovery',11,'r','#BBD0DF')
line(48,659,564,659,'#355064');txt(48,697,'Randall S. Young, Ed.S.',17,'b',W);txt(48,718,'Project lead   •   Project ATLAS',11,'r',A);txt(564,718,'17 DECEMBER 2026',10,'s',W,'r')
y=718;end()
start(2,'Find your starting point','Navigation')
lead('First visit? Install FFT and choose Demo. To review the code, start with the workload calculation and follow a session through the controllers.')
for title,items in [('01    Using the app',['What FFT measures','Install and choose a mode','Follow the 45-second demo','Set up a live session','Read the results','Troubleshoot and verify stops']),('02    Programming and verification',['Calculate the workload','Trace a session','Find the source code','Build on Android and iPhone','Decode and score a session','Bench checkout record']),('03    Project reference',['Evidence and release plan','Downloads and project links'])]:
 h(title)
 for t in items:
  i=globals().get('i',2)+1
  txt(55,y+14,'%02d'%i,11,'b',T);txt(91,y+14,t,11.5,'s');txt(554,y+14,'›',14,'b',T,'r');line(48,y+21,564,y+21);link((48,y,516,22),i);y+=24
 y+=9
note('Navigation','Select any entry or use the PDF bookmarks. The Contents link at the foot of each page returns here. Page 14 is designed for printing and repeat use.');end()
start(3,'What FFT measures','User guide   /   Purpose')
lead('Two people step onto the same platform at the same pace. If one person has more mass, is the test asking both people to do the same work?')
body('Fair Fitness Testing (FFT) begins with that question. The app calculates a target stepping pace from body mass, step height and a chosen external power. It then compares movement with the target and records the heart-rate response.')
for j,(a,b,d) in enumerate([('01','Prescribe','Estimate the pace needed to lift a given mass at the selected power.'),('02','Verify','Compare detected steps with the cadence prompts and target pace.'),('03','Observe','Read the heart-rate signal independently of the motion estimate.')]):
 x=48+j*175;box(x,y,166,135,L,7);txt(x+12,y+23,a,10,'b',T);txt(x+12,y+46,b,15,'b');para(x+12,y+55,d,142,10.7,14)
y+=153
body('For example, a target of 90 SPM sets the time between cadence prompts to 60 ÷ 90 = 0.67 seconds. A monitor reading of 72 BPM describes the heart. It does not set the stepping pace.')
h('What “fair” means here')
body('At a fixed step height, a heavier participant needs fewer ascents per minute to match the same estimated external power. The model does not account for every source of energy expenditure. The same mechanical target can feel different to two people.')
body('Whether this approach improves fairness is a research question. Answering it requires repeatable measurements, comparisons across participants and independent review.')
h('What you can use today')
body('The Android preview is installable. The iPhone package contains an Xcode project. Both include a self-contained demonstration and a live interface for a compatible Bluetooth heart-rate monitor. Physical testing of this version is pending.')
note('Use the demonstration for learning','FFT is an experimental measurement tool. It has no clinical validation. Stopping FFT ends cadence prompts and recording. It cannot physically stop a person from moving.',True);end()
start(4,'Install and choose a mode','User guide   /   Quick start')
lead('Try Demo with the phone on a table. No strap or sensor permissions are needed.')
step(1,'Android 8.0 or later','Open the Android preview APK from page 16 on your phone. Use the Android installer and confirm the app name FFT Demo + Live. This test build has a separate ID, so your earlier installation and settings stay separate.')
step(2,'iPhone with iOS 17 or later','Download the iPhone ZIP on your Mac. Open FFT_iOS.xcodeproj and follow page 12. You can try Demo in an iPhone simulator first. Live Bluetooth and motion checks require a physical phone.')
h('Choose one of the two opening options')
for j,(label,sub,t,color) in enumerate([('LIVE','Polar or other BLE monitor','Choose this for a monitor or an external Bluetooth simulator. Setup and preflight checks apply.','#77E9BC'),('DEMO','Watch a sample test','Choose this for a silent, scripted run. You can pause, resume, replay or exit without saving a measurement.','#96CBFF')]):
 x=48+j*263;box(x,y,253,137,N,8);txt(x+14,y+24,label,12,'b',color);txt(x+14,y+48,sub,13,'s',W);para(x+14,y+59,t,223,11,15,'r','#DAE7F0')
y+=148
y-=6
note('One sound, one intended step','A cadence prompt is the sound FFT makes to tell you when to take a step. Cadence is measured in steps per minute (SPM). Heart rate is measured in beats per minute (BPM).')
h('How to switch')
body('Tap Exit demo to discard the sample. In Live, finish or stop the run, record any results you need, then select Home → Change mode. This disconnects the monitor. Saved profile and setup values remain available.')
note('Keep the sources straight','A simulator sending readings over Bluetooth appears in Live. Mark those trials as simulated in your own records, even when the phone detects real motion.');end()
start(5,'Follow the 45-second demo','User guide   /   Demo')
lead('Demo silently simulates cadence prompts, steps and heart rate. Watch what happens when the simulated participant misses two steps.')
plot(y+7);y+=174
table(['Time','What appears','What changed'],[('0 s','90 SPM  /  72 BPM','Target pace and initial simulated heart rate.'),('10 s','14 of 15 steps  /  93%','The first missed footfall reduces compliance.'),('22 s','31 of 33 steps  /  94%','The example misses a second footfall.'),('30 s','43 steps  /  117 BPM','Stepping ends. The cadence card changes to the average. The count stops increasing.'),('45 s','87 BPM  /  96%','The heart-rate trace has fallen by 30 BPM in 15 seconds. The trial is complete.')],[66,149,301],pad=5)
h('Check the arithmetic')
body('At 90 SPM, 30 seconds gives 45 simulated cadence prompts and 43 steps. The average cadence is 43 ÷ 0.5 = 86 SPM. Demo compliance is 43 ÷ 45 × 100 = 95.56%, rounded to 96%. Live mode uses a separate calculation on page 13.')
body('Use Pause to inspect a reading, Resume to continue, and Replay to start again. If you leave the app during the demo, a retained session pauses.')
note('What the falling line represents','This is a scripted recovery trend. FFT v0.5.0 does not provide a validated live heart-rate recovery score. The demo does not save any participant measurements.');end()
start(6,'Set up a live session','User guide   /   Live')
lead('Live connects to an external Bluetooth Low Energy (BLE) device. A Polar H9 or H10 supplies a heart-rate signal. A BLE simulator can supply a controlled bench signal through the same interface.')
step(1,'Choose Live and open Setup','Use a participant ID if needed. Enter mass in kilograms, target power in watts, step height in centimeters and duration in minutes. Confirm that the mass and height units are correct before saving.')
step(2,'Set limits and cadence prompts','Enter the heart-rate ceiling specified by the test protocol or clinician. Set cadence tolerance. Choose sound or vibration for cadence prompts. On iPhone, use Test Beep to check volume. Tap Save Setup. Recheck the calculated target in SPM.')
step(3,'Allow access to the sensors','On Android, use Grant sensor permissions. Older Android versions may ask for location access for BLE discovery. On iPhone, allow Bluetooth and choose Enable Motion & Fitness. Demo needs no sensor access.')
step(4,'Connect the monitor','Activate the monitor, open Sensors and tap Scan. Select the matching name or device identifier. Confirm a changing or regularly refreshed BPM reading. For a bench trial, select the simulator and label the record accordingly.')
step(5,'Check Home before starting','Confirm the profile, power, height, stop ceiling, motion access and fresh BLE reading. The incoming rate must be below the ceiling. Secure the phone in a consistent position for motion testing. Find Stop Test before starting.')
step(6,'Start, observe and finish','Tap Start FFT. Keep the app in the foreground. Watch cadence in SPM, heart rate in BPM, step count and compliance. Tap Stop Test to end early. Record the summary and any stop reason before leaving Live.')
note('Bench testing first','Use an external simulator when testing signal loss or threshold crossings. Never ask someone to raise their heart rate to trigger a software stop.',True);end()
start(7,'Read the results','User guide   /   Interpretation')
lead('A cadence prompt tells you when to step. A detected step tells you what the phone sensed. Only the heart-rate monitor reports beats per minute.')
top=y
box(48,y,188,421,N,10)
txt(142,y+27,'ANDROID   /   3 MINUTES',10,'b',W,'c')
for j,(label,val,unit,col,desc) in enumerate([('Target cadence','87','SPM',A,'steps per minute'),('Average cadence','84.3','SPM',A,'253 detected steps'),('Average heart rate','94','BPM',C,'simulated  •  peak 119 BPM')]):
 v=y+47+j*108
 line(62,v,222,v,'#33536B')
 txt(142,v+22,label,11,'s',W,'c')
 txt(142,v+60,val+' '+unit,25,'b',col,'c')
 txt(142,v+82,desc,10,'r',W,'c')
line(62,y+371,222,y+371,'#33536B')
txt(142,y+400,'96% compliance',13,'b',W,'c')
x=257;u=top
for label,t,col in [('01    Target cadence','The target was 87 steps per minute. FFT scheduled one cadence prompt for each intended step, whether or not the participant moved.',T),('02    Detected movement','The phone detected 253 steps over 3 minutes. The average was 253 ÷ 3 = 84.3 SPM. This is the observed pace, separate from the target.',T),('03    Cadence prompts','The app logged 263 cadence prompts and reported 96% compliance. Use the logged count. Multiplying the rounded dial by three gives 261 and does not reproduce the logged total.',T),('04    Heart rate','The Bluetooth simulator produced an average of 94 BPM and a peak of 119 BPM. These simulated readings are independent of step timing.',R)]:
 txt(x,u+13,label,12.4,'b',col);u=para(x,u+21,t,305,11.2,15.2)+16
y=max(u,top+425)+4
txt(48,y+10,'Trial data redrawn from the 23 August 2026 Android capture   /   Real motion, simulated heart rate',9.5,'s',M);y+=29
note('How to interpret a completed test','Completion means the timer finished. A high compliance score alone cannot confirm full step height, foot placement or cardiovascular fitness. Keep the test conditions alongside the numbers.');end()
start(8,'Troubleshoot and verify stops','User guide   /   Field reference')
lead('Start with the displayed message. If the trial stopped, preserve the reason and elapsed time before reconnecting or restarting.')
table(['Symptom','What to check'],[
('Start FFT is unavailable','Confirm that Setup was saved. Check motion access, monitor connection and an HR update less than five seconds old. The incoming rate must be below the configured ceiling.'),
('Target out of range','The controller accepts 40–240 SPM. Check kilogram and centimeter entries and the prescribed power. Do not alter an approved protocol just to enable Start.'),
('No monitor appears','Check Bluetooth permissions, monitor activation and device identity. Disconnect any competing connection if needed. Scan again in Sensors.'),
('Connected, no BPM','Check for fresh notifications from the Heart Rate Measurement characteristic. On iPhone inspect the HR connection log. A device name alone is insufficient.'),
('Few or no steps','A stationary phone may register none. Check motion permission, the sensor path and placement. Compare with an independently counted sequence.'),
('Demo paused','Returning from the background can leave the demo paused. Tap Resume. A live test that lost the foreground requires a new run.')],[151,365],10.7,14,7)
h('Why a live run ends')
body('The controller completes a run when the requested duration elapses. It stops early after a manual stop, a reported disconnection, a received rate at or above the ceiling, or a heart-rate update gap longer than eight seconds.')
body('On Android, the activity’s onStop callback ends a running test. On iPhone, leaving the active scene ends it. A brief interruption can therefore behave differently on each platform.')
note('A stop is a software action','The app ends cadence prompts and recording. It cannot guarantee that a stop will be detected in time or prevent an injury. Test these events with simulated inputs.',True);end()
start(9,'Calculate the workload','Programmer’s guide   /   Mechanics')
lead('One cycle has four cadence prompts and four intended steps — up, up, down, down. The calculation counts one upward lift per cycle.')
box(48,y,516,91,N,7);txt(66,y+33,'P = m × g × h × f',20,'s',A);txt(66,y+63,'SPM = 240 × P ÷ (m × g × h)',17,'s',W)
for j,(a,b) in enumerate([('1','UP'),('2','UP'),('3','DOWN'),('4','DOWN')]):
 xx=349+51*j;yy=y+(24 if j in [0,1] else 40);box(xx,yy,44,26,'#214458',4);txt(xx+22,yy+17,a,11,'b',A,'c');txt(xx+22,y+80,b,8,'b',W,'c')
y+=104
body('P is external power in watts. Use mass m in kilograms, g = 9.80665 m/s², height h in meters and frequency f in cycles per second. Divide the input centimeters by 100. Multiply f by 60 seconds and four footfalls to get SPM.')
h('Worked comparison   /   60 W at a 20 cm rise')
table(['Mass','Ascents per minute','Target SPM'],[(str(m)+' kg',f'{3600/(m*9.80665*.2):.1f}',f'{14400/(m*9.80665*.2):.1f}') for m in (60,75,90,105,120,150)],[126,213,177],11,14,6)
body('At 90 kg, one modeled lift requires 90 × 9.80665 × 0.20 = 176.52 joules. Divide 60 W by 176.52 J to get 0.340 cycles per second. That gives 20.4 ascents per minute and 81.6 SPM. A whole-number display rounds the target to 82.')
note('Scope of the calculation','These examples illustrate the formula. The model omits descent energetics, individual movement efficiency and other metabolic costs. Target power is an estimate, not a measured physiological workload.');end()
start(10,'Trace a session','Programmer’s guide   /   Architecture')
lead('FFT separates the simulated timeline from live measurement at launch. Only the Live branch creates a controller for the participant, monitor and motion sensors.')
def node(x,t,w,a,b,fill=L,fg=N):
 box(x,t,w,53,fill,6);txt(x+w/2,t+21,a,11,'b',fg,'c',w-8);txt(x+w/2,t+39,b,9.4,'r',fg,'c',w-8)
def arrow(x,t,x2,t2):
 line(x,t,x2,t2,T,1.4);u=atan2(t2-t,x2-x)
 for d in [-.5,.5]:line(x2,t2,x2-6*cos(u+d),t2-6*sin(u+d),T,1.4)
t=y;node(48,t,516,'Opening screen','Choose one source of data',N,W)
for x in [148,417]:arrow(x,t+53,x,t+75)
node(48,t+75,199,'DEMO','Local clock and scripted values',K);node(270,t+75,294,'LIVE','Profile, workload and cadence prompts',K)
arrow(148,t+128,148,t+155);node(48,t+155,199,'Sample timeline','30 s stepping + 15 s recovery')
for x,a,b in [(270,'Phone motion','Steps and cadence'),(425,'BLE monitor','Heart rate and age')]:
 arrow(x+69,t+128,x+69,t+155);node(x,t+155,139,a,b);arrow(x+69,t+208,x+69,t+235)
arrow(148,t+208,148,t+235);node(48,t+235,199,'Replay or discard','No participant record',N,W);node(270,t+235,294,'Controller and stop rules','Summary or early stop with reason',N,W)
y+=310
h('How the live controller makes decisions')
body('FFT times one cadence prompt per intended step. Movement events update detected steps and observed cadence. BLE notifications update the current rate and its timestamp. The controller checks the threshold when a reading arrives and checks elapsed time and signal age on timer ticks.')
h('Keep data ownership explicit')
body('The profile store preserves setup. A live summary belongs to its current session. Changing mode disconnects the monitor. Demo uses its own counter and clock. Its pause, resume and replay controls cannot start a live test or write a participant result.')
note('Capture → Analyze → Publish','Capture device events, analyze them against the plan, then document the session and evidence source. Publication is a separate project workflow.');end()
start(11,'Find the source code','Programmer’s guide   /   Source map')
lead('Use this map to locate a change on both platforms. Android uses Kotlin and Jetpack Compose. The iPhone app uses Swift, SwiftUI, Core Bluetooth and Core Motion.')
table(['Responsibility','Android','iPhone'],[
('Entry and mode choice','MainActivity.kt, DemoScreen.kt','FFTApp.swift, ContentView.swift'),
('Live screens','FftApp.kt, Theme.kt','ContentView.swift'),
('Session decisions','FftController.kt','FFTController.swift'),
('Inputs and results','Models.kt','Models.swift'),
('Saved preferences','ProfileStore.kt','ProfileStore.swift'),
('Work and cadence','StepPowerCalculator.kt','StepPowerCalculator.swift'),
('Cadence prompts','Metronome.kt','Metronome.swift'),
('BLE and parsing','BleHeartRateClient.kt, HeartRateParser.kt','HeartRateManager.swift'),
('Movement','ImuComplianceMonitor.kt','MotionComplianceManager.swift'),
('Sample timeline','DemoFrame.kt, DemoScreen.kt','DemoFrame and DemoSession in ContentView.swift')],[132,181,203],10.6,14,7)
h('Where to begin')
body('On Android, open FFT_Android and look under app/src/main/java/com/fairfit/fft. The ble, imu and ui folders hold the device adapters and views. On iPhone, open FFT_iOS.xcodeproj and expand the FFT group.')
h('Changing a label or calculation')
body('Use targetCadenceSpm for the requested pace and cadencePromptCount for the number of prompts. Reserve BPM for heart rate. These are naming recommendations for new code. Older identifiers in the archived source may differ.')
end()
start(12,'Build on Android and iPhone','Programmer’s guide   /   Deployment')
lead('Start from the v0.5.0 source archives on page 16. The APK installs directly on Android. The iPhone archive needs Xcode on a Mac.')
h('Android Studio and Gradle')
body('Extract the Android ZIP. Open FFT_Android as the project root. Select JDK 17, install Android SDK 36 and allow Gradle to sync. The project uses Gradle 9.1.0, Android Gradle Plugin 9.0.1 and the Kotlin Compose plugin 2.2.10.')
box(48,y,516,57,N,5)
for j,(os,cmd) in enumerate([('macOS / Linux','./gradlew testDebugUnitTest assembleDebug'),('Windows','gradlew.bat testDebugUnitTest assembleDebug')]):
 txt(60,y+21+j*20,os,10,'s',A);txt(163,y+21+j*20,cmd,10,'m',W)
y+=68
body('Select the debug variant and Run, or install app/build/outputs/apk/debug/app-debug.apk. The debug application ID is com.fairfit.fft.preview.demo. The release ID remains com.fairfit.fft. Preserve the existing release signing key.')
h('Mac mini and iPhone SE')
step(1,'Open the project','Extract the iOS ZIP. In FFT_iOS, open FFT_iOS.xcodeproj and select the FFT scheme. For Demo, choose an installed iPhone simulator with iOS 17 or later and press Command-R.')
step(2,'Set up signing for a phone','In Xcode Settings, add your Apple Account. Under the FFT target, open Signing & Capabilities. Enable automatic signing and select your team. To keep an earlier installation, use a unique test bundle ID.')
step(3,'Pair and run','Use a second- or third-generation SE with iOS 17 or later. Connect it by data cable, unlock and trust the Mac. If prompted, enable Developer Mode in Privacy & Security, restart and confirm. Select the phone in Xcode and press Command-R.')
step(4,'Check the demo model independently','In Terminal, open the FFT_iOS folder and run bash CheckDemo.command. It extracts and tests the Swift model. Run the app separately to verify layout, sensor access and behavior on the SE.')
end()
start(13,'Decode and score a session','Programmer’s guide   /   Data handling')
lead('A received heart rate, a detected footfall and a cadence prompt are three different events. Keep each event’s source and units explicit.')
h('Bluetooth notification path')
body('Scan for the standard BLE Heart Rate Service (0x180D). Connect to the selected peripheral and subscribe to Heart Rate Measurement (0x2A37). FFT uses the standard service without requiring the Polar SDK.')
table(['Payload in hex','Decoder behavior','Expected result'],[('00 48','Flags bit 0 is clear. Read one unsigned byte.','72 BPM'),('01 2C 01','Bit 0 is set. Decode two bytes, low byte first.','300 at parser level only'),('01 2C','A 16-bit value requires a third byte.','Reject incomplete data')],[109,257,150],10.5,14,6)
body('Both clients pass readings in the 30–240 BPM range to the controller. The 300 example checks byte order. It must not appear as a live reading. A new run requires an update less than five seconds old. An active run stops after more than eight seconds without a reading.')
h('Live compliance')
body('Let E count cadence prompts and D count detected steps. T and O are target and observed cadence in SPM. Clamp each component to 0–100. When E is below four, the implementation returns 100 as an initial value.')
box(48,y,516,84,N,5)
for j,a in enumerate(['count    = clamp(100 × (1 − |D − E| / E))','cadence  = clamp(100 × (1 − |O − T| / T))','score    = round(0.65 × count + 0.35 × cadence)']):txt(62,y+21+j*22,a,11,'m',A if j==2 else W)
y+=97
body('If cadence is unavailable, use the count score for both components. A surplus of detected steps also lowers the count score. The summary shows average cadence as 60 × D ÷ elapsed seconds for a positive duration.')
note('Interpretation','The live score measures agreement with cadence prompts. It cannot verify full step height. The heart-rate summary reports the arithmetic mean and maximum of received samples.');end()
start(14,'Bench checkout record','Verification   /   Print one per device')
lead('Use the internal Demo first. For Live stop checks, use an external BLE simulator and a stationary phone. Use a fresh session for each stop condition.')
for lab1,lab2 in [('Operator','Date'),('Phone / OS','Build'),('Signal source','Sensor ID')]:
 for x,w,t in [(48,276,lab1),(338,226,lab2)]:
  txt(x,y+13,t,10,'s',M);line(x+78,y+16,x+w,y+16,M,.6)
 y+=26
y+=6
note('Controlled test inputs only','Use a fictional 90 kg profile, 20 cm step, 60 W and 0.5 minutes. Configure the simulator at 80 BPM and the app ceiling at 120 BPM. Expect about 82 SPM. Do not use these numbers as personal exercise guidance.')
table(['Check','Expected observation','Pass / Fail / N.A.'],[
('Demo entry','No permission request. SIMULATED DATA is visible.',''),
('Demo finish','43 of 45 steps, 86 SPM, 96% and final 87 BPM.',''),
('Mode separation','Replay resets. Exit returns to the chooser. Live has no sample readings.',''),
('BLE connection','Fresh 80 BPM. A stationary phone may show no steps.',''),
('Normal completion','Timer ends at about 30 s. Summary is visible.',''),
('Manual stop','Stop Test ends the run and records the reason.',''),
('Ceiling crossing','Change simulator to 125 BPM. Verify stop at the next accepted reading.',''),
('Disconnect','Disconnect the transmitter. Verify the reason.',''),
('Stale signal','Keep BLE connected but pause updates. Verify stop after more than eight seconds.',''),
('Foreground exit','Leave the app during Live. Verify the stop on return.','')],[122,287,107],9.9,12.5,5)
txt(48,y+10,'Observed values, problems and retest date',10,'b',T);y+=16
while y<722:
 y+=19;line(48,y,564,y,M,.5)
end()
start(15,'Evidence and release plan','Project reference   /   17 December 2026')
lead('Version 0.5.0 is a development preview. The Android build and unit tests establish a software baseline. Device performance and scientific validity require separate evidence.')
table(['Area','Evidence available','Still to verify'],[
('Android','Debug APK built and signature verified. Eight unit tests passed.','Installation, small-screen layout, sensor behavior and stop timing.'),
('iPhone','Nine Swift files passed syntax checks. The project, scheme and permission declarations were inspected.','Compile and sign in Xcode. Run the model check and complete the SE checkout.'),
('Measurement','Both source projects implement motion checks, BLE input and workload calculations.','Polar interoperability, step accuracy, repeatability and workload estimates.'),
('Distribution','ATLAS exhibit and archived Android screens published. Version 0.5.0 archived on GitHub.','Update exhibit downloads and complete store preparation.')],[103,208,205],10.5,14,7)
body('The eight Android tests comprise two workload calculations, two heart-rate parser cases and four demonstration tests. They do not exercise the physical sensors or prove that the interface works on a particular phone.')
h('Four steps toward a documented release')
for j,(a,t) in enumerate([('Engineering','Repeat page 14 on both platforms. Compare movement counts against independent observations and record device, OS and placement.'),('Research','Quantify repeatability and error. Test differences across mass and fitness groups. Define a live recovery protocol and seek independent review.'),('Distribution','Consolidate source and signing records. Document privacy practices. Prepare a signed Android App Bundle, TestFlight build and store materials.'),('Education','Publish the derivation, educator notes and an approved, de-identified validation dataset. Update ATLAS and prepare a technical manuscript.')]):
 txt(48,y+11,a,10.7,'b',T);y=para(145,y,t,419,10.8,14.5)+9
end()
start(16,'Downloads and project links','Project reference   /   Resources')
lead('Select a file name to download the v0.5.0 preview from GitHub. Verify each file against SHA256SUMS in the mobile archive before use.')
def item(a,b,url):
 global y
 txt(48,y+13,a,12,'b',T);txt(560,y+13,'›',14,'b',T,'r');txt(48,y+29,b,10,'r',M,limit=509);link((48,y,516,36),url);line(48,y+36,564,y+36);y+=44
for nm,desc in [('FFT_Demo_Live_0.5.0.apk','Android installation package  •  Debug-signed preview'),('FFT_Android_Demo_Live_0.5.0.zip','Kotlin source  •  Gradle wrapper, unit tests and README'),('FFT_iOS_Demo_Live_0.5.0.zip','Swift source  •  Xcode project, model check and README')]:
 item(nm,desc,'https://github.com/RandoSY/measured-human-performance/raw/main/fft/mobile/v0.5.0/downloads/'+nm)
h('Public exhibits and repositories')
root='https://randosy.github.io/project-atlas/atlas/'
for a,b in [('Fair Fitness Testing exhibit',root+'fair-fitness-testing/'),('FFT gallery entry',root+'exhibits/#fair-fitness-feature'),('Archived Android screenshots',root+'fair-fitness-testing/#android-captures'),('micro:bit V2 heart-rate simulator','https://github.com/RandoSY/FFT-HRM-Simulator-Microbit-V2'),('Measured Human Performance','https://github.com/RandoSY/measured-human-performance')]:
 item(a,b.replace('https://',''),b)
h('FFT in the STAR portfolio')
body('AVR Spirit and the SAM Root emulator explore accessible instrumentation and hardware interfaces. SQM+ investigates movement quality. FFT asks how a person responds to a specified workload. IAS focuses on independence over time. Any combined interpretation would require its own validation.')
note('Project credit','Randall S. Young, Ed.S. leads Project ATLAS and developed FFT with assistance from ChatGPT. This guide documents version 0.5.0 and the evidence available on 17 December 2026.');end()
c.save()
