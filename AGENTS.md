# AGENTS.md — Guide pour agents IA

Ce fichier donne le contexte pour travailler sur le projet sans relire toute la documentation.
**Lecture de référence** : `README.md` → `synthe_hybride_etape1.md` (v4) → `etape2.md` → `bom_v1.md` → `etape3.md` → `etape4.md`.
**Règle de précedence** : en cas de contradiction, le document de l'étape la plus récente prévaut sur son périmètre (l'Étape 4 prévaut sur le placement, l'Étape 3 sur le schéma et les valeurs analogiques, l'Étape 2 sur le ladder/VCA, l'Étape 1 sur le reste).

## Le projet en une phrase

Synthé monophonique hybride : 2 DCO numériques sur ESP32-S3 (DevKit enfiché) → PCM5102A (I2S) → ladder Moog 4 étages à 17× MMBT3904 (mode commun +3 V, 4× 47 nF film) → VCA OTA (LM13700 DIP sur support) → volume analogique A10K → jack 6,35 mm ; USB-C unique sur la tranche (MIDI + 5 V), ±12 V via module DC-DC activable par GPIO21, 5 potentiomètres + OLED SSD1306, PCB 100×100 mm 2 couches.

## État courant (11/12/2026)

- **Étapes 1–4 faites, étape 5 (firmware) à venir.** PCB **placé et auto-routé** (VCF regroupé en bloc compact), **~37 liaisons restantes** à terminer à la main dans KiCad 10.
- Fichiers KiCad au format **7** (version `20221018`), à ouvrir dans **KiCad 10** (conversion automatique à l'ouverture). Pour relier le PCB au schéma : *Mettre à jour le PCB depuis le schéma* avec « relier les empreintes aux symboles d'après leur référence ».
- ERC (KiCad 10) : 0 erreur, 25 avertissements `lib_symbol_mismatch` (versions de symboles KiCad 7 vs 10 ; correction : *Outils → Mettre à jour les symboles depuis la bibliothèque*, tout sélectionner).
- DRC post-routage (`kicad/DRC.rpt`, 11/12) : **164 violations** = 37 pads non connectés (attendus) + ~127 écarts d'isolement (0,17 à 0,18 mm au lieu de 0,2 mm) à nettoyer, surtout autour des potentiomètres et des via I2S.
- Connectivité vérifiée : netlist `kicad-cli` **identique** à la définition du circuit (97→98 nets, 0 écart), 450 pads avec net, 0 écart sur la définition.
- Variantes de routage dans `kicad/variantes/` : `routed_libre` (25 liaisons, mais C1N avec 2 vias) et `place_non_route` (348). La carte principale (`kicad/synthe_hybride.kicad_pcb`) est la référence : C1N 15 mm **sans via**, nets sensibles sans via.

## Source unique

`generateur/circuit.py` est la **source unique** du circuit (composants, nets, empreintes). Tout le reste est dérivé :
- `gen.py` → `.kicad_sch` · `pcbgen.py` + `placement.py` → `.kicad_pcb` (placement, coordonnées dans `placement.py`)
- **Placement VCF compact + autoroutage** : `s1a.py`, `s1b.py` (placement par proximité, regroupement VCF), `route_lib.py` + `route.py` (autoroutage Freerouting 1.9.0 **en deux temps** : d'abord les nets sensibles seuls, couche arrière uniquement, sans via ; puis le reste), `final.py`, `conn_check.py` (comptage des liaisons ouvertes), `strip_silk.py` (sérigraphie des petits CMS → couche Fab)
- `spice_gen.py` + `run_fe.py` / `run_fe2.py` → SPICE ngspice · `export_bom.py` → BOM/CPL JLCPCB
- `check_net.py`, `erc_lite.py` → contrôles de connectivité et de types de broches

**Ne pas modifier les fichiers KiCad à la main si le changement concerne la connectivité ou les valeurs** : changer `circuit.py` et régénérer (ou le faire dans KiCad et remonter la correction dans `circuit.py`). Les chemins codés en dur dans les scripts pointent vers `/home/claude/sch` (à adapter).

## Valeurs analogiques clés (issues de la simulation, ne pas les changer sans re-simuler)

| Bloc | Valeur |
|---|---|
| Expo converter | Rref 10 MΩ, Cf 1 nF, Rbuf 100 Ω, diviseur CV 10 kΩ/1 kΩ (÷11) |
| Ladder | 8 transistors + 8 queues MMBT3904, 4× 47 nF film entre émetteurs, mode commun +3 V, entrée 25 mV crête différentiels |
| Résonance | OTA B, Rfb 330 Ω vers 3 V + 68 kΩ d'entrée ; seuil k=4 à CV_RES ≈ 1,39 V |
| VCA | OTA A, diviseur 10 kΩ/100 Ω, RL 10 kΩ, seuil de conduction 0,233 V |
| Commande Iabc | LM358, gain 6, Vr = +2,4 V, Rs 22 kΩ (LM358 et non TL072 : la sortie doit descendre à V−) |
| Gain audio | U5A ×10 + U5B ×4, atténuation d'entrée ~÷113 depuis le PCM5102A |
| Cutoff | 35 Hz → ~32 kHz sur 0→2,048 V DAC (MCP4728 à 3,3 V, réf 2,048 V) ; firmware limité à 20 kHz (~1,87 V) |

MCP4728 : A = cutoff, B = VCA, C = résonance, D = libre. GPIO : pots 1/2/4/10, NTC 8, I2S 5/6/7, I2C 17/18, USB 19/20, EN_RAIL 21. **Le Volume (RV5) est analogique** : il n'entre ni dans l'ADC ni dans le firmware.

## Risques par priorité (à traiter avant fabrication)

1. **Empreintes et pinouts génériques** : USB-C (HRO TYPE-C-31-M-12), jack (Neutrik NMJ4HHD2), pots (Alps RK09K), perles, PTC, NTC sont des substituts. Ordres de broches des modules (OLED, MCP4728, PCM5102A, DC-DC) **à vérifier sur les pièces reçues** ; espacements d'embases estimés (DevKit 22,86 mm, modules 15,24 mm) à mesurer. → Commander/recevoir les modules **avant** le routage final.
2. **LM13700** : broches *Diode Bias* laissées non connectées, tension de la broche Iabc = V− + 1,4 V est une **hypothèse** ; risque de contrefaçon (pièce AliExpress, test à la réception). Confirmer contre la datasheet avant de router.
3. **Modèles de simulation** : 2N3904 générique (pas JSCJ), AOP comportementaux, OTA idéal. Stabilité de la boucle expo (Cf 1 nF) et performances réelles à valider au banc.
4. **Topologie du ladder** : cohérente en petit signal (4 pôles, seuil k=4) mais à comparer avec un schéma Moog publié avant de figer (comportement en saturation).
5. **BOM** : 2 références à trouver en 0603 Basic (330 Ω et 68 kΩ) ; 7 références ⚠️ de mémoire à confirmer « Basic » dans la bibliothèque JLCPCB.
6. Divers : Iref expo dépend de +12 V (±70 cents) — option : référence stabilisée ; CPL : rotations côté Bottom à vérifier dans l'aperçu 3D JLCPCB ; plans de masse GND/GNDA définis mais **non remplis** (toucher B, seront fragmentés par les pistes de la couche avant) ; 4× 47 nF film pas 5 mm soudés à la main (disponibilité) ; budget USB ~310 mA pire cas à mesurer (testeur UM25C) ; broche 5V de certains clones DevKit à contrôler au multimètre.

## Contraintes à respecter

- **Autoroutage** : Freerouting 1.9.0 est disponible et s'utilise **en deux temps** (nets sensibles d'abord, B.Cu seule, sans via ; puis le reste). Mais le DRC ne s'exécute que dans KiCad 10 (pas de DRC en ligne de commande avec KiCad 7) : **tout routage doit être validé par un DRC dans KiCad 10**. Les cartes auto-routées sont des bases de travail, pas des cartes à fabriquer.
- **Nets sensibles du VCF** : C1N (10 MΩ, sans via, court), CV_D, TB_OUT, A0, A3/A4/B0/B4 sans via. Ne pas sacrifier ces contraintes pour fermer les dernières liaisons (comparaison : `routed_libre` ferme 12 liaisons de plus mais met 2 vias sur C1N — refusé).
- Ordre imposé : **firmware en dernier** (simulation → schéma → placement/routage → firmware).
- Cible JLCPCB : **0 référence Extended**, CMS une seule face (Bottom). Toute nouvelle pièce doit être vérifiée en Basic (piège : un même nom existe parfois en Basic ET Extended selon le fabricant, ex. AO3401A = C15127 uniquement).
- Éviter les PNP dans le design (MMBT3906 non Basic) ; éviter les GPIO strapping (0, 3, 45, 46) et 26-37 si PSRAM octale.
- Un seul port USB : le DC-DC ne démarre qu'après énumération USB (interrupteur AO3401A piloté par GPIO21).
- Firmware : Arduino-ESP32 3.x sous PlatformIO (fork pioarduino), TinyUSB pour l'USB-MIDI ; repli ESP-IDF. À écrire sans compilation (toolchain non disponible dans l'environnement de génération) — le code doit être relu/compilé par l'utilisateur.
- Firmware à prévoir : table de calibration du cutoff (écart −59 cents en haut), correction T/T0 par NTC sur le CV cutoff **et** sur Iabc_B (résonance), seuil VCA 0,233 V, table de fréquence d'oscillation (débattement 3,8→2,8 kHz), lissage des CV (zipper), compensation de gain −14 dB près du seuil de résonance (1/(1+k)).

## Prochaines étapes

1. **Finir le routage à la main** dans KiCad 10 : ~37 liaisons restantes, surtout dans le bloc VCF (E_BUS, TB, C1N, collecteurs A1/B4, N_SUM, V3, +12V/GNDA/GND/-12V) + nettoyer les ~127 écarts d'isolement du DRC. Si le bloc reste trop dense : écarter les colonnes d'étage (pas 9,5 mm au lieu de 8,4).
2. Remplir les plans de masse (touche B), corriger les 5 à 8 liaisons de masse/alimentation qui en découlent, relancer le DRC jusqu'à zéro erreur.
3. Mesurer les modules reçus → corriger empreintes, pinouts, embases (dans `placement.py` + bibliothèques custom).
4. Générer Gerber + BOM/CPL JLCPCB ; vérifier les rotations Bottom dans l'aperçu 3D.
5. **Étape 5** : écrire le firmware.
