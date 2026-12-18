"""Standard BLE heart rate by default. Isolated private service for FFT Bench."""
import math, csv, io, time, secrets
from bless import GATTCharacteristicProperties as Props, GATTAttributePermissions as Perm
from reportlab.pdfgen import canvas

def sig(s):
    return '0000'+s+'-0000-1000-8000-00805f9b34fb'

HRS, HRM, DIS, MAKER = map(sig, ('180d','2a37','180a','2a29'))
LAB = '8530c180-d805-4991-9049-f5f45abc8b42'
DATA = '8530c181-d805-4991-9049-f5f45abc8b42'
NAME = b'Project ATLAS - FFT Simulator'
FIELDS = 'second tx_bpm queued token reply_bpm spm phase limit reason baseline peak end recovered tick_to_reply_ms'.split()

async def configure(server, feedback, receive):
    if feedback:
        await server.add_new_service(LAB)
        await server.add_new_characteristic(LAB, DATA, Props.notify|Props.write, None, Perm.writeable)
        server.write_request_func = lambda char, data: receive(bytes(data))
        return
    await server.add_new_service(HRS)
    await server.add_new_characteristic(HRS, HRM, Props.notify, None, Perm.readable)
    await server.add_new_service(DIS)
    # Bless 0.3.0 marks subsequent BlueZ services secondary unless overridden.
    if hasattr(server,'app') and hasattr(server.app,'services'):
        for service in server.app.services:
            if hasattr(service,'_primary'):
                service._primary=True
    await server.add_new_characteristic(DIS, MAKER, Props.read, bytearray(NAME), Perm.readable)
    server.read_request_func=lambda char: bytearray(NAME) if str(char.uuid).lower()==MAKER else bytearray()

def notify(server,bpm,token=None):
    if not bpm:
        return False
    if not 30<=bpm<=240:
        raise ValueError('BPM')
    service,char=(HRS,HRM) if token is None else (LAB,DATA)
    packet=bytearray([0,bpm])
    if token is not None:
        packet.extend(token.to_bytes(4,'little'))
    server.get_characteristic(char).value=packet
    return bool(server.update_value(service,char))

def validate(p):
    for key,lo,hi in [('rest',30,239),('gain',1,100),('tau',10,120),('cool',10,120),('factor',0.001,14),('movement',0,2)]:
        if type(p[key]) not in (int,float) or not lo<=p[key]<=hi:
            raise ValueError(key)
    for k in ('gap','wave','lag','spike','drift','longer'):
        if type(p[k]) is not bool:
            raise ValueError(k)

class Trial:
    def __init__(self, mode, seq, p, feedback):
        self.start=time.monotonic()
        self.mode,self.seq,self.p,self.feedback=mode,seq,p,feedback
        self.fast=self.slow=0.
        self.elapsed=0
        self.delay=[0]*5
        self.pace=self.count=0
        self.last_reply=-1
        self.log={}
        self.saved=False
        self.seed=secrets.randbits(32)
        self.tick=-1

    def value(self,t):
        if not self.feedback or self.mode!=8:
            return self.seq[min(t,len(self.seq)-1)]
        p=self.p
        if time.monotonic()-self.last_reply>3:
            self.pace=0
        for i in range(self.tick+1,t+1):
            pace=self.pace
            if p['lag']:
                self.delay.append(pace)
                pace=self.delay.pop(0)
            self.elapsed+=int(pace>0)
            target=pace*p['gain']*p['factor']/100
            if pace and p['drift']:
                target+=min(10,self.elapsed/60)
            self.fast+=(target-self.fast)*(1-math.exp(-1/(12 if target<self.fast else 8)))
            tau=p['cool']*(2 if p['longer'] else 1) if target<self.slow else p['tau']
            self.slow+=(target-self.slow)*(1-math.exp(-1/tau))
        self.tick=t
        raw=p['rest']+.25*self.fast+.75*self.slow
        if p['wave']:
            raw+=1.5*math.sin(.52*t)+.6*math.sin(.17*t)
        if p['spike'] and t==45:
            raw+=25
        return 0 if p['gap'] and 60<=t<70 else max(30,min(240,int(raw+.5)))

    def record(self,t,bpm,queued):
        key=(self.seed+t)&0xffffffff
        self.log[key]=[t,bpm,int(queued),key]+['']*10
        if len(self.log)>50000:
            self.log.pop(next(iter(self.log)))
        return key

    def receive(self,data):
        if len(data)!=14 or data[0]!=0 or data[7]>4 or data[6]>160:
            return False
        key=int.from_bytes(data[2:6],'little')
        row=self.log.get(key)
        if not row or not row[2] or row[4]!='':
            return False
        now=time.monotonic()
        row[4:]=[data[1],*data[6:],round(1000*(now-self.start-row[0]))]
        self.count+=1
        if row[0]>getattr(self,'latest',-1) and now-self.start-row[0]<3:
            self.latest=row[0]
            self.last_reply=now
            self.pace=data[6] if data[7]==1 else 0
        return data[7]==4 and not self.saved

    def csv(self):
        f=io.StringIO()
        w=csv.writer(f)
        w.writerow(FIELDS)
        w.writerows(self.log.values())
        return f.getvalue().encode()

    def results(self):
        sent=[r for r in self.log.values() if r[2]]
        a=[r for r in sent if r[4]!='']
        checks=[]
        def add(name,exp,got):
            grade='INCONCLUSIVE' if exp is None or got is None else ('PASS' if exp==got else 'FAIL')
            checks.append((name,exp,got,grade))
        add('Acknowledged samples',len(sent) or None,len(a) if a else None)
        add('BPM mismatches',0,sum(r[1]!=r[4] for r in a) if a else None)
        active=[r for r in a if r[6] in (1,2)]
        final=next((r for r in a if r[6]==4),None)
        if final and (active or final[8]==1):
            start=active[0] if active else final
            prior=[r for r in a if r[0]<start[0] and r[6]==0]
            add('Baseline BPM',prior[-1][1] if prior else None,final[9])
            window=[r for r in a if start[0]<=r[0]<=final[0]]
            crossing=next((r for r in window if r[1]>=r[7] and r[7]),None)
            add('Limit stop second',crossing[0] if crossing else None,final[0] if final[8]==1 else ("No stop" if crossing else None))
            peak=[r[1] for r in active]+[final[9]]
            if final[8]==1 and not final[11]:
                peak.append(final[1])
            add('Peak BPM',max(peak),final[10])
            rec=[r for r in window if r[6]==3]
            if rec and final[12] and active:
                add('End BPM',active[-1][1],final[11])
                add('Recovery BPM',final[1],final[12])
                add('Recovery drop',active[-1][1]-final[1],final[11]-final[12])
        return checks

    def pdf(self):
        f=io.BytesIO()
        c=canvas.Canvas(f,pagesize=(612,792))
        c.setTitle('FFT Bench | Simulated data')
        def label(x,y,v,size=11):
            c.setFont('Helvetica',size)
            c.drawString(x,y,str(v) if v is not None else '-')
        c.setFillColorRGB(.07,.19,.28)
        label(44,730,'FFT 2.0   /   SIMULATED DATA',20)
        label(44,700,('FFT feedback' if self.feedback else 'Standard BLE, no receiver telemetry')+'   |   Profile '+str(self.mode)+'   |   '+time.strftime('%Y-%m-%d %H:%M:%S'))
        label(44,675,'Transmission ticks: %d     Queued: %d     Replies: %d'%(len(self.log),sum(r[2] for r in self.log.values()),self.count))
        for i,row in enumerate([('Check','Expected','Received','Result')]+self.results()):
            for x,v in zip([44,230,330,445],row):
                label(x,630-28*i,v)
        label(44,345,'Receipt comparison uses matched tokens from this run only. Missing data limits interpretation.')
        label(44,325,'Only the private bench receiver sends replies. An operating system update is not proof of receipt.')
        label(44,305,'Check log.csv for gaps, timing, phase changes and samples excluded from summaries.')
        label(44,285,'Baseline and recovery comparisons use adjacent whole-second samples. Inspect boundary timing.')
        label(44,255,'Bench testing only. This report does not establish clinical accuracy or Bluetooth certification.')
        c.save()
        return f.getvalue()
