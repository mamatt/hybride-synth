import ezdxf
POTS={'Cutoff':(27,52,30),'Forme d onde':(73,52,20),'Resonance':(27,83,20),'Mix OSC1/OSC2':(73,83,20),'Volume':(84,18,20)}
HOLE_D=7.5; WIN=(20.15,20.0,24.0,13.0); OLED=(6.5,6.3,33.8,34.1); STANDOFF=[(96,4),(4,39),(4,96),(96,96)]
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1000mm" height="1000mm" viewBox="-10 -10 120 130">',
     '<style>text{font-family:Arial;font-size:2.2px;fill:#333} .b{fill:none;stroke:#999;stroke-width:.2;stroke-dasharray:1,1} .h{fill:#fff;stroke:#c00;stroke-width:.3} .k{fill:none;stroke:#06c;stroke-width:.2;stroke-dasharray:1.5,1}</style>',
     '<rect class="b" x="0" y="0" width="100" height="100"/>',
     '<text x="0" y="-3">Gabarit face avant, vue de FACE, unite mm, origine = coin haut-gauche du PCB 100x100</text>']
for n,(x,y,d) in POTS.items():
    svg.append(f'<circle class="h" cx="{x}" cy="{y}" r="{HOLE_D/2}"/><circle class="k" cx="{x}" cy="{y}" r="{d/2}"/><text x="{x}" y="{y+d/2+3}" text-anchor="middle">{n} (bouton D{d})  ({x} ; {y})</text>')
cx,cy,w,h=WIN
svg.append(f'<rect class="h" x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}"/><rect class="b" x="{OLED[0]}" y="{OLED[1]}" width="{OLED[2]-OLED[0]}" height="{OLED[3]-OLED[1]}"/>')
svg.append(f'<text x="{cx}" y="{OLED[3]+3}" text-anchor="middle">Fenetre OLED {w}x{h} (a verifier sur le module) centre ({cx} ; {cy})</text>')
for x,y in STANDOFF: svg.append(f'<circle class="h" cx="{x}" cy="{y}" r="1.6"/>')
svg.append('<text x="0" y="104">Tranche haute (au-dessus de y=0) : USB-C centre x=40.0 ; jack 6.35 axe x=60.4 (cf. document)</text></svg>')
open('out/face_avant_gabarit.svg','w').write('\n'.join(svg))
doc=ezdxf.new('R2010'); msp=doc.modelspace()
for l,c in (('BOARD',8),('TROUS',1),('BOUTONS',5),('FENETRE',3)): doc.layers.add(l,color=c)
msp.add_lwpolyline([(0,0),(100,0),(100,100),(0,100)],close=True,dxfattribs={'layer':'BOARD'})
for n,(x,y,d) in POTS.items():
    msp.add_circle((x,100-y),HOLE_D/2,dxfattribs={'layer':'TROUS'}); msp.add_circle((x,100-y),d/2,dxfattribs={'layer':'BOUTONS'})
msp.add_lwpolyline([(cx-w/2,100-(cy-h/2)),(cx+w/2,100-(cy-h/2)),(cx+w/2,100-(cy+h/2)),(cx-w/2,100-(cy+h/2))],close=True,dxfattribs={'layer':'FENETRE'})
for x,y in STANDOFF: msp.add_circle((x,100-y),1.6,dxfattribs={'layer':'TROUS'})
doc.saveas('out/face_avant_gabarit.dxf'); print('ok')
