import pcbnew
FP='/usr/share/kicad/footprints'
def load(lib,name): return pcbnew.FootprintLoad(f'{FP}/{lib}.pretty',name)
def mm(v): return pcbnew.ToMM(v)
def layer_bbox(fp,layer):
    box=None
    for g in fp.GraphicalItems():
        if g.GetLayer()==layer:
            b=g.GetBoundingBox()
            if box is None: box=pcbnew.BOX2I(b.GetPosition(),b.GetSize())
            else: box.Merge(b)
    return box
def pad_bbox(fp):
    box=None
    for p in fp.Pads():
        b=p.GetBoundingBox()
        if box is None: box=pcbnew.BOX2I(b.GetPosition(),b.GetSize())
        else: box.Merge(b)
    return box
def info(lib,n):
    fp=load(lib,n)
    out={}
    for nm,ly in (('crtyd',pcbnew.F_CrtYd),('fab',pcbnew.F_Fab)):
        b=layer_bbox(fp,ly)
        out[nm]=None if b is None else (mm(b.GetX()),mm(b.GetY()),mm(b.GetRight()),mm(b.GetBottom()))
    b=pad_bbox(fp); out['pads']=(mm(b.GetX()),mm(b.GetY()),mm(b.GetRight()),mm(b.GetBottom()))
    return out
if __name__=='__main__':
    for lib,n in [('Connector_USB','USB_C_Receptacle_HRO_TYPE-C-31-M-12'),('Connector_Audio','Jack_6.35mm_Neutrik_NMJ4HHD2_Horizontal'),('Potentiometer_THT','Potentiometer_Alps_RK09K_Single_Vertical'),
              ('Connector_PinSocket_2.54mm','PinSocket_1x22_P2.54mm_Vertical'),('Package_DIP','DIP-16_W7.62mm_Socket'),('Capacitor_THT','CP_Radial_D6.3mm_P2.50mm'),
              ('Capacitor_THT','C_Rect_L7.2mm_W2.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2'),('Package_SO','SOIC-8_3.9x4.9mm_P1.27mm'),('Package_TO_SOT_SMD','SOT-23'),('Resistor_SMD','R_0603_1608Metric'),
              ('Capacitor_SMD','C_0805_2012Metric'),('Diode_THT','D_DO-41_SOD81_P10.16mm_Horizontal'),('Resistor_THT','R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal'),('Capacitor_THT','C_Disc_D5.0mm_W2.5mm_P5.00mm'),('Connector_PinHeader_2.54mm','PinHeader_1x04_P2.54mm_Vertical')]:
        i=info(lib,n); f=lambda t: 'None' if t is None else '[%.1f,%.1f]-[%.1f,%.1f] (%.1fx%.1f)'%(t[0],t[1],t[2],t[3],t[2]-t[0],t[3]-t[1])
        print(n[:44].ljust(44),'crtyd',f(i['crtyd']),'| fab',f(i['fab']))
