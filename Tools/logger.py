"""Capture R1 frames or replay binary samples. Only integrate contiguous intervals."""
import argparse, binascii, csv, json, math, struct
from pathlib import Path
import matplotlib.pyplot as plt

BODY=struct.Struct('<2sBBIHH')
DEFAULT={'i0':0,'i1':3300/40950/2,'v0':0,'v1':6600/40950}
def packet(flags,seq,ms,i,v):
    body=BODY.pack(b'R1',flags,seq%256,ms%2**32,i,v)
    return body+struct.pack('<H',binascii.crc_hqx(body,65535))

class Stream:
    def __init__(self):
        self.buf=bytearray()
        self.errors=0
    def feed(self,chunk):
        self.buf.extend(chunk)
        while len(self.buf)>=14:
            start=self.buf.find(b'R1')
            if start<0:
                del self.buf[:-1]
                break
            del self.buf[:start]
            if len(self.buf)<14:break
            frame=self.buf[:14]
            rec=BODY.unpack(frame[:12])[1:]
            if (binascii.crc_hqx(frame[:12],65535)!=int.from_bytes(frame[12:],'little')
                or rec[0]>7 or max(rec[-2:])>40950):
                del self.buf[0]
                self.errors+=1
                continue
            del self.buf[:14]
            yield rec

def fit(low,high):
    # Input tuples contain summed ADC counts and independent reference readings.
    for row in (low,high):
        if (not isinstance(row,(list,tuple)) or len(row)!=4 or
            any(type(x) not in (int,float) or not math.isfinite(x) for x in row) or
            any(not 0<=x<=maximum for x,maximum in zip(row,(40950,1000,40950,5000)))):
            raise ValueError('Expected ADC sums and reference readings within instrument limits')
    result={}
    for key,j in [('i',0),('v',2)]:
        dx=high[j]-low[j]
        if dx<1000 or high[j+1]<=low[j+1]:raise ValueError('Calibration span too small or reversed')
        result[key+'1']=(high[j+1]-low[j+1])/dx
        result[key+'0']=low[j+1]-low[j]*result[key+'1']
    return result

def measure(records,cal=DEFAULT):
    previous=None
    elapsed=energy=0
    for flags,seq,ms,i,v in records:
        ma=cal['i0']+cal['i1']*i
        mv=cal['v0']+cal['v1']*v
        mw=ma*mv/1000
        gap=False
        if previous:
            last,old,prior,invalid=previous
            dt=(ms-last)%2**32
            if dt>60000:raise ValueError('Clock discontinuity or reset')
            elapsed+=dt
            gap=(dt!=10 or (seq-old)%256!=1)
            if not (flags or invalid or gap):energy+=(prior+mw)*dt/2/3600000
        previous=ms,seq,mw,flags
        yield elapsed/1000,seq,i,v,ma,mv,mw,energy,flags,int(gap)

def synthetic():
    for n in range(800):
        if n==462:continue
        i=75+430*(1<=n/100<3)+720*(4<=n/100<6)+12*math.sin(n*.18)
        v=5000-.1*i
        yield packet(0,n,n*10,round(2*i*40950/3300),round(v*40950/6600))

def main():
    ap=argparse.ArgumentParser()
    source=ap.add_mutually_exclusive_group(required=True)
    source.add_argument('--demo',action='store_true')
    source.add_argument('--port')
    source.add_argument('--replay',type=Path)
    ap.add_argument('--seconds',type=float,default=10)
    ap.add_argument('--cal',type=Path)
    ap.add_argument('--out',type=Path)
    args=ap.parse_args()
    base=args.out or Path('Results/demo' if args.demo else 'recordings/capture')
    base.parent.mkdir(exist_ok=True,parents=True)
    if not args.demo and any(base.with_suffix(s).exists() for s in ['.bin','.csv','.png']):
        ap.error('Choose an unused --out path')
    cal=DEFAULT
    if args.cal:
        try:
            points=json.loads(args.cal.read_text())
            if not isinstance(points,list) or len(points)!=2:
                raise ValueError('Expected exactly two calibration rows')
            cal=fit(*points)
        except (OSError,ValueError,OverflowError) as exc:
            ap.error(str(exc))
    if args.demo:
        data=b''.join(synthetic())
    elif args.port:
        import serial,time
        if not 0<args.seconds<=3600:ap.error('Capture 0 to 3600 seconds')
        with serial.Serial(args.port,115200,timeout=.1) as port:
            stop=time.monotonic()+args.seconds
            data=bytearray()
            while time.monotonic()<stop:data.extend(port.read(128))
    else:data=args.replay.read_bytes()
    # Preserve a live acquisition even if decoding fails after a board reset.
    base.with_suffix('.bin').write_bytes(data)
    decoder=Stream()
    rows=list(measure(decoder.feed(data),cal))
    if not rows:raise SystemExit('No valid R1 frames')
    with base.with_suffix('.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('seconds seq sum_i sum_v mA mV mW mWh flags gap'.split())
        w.writerows(rows)
    print(f'{len(rows)} frames, {decoder.errors} rejected, {sum(r[-1] for r in rows)} gaps, {sum(bool(r[-2]) for r in rows)} flagged, {rows[-1][7]:.4f} mWh integrated')
    fig,axes=plt.subplots(3,1,sharex=True,figsize=(10,6),layout='constrained')
    fig.suptitle('RailScope-MK12   /   '+('Synthetic load profile' if args.demo else 'R1 record'))
    for ax,j,name,col in zip(axes,[4,5,7],['Current (mA)','Load (mV)','Energy (mWh)'],['#087f77','#2a5174','#af4e21']):
        ax.plot([r[0] for r in rows],[r[j] if not any(r[-2:]) else math.nan for r in rows],color=col)
        ax.set_ylabel(name)
        ax.grid(alpha=.18)
        for r in rows:
            if any(r[-2:]):ax.axvline(r[0],ls=':',color='#ce4837')
    axes[0].set_title('Dotted red lines mark missing or invalid intervals',fontsize=10)
    axes[-1].set_xlabel('Elapsed time (s)')
    fig.savefig(base.with_suffix('.png'),dpi=145)
if __name__=='__main__':main()
