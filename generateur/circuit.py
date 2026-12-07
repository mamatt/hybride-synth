# Définition du circuit complet (netlist logique) du synthé hybride - Étape 3
from collections import OrderedDict
SHEETS=OrderedDict([
 ('alimentation',('Alimentation','USB-C, protection, interrupteur ±12 V, filtres, masses')),
 ('mcu_ui',('MCU_UI','DevKit ESP32-S3, modules DAC/CV/OLED, potentiomètres, NTC')),
 ('expo_ladder',('Expo_Ladder','Expo converter, queues, ladder 4 étages, entrée différentielle, tampons')),
 ('sortie_vca',('Sortie_VCA','Gain, OTA (VCA + résonance), sortie jack 6,35')),
 ('iabc',('Commande_Iabc','Commande de courant des OTA (LM358)')),
])
parts=[]
_cnt={}
_sheet=None; _group=''
def S(s): 
    global _sheet; _sheet=s
def G(g):
    global _group; _group=g
def ref(prefix):
    _cnt[prefix]=_cnt.get(prefix,0)+1
    return f'{prefix}{_cnt[prefix]}'
LCSC={'10k':'C25804','5.1k':'C23186','10M':'C7250','100':'C22775','1k':'C21190','100k':'C25803','4.7k':'C23162','22k':'C31850','20k':'C4184','68k':'','330':'',
      '100n':'C14663','1u':'C15849','10u':'C15850','1n':'C1588','100p':'C14858'}
def add(prefix,libid,value,fp,pins,lcsc='',hand=False,role='',nobom=False,refname=None):
    r=refname or ref(prefix)
    parts.append(dict(ref=r,libid=libid,value=value,fp=fp,sheet=_sheet,group=_group,pins=pins,lcsc=lcsc,hand=hand,role=role,nobom=nobom))
    return r
def R(value,a,b,role=''):
    return add('R','Device:R',value,'Resistor_SMD:R_0603_1608Metric',{'1':a,'2':b},LCSC.get(value,''),role=role)
def C(value,a,b,role='',big=False):
    fp='Capacitor_SMD:C_0805_2012Metric' if value=='10u' else 'Capacitor_SMD:C_0603_1608Metric'
    return add('C','Device:C',value,fp,{'1':a,'2':b},LCSC.get(value,''),role=role)
def CPOL(value,plus,minus,fp='Capacitor_THT:CP_Radial_D6.3mm_P2.50mm',role=''):
    return add('C','Device:C_Polarized',value,fp,{'1':plus,'2':minus},hand=True,role=role)
def CFILM(value,a,b,role=''):
    return add('C','Device:C',value+' film','Capacitor_THT:C_Rect_L7.2mm_W2.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2',{'1':a,'2':b},hand=True,role=role)
def NPN(c,b,e,role=''):
    return add('Q','Transistor_BJT:MMBT3904','MMBT3904','Package_TO_SOT_SMD:SOT-23',{'1':b,'2':e,'3':c},'C20526',role=role)
def TP(net,role=''):
    return add('TP','Connector:TestPoint','TP','TestPoint:TestPoint_Pad_D1.5mm',{'1':net},hand=True,role=role,nobom=True)
def HDR(n,pins,role='',socket=False,value=None):
    fp=(f'Connector_PinSocket_2.54mm:PinSocket_1x{n:02d}_P2.54mm_Vertical' if socket else f'Connector_PinHeader_2.54mm:PinHeader_1x{n:02d}_P2.54mm_Vertical')
    return add('J',f'Connector_Generic:Conn_01x{n:02d}',value or role or f'Conn_01x{n:02d}',fp,{str(i+1):p for i,p in enumerate(pins)},hand=True,role=role)
def FLAG(net):
    return add('#FLG','power:PWR_FLAG','PWR_FLAG','',{'1':net},nobom=True)

# =================== 1. ALIMENTATION ===================
S('alimentation')
G('USB-C et protection')
add('J','Connector:USB_C_Receptacle_USB2.0_16P','USB-C (USB 2.0)','Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12',
    {'A1':'GND','A12':'GND','B1':'GND','B12':'GND','A4':'VBUS','A9':'VBUS','B4':'VBUS','B9':'VBUS','A5':'CC1','B5':'CC2',
     'A6':'USB_DP','B6':'USB_DP','A7':'USB_DN','B7':'USB_DN','A8':'NC','B8':'NC','S1':'GND'},hand=True,role='Connecteur USB-C (MIDI + alimentation)')
R('5.1k','CC1','GND','CC1 pull-down 5,1k')
R('5.1k','CC2','GND','CC2 pull-down 5,1k')
add('F','Device:Polyfuse','PTC 0.5-0.75A','Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm',{'1':'VBUS','2':'VBUS_F'},hand=True,role='Fusible réarmable')
add('FB','Device:FerriteBead','Ferrite','Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal',{'1':'VBUS_F','2':'+5V_IN'},hand=True,role='Perle ferrite 5V')
CPOL('100u 16V','+5V_IN','GND',role='Réserve 5V')
C('10u','+5V_IN','GND','Découplage 5V'); C('100n','+5V_IN','GND','Découplage 5V')
add('D','Device:D_Schottky','1N5819','Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal',{'1':'+5V_DK','2':'+5V_IN'},hand=True,role='Anti-retour vers broche 5V du DevKit')
TP('+5V_IN','TP 5V'); TP('GND','TP GND')
G('Interrupteur des +-12 V (commande GPIO21)')
add('Q','Transistor_FET:AO3401A','AO3401A','Package_TO_SOT_SMD:SOT-23',{'1':'GATE_SW','2':'+5V_IN','3':'+5V_SW'},'C15127',role='Interrupteur haut PMOS')
R('100k','GATE_SW','+5V_IN','Rappel de grille'); C('1u','GATE_SW','+5V_IN','Démarrage progressif')
R('4.7k','GATE_SW','DRV_C','Résistance de collecteur (soft-start)')
NPN('DRV_C','DRV_B','GND','Pilote de grille')
R('10k','EN_RAIL','DRV_B','Base du pilote'); R('100k','DRV_B','GND','Pull-down base')
CPOL('100u 16V','+5V_SW','GND',role='Réserve entrée DC-DC'); C('10u','+5V_SW','GND','Découplage entrée DC-DC')
HDR(5,['+5V_SW','GND','+12V_RAW','GND','-12V_RAW'],role='Module DC-DC 5V vers +-12V (VIN, GND, +12V, GND, -12V)',socket=True,value='DC-DC module')
G('Filtres des rails +-12 V')
add('FB','Device:FerriteBead','Ferrite','Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal',{'1':'+12V_RAW','2':'+12V'},hand=True,role='Filtre +12V')
add('FB','Device:FerriteBead','Ferrite','Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal',{'1':'-12V_RAW','2':'-12V'},hand=True,role='Filtre -12V')
C('10u','+12V_RAW','GND','Découplage sortie module +12V'); C('10u','GND','-12V_RAW','Découplage sortie module -12V')
CPOL('47u 25V','+12V','GNDA',role='Réserve +12V'); C('10u','+12V','GNDA','Découplage +12V'); C('100n','+12V','GNDA','Découplage +12V')
CPOL('47u 25V','GNDA','-12V',role='Réserve -12V'); C('10u','GNDA','-12V','Découplage -12V'); C('100n','GNDA','-12V','Découplage -12V')
G('Masses et points de test')
add('NT','Device:NetTie_2','NetTie GND-GNDA','NetTie:NetTie-2_SMD_Pad0.5mm',{'1':'GND','2':'GNDA'},role='Point de jonction unique des masses',nobom=True)
TP('+12V','TP +12V'); TP('-12V','TP -12V'); TP('GNDA','TP GNDA'); TP('+3V3','TP 3V3')
for n in ('+12V','-12V','GND','GNDA','+3V3'): FLAG(n)
for i in range(4): add('H','Mechanical:MountingHole','M3','MountingHole:MountingHole_3.2mm_M3',{},hand=True,role='Trou de fixation M3',nobom=True)

# =================== 2. MCU_UI ===================
S('mcu_ui')
G('DevKit ESP32-S3-DevKitC-1 (J1 et J3 Espressif)')
HDR(22,['+3V3','+3V3','NC','ADC_MIX','I2S_BCK_MCU','I2S_LRCK_MCU','I2S_DIN_MCU','EXP2','EXP3','I2C_SDA','I2C_SCL','NTC_SENSE','NC','NC','EXP1','ADC_MACRO','EXP4','EXP5','EXP6','EXP7','+5V_DK','GND'],
    role='DevKit gauche J1 : 3V3,3V3,RST,4,5,6,7,15,16,17,18,8,3,46,9,10,11,12,13,14,5V,G',socket=True,value='DevKit J1')
HDR(22,['GND','NC','NC','ADC_CUTOFF','ADC_RES','NC','NC','NC','NC','NC','NC','NC','NC','NC','NC','NC','NC','EN_RAIL','USB_DP','USB_DN','GND','GND'],
    role='DevKit droite J3 : G,TX,RX,1,2,42,41,40,39,38,37,36,35,0,45,48,47,21,20,19,G,G',socket=True,value='DevKit J3')
HDR(8,['EXP1','EXP2','EXP3','EXP4','EXP5','EXP6','EXP7','GND'],role='Extension : GPIO9,15,16,11,12,13,14 + GND',value='Extension')
C('100n','+3V3','GND','Découplage 3V3'); C('100n','+3V3','GND','Découplage 3V3')
G('Potentiomètres et références ADC')
R('100','+3V3','+3V3_POT','Filtre alimentation pots'); C('10u','+3V3_POT','GND','Filtre alimentation pots')
for name,adc,fp in (('Cutoff','ADC_CUTOFF','Potentiometer_THT:Potentiometer_Alps_RK09K_Single_Vertical'),('Resonance','ADC_RES','Potentiometer_THT:Potentiometer_Alps_RK09K_Single_Vertical'),
                    ('Mix OSC1/OSC2','ADC_MIX','Potentiometer_THT:Potentiometer_Alps_RK09K_Single_Vertical'),('Forme d onde (Macro)','ADC_MACRO','Potentiometer_THT:Potentiometer_Alps_RK09K_Single_Vertical')):
    add('RV','Device:R_Potentiometer','10k lin '+name,fp,{'1':'GND','2':adc+'_RAW','3':'+3V3_POT'},hand=True,role='Potentiomètre '+name)
    R('1k',adc+'_RAW',adc,'Série ADC '+name); C('100n',adc,'GND','Filtre ADC '+name)
G('Capteur de température et I2C')
add('RT','Device:Thermistor_NTC','NTC 10k','Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',{'1':'NTC_SENSE','2':'GND'},hand=True,role='NTC (à coller près du ladder)')
R('10k','+3V3','NTC_SENSE','Pull-up NTC'); C('100n','NTC_SENSE','GND','Filtre NTC')
R('4.7k','I2C_SDA','+3V3','Pull-up SDA'); R('4.7k','I2C_SCL','+3V3','Pull-up SCL')
G('Modules : OLED, MCP4728, PCM5102A')
HDR(4,['GND','+3V3','I2C_SCL','I2C_SDA'],role='OLED SSD1306 I2C (ordre : GND, VCC, SCL, SDA - à vérifier sur le module)',value='OLED')
HDR(6,['+3V3','GNDA','I2C_SCL','I2C_SDA','GNDA','NC'],role='MCP4728 entrée (VCC, GND, SCL, SDA, LDAC->GND, RDY)',value='MCP4728 in',socket=True)
HDR(4,['CV_CUTOFF','CV_VCA','CV_RES','CV_SPARE'],role='MCP4728 sorties A,B,C,D',value='MCP4728 out',socket=True)
HDR(6,['+3V3','GNDA','I2S_LRCK','I2S_DIN','I2S_BCK','GNDA'],role='PCM5102A entrée (VIN, GND, LCK, DIN, BCK, SCK->GND)',value='PCM5102A in',socket=True)
HDR(3,['AUDIO_L','GNDA','NC'],role='PCM5102A sortie (L, GND, R)',value='PCM5102A out',socket=True)
R('100','I2S_BCK_MCU','I2S_BCK','Série BCK'); R('100','I2S_LRCK_MCU','I2S_LRCK','Série LRCK'); R('100','I2S_DIN_MCU','I2S_DIN','Série DIN')

# =================== 3. EXPO_LADDER ===================
S('expo_ladder')
G('Expo converter (Q1 + TL072 A)')
add('U','Amplifier_Operational:TL072','TL072CDT','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
    {'1':'E_BUS','2':'C1N','3':'GNDA','5':'CV_D','6':'TB_OUT','7':'TB_OUT','4':'-12V','8':'+12V'},'C6961',role='TL072 expo : A = expo converter, B = tampon de CV')
NPN('C1N','GNDA','E_BUS','Q1 référence expo')
R('10M','+12V','C1N','Rref expo (1,2 uA)'); C('1n','C1N','E_BUS','Cf compensation boucle expo')
R('10k','CV_CUTOFF','CV_D','Diviseur CV haut'); R('1k','CV_D','GNDA','Diviseur CV bas'); C('100n','CV_D','GNDA','Filtre CV')
R('100','TB_OUT','TB','Rbuf')
C('100n','+12V','GNDA','Découplage U1'); C('100n','GNDA','-12V','Découplage U1')
G('Queues de courant du ladder (repliques de Q1)')
for n in (1,2,3,4):
    for s in 'ab':
        NPN(f'{s.upper()}{n}','TB','E_BUS',f'Queue étage {n} côté {s}')
G('Ladder 4 étages (suiveurs d emetteur + condensateurs film)')
for n in (1,2,3,4):
    for s in 'ab':
        NPN('+12V',f'{s.upper()}{n-1}',f'{s.upper()}{n}',f'Ladder étage {n} côté {s}')
    CFILM('47n',f'A{n}',f'B{n}',f'Condensateur étage {n}')
C('100n','+12V','GNDA','Découplage ladder'); C('100n','+12V','GNDA','Découplage ladder'); TP('E_BUS','TP E_BUS'); TP('TB','TP TB')
G('Entrée différentielle (mode commun 3 V) et résonance')
R('10k','+12V','V3_D1','Diviseur 3 V'); R('10k','V3_D1','V3_D2','Diviseur 3 V'); R('10k','V3_D2','V3_DIV','Diviseur 3 V'); R('10k','V3_DIV','GNDA','Diviseur 3 V')
C('10u','V3_DIV','GNDA','Filtre référence 3 V')
add('U','Amplifier_Operational:TL072','TL072CDT','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
    {'1':'V3','2':'V3','3':'V3_DIV','5':'VCA_OUT','6':'OUT_BUF','7':'OUT_BUF','4':'-12V','8':'+12V'},'C6961',role='TL072 : A = référence 3 V, B = tampon de sortie')
C('100n','V3','GNDA','Filtre V3'); C('100n','+12V','GNDA','Découplage U4'); C('100n','GNDA','-12V','Découplage U4')
C('1u','AUDIO_L','AUDIO_N1','Couplage entrée'); R('68k','AUDIO_N1','N_SUM','Entrée audio'); R('330','N_SUM','V3','Rappel 3 V / injection résonance')
add('U','Amplifier_Operational:TL072','TL072CDT','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
    {'1':'A0','2':'A0','3':'N_SUM','5':'V3','6':'B_INV','7':'B0','4':'-12V','8':'+12V'},'C6961',role='TL072 entrée : A = suiveur (A0), B = inverseur (B0 = 2*V3 - A0)')
R('10k','A0','B_INV','Inverseur B0'); R('10k','B_INV','B0','Inverseur B0')
C('100n','+12V','GNDA','Découplage U2'); C('100n','GNDA','-12V','Découplage U2')
G('Tampons de sortie du ladder')
add('U','Amplifier_Operational:TL072','TL072CDT','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
    {'1':'LAD_A4B','2':'LAD_A4B','3':'A4','5':'B4','6':'LAD_B4B','7':'LAD_B4B','4':'-12V','8':'+12V'},'C6961',role='TL072 : tampons de A4 et B4 (sorties du ladder)')
C('100n','+12V','GNDA','Découplage U3'); C('100n','GNDA','-12V','Découplage U3')

# =================== 4. SORTIE_VCA ===================
S('sortie_vca')
G('Gain après le ladder (diff x10, puis x4)')
add('U','Amplifier_Operational:TL072','TL072CDT','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
    {'1':'DA_OUT','2':'DA_INV','3':'DA_NI','5':'DA_OUT','6':'G_INV','7':'AUDIO_FILT','4':'-12V','8':'+12V'},'C6961',role='TL072 gain : A = ampli différentiel x10, B = non inverseur x4')
R('10k','LAD_B4B','DA_INV','Ampli diff'); R('100k','DA_INV','DA_OUT','Ampli diff'); R('10k','LAD_A4B','DA_NI','Ampli diff'); R('100k','DA_NI','GNDA','Ampli diff')
R('10k','G_INV','GNDA','Gain x4'); R('10k','AUDIO_FILT','G_F1','Gain x4 (3 x 10k)'); R('10k','G_F1','G_F2','Gain x4'); R('10k','G_F2','G_INV','Gain x4')
C('100n','+12V','GNDA','Découplage U5'); C('100n','GNDA','-12V','Découplage U5')
G('VCA et résonance : LM13700 (2 OTA)')
add('U','Amplifier_Operational:LM13700','LM13700N','Package_DIP:DIP-16_W7.62mm_Socket',
    {'1':'IABC_A','2':'NC','3':'VCA_IN','4':'VCA_INM','5':'VCA_OUT','7':'NC','8':'NC','9':'NC','10':'NC',
     '12':'N_SUM','13':'LAD_A4B','14':'LAD_B4B','15':'NC','16':'IABC_B','11':'+12V','6':'-12V'},hand=True,role='LM13700 : OTA A = VCA, OTA B = résonance')
C('100n','+12V','GNDA','Découplage U8'); C('100n','GNDA','-12V','Découplage U8')
C('10u','AUDIO_FILT','VCA_IN_C','Couplage VCA'); R('10k','VCA_IN_C','VCA_IN','Diviseur VCA haut'); R('100','VCA_IN','GNDA','Diviseur VCA bas'); R('100','VCA_INM','GNDA','Équilibrage entrée -')
R('10k','VCA_OUT','GNDA','RL de l OTA')
G('Volume et sortie jack 6,35 mm')
C('10u','OUT_BUF','OUT_C','Couplage sortie')
add('RV','Device:R_Potentiometer','10k log Volume','Potentiometer_THT:Potentiometer_Alps_RK09K_Single_Vertical',{'1':'GNDA','2':'VOL_W','3':'OUT_C'},hand=True,role='Potentiomètre Volume (taper log), sens horaire = plus fort')
R('1k','VOL_W','OUT_TIP','Série sortie'); R('100k','OUT_TIP','GNDA','Pull-down sortie')
add('J','Connector_Audio:AudioJack2','Jack 6.35 mono','Connector_Audio:Jack_6.35mm_Neutrik_NMJ4HHD2_Horizontal',{'T':'OUT_TIP','S':'GNDA'},hand=True,role='Jack de sortie 6,35 mm (horizontal, sur la tranche)')

# =================== 5. IABC ===================
S('iabc')
G('Référence Vr = -V-/5 (AOP inverseur) et commande de l OTA A')
add('U','Amplifier_Operational:LM358','LM358DR2G','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
    {'1':'IA_OUT','2':'IA_INV','3':'CV_VCA','5':'GNDA','6':'INV_IN','7':'VR','4':'-12V','8':'+12V'},'C7950',role='LM358 : A = Iabc du VCA (gain 6), B = inverseur Vr')
R('20k','VR','IA_INV','Rg commande VCA'); R('100k','IA_OUT','IA_INV','Rf commande VCA'); R('22k','IA_OUT','IABC_A','Rs Iabc A')
R('100k','-12V','INV_IN','Inverseur Vr'); R('20k','VR','INV_IN','Contre-réaction Vr')
C('100n','+12V','GNDA','Découplage U6'); C('100n','GNDA','-12V','Découplage U6'); C('100n','CV_VCA','GNDA','Filtre CV VCA')
G('Commande de l OTA B (résonance)')
add('U','Amplifier_Operational:LM358','LM358DR2G','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
    {'1':'IB_OUT','2':'IB_INV','3':'CV_RES','5':'GNDA','6':'U7B_FB','7':'U7B_FB','4':'-12V','8':'+12V'},'C7950',role='LM358 : A = Iabc résonance (gain 6), B = spare (suiveur)')
R('20k','VR','IB_INV','Rg commande résonance'); R('100k','IB_OUT','IB_INV','Rf commande résonance'); R('22k','IB_OUT','IABC_B','Rs Iabc B')
C('100n','+12V','GNDA','Découplage U7'); C('100n','GNDA','-12V','Découplage U7'); C('100n','CV_RES','GNDA','Filtre CV résonance')
TP('CV_SPARE','TP CV spare')
