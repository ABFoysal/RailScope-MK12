import pcbnew as p, csv,uuid
B=p.BOARD();B.SetCopperLayerCount(2)
def point(x,y):return p.VECTOR2I_MM(x+100,y+60)
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_DNS,'RailScope-MK12.'+s))
parts=[]
nets={}
def part(ref,val,fp,x,y,pins,angle=0):
    lib,name=fp.split(':')
    f=p.FootprintLoad('C:/Program Files/KiCad/10.0/share/kicad/footprints/'+lib+'.pretty',name)
    assert f,fp
    f.SetReference(ref);f.SetValue(val);f.SetPosition(point(x,y));f.SetOrientationDegrees(angle)
    f.SetFPID(p.LIB_ID(lib,name))
    f.Reference().SetVisible(False);f.Value().SetVisible(False)
    path=p.KIID_PATH()
    path.push_back(p.KIID(uid('root')));path.push_back(p.KIID(uid(ref)));f.SetPath(path)
    B.Add(f)
    pins=pins.split()
    parts.append((ref,val,fp,pins))
    for pad in f.Pads():
        n=pins[int(pad.GetNumber())-1]
        if n=='NC':continue
        if n not in nets:
            nets[n]=p.NETINFO_ITEM(B,'/'+n);B.Add(nets[n])
        pad.SetNet(nets[n])
def header(i,x,y,pins,angle=0):
    part('J'+str(i),'Header','Connector_PinHeader_2.54mm:PinHeader_1x%02d_P2.54mm_Vertical'%len(pins.split()),x,y,pins,angle)
def cap(i,x,y,pins='VDD GND',v='100n',a=0):
    part('C'+str(i),v,'Capacitor_SMD:C_0603_1608Metric',x,y,pins,a)
def res(i,x,y,n,v='10k'):
    part('R'+str(i),v,'Resistor_SMD:R_0603_1608Metric',x,y,n)
def label(x,y,text,h=.9):
    t=p.PCB_TEXT(B);t.SetText(text);t.SetTextSize(p.VECTOR2I_MM(h,h));t.SetTextThickness(p.FromMM(.14))
    t.SetLayer(p.F_SilkS);t.SetPosition(point(x,y));B.Add(t)

title='RailScope-MK12'
def pad(s):
    r,n=s.split('.')
    return B.FindFootprintByReference(r).FindPadByNumber(n)
def wire(*seq,w=.25):
    net=pad(seq[0]).GetNet()
    for a,b in zip(seq,seq[1:]):
        def pos(e):
            if isinstance(e,tuple):return point(*e)
            assert pad(e).GetNetname()==net.GetNetname(), e
            return pad(e).GetPosition()
        t=p.PCB_TRACK(B);t.SetLayer(p.F_Cu);t.SetNet(net);t.SetWidth(p.FromMM(w))
        t.SetStart(pos(a));t.SetEnd(pos(b));B.Add(t)
def ground(ref,x,y):
    wire(ref,(x,y),w=.35)
    t=p.PCB_VIA(B);t.SetPosition(point(x,y));t.SetWidth(700000);t.SetDrill(350000)
    t.SetNet(nets['GND']);B.Add(t)

W,H=40,34
header(1,4,24,'SOURCE GND')
header(2,36,24,'LOAD GND')
header(3,15,5,'ADC_I GND VDD ADC_V',90)
part('U1','INA180A1IDBVR','Package_TO_SOT_SMD:SOT-23-5',20,17,'AMP GND SOURCE LOAD VDD')
part('R1','100m 1% 1W','Resistor_SMD:R_2512_6332Metric',20,24,'SOURCE LOAD')
res(2,13,15,'ADC_I AMP','1k')
cap(1,24,17,'VDD GND','100n',-90)
cap(2,9,15,'GND ADC_I')
res(3,31,16,'ADC_V LOAD')
res(4,31,12,'ADC_V GND')
cap(3,31,8,'ADC_V GND','22n')
wire('J1.1','R1.1',w=1.25);wire('R1.2','J2.1',w=1.25)
wire('R1.1',(17,20),'U1.3');wire('R1.2',(23,20),'U1.4')
wire('J2.1',(36,20),(32,16),'R3.2')
wire('R3.1','R4.1','C3.1',(27,5),'J3.4')
wire('U1.5','C1.1');wire('U1.5',(21.1375,11),(20.08,9.94),'J3.3')
wire('U1.1',(17,16.05),(15.95,15),'R2.2')
wire('R2.1','C2.2');wire('R2.1',(12.175,7.825),'J3.1')
ground('U1.2',17.6,17);ground('C1.2',25.4,17.775);ground('C2.1',7,15)
ground('C3.2',33,8);ground('R4.2',33,12)
label(20,1.7,'RAILSCOPE   /   MK12',1.05)
label(15,8,'I');label(17.54,8,'G');label(20.08,8,'3V');label(22.62,8,'V')
label(4,21,'IN +');label(36,21,'OUT +')
label(4,29.5,'GND');label(36,29.5,'GND')
label(20,31,'5 V MAX   /   1 A   /   REV A')

for a,b in zip([(0,0),(W,0),(W,H),(0,H)],[(W,0),(W,H),(0,H),(0,0)]):
    e=p.PCB_SHAPE(B);e.SetShape(p.SHAPE_T_SEGMENT);e.SetStart(point(*a));e.SetEnd(point(*b));e.SetWidth(50000);e.SetLayer(p.Edge_Cuts);B.Add(e)
z=p.ZONE(B);z.SetLayer(p.B_Cu);z.SetNet(nets['GND']);z.SetLocalClearance(250000);z.SetMinThickness(250000);z.SetPadConnection(p.ZONE_CONNECTION_FULL)
z.Outline().NewOutline()
for x,y in [(.5,.5),(W-.5,.5),(W-.5,H-.5),(.5,H-.5)]:z.Outline().Append(point(x,y))
B.Add(z)
p.ZONE_FILLER(B).Fill(B.Zones())
p.SaveBoard('KiCad/'+title+'.kicad_pcb',B)
with open('Hardware/bom.csv','w',newline='') as f:
    writer=csv.writer(f);writer.writerow(['Ref','Value','Footprint','Nets in pin order'])
    for r,v,fp,n in parts:writer.writerow([r,v,fp,' '.join(n)])
import schematic
