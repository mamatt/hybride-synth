import json
def nc(name,track,clear,via_d=0.6,via_drill=0.3):
    return {"bus_width":12,"clearance":clear,"diff_pair_gap":0.2,"diff_pair_via_gap":0.25,"diff_pair_width":0.2,"line_style":0,"microvia_diameter":0.3,"microvia_drill":0.1,"name":name,"pcb_color":"rgba(0, 0, 0, 0.000)","schematic_color":"rgba(0, 0, 0, 0.000)","track_width":track,"via_diameter":via_d,"via_drill":via_drill,"wire_width":6}
classes=[nc('Default',0.18,0.15),nc('Alim',0.4,0.2,0.8,0.4),nc('Analogique_sensible',0.2,0.25)]
pat=[{"netclass":"Alim","pattern":n} for n in ['+12V','-12V','+12V_RAW','-12V_RAW','+5V_IN','+5V_SW','+5V_DK','VBUS','VBUS_F','+3V3','+3V3_POT']]
pat+=[{"netclass":"Analogique_sensible","pattern":n} for n in ['C1N','CV_D','TB','TB_OUT','E_BUS','A0','B0','A1','B1','A2','B2','A3','B3','A4','B4','N_SUM','V3','V3_DIV','LAD_A4B','LAD_B4B','IABC_A','IABC_B']]
pro={"board":{"design_settings":{"rules":{"min_clearance":0.15,"min_track_width":0.15,"min_via_diameter":0.6,"min_through_hole_diameter":0.3,"min_copper_edge_clearance":0.3,"min_hole_clearance":0.25,"min_hole_to_hole":0.25,"min_via_annular_width":0.15}}},
     "meta":{"filename":"synthe_hybride.kicad_pro","version":1},
     "net_settings":{"classes":classes,"meta":{"version":3},"net_colors":None,"netclass_assignments":None,"netclass_patterns":pat},
     "sheets":[],"text_variables":{}}
json.dump(pro,open('/home/claude/sch/out/synthe_hybride.kicad_pro','w'),indent=2); print('pro ok (defaut 0,15 mm = routeur)')
