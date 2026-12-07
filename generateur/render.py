import subprocess, cairosvg, sys
layers=sys.argv[1] if len(sys.argv)>1 else "B.Cu,B.SilkS,B.CrtYd,Edge.Cuts,Dwgs.User,Cmts.User"
out=sys.argv[2] if len(sys.argv)>2 else 'pcb_b'
subprocess.run(['kicad-cli','pcb','export','svg','--layers',layers,'--page-size-mode','2','--output',out+'.svg','synthe_hybride.kicad_pcb'],capture_output=True)
cairosvg.svg2png(url=out+'.svg',write_to=out+'.png',output_width=1500)
