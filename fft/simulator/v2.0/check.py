"""Run offline with the same Python environment as bench.py."""
import asyncio, csv, time
from pathlib import Path
from unittest.mock import MagicMock,AsyncMock
from protocol import Trial,configure,notify,Props,HRS,HRM,DIS,MAKER,NAME,LAB,DATA

def server(feedback):
    s=MagicMock()
    s.add_new_service=AsyncMock()
    s.add_new_characteristic=AsyncMock()
    asyncio.run(configure(s,feedback,lambda payload: None))
    return s

s=server(False)
assert [a.args[0] for a in s.add_new_service.await_args_list]==[HRS,DIS]
assert [a.args[:3] for a in s.add_new_characteristic.await_args_list]==[(HRS,HRM,Props.notify),(DIS,MAKER,Props.read)]
s.get_characteristic.return_value.uuid=MAKER
assert s.read_request_func(s.get_characteristic())==NAME
for bpm in range(30,241):
    assert notify(s,bpm)
    assert s.get_characteristic.return_value.value==bytes([0,bpm])
assert not notify(s,0) and s.update_value.call_count==211
s=server(True)
assert s.add_new_characteristic.await_args.args[:3]==(LAB,DATA,Props.notify|Props.write)
assert notify(s,76,123) and s.get_characteristic.return_value.value==bytes([0,76,123,0,0,0])

def reply(trial,t,bpm,phase,peak=76,end=0,recovered=0,reason=0,echo=None):
    key=trial.record(t,bpm,True)
    frame=bytes([0,echo or bpm])+key.to_bytes(4,'little')+bytes([80,phase,120,reason,76,peak,end,recovered])
    trial.receive(frame)
    assert not trial.receive(frame)
    return frame

a=Trial(0,[76],{},True)
reply(a,0,76,0)
reply(a,1,90,1,90)
reply(a,2,120,4,120,reason=1)
assert a.count==3 and all(r[-1]=='PASS' for r in a.results())
assert a.pdf().startswith(b'%PDF')
b=Trial(0,[76],{},True)
reply(b,0,76,0)
reply(b,1,112,1,112)
reply(b,2,111,3,112,112)
reply(b,62,83,4,112,112,83)
assert b.results()[-1]==('Recovery drop',29,29,'PASS')
reply(b,63,84,4,112,112,83,echo=85)
assert b.results()[1][-1]=='FAIL'
c=Trial(0,[76],{},False)
c.record(0,76,True)
assert all(row[-1]=='INCONCLUSIVE' for row in c.results())
p=dict(rest=76,gain=48,factor=1,tau=40,cool=50,lag=False,wave=False,drift=False,spike=False,gap=False,longer=False)
with Path(__file__).with_name('FFT_Default_Trace.csv').open() as stream:
    x=Trial(8,[],p,True)
    for row in csv.DictReader(stream):
        t=int(row['second'])
        assert x.value(t)==int(row['planned_bpm']),t
        x.pace=int(row['command_spm'])
        x.last_reply=time.monotonic()
print('PASS: service definitions, 211 standard packets, private telemetry, gap, reports, 406 model samples')
