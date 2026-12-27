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
- **Module USB-C 4 trous** : 4 broches au pas de 2,54 mm en **x = 36,19 / 38,73 / 41,27 / 43,81, y = 7,0** (centre x = 40,0). Le réceptacle du module dépasse sur la tranche haute : **dimensions à relever sur le module reçu** (ajuster `y = 7,0` dans `placement.py`) et ouverture à ménager dans le boîtier.
- Jack 6,35 mm : axe **x = 60,4**, corps de x 50,2 à 70,5. **Il dépasse de 7 mm hors du bord haut de la carte** (de y = −6,7 à y = 27,2) pour que la bague filetée traverse la paroi du boîtier : paramètre `JACK_OVERHANG` de `placement.py` (empreinte Neutrik NMJ4HHD2 générique ⚠️ : **à remplacer par l'empreinte de la pièce achetée et à ajuster selon l'épaisseur de paroi**).

---

## 3. Modifications du schéma (régénéré, 98 nets, 0 écart avec le netlist KiCad)

1. **Volume** : après le condensateur de sortie, RV5 (A10K) en diviseur, curseur → R 1 kΩ → jack. Sens horaire = plus fort.
2. **Sens des 4 autres potentiomètres** : broche 3 = +3V3, broche 1 = GND, donc **sens horaire = valeur croissante** à l'ADC.
3. **Modules sur supports** : DC-DC, MCP4728, PCM5102A sont enfichés sur des **embases femelles** (le DevKit aussi). L'OLED et la barrette d'extension J5 restent en broches mâles.
4. **Jack** : empreinte horizontale (montage sur la tranche). **Cutoff** : même empreinte que les autres potentiomètres (Alps RK09K).
5. **USB-C : module 4 trous** (VBUS, D−, D+, GND) à la place du connecteur CMS. Les deux résistances CC de 5,1 kΩ (C23186) **disparaissent de la carte** : elles doivent être **sur le module** (voir section 11). Les numéros de résistances sont décalés de deux (R1 et R2 supprimées).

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
| Bande analogique | 66,7 à 99,6 | **bloc VCF compact** (expo converter + ladder + tampons, x 14,5 à 54,8, colonnes d'étage au pas de 9,5 mm), PCM5102A (embases x 56,5 à 69,2) et MCP4728 (x 85 à 97,7) aux rangées y = 69 et 84,24, LM13700 (support DIP en x 3,4 à 14,2, y 70,5 à 91,5), AOP du gain et du VCA |
| Bande gauche | x 2,5 à 14,5, y 38 à 66 | Réserves ±12 V (47 µF), perles de ferrite des rails (zone analogique en prolongement) |

**Positions fixes** (face arrière) : J1 module USB-C 4 trous (broche 1 en (36,19 ; 7,0)), J11 jack (axe x = 60,4), J3/J4 embases DevKit, J2 DC-DC (13,5 ; 15,5) à la verticale, J5 extension (94 ; 27) à la verticale, J9/J10 PCM5102A en (56,5 ; 69) et (56,5 ; 84,24), J7/J8 MCP4728 en (85 ; 69) et (85 ; 84,24), net-tie NT1 en (60 ; 66), trous M3 en (96 ; 4), (4 ; 39), (4 ; 96), (96 ; 96).

**Contrôles faits par script** : 167 empreintes, **450 pads avec net, 0 écart** avec la définition du circuit ; **0 chevauchement** de boîtes englobantes (une exception de moins de 0,1 mm entre NT1 et J9) ; rien hors de la carte.

**DevKit** : le DevKit est enfiché sur la face arrière, antenne à gauche (vue de face). **Aucun cuivre dessous l'antenne**, ni composant haut sous le DevKit (survol de 8,5 mm). ⚠️ Espacement des deux rangées du DevKit : 22,86 mm retenu (à mesurer sur la carte reçue).

---

## 5. Plans de masse (couche avant) ✅ définis, ❌ non remplis

| Zone de cuivre | Net | Étendue |
|---|---|---|
| GNDA | GNDA | y de 66,7 à 99,6 sur toute la largeur, plus la bande gauche (x 0,4 à 15, y 36 à 66,7) |
| GND | GND | le reste (y jusqu'à 65,9 et la partie haute) |

- La **séparation** entre les deux plans passe en y ≈ 66. Le **net-tie NT1** (58 ; 66) les relie en **un seul point**, **placé au passage des signaux I2S** (x 56 à 69) pour limiter les boucles de retour.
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
4. **NTC (RT1)** : posée **entre les colonnes des étages 2 et 3**, au centre des transistors Q12 à Q19, en (37 ; 80).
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
4. **Empreintes ⚠️** : module USB-C (embase 4 trous), jack (Neutrik NMJ4HHD2), potentiomètres (RK09K), perles (empreinte de résistance axiale), PTC (disque 5 mm), NTC (embase 2 broches) : génériques.
5. **Assemblage côté Bottom ⚠️** : à choisir dans la commande Economic PCBA. D'après la documentation JLCPCB consultée, le placement d'un seul côté est le critère de l'Economic, mais je n'ai pas confirmé que le côté Bottom y est proposé sans surcoût.
6. **Hauteurs** ⚠️ : électrolytiques (≈ 11 mm), support DIP du LM13700 et jack (≈ 16 mm de haut) restent **hors de l'emprise des modules et du DevKit** (survol de 8,5 mm). À revérifier avec les pièces réelles pour fixer la profondeur du boîtier.
7. **OLED** : la fenêtre (24 × 13 mm) et l'emplacement de l'embase sont estimés.
8. **Plans de masse** : définis mais **non remplis** ; à finaliser avec le routage.

---

## 9. Étape suivante : Étape 5, firmware (en dernier, comme demandé)

Je peux écrire le code complet (Arduino-ESP32 3.x sous PlatformIO) : USB-MIDI, 2 DCO + loi Macro, ADSR, lecture des 4 potentiomètres (+ correction NTC), MCP4728 (cutoff, VCA, résonance), I2S, oscilloscope OLED. Je ne peux pas le **compiler** ici (toolchain bloquée) : le code est écrit sans test sur cible.

**Remarque pour le firmware** : le **Volume est analogique** (pas d'ADC), les 4 autres potentiomètres sont lus sur GPIO1 (Cutoff), 2 (Résonance), 4 (Mix), 10 (Forme d'onde), la NTC sur GPIO8, et l'activation des ±12 V sur GPIO21.

---

## 11. Retours KiCad 10, VCF élargi, jack en saillie, module USB-C et routage (12/2026)

### Retour du premier DRC (`DRC.rpt`) et de l'ERC
- **ERC** : 25 avertissements de version de symboles ; tu as lancé la mise à jour des symboles, **l'ERC est maintenant vierge** ✅.
- **Premier DRC** : 327 liaisons non routées (carte alors non routée) et 240 avertissements de sérigraphie (cosmétique), sans défaut de courtyard, de perçage ni de bord.

### Retour du deuxième DRC (`DRC_1.rpt`, 164 violations) et corrections
| Violation | Nombre | Cause | Correction |
|---|---|---|---|
| `clearance` | 152 | **Désaccord entre le routeur (isolement 0,15 mm) et la règle du projet (0,20 mm)** : isolement réel 0,151 à 0,199 mm, médiane 0,164. Pas de court-circuit | Classes de nets du projet alignées sur le routeur : **Default 0,15 mm** (JLCPCB sait faire 0,127 mm), Alim 0,2 mm, Analogique_sensible 0,25 mm. Les classes USB et Audio sont supprimées (le routeur ne les connaissait pas) |
| `unconnected_items` | 37 | Liaisons restantes | Voir plus bas |
| `track_dangling` | 8 | Bouts de piste en cul-de-sac laissés par l'import du routage | **Retirés** (22 segments, script `clean.py`) |
| `starved_thermal` | 3 | Reliefs thermiques de zone coincés entre des pistes | Zones GND/GNDA en **connexion pleine** des pastilles traversantes |
| `silk_over_copper` | 1 | Texte de sérigraphie de D1 sur une pastille | Non traité (cosmétique) |

⚠️ Ces corrections ne sont pas vérifiées par un DRC de ma part. Relance le DRC et renvoie le rapport.

### Colonnes du ladder élargies (pas 8,4 → 9,5 mm)
Le PCM5102A passe en x 56,5, le bloc VCF s'étend de x 14,5 à 54,8, U3 et U4 sont recentrés. Effet : **les liaisons ouvertes sont passées de 37 à 14** (KiCad).

### Résultat actuel (`synthe_hybride_routed_v4`, carte principale, module USB-C 4 trous)
- **16 liaisons ouvertes** (KiCad, après remplissage) sur 11 nets : TB (3), GNDA (2), +12V (2), B4 (2), puis ADC_RES_RAW, V3, N_SUM, B_INV, B0, B3 et NTC_SENSE (1 chacun). Le routage fluctue d'une itération à l'autre (14 à 20) : c'est le meilleur résultat obtenu.
- **Nets sensibles** : C1N **14 mm sans via** ; CV_D 12 mm, TB_OUT 12 mm, A0 12 mm sans via ; A3, A4, B1 et B2 sans via ; B0 (26 mm) et B3 (24 mm) 2 vias chacun, B4 1 via. ⚠️ **Les liaisons A1 (45 mm) et A2 (60 mm) sont longues** : la première passe, sur une seule couche, a contourné des obstacles. À raccourcir à la main. TB (71 mm, 5 vias) et E_BUS (103 mm, 11 vias) restent longs.
- Les lignes USB D+ / D− font 73 et 76 mm (le module est en haut, le DevKit au milieu) : acceptable en full-speed.
- 118 vias, 1 554 segments.

⚠️ **Base de travail, pas une carte à fabriquer** : 14 liaisons à finir à la main, DRC à relancer, plans de masse de la face avant fragmentés par les pistes, et le routage n'a pas été revu pour l'analogique au-delà des nets sensibles. Le routeur automatique ne finit plus les dernières liaisons (il bloque à l'ouverture du fichier sur certaines itérations).

### USB-C : décision prise, module à 4 trous ✅
L'ancienne empreinte (HRO TYPE-C-31-M-12, LCSC **C165948**) était **Extended** chez JLCPCB et en CMS à pas fin de 0,5 mm. Elle est remplacée par un **module breakout USB-C à 4 trous** (VBUS, D−, D+, GND) acheté sur AliExpress et soudé à la main : aucun frais Extended.
- **À vérifier à la réception** : le module doit contenir les **deux résistances CC de 5,1 kΩ** (mesurer 5,1 kΩ entre chaque broche CC et GND sur le module). Sans elles, un câble USB-C vers USB-C ne fournit pas le 5 V. Si le module n'en a pas, on ajoute deux résistances de 5,1 kΩ **sur le module** (les broches CC ne sont pas sorties).
- **Ordre des broches** : j'ai supposé VBUS, D−, D+, GND de gauche à droite en vue de face. **À relever sur le module** (le brochage varie selon les fournisseurs).
- BOM : les 2 résistances 5,1 kΩ sortent de la liste JLCPCB (**120 composants CMS**), le module (≈ 0,5 $) remplace le connecteur côté AliExpress. Coût total pratiquement inchangé : **≈ 83 € TTC**.

### Troisième DRC (`DRC_ca3447.rpt`, 321 violations) : lecture
| Violation | Nombre | Cause | Action |
|---|---|---|---|
| `clearance` | 314 | **Ton projet exige encore 0,20 mm** (« isolement 0,2000 mm » sur les 314) alors que la carte est routée à 0,15 mm (réel de 0,150 à 0,199 mm, médiane 0,169). La règle `Default` à 0,15 mm du `.kicad_pro` fourni n'est pas appliquée : le projet ouvert est probablement l'ancien | Dans KiCad : *Configuration de la carte → Règles de conception → Classes de nets → Default → Isolement 0,15 mm* (ou utiliser le `.kicad_pro` du zip, à côté du `.kicad_pcb`). Ce ne sont pas des courts-circuits. 215 sont pastille-piste, 51 piste-piste, 43 piste-via |
| `shorting_items` | 1 | **Réel** : une piste de LAD_B4B passe sous le polygone du net-tie NT1 (non connu du routeur) | Remplacer NT1 par une **résistance 0 Ω 0603** (Basic ⚠️ C21189 de mémoire) ou écarter la piste |
| `via_dangling` | 3 | Vias B0, B3, B4 connectés sur une seule couche (restes de routage) | Retirer ces vias |
| `unconnected_items` | 16 | Liaisons restantes | |
| `silk_edge_clearance` | 2 | Sérigraphie du jack qui déborde de la carte (normal, il est en saillie) | Retirer la sérigraphie de J11 |
| `silk_over_copper` | 1 | Texte « K » de D1 | Retirer |

### 4 couches : oui, ce serait nettement plus simple ✅ (mais pas au même prix)
- **Prix** ⚠️ : les 2 $ des 5 cartes ne valent que pour le **2 couches** en 100 × 100 mm ; les 4 couches à 2 $ sont limités au **50 × 50 mm**. Pour 100 × 100 mm, un témoignage de forum donne **environ 7 $** les 5 cartes en 4 couches (à vérifier sur le devis JLCPCB). Surcoût estimé : **+ 5 $**, soit environ **+ 4,5 € sur les ≈ 83 €**.
- **Assemblage Economic** : accepte **2, 4 et 6 couches** (page JLCPCB des capacités). Un témoignage de forum indique que l'Economic en 4 couches n'existe qu'en **vert** ⚠️.
- **Intérêt ici** : les deux couches internes portent les **plans de masse (GND et GNDA séparés) et les alimentations (+12V, −12V, +3V3)**. Environ 150 pastilles de masse et d'alimentation se connectent alors par un via au plan, au lieu d'être routées. Les deux couches externes ne servent plus qu'aux ~90 signaux. Les liaisons d'alimentation et de masse de la liste des liaisons ouvertes disparaissent, les isolements sont moins tendus, le bloc VCF peut avoir sa masse GNDA continue juste dessous (meilleur pour le bruit), et les retours de courant sont courts.
- **Recommandation** : passer en 4 couches (empilement 1,6 mm standard JLCPCB : signal / GND-GNDA / alimentations / signal).

### Passage en 4 couches réalisé (version v5, carte principale) ✅
**Empilement** : F.Cu (signaux, potentiomètres, OLED) / In1.Cu (plans **GND** et **GNDA**) / In2.Cu (plans **+3V3** au-dessus de la zone numérique, **+12V** au-dessus de la zone analogique) / B.Cu (composants CMS et signaux). Le −12V reste routé en pistes.

**Changements**
- Le net-tie NT1 (cause du court-circuit) est remplacé par une **résistance 0 Ω 0603 (RZ1)**, placée en (60 ; 66,4) à cheval sur la séparation GND / GNDA (C21189 ⚠️ de mémoire, à confirmer en Basic).
- La séparation des plans passe en y ≈ 67. Les embases du PCM5102A descendent à y = 71 et 86,24.
- Classes de nets : Default 0,15 mm, Alim 0,2 mm, Analogique_sensible 0,25 mm.
- Vias isolés et bouts de piste retirés, sérigraphie de J11 et D1 retirée.

**Résultat** : **23 liaisons ouvertes** selon KiCad 7. Ma vérification géométrique n'en identifie que 13 (GND 3, GNDA 3, +3V3, V3, B0, OUT_BUF, VCA_IN, EN_RAIL, IA_OUT) ; l'écart vient probablement de liaisons via-vers-plan que mon contrôle suppose faites. **Le DRC de KiCad 10 fait foi.** C1N 15 mm sans via ; CV_D, TB_OUT et A0 12 mm sans via ; A1 (47 mm), B1 (42 mm), TB (113 mm) et E_BUS (84 mm) restent longs. 162 vias. La distance de piste totale passe de 5 353 mm (2 couches) à 3 873 mm.

**Ce que le 4 couches n'a pas réglé** : le routeur automatique n'atteint toujours pas 100 % (les itérations supplémentaires ne l'améliorent pas). Les liaisons restantes sont à finir à la main.

**À faire dans KiCad 10** : ouvrir le nouveau projet **complet** (le `.kicad_pro` à côté du `.kicad_pcb`), vérifier *Configuration de la carte → Classes de nets → Default → Isolement 0,15 mm*, appuyer sur **B** pour remplir les zones, puis lancer le DRC.

**Coût** : PCB 4 couches retenu à 10 $ (au lieu de 5 $), soit environ **89 € TTC** pour 1 synthé (fourchette 77 à 118 €). À la commande : 4 couches, 1,6 mm, côté d'assemblage **Bottom**, vérifier les options disponibles en Economic (couleur verte ⚠️).

### Fichiers
`kicad/synthe_hybride.kicad_pcb` = carte principale routée (VCF compact, colonnes élargies). `kicad/variantes/synthe_hybride_place_non_route.kicad_pcb` = placée, non routée. Scripts dans `generateur/` : placement, routage en deux temps (`s1a.py`, `s2.py`), `clean.py` / `clean_all.sh` (nettoyage), `fillsave.py`, `make_pro.py` (classes de nets).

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
Étape 4 faite : PCB placé (167 empreintes, 450 pads avec net, 0 écart), plans de masse GND/GNDA séparés par un net-tie en (60;66). Retour KiCad 10 : ERC vierge ; DRC corrigé (isolement aligné sur 0,15 mm). VCF compact (colonnes au pas 9,5 mm), jack en saillie de 7 mm sur la tranche haute, routage de base à 14 liaisons ouvertes (nets sensibles courts et sans via), DRC à relancer ; USB-C remplacé par un module breakout à 4 trous (CC 5,1 kΩ sur le module), BOM sans le connecteur Extended (section 11 du document étape 4).
DERNIER ÉTAT : PCB passé en 4 couches (In1 = GND/GNDA, In2 = +3V3/+12V), RZ1 0 ohm à la place du net-tie, 23 liaisons ouvertes, isolement 0,15 mm (section 11). Cela remplace les mentions de 2 couches ci-dessus.
Je n'ai pas de MCP KiCad : ne génère pas de PCB routé. Commence par l'Étape 5 (firmware Arduino-ESP32 3.x sous PlatformIO)
en respectant l'attribution des GPIO du document étape 3, section 3, et la correction de dérive par la NTC.
```
