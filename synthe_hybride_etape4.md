# Synthé hybride — Étape 4 : placement et règles de routage (document de reprise)

> Date : 07/12/2026. À coller avec `etape1.md` (v4), `etape2.md`, `bom_v1.md`, `etape3.md`.
> **En cas de contradiction, ce document prévaut** pour le placement, la face avant, les potentiomètres et les règles de routage.
> Fichiers : `synthe_hybride_etape4_kicad.zip` (projet KiCad complet, remplace celui de l'Étape 3), `synthe_hybride_placement_avant.png` et `synthe_hybride_placement_arriere.png`, `synthe_hybride_face_avant_gabarit.svg` (gabarit de perçage), `synthe_hybride_schema.pdf`, `synthe_hybride_BOM_couts.xlsx` (v3).
> Légende : ✅ vérifié · ⚠️ hypothèse ou point à valider · ❌ non fait.

---

## 1. Décisions prises dans ce tour

| Sujet | Décision |
|---|---|
| Face avant | Impression 3D, fait partie du boîtier. Le PCB est derrière, potentiomètres et OLED sur la **face visible** |
| Potentiomètre Cutoff | **Même modèle que les autres** (9 mm). Seul le **bouton** est plus gros (D30), le potentiomètre est simplement **écarté** des voisins |
| Connecteurs | **USB-C et jack 6,35 mm sur la tranche haute** (face perpendiculaire à la façade), montés sur la face arrière |
| Disposition | OLED en haut à gauche · Volume en haut à droite à la même hauteur · Cutoff et Forme d'onde sur la même ligne · Résonance sous Cutoff · Mix OSC1/OSC2 sous Forme d'onde |
| **Nouveau : Volume** | 5e potentiomètre, **analogique** (A10K log) en sortie, avant le jack. Il n'existait pas dans les étapes précédentes |

---

## 2. Face avant (coordonnées en mm, vue de face, origine = coin haut-gauche du PCB 100 × 100)

| Élément | Centre de l'axe | Bouton | Remarque |
|---|---|---|---|
| OLED 0,96" | module de x 6,5 à 33,8, y 6,3 à 34,1 | | Embase J6 : broche 1 en (16,34 ; 8,8), 4 broches vers la droite |
| Volume (RV5) | (84 ; 18) | D20 | Même hauteur que l'écran |
| Cutoff (RV1) | (27 ; 52) | **D30** | |
| Forme d'onde / Macro (RV4) | (73 ; 52) | D20 | Même ligne que Cutoff |
| Résonance (RV2) | (27 ; 83) | D20 | Sous Cutoff |
| Mix OSC1/OSC2 (RV3) | (73 ; 83) | D20 | Sous Forme d'onde |

**Vérifications d'écart (calcul)** : Cutoff–Résonance 31 mm de centre à centre (boutons 15 + 10 = 25 mm, **jeu 6 mm**) ; Cutoff–OLED : bord haut du bouton à y = 37, bas du module à y = 34,1 (**jeu 2,9 mm**) ; Forme d'onde–Volume 35,7 mm (jeu 15 mm) ; bord bas des boutons du bas à y = 93 (7 mm du bord).

**Gabarit de perçage** (`face_avant_gabarit.svg` et `.dxf` dans le zip) : trous de potentiomètre **Ø 7,5 mm** (⚠️ à confirmer avec la bague filetée M7 du modèle reçu), fenêtre OLED **24 × 13 mm** centrée en (20,15 ; 20,0) (⚠️ **position à vérifier sur le module reçu** : j'ai estimé le centre de la zone active), 4 plots de fixation M3 aux coins du PCB.

**Tranche haute** (le boîtier doit y percer deux ouvertures) :
- USB-C : centre **x = 40,0**, ouverture à ménager d'environ 9,5 × 3,5 mm plus jeu.
- Jack 6,35 mm : axe **x = 60,4**, corps de x 50,2 à 70,5 sur une profondeur de 34 mm (empreinte Neutrik NMJ4HHD2 générique ⚠️ : **à remplacer par l'empreinte de la pièce achetée**).

---

## 3. Modifications du schéma (régénéré, 98 nets, 0 écart avec le netlist KiCad)

1. **Volume** : après le condensateur de sortie, RV5 (A10K) en diviseur, curseur → R 1 kΩ → jack. Sens horaire = plus fort.
2. **Sens des 4 autres potentiomètres** : broche 3 = +3V3, broche 1 = GND, donc **sens horaire = valeur croissante** à l'ADC.
3. **Modules sur supports** : DC-DC, MCP4728, PCM5102A sont enfichés sur des **embases femelles** (le DevKit aussi). L'OLED et la barrette d'extension J5 restent en broches mâles.
4. **Jack** : empreinte horizontale (montage sur la tranche). **Cutoff** : même empreinte que les autres potentiomètres (Alps RK09K).

---

## 4. Principe de placement ✅ (généré, vérifié par script)

**Deux faces** :
- **Face avant (couche Top)** : potentiomètres et embase OLED seulement. Elle sert aussi de **plan de masse** (voir section 5).
- **Face arrière (couche Bottom)** : tous les composants CMS (donc **assemblage JLCPCB côté Bottom** ⚠️ à choisir à la commande, à confirmer), le DevKit, les modules, les connecteurs, les gros condensateurs.

**Bandes de la face arrière** :
| Zone | y (mm) | Contenu |
|---|---|---|
| Bande haute | 0 à 37 | USB-C, jack, alimentation (PTC, ferrite, Schottky, interrupteur ±12 V, DC-DC, électrolytiques 5 V) |
| Bande DevKit | 39,7 à 65,1 | DevKit horizontal. Rangées d'embases à **y = 41,0 et y = 63,86**, broche 1 en **x = 23,33**, pas 2,54 mm, broche 22 en x = 76,67 |
| Bande analogique | 66,7 à 99,6 | PCM5102A et MCP4728 (embases à y = 69 et 84,24), LM13700 (support DIP en x 3,4 à 14,2, y 70,5 à 91,5), expo converter, ladder, AOP, VCA |
| Bande gauche | x 2,5 à 14,5, y 38 à 66 | Réserves ±12 V (47 µF), perles de ferrite des rails (zone analogique en prolongement) |

**Positions fixes** (face arrière) : J1 USB-C (40,0 ; 4,2), J11 jack (axe x = 60,4), J3/J4 embases DevKit, J2 DC-DC (13,5 ; 15,5) à la verticale, J5 extension (94 ; 27) à la verticale, J9/J10 PCM5102A en (40 ; 69) et (40 ; 84,24), J7/J8 MCP4728 en (82 ; 69) et (82 ; 84,24), net-tie NT1 en (46,0 ; 66,5), trous M3 en (96 ; 4), (4 ; 39), (4 ; 96), (96 ; 96).

**Contrôles faits par script** : 167 empreintes, **450 pads avec net, 0 écart** avec la définition du circuit ; **0 chevauchement** de boîtes englobantes (une exception de moins de 0,1 mm entre NT1 et J9) ; rien hors de la carte.

**DevKit** : le DevKit est enfiché sur la face arrière, antenne à gauche (vue de face). **Aucun cuivre dessous l'antenne**, ni composant haut sous le DevKit (survol de 8,5 mm). ⚠️ Espacement des deux rangées du DevKit : 22,86 mm retenu (à mesurer sur la carte reçue).

---

## 5. Plans de masse (couche avant) ✅ définis, ❌ non remplis

| Zone de cuivre | Net | Étendue |
|---|---|---|
| GNDA | GNDA | y de 66,7 à 99,6 sur toute la largeur, plus la bande gauche (x 0,4 à 15, y 36 à 66,7) |
| GND | GND | le reste (y jusqu'à 65,9 et la partie haute) |

- La **séparation** entre les deux plans passe en y ≈ 66. Le **net-tie NT1** (46 ; 66,5) les relie en **un seul point**, **placé au passage des signaux I2S** (x 40 à 53) pour limiter les boucles de retour.
- Les signaux numériques qui traversent (I2S, I2C, CV) passent par la face arrière et sont en série avec 100 Ω pour I2S.
- Le **jack** (sleeve = GNDA) est dans la zone GND : faire courir le signal de sortie et son retour GNDA côte à côte depuis la zone analogique jusqu'au jack (ou accepter un pont de GNDA local).
- Les zones se remplissent dans KiCad avec la touche **B**. Dans un test sur copie, le remplissage donne bien deux plans séparés avec thermiques sur les pastilles.

---

## 6. Règles de routage

### Fabrication JLCPCB (2 couches)
Piste minimale 0,15 mm (retenue ≥ 0,2), isolement ≥ 0,2 mm, via **0,3 / 0,6 mm**, bord de cuivre ≥ 0,3 mm. Ces valeurs sont dans le fichier projet.

### Classes de nets (dans `synthe_hybride.kicad_pro` ⚠️ non testé avec KiCad 10)
| Classe | Piste | Isolement | Nets |
|---|---|---|---|
| Default | 0,25 mm | 0,2 mm | tout le reste |
| Alim | 0,5 mm (via 0,8 / 0,4) | 0,25 mm | ±12 V, +5V_IN / SW / DK, VBUS, +3V3, ±12V_RAW |
| Analogique_sensible | 0,2 mm | 0,3 mm | C1N, CV_D, TB, TB_OUT, E_BUS, A0 à B4, N_SUM, V3, tampons du ladder, IABC_A/B |
| USB | 0,3 mm | 0,2 mm | USB_DP, USB_DN |
| Audio | 0,25 mm | 0,25 mm | chaîne audio de AUDIO_L à OUT_TIP |

### Règles de l'analogique
1. **C1N** (collecteur de Q3, entrée inverseuse de U1, Rref 10 MΩ) : nœud à très haute impédance. Le plus court possible, **sans via**, entouré d'un **anneau de garde relié à GNDA**, à nettoyer du flux après soudure.
2. **Bus TB** (bases des 8 queues) : en **étoile** depuis la sortie de U1B (via 100 Ω). **E_BUS** (9 émetteurs) : étoile courte autour de Q3, 0,3 mm minimum.
3. **Ladder** : les paires A et B de chaque étage de **longueurs égales** et symétriques, les 4 condensateurs film placés entre les paires correspondantes. Éloigner le ladder des alimentations (le DC-DC est à plus de 50 mm).
4. **NTC (RT1)** : la poser **au centre des transistors Q12 à Q19** (centre du ladder en environ (62 ; 94)). Le placeur l'a mise à environ 12 mm de ce centre (54,7 ; 82,2) : **à rapprocher à la main**.
5. **Découplage** : chaque 100 nF au plus près de la broche d'alimentation de son circuit, sur les deux rails.
6. **Rails ±12 V** : pistes larges, ferrites et réserves en tête, chemin direct vers l'analogique par la bande gauche.
7. **USB** : D+ / D− courtes, en parallèle, sur le plan de masse ; le rythme full-speed (12 Mb/s) ne demande pas d'adaptation de longueur.
8. **Sortie audio** : signal et retour en paire jusqu'au jack, loin de l'ESP32 et du DC-DC.

---

## 7. Fichiers de fabrication (préliminaires)

- `bom_jlcpcb.csv` : 122 composants CMS en 19 lignes, désignateurs réels. Deux lignes **sans numéro LCSC** (330 Ω et 68 kΩ en 0603) : à chercher.
- `cpl_jlcpcb_PRELIMINAIRE.csv` : 122 positions, couche **Bottom**, origine en bas à gauche de la carte. ⚠️ La rotation des composants posés **côté Bottom** est celle de KiCad, **JLCPCB demande parfois des corrections** : vérifier dans l'aperçu 3D de la commande. À régénérer après tout déplacement.
- `bom_manuel_aliexpress.csv` : pièces à souder à la main (dont les 5 potentiomètres, le DevKit, les modules, le LM13700 sur support).
- **BOM et coût** : tableur v3 : environ **83 € TTC** pour 1 synthé (fourchette 71 à 112 €), le potentiomètre de volume, les boutons et les embases supplémentaires ajoutent environ 1,5 €.

---

## 8. Limites et points à valider

1. **Ni routage ni DRC** ❌ : le PCB est **placé, non routé**. Le DRC de KiCad n'existe pas en ligne de commande dans KiCad 7. La carte se route et se vérifie dans KiCad 10.
2. **Format KiCad 7 ⚠️** : le `.kicad_pcb` et le `.kicad_sch` sont à ouvrir dans KiCad 10, non testés. Pour **relier** le PCB au schéma : *Mettre à jour le PCB depuis le schéma* en cochant **« relier les empreintes aux symboles d'après leur référence »**. Les noms de nets locaux prendront un préfixe de feuille, sans changer la connectivité.
3. **Dimensions des modules ⚠️** : les emplacements de PCM5102A, MCP4728, DC-DC et le **survol du DevKit** sont **estimés**. Les rangées d'embases (espacement 15,24 mm entre rangées pour les modules, ordre des broches) sont à **ajuster d'après les modules reçus**. Je recommande de **commander les modules, de les mesurer, puis de corriger `placement.py`** avant de router.
4. **Empreintes ⚠️** : USB-C (HRO TYPE-C-31-M-12), jack (Neutrik NMJ4HHD2), potentiomètres (RK09K), perles (empreinte de résistance axiale), PTC (disque 5 mm), NTC (embase 2 broches) : génériques.
5. **Assemblage côté Bottom ⚠️** : à choisir dans la commande Economic PCBA. D'après la documentation JLCPCB consultée, le placement d'un seul côté est le critère de l'Economic, mais je n'ai pas confirmé que le côté Bottom y est proposé sans surcoût.
6. **Hauteurs** ⚠️ : électrolytiques (≈ 11 mm), support DIP du LM13700 et jack (≈ 16 mm de haut) restent **hors de l'emprise des modules et du DevKit** (survol de 8,5 mm). À revérifier avec les pièces réelles pour fixer la profondeur du boîtier.
7. **OLED** : la fenêtre (24 × 13 mm) et l'emplacement de l'embase sont estimés.
8. **Plans de masse** : définis mais **non remplis** ; à finaliser avec le routage.

---

## 9. Étape suivante : Étape 5, firmware (en dernier, comme demandé)

Je peux écrire le code complet (Arduino-ESP32 3.x sous PlatformIO) : USB-MIDI, 2 DCO + loi Macro, ADSR, lecture des 4 potentiomètres (+ correction NTC), MCP4728 (cutoff, VCA, résonance), I2S, oscilloscope OLED. Je ne peux pas le **compiler** ici (toolchain bloquée) : le code est écrit sans test sur cible.

**Remarque pour le firmware** : le **Volume est analogique** (pas d'ADC), les 4 autres potentiomètres sont lus sur GPIO1 (Cutoff), 2 (Résonance), 4 (Mix), 10 (Forme d'onde), la NTC sur GPIO8, et l'activation des ±12 V sur GPIO21.

---

## 10. Prompt de reprise (à coller dans une nouvelle conversation)

```
Je reprends un projet de synthétiseur hybride (ESP32-S3 + ladder Moog et VCA analogiques).
Documents joints : synthe_hybride_etape1.md (v4), etape2.md, bom_v1.md, etape3.md, etape4.md,
synthe_hybride_BOM_couts.xlsx (v3) et synthe_hybride_etape4_kicad.zip (projet KiCad : schéma, PCB placé non routé, BOM, CPL préliminaire, gabarit face avant).
Décisions figées : PCB 100×100 mm 2 couches, CMS Basic JLCPCB côté arrière, modules et traversants AliExpress (dont LM13700) soudés à la main,
USB-C unique sur la tranche haute (MIDI + alimentation), ±12 V activés par GPIO21, KiCad 10, compensation en température logicielle (NTC GPIO8),
condensateurs du ladder en film 47 nF.
Face avant (vue de face, mm) : OLED en haut à gauche, Volume (analogique, A10K) en (84;18), Cutoff (27;52, bouton D30), Forme d'onde (73;52),
Résonance (27;83), Mix OSC1/OSC2 (73;83). Jack 6,35 mm et USB-C sur la tranche haute.
Étape 4 faite : PCB placé (167 empreintes, 450 pads avec net, 0 écart), plans de masse GND/GNDA séparés par un net-tie en (46;66,5), pas de routage.
Je n'ai pas de MCP KiCad : ne génère pas de PCB routé. Commence par l'Étape 5 (firmware Arduino-ESP32 3.x sous PlatformIO)
en respectant l'attribution des GPIO du document étape 3, section 3, et la correction de dérive par la NTC.
```
