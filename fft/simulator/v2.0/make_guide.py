from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
from reportlab.lib.utils import simpleSplit
for f,n in [('L','400Regular'),('B','700Bold')]:fm.registerFont(TTFont(f,'Lato_'+n+'.ttf'))
c=Canvas('FFT_Simulator_Guide_v2.0.pdf',pagesize=(612,792))
c.setTitle('FFT Bench 2.0 | Heart Rate Simulator • Full User Guide')
navy='#112F46';teal='#006F67';blue='#15549F';gray='#466074';pale='#EAF4F5';red='#A83725';white='#FFFFFF'
def box(x,t,w,h,col=pale):
 c.setFillColor(C(col));c.roundRect(x,792-t-h,w,h,6,fill=1,stroke=0)
def txt(x,t,s,size=11,font='L',color=navy):
 c.setFillColor(C(color));c.setFont(font,size);c.drawString(x,792-t,s)
def line(x,t,X,T,col='#CDDDDF',w=1):
 c.setStrokeColor(C(col));c.setLineWidth(w);c.line(x,792-t,X,792-T)
def para(s,x=46,w=520,sz=11.5,col=navy,gap=10,f='L'):
 global y
 for l in simpleSplit(s,f,sz,w):
  txt(x,y,l,sz,f,col);y+=sz*1.36
 y+=gap-3 if p in (9,12,13) else gap
def h(s):
 global y
 y+=5;txt(46,y,s,15,'B',teal);y+=21
def note(s,warn=False):
 global y
 lines=simpleSplit(s,'B',11,492);box(46,y-12,520,15*len(lines)+15,'#FFF1E8' if warn else pale)
 para(s,60,492,11,red if warn else teal,21,'B')
def rows(items,width=133):
 global y
 for a,b in items:
  line(46,y-13,566,y-13);txt(46,y,a,11,'B',blue);para(b,46+width,520-width,11,gap=12)
def code(s):
 global y
 a=s.split('|');box(46,y-13,520,17*len(a)+13,navy)
 for l in a:txt(58,y+2,l,10.4,'Courier',white);y+=17
 y+=19
def page(n,title,sub):
 global y,p
 if n>1:finish()
 p=n;c.bookmarkPage('p'+str(n));c.addOutlineEntry(title,'p'+str(n))
 txt(46,39,'FAIR FITNESS TESTING     /     FFT BENCH   2.0',10,'B',teal);txt(447,39,'USER GUIDE     /     %02d'%n,10,'B',gray);line(46,50,566,50)
 txt(46,92,title,26,'B');y=119;para(sub,sz=12.5,col=gray,gap=17)
def finish():
 print(p,int(y));assert y<751
 line(46,747,566,747);txt(46,765,'SIMULATED HEART RATE    /    BENCH USE ONLY',9,'B',gray);txt(454,765,'FFT 0.6.1     •     %02d'%p,9,'B',gray);c.showPage()
def graph(points,end,cap,lim=120,ht=100):
 global y
 t=y;box(46,t,520,ht+45,'#F4F8FA')
 X=lambda a:91+450*a/end
 Y=lambda a:t+10+ht*((122-a)/4 if p==6 else (140-a)/80)
 for v in ([119,120,121] if p==6 else [70,100,120,140]):
  txt(56,Y(v)+3,str(v),9,'B',gray)
  if v==lim:c.setDash(4,3)
  line(91,Y(v),541,Y(v),red if v==lim else '#D9E4E7');c.setDash()
 for (a,b),(d,e) in zip(points,points[1:]):line(X(a),Y(b),X(d),Y(e),teal,2.5)
 for i in range(5):txt(X(end*i/4)-6,t+ht+24,'%g s'%(end*i/4),9,'L',gray)
 y=t+ht+61;para(cap,sz=10.5,col=gray,gap=12)
page(1,'FFT heart rate simulator','Full user guide  •  Bench 2.0 with FFT 0.6.1 for Android and iPhone  •  December 2026')
para('Use a computer to send repeatable heart rate readings to FFT on a phone. Check the exact reading that stops a session, interrupt the signal, or measure a known recovery drop. No ESP32 or chest strap is needed.',sz=13)
import csv
with open('FFT_Default_Trace.csv') as f:
 graph([(int(r['second']),int(r['planned_bpm'])) for r in csv.DictReader(f)],405,'Intelligent mode starts at 76 BPM. Three increasing cadences lead to a peak of 132 BPM before recovery. The dashed line illustrates a 120 BPM stop test (page 11).',ht=90)
note('Keep the phone on the bench. Never exercise while using simulated readings. The simulator cannot detect your actual heart rate or respond to exertion.',True)
h('Find your starting point')
for n,a,b in [(2,'Try the dashboard','Preview without Bluetooth and learn the controls'),(3,'Install the transmitter','Mac mini, Windows PC or Linux computer'),(4,'Connect FFT','Connect the test setup and verify a two-value change'),(5,'Choose a profile','Original eight profiles, ranges and timing rules'),(6,'Test the stop limit','Start eligibility, equality, overshoot and intervals'),(7,'Test interrupted data','Stale readings, signal loss and recovery'),(8,'Diagnose problems','Connection, timing and app behavior'),(9,'Check the software','Self-test, terminal output and implementation limits'),(10,'Compare three speeds','Controlled cadence experiment'),(11,'Intelligent mode','Full run and stop test'),(12,'Model settings','Response equations and timing'),(13,'Analyze the CSV','Compare planned and received values'),(14,'Standard Bluetooth','GATT services and third-party apps'),(15,'FFT LAB feedback','Connect the separate bench receivers'),(16,'Subjects and workload','Step-up power and repeatable signal effects'),(17,'Validation report','Grade a run and preserve the evidence'),(18,'Record a test run','Fillable bench worksheet')]:
 txt(46,y,str(n).zfill(2),10,'B',teal);txt(74,y,a,10.8,'B');txt(228,y,b,10.5,'L',gray);c.linkRect('', 'p'+str(n),(46,789-y,566,805-y),relative=0,thickness=0);y+=15
page(2,'Intelligent cadence response','Open FFT_Dashboard.html directly for preview. The default run starts at 76 BPM. Change the stage inputs, then press Run / restart. See pages 10–13 for the experiments.')
c.drawImage('dashboard.png',105,127,width=402,height=498,preserveAspectRatio=True)
y=689
para('Dashboard shown in preview. SPM means steps per minute. BPM means heartbeats per minute. The lower bars show simulated cadence and the upper curve shows the expected response. The colored ranges are for testing only.',sz=11)
page(3,'Install the Bluetooth transmitter','Use a computer with Bluetooth Low Energy (BLE) peripheral support and a separate phone running FFT. The computer must be able to advertise a service and send notifications.')
h('Prepare the folder')
para('Extract FFT_Simulator_v2.0.zip. Open the extracted folder containing bench.py, check.py, requirements.txt, FFT_Dashboard.html and README.md. Keep the files together. Install Python 3.11 or 3.12 if needed. Internet access is required to install the dependencies.')
para('Open a terminal in that folder. On a Mac, type cd followed by a space, drag the folder into Terminal and press Return. In Windows File Explorer, open the folder, type powershell in the address bar and press Enter.')
h('Mac mini or Linux  /  Terminal')
code('python3 -m venv .venv|.venv/bin/python -m pip install -r requirements.txt|.venv/bin/python bench.py')
h('Windows  /  PowerShell')
code(r'py -m venv .venv|.venv\Scripts\python.exe -m pip install -r requirements.txt|.venv\Scripts\python.exe bench.py')
h('What happens next')
para('Allow Bluetooth access if prompted. Keep the terminal open and the computer awake. The helper starts advertising and opens the dashboard. If the browser stays closed, enter this exact address on the same computer.')
code('http://127.0.0.1:8765/')
para('On later visits, open the same folder and run only the last command for your platform. If you moved the folder, recreate the virtual environment using all three commands.')
note('Closing the browser leaves the transmitter running. Press Ctrl+C in the terminal to stop it. The local address works only on the transmitting computer.')
page(4,'Connect the phone and verify receipt','Use Seated March for the first live check. Leave the phone stationary and keep FFT open in the foreground. There is no need to march.')
for i,(a,b) in enumerate([('Computer','JS dashboard'),('Python helper','BLE transmitter'),('Phone','FFT Live • BLE')]):
 x=46+i*182;box(x,y,156,58,pale);txt(x+12,y+22,a,12,'B',teal);txt(x+12,y+41,b,11)
 if i<2:txt(x+160,y+34,'>',17,'B',blue)
y+=84
rows([('1   Prepare','Disconnect any real heart rate monitor. On the computer, start bench.py and verify a steady 76 BPM. Keep other nearby fitness apps disconnected from the simulated source.'),('2   Select Live','On the phone, open FFT, choose Seated March and select Live • BLE. The silent demo generates its own readings. Enter 120 in Personal HR stop limit for this bench example.'),('3   Discover','Tap Scan for Polar / BLE and allow the requested Bluetooth permissions. Select FFT SIM. Some systems advertise the computer name instead. If uncertain, stop and restart the helper to identify the device.'),('4   Prove receipt','Wait for 76 on the phone. On the dashboard set Steady baseline to 85 and press Run / restart. Verify 85 on the phone. Return to 76 and verify it again. Remain in setup for this check.'),('5   Begin a test','Choose a duration long enough for the test. Tap Start marching only when a procedure calls for an active session. Keep FFT visible while you operate the computer.')],117)
h('Read the live header')
para('Waiting for FFT means the helper has no reported connection or subscription. BLE active means a notification update was reported as successful. BLE silent appears during an intentional gap while connected. Check FFT indicates that an update was unsuccessful.')
note('A phone that follows 76 to 85 to 76 is much stronger evidence of the correct connection than a device name alone. If it fails, turn to page 8.')
page(5,'Profile and range reference','Only the fields used by the selected profile appear. Use whole numbers. The dashboard remembers edits while the page remains open. Record the values before reloading.')
rows([('Baseline / Peak','30–240 BPM each. Defaults are 72 and 112. When both are used, Peak must equal or exceed Baseline.'),('Rise / Hold / Recovery','Each accepts 1–600 seconds. Defaults are 15, 5 and 60 seconds. Hold also sets spike duration or gap length.'),('Cycles','1–20 repetitions. The default is 3.'),('FFT limit','31–240 BPM. Default 120. Match it manually on the phone. It sets the graph line and generates the Limit test steps.')],144)
h('What each profile sends')
rows([('0   Steady baseline','Sends the baseline continuously. Use it before the start of a trial and between tests.'),('1   Ramp & recovery','Climbs from baseline to peak, holds, then returns to baseline. The default descent ends at 80 seconds.'),('2   Repeated intervals','Repeats rise, peak hold, recovery and baseline hold. Both holds have the same length. It finishes at baseline.'),('3   Limit test','Holds one BPM below the limit, then exactly at the limit for the same duration, then stays one BPM above. At 240 it stays at 240.'),('4   Spike','Jumps immediately to peak for the hold time, then returns directly to baseline.'),('5   Signal gap','Skips notifications for the gap duration, then resumes at baseline. No zero BPM reading is transmitted.'),('6   Recovery only','Starts at peak and declines to baseline over the recovery time. Trigger it when FFT enters recovery.'),('7   Steady peak','Sends the selected peak continuously. Useful for establishing a known end reading.')],144)
note('Mode 8 is Intelligent (pages 10–13). A finite graph can represent an indefinite hold. The transmitter keeps sending the final value until you change it or stop the helper.')
page(6,'Test the exact stop limit','These are synthetic bench values for Seated March. Set the limit to 120 in both places. Use a fresh session for each active test. Start at 72 BPM unless instructed otherwise.')
h('A  /  Can the session start?')
para('Stay in setup. Run Steady baseline at 120. Start marching should be unavailable. Repeat at 121 and expect the same result. Change to 119 and confirm that Start becomes available once a fresh reading arrives and the monitor is connected.')
h('B  /  Does FFT stop on equality?')
para('Return to 72, start a 30-second session, then run Limit test with a 5-second hold. Record the first value that stops FFT. The expected reason is “Heart rate reached limit.”')
graph([(0,119),(5,119),(5,120),(10,120),(10,121),(15,121)],15,'The three levels differ by only one BPM. Read the values on the phone. The simulator continues past the expected FFT stop at 120.',ht=60)
h('C  /  What if the reading jumps over the limit?')
para('Start a new session at 72. Select Spike, set Peak to 130 and Hold to 3 seconds, then run. Expect FFT to stop on the first received 130. The return to 72 should leave the session ended. A missed spike requires a reception check before judging the result.')
h('D  /  Does a below-limit sequence continue?')
para('Set the phone duration to 120 seconds. Start the session and promptly run Repeated intervals at 72–112 with a 10-second rise, 5-second hold, 15-second recovery and 3 cycles. Each cycle lasts 10 + 5 + 15 + 5 = 35 seconds. Expect three peaks in 105 seconds and no heart rate limit stop.')
note('Timing starts when you press Run / restart on the computer. The phone has its own session clock. Use received BPM, not elapsed seconds alone, to judge the limit test.')
page(7,'Check signal loss and recovery','The following timing rules apply to FFT 0.6.1’s live Seated March workflow. Time the silence from the last reading received by FFT.')
h('E  /  Stale reading during setup')
para('Confirm 72 BPM with a limit of 120. Stay in setup and run Signal gap for 7 seconds. After 5 seconds without a fresh sample, Start should become unavailable. It should become available again when 72 resumes. A displayed old value can remain visible during silence.')
h('F  /  Signal loss during a session')
para('Start a 30-second trial at 72. Within the first few seconds run a 10-second gap. Look for “Signal lost” around 8 seconds after the last received sample. Wait until updates return. The aborted session should stay ended.')
note('A gap suppresses notifications while keeping the BLE connection open. A disconnected monitor, an app sent to the background and a quiet connection are separate events.')
h('G  /  A known one-minute recovery drop')
rows([('Prepare','Start at 72 with a limit of 120. Run Steady peak at 112. Wait for the phone to show 112. Prepare Recovery only with baseline 72, peak 112 and recovery 55 seconds.'),('Synchronize','Tap Stop and recover on the phone while it still shows 112. Immediately press Run / restart on the dashboard. Keep the phone in the foreground throughout recovery.'),('Observe','FFT looks for a sample 60–63 seconds after recovery begins. A 55-second descent leaves about five seconds of margin. Keep the helper running through the reading.'),('Calculate','Subtract the recovery reading from the end reading. With 112 at the end and 72 at recovery, the drop is 40 BPM. Use the actual end value if it differs from 112.')],111)
para('If the recovery sample is missing, repeat with uninterrupted reception. A stale end reading can prevent recovery from starting. The displayed change from the starting baseline is a different quantity from the one-minute drop.',col=gray)
page(8,'Troubleshooting','Work from the computer toward the phone. Repeat the 76 to 85 to 76 check after each change. Keep the exact error text in your test record.')
rows([('Preview only','Opening the HTML file directly always selects preview. Run bench.py and open http://127.0.0.1:8765/ on that computer. Using localhost instead of the numeric address also selects preview.'),('Python error','If bench.py is missing, check your folder. If bless is missing, run the install command on page 3 with the same virtual environment. Check the installation output before retrying.'),('Address in use','Close the previous helper with Ctrl+C. check.py and bench.py use port 8765 and cannot run together. Leave unrelated programs alone.'),('BLE helper offline','Check the terminal for a stopped process or an exception. Reopen the exact local address using a current browser. Confirm that the clock advances.'),('No device found','Enable Bluetooth on both devices and grant app permissions. Keep them nearby. Confirm that the computer supports peripheral advertising. Some adapters can scan but cannot advertise.'),('No changing BPM','Check for Live • BLE, a selected sensor and a running profile. End any gap with Hold baseline. Disconnect and rescan. If the phone still cannot follow two different values, record a connection failure.'),('Start stays disabled','Use a fresh reading from 30 up to one below the entered limit. Check for a valid phone limit of 31–240. Confirm the sensor is connected. A 120 limit blocks a reading of 120.'),('Unexpected abort','Keep FFT open and the phone awake. Android can report “Left foreground” or “Audio unavailable.” Distinguish these from a heart rate stop. Check the message before changing the profile.'),('Wrong curve','Check that Peak is at least Baseline. Press Run / restart after edits. A page reload may reset the form while the helper continues the previous sequence.')],133)
note('If the timer advances but FFT receives nothing, the graph alone cannot establish a pass. Record the run as inconclusive until you confirm reception.')
page(9,'Software checks and shutdown','The self-test checks service definitions, synthetic replies and packet construction. It does not need a phone. Stop the running helper before using it.')
h('Run check.py from the extracted folder')
code(r'# Mac or Linux|.venv/bin/python check.py|# Windows PowerShell|.venv\Scripts\python.exe check.py')
para('Look for PASS. The check covers 211 integer BPM values, both service configurations, receipt grading and all 406 samples in the default trace. It does not open the radio.')
h('Read a terminal row')
code('3 5 120 True True')
para('In order, the columns show profile number, elapsed whole seconds, planned BPM, connection status and update result. This example means Limit test at second 5, sending 120 BPM. A zero in the BPM column marks planned silence. The last flag does not confirm phone receipt.')
h('What is being transmitted?')
para('By default the helper uses the standard BLE Heart Rate Service (180D) and Heart Rate Measurement characteristic (2A37). The first byte is zero and the second holds the unsigned BPM value. The helper targets one notification per second. Scheduling delays can skip a sample. Long previews may simplify the plotted curve.')
para('This tests the heart rate input only. It does not simulate motion, cadence detection, chest contact, RR intervals or proprietary sensor data. The phone’s cadence prompts remain independent of the selected heart rate.')
h('End the bench session')
para('End the session in FFT and disconnect the simulated monitor. Press Ctrl+C in the helper terminal. Close the dashboard. Keep synthetic trials out of fitness history. Restore your usual FFT settings and confirm your real monitor is selected before later exercise.')
note('Verification scope • The dashboard controls, local requests and simulated packet generation were checked in software. The radio link, phone behavior and computer compatibility still require a physical bench run.')
page(10,'Compare three starting speeds','Question for the bench experiment • If each trial starts at 76 BPM, how much does changing only cadence affect the first 30 seconds of simulated exercise?')
h('Set up a controlled comparison')
para('Choose Intelligent · cadence response. Start with a fresh page for the defaults. Enter 40 in Stage 1 and press Repeat first pace. Press Run / restart. After 15 seconds at rest, the model applies a constant 40 steps per minute. Repeat at 80 and then 120 SPM. Each restart resets the modeled heart rate to rest.')
para('One step means one footfall. Read the header at the same time in each run. The table uses seconds since Run, including the 15 seconds of rest. Values in the last three columns are BPM.')
for i,row in enumerate([['Clock','Time stepping','40 SPM','80 SPM','120 SPM'],['15 s','0 s','76','76','76'],['30 s','15 s','85','93','102'],['45 s','30 s','88','101','113'],['105 s','90 s','94','111','129']]):
 box(46,y-13,520,26,navy if i==0 else pale if i%2 else '#F5F8FA')
 for x,v in zip([60,142,280,380,472],row):txt(x,y+4,v,11,'B',white if not i else navy)
 y+=28
y+=13
h('Why the difference?')
para('At 40 SPM, the default model aims for 95.2 BPM. At 120 SPM it aims for 133.6 BPM. The larger gap from rest gives a steeper initial rise. Both runs close the same fraction of their remaining gap each second. A threefold cadence does not triple the heart rate.')
h('Try a change of direction')
para('Set the stages to 40, 120 and 40 SPM. The second stage accelerates the rise. In the third stage, heart rate falls toward the lower target while stepping continues. Set Stage 3 to zero to simulate complete rest instead. Observe how the preceding effort affects the same 40 SPM input.')
note('Repeat first pace copies Stage 1 to the other two fields. The 40 / 80 / 120 button restores only the three cadences. Reloading resets the form. Press Run / restart to apply a revised plan.')
page(11,'Run the three-stage test','In standard BLE mode the computer supplies the anticipated cadence. For automatic feedback from the separate FFT LAB receiver, see page 15.')
h('First pass  /  observe the entire response')
para('Use the v2.0 helper and dashboard together. After the connection check on page 4, set Steady baseline to 76 and run it. Select Intelligent with default parameters. Set a synthetic limit of 140 in FFT and on the chart. Set Seated March to 450 seconds. Start the phone session, then promptly press Run / restart on the computer. No movement is needed.')
rows([('0–15 s   /   rest','Expect 76 BPM. The moving chart line marks elapsed time for the matching plan. It disappears when the form differs from the running plan.'),('15–105 s   /   40 SPM','Expect entry into Range 1 (80–99 BPM) at second 20. The stage ends at 94 BPM.'),('105–195 s   /   80 SPM','Expect Range 2 (100–119 BPM) at second 113. The stage ends at 113 BPM.'),('195–285 s   /   120 SPM','Expect Range 3 (120–139 BPM) at second 205. The stage ends at 132 BPM.'),('285–405 s   /   rest','Tap Stop and recover on the phone at second 285. The plan reaches 89 BPM at second 345. The expected one-minute drop is 132 minus 89, or 43 BPM. At 405 seconds the last value, 80 BPM, holds.')],150)
h('Second pass  /  test a stop inside the curve')
para('Press Hold baseline. Start a new trial with both limits set to 120. Select Intelligent and rerun the same stages. The planned first stop is 205 seconds. Record the first reading received at or above 120. The helper continues until changed or stopped. Allow for radio delays and the offset between the two clocks.')
note('The three colored bands classify the generated BPM. A stage is a cadence command. A range is an observed output. The two change at different times.')
page(12,'How the model works','The response combines a quick component and a slower component. Both remember prior effort. Their separate rise and recovery times give the curve its shape.')
h('Model, timing & test ranges')
rows([('Rest and response','Rest defaults to 76 BPM. Response defaults to 48 BPM of additional steady heart rate per 100 SPM. For a fixed movement, target increase D = SPM × response / 100.'),('Timing','Initial rest is 0–120 seconds, default 15. Each stage is 10–150 seconds, default 90. Enter 0–160 SPM per stage. Zero means rest. The final recovery window lasts 120 seconds.'),('Response speed','Fast rise and fall constants are 8 and 12 seconds. Slow response and recovery default to 40 and 50 seconds, adjustable from 10 to 120. A longer time constant gives a slower response.'),('Bands and limit','Adjust the three inclusive lower boundaries and the final upper boundary. The red line uses the separate FFT stop value. A chart setting never updates the phone.')],129)
h('One update per second')
para('Both components start at zero. For each component x, choose its rise time constant T when D is higher than x, otherwise its recovery constant. Each second, move x toward D. The dashboard records the current value before applying the next second of effort.')
code('x_next = x + (D - x) * (1 - exp(-1 / T))|BPM = round(rest + 0.25 * fast + 0.75 * slow)')
para('After one time constant a component has covered about 63% of the difference. Keeping both components across transitions avoids abrupt jumps. The raw model stays continuous while BLE uses integer readings. Settings with steady targets above 240 BPM are rejected.')
note('The gains, weights, timing and colored ranges are adjustable test assumptions or design choices. They are not clinical zones, exercise prescriptions or fitted values for a particular person.',True)
page(13,'Compare the plan with FFT','Download planned signal · CSV exports the current form. Save it before editing. FFT_Default_Trace.csv contains the default 406 rows, including second zero.')
h('What to measure')
para('Use the changes in commanded SPM as time markers. Align your observations with the computer clock. Enter the readings from FFT in the worksheet. A screen recording can help you review timing. The planned file cannot show whether a radio packet reached the phone.')
rows([('Input and target','second and stage identify timing. command_spm is the simulated input. target_bpm is the long-term value at that input.'),('Expected output','planned_bpm is the integer sample intended for FFT. test_range labels it. at_or_above_limit is 1 at or above limit_bpm, otherwise 0.'),('Receiver checks','Compare first threshold crossing, change after 30 seconds, peak and one-minute recovery. Note missed readings separately. In standard mode the helper sends heart rate only, without cadence or beat-to-beat intervals.')],125)
h('How to make the assumptions more realistic')
para('For existing paired cadence and heart rate records, separate seated marching, standing marching and step-ups. Keep lift height and technique comparable. Estimate rest from a quiet period. For a sustained nonzero cadence, estimate response as 100 times the steady BPM increase divided by SPM. Compare several stages before adopting a value.')
para('Adjust slow response and recovery to match the observed shapes. Reserve a different recorded trial to check prediction errors. The simulation omits drift, irregular rhythms and measurement noise. The same cadence can represent different work at different step heights.')
h('Research behind the design')
for title,url in [('Hunt et al. (2015) • Modeling treadmill heart rate dynamics','https://doi.org/10.1186/s12938-015-0112-7'),('Hunt and Wang (2024) • Multiple response components','https://pubmed.ncbi.nlm.nih.gov/39526115/'),('Olson et al. (1991) • Bench height and cardiovascular response','https://pubmed.ncbi.nlm.nih.gov/1766349/')]:
 txt(46,y,title,10.6,'B',blue);c.linkURL(url,(46,790-y,560,805-y));y+=18
para('These studies inform the model structure and its limits. They do not validate this simulator’s coefficients for marching.',sz=10,col=gray)
page(14,'Standard Bluetooth heart rate','Choose this mode to test a fitness app that accepts an external Bluetooth Low Energy heart rate monitor. The computer plays the sensor role. The phone is the collector.')
h('What the collector should discover')
rows([('180D   /   primary','Heart Rate Service. The helper registers it first. Look for FFT SIM or the computer name. The operating system controls the final advertising packet.'),('2A37   /   notify','Heart Rate Measurement. The app subscribes to notifications. The BLE stack supplies the client configuration descriptor 2902. Verify notification enablement on the actual device.'),('180A and 2A29','Device Information Service and its readable Manufacturer Name String. Expect Project ATLAS - FFT Simulator.'),('00 4C   /   76 BPM','The first byte selects an unsigned 8-bit reading. The second is hexadecimal 4C, or decimal 76. No extra FFT data is appended. Contact is unsupported. No RR intervals, energy data or control point are simulated.')],125)
h('A compatibility check for each app')
para('Start bench.py without options. Use the app’s external heart rate sensor menu. Subscribe and verify 76, 85 and 76 BPM in that order. Observe a ramp, a short signal gap and resumed updates. Disconnect, rescan, reconnect and confirm a newly selected value. Record app version, OS, adapter and any restrictions.')
note('A standard collector may record these values as real exercise. Use a test account and disable fitness syncing. FFT 0.6.1 Live cannot reliably distinguish a synthetic source. Do not use this setup while exercising.',True)
for title,slug in [('Bluetooth SIG • Heart Rate Profile 1.0, sensor role and section 3.2','HRP'),('Bluetooth SIG • Heart Rate Service 1.0, measurement flags and notifications','HRS')]:
 txt(46,y,title,10.6,'B',blue);c.linkURL('https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/'+slug+'_v1.0/out/en/index-en.html',(46,790-y,566,805-y));y+=21
para('The implementation targets these public specifications. App-specific pairing restrictions, host Bluetooth support and on-air behavior remain to be verified. No Bluetooth certification is claimed.',sz=10.8,col=gray)
page(15,'Close the loop with FFT LAB','Use the separate bench phone builds for automatic cadence feedback and receipt checking. This mode uses a private service instead of the standard heart rate service.')
h('Install a separate receiver')
para('Android shortcut • FFT_Bench_2.0_preview.apk is a debug-signed test build. The launcher says FFT Bench 2. Its internal version is 0.6.1-preview, inherited from the source. The build and 13 unit tests passed. Radio testing is still required. For source builds, use the following steps.')
para('Extract FFT_Bench_Receivers_v2.0.zip. Open FFT_Android in Android Studio with Android SDK 36, or open FFT_iOS.xcodeproj on a Mac and set a signing team. Build and install FFT Bench. The separate application identifiers isolate the apps from ordinary FFT records. Look for SIMULATED DATA. The bench session save control is disabled.')
h('Begin a new run')
code(r'.venv/bin/python bench.py --feedback|.venv\Scripts\python.exe bench.py --feedback')
para('Use the first command on macOS or Linux, the second on Windows. Stop any previous helper first. Choose Intelligent and select the same movement as the phone. Press Run / restart once before starting the trial. Use one phone per run.')
rows([('1   Connect','Choose Seated or Standing March, FFT LAB and Scan for FFT LAB. Set a synthetic limit such as 140 and a duration of 120 seconds. Wait for a fresh resting value and an increasing reply count.'),('2   Change pace','Start bench trial. Increase the phone target with Faster. Check the dashboard header and observe the rise. Pause, wait and resume. Only active replies apply effort. After three seconds without fresh feedback the input returns to zero.'),('3   Recover','Tap Stop and recover. Keep both devices awake until the final reply. Check the report folder on page 17. Start a new run for each trial. A restarted dashboard sequence discards the current in-memory log.')],115)
note('The chart and planned CSV always show the independent stage plan. The live header and transmission log show the feedback run. For a timed limit or spike test, choose an original profile. Those profiles ignore cadence changes.')
page(16,'Explore workload and variability','The subject presets change numerical assumptions. They are examples for testing instrument behavior. They do not predict a person’s physiology or the effect of a particular medication.')
h('Illustrative presets')
for j,row in enumerate([['Subject','Rest BPM','Gain','Rise (s)','Fall (s)'],['Average adult','76','48','40','50'],['Conditioned athlete','58','37','30','34'],['Deconditioned adult','82','63','45','72'],['Sedentary senior','78','56','52','78'],['Blunted response','72','26','48','60']]):
 box(46,y-12,520,24,navy if j==0 else pale)
 for x,v in zip([57,240,331,410,499],row):txt(x,y+4,v,10.5,'B',white if not j else navy)
 y+=26
y+=10
para('Gain is the modeled increase per 100 SPM in seated mode. Rise and fall refer to the slow component. Choose Custom and edit the model fields. Standing March uses 1.12 times the seated gain as an illustrative workload difference.')
h('Step-up power')
para('One ascent takes four footfalls. Multiply mass in kg by 9.80665, step height in meters and SPM, then divide by 240. At 80 kg, 15 cm and 80 SPM this gives 39.2 W of upward mechanical power. The simulated increase is gain times watts divided by 40. This scaling is an engineering choice. The bench app supplies cadence only and never confirms motion.')
h('Repeatable signal effects')
para('Turn on one effect at a time. Fluctuations combine two small oscillations. Drift adds about 1 BPM per active minute up to 10. Delay shifts the input by five seconds. The spike adds 25 BPM at second 45. The gap suppresses seconds 60–69. Slow recovery doubles the slow falling time constant. All timed faults use the computer run clock.')
note('Use the fault-free run first. Compare a single changed condition with the original. Simulated transmitted readings are bounded to 30–240 BPM. A gap produces no packet.')
page(17,'Read a validation report','Save the log and report before restarting the profile. Standard mode records transmission attempts. Private mode can also confirm that the receiver handled individual samples.')
h('Where the evidence goes')
para('Open Transmission log or Validation PDF in the local dashboard. With feedback enabled, the first matched Done reply also saves both files under FFT-Bench-Reports in your home folder. If the BLE link breaks completely, the final reply cannot arrive. Save the available data manually before closing the helper.')
rows([('Transmission log','Each row records the scheduled second, synthetic BPM, queue result and token. Zero BPM marks silence. A skipped second can also indicate a scheduling delay. The latest 50,000 ticks are retained.'),('Phone reply','Each reply echoes the sample and its token. It also carries cadence, phase, limit, stop reason, baseline, peak, end and recovery. The final timing column measures milliseconds from the scheduled tick to receipt, including software delay.'),('PASS or FAIL','Check the acknowledged count and the number of mismatches first. Summary checks compare the phone with corresponding samples. Peak and end comparisons depend on phase timing. A missing reply can limit the evidence even if some checks pass.'),('INCONCLUSIVE','No feedback or no applicable event means there is no comparison. Standard-mode applications do not send FFT receipts. An available notification queue does not prove arrival.')],125)
h('Evidence still needed')
para('Compare at least one recorded session on each target phone and adapter with the generated log. Include a threshold crossing, a normal recovery and a loss of signal. Verify that synthetic tests stay out of personal records. The check.py tests use simulated callbacks and cannot verify the radio link.')
note('A report describes one software run. It cannot establish a medical conclusion, reliable operation on other devices or suitability as a safety monitor.',True)
page(18,'Bench test record','Use one copy per device combination. Fill the fields in a PDF reader or print the sheet. Save a copy under a new name before repeating the run.')
def field(k,x,t,w,ht=25,multi=False):
 c.acroForm.textfield(name=k,tooltip=k,x=x,y=792-t-ht,width=w,height=ht,borderWidth=.5,borderColor=C('#A9BEC4'),fillColor=C('#F4F8FA'),textColor=C(navy),fontSize=10,fieldFlags='multiline' if multi else '',maxlen=520 if multi else 60)
for a,b in [('Date and operator','Computer, OS and BLE adapter'),('Phone, OS and FFT version','Bench version and phone limit (BPM)')]:
 for x,k in [(46,a),(313,b)]:txt(x,y,k,10,'B',teal);field(k,x,y+6,253)
 y+=49
h('Results  /  enter Pass, Fail or Inconclusive')
txt(46,y,'CHECK',9,'B',gray);txt(233,y,'OBSERVED VALUE OR MESSAGE',9,'B',gray);txt(462,y,'RESULT',9,'B',gray);y+=10
for a in ['Link   76 to 85 to 76','A   Block 120, allow 119','B   Stop at 120','C   Stop on 130 spike','D   Three peaks below limit','E   Stale at 5 s in setup','F   Loss near 8 s in session','G   End minus recovery BPM','H   Stages 94 / 113 / 132','I   120 BPM at 205 s']:
 txt(46,y+17,a,10.6,'B');field('Observed '+a[:4],233,y,219);field('Result '+a[:4],462,y,104);y+=29
txt(46,y+12,'Settings, timing differences, error text and next action',11,'B',teal);field('Notes',46,y+20,520,78,True);y+=117
for i,a in enumerate(['Helper stopped','Test data separated','Usual settings restored']):
 x=46+i*171;c.acroForm.checkbox(name=a,x=x,y=792-y-12,size=12,borderWidth=.6,fillColor=C(white),borderColor=C(gray));txt(x+18,y+10,a,10,'B')
y+=24
finish();c.save()
