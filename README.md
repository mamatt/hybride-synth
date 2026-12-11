# Synthé hybride — ESP32-S3 + VCF Ladder Moog / VCA analogiques

Synthétiseur **monophonique hybride** : 2 oscillateurs numériques sur ESP32-S3, chaîne de traitement analogique (filtre passe-bas Ladder Moog à transistors + VCA à OTA), USB-MIDI natif, écran OLED en oscilloscope.

```
ESP32-S3 (2 DCO) → I2S → PCM5102A (DAC) → Ladder Moog (VCF) → VCA (LM13700) → volume → jack 6,35 mm
```

## Faits clés

| | |
|---|---|
| Format | PCB 2 couches 100 × 100 mm, face avant impression 3D |
| Interface | 5 potentiomètres (Cutoff, Résonance, Mix, Macro, Volume analogique) + OLED 0,96" |
| USB | **Un seul port USB-C** : MIDI **et** alimentation (±12 V activés par GPIO après énumération) |
| Assemblage | CMS Basic JLCPCB (face arrière) + modules/traversants AliExpress soudés à la main |
| Coût estimé | **≈ 83 € TTC** par synthé (fourchette 71 à 112 €) |

## Documents (ordre de lecture)

Chaque document est autonome et contient un **prompt de reprise** en fin de fichier.
**En cas de contradiction, le document de l'étape la plus récente prévaut sur son périmètre.**

| Document | Contenu | Statut |
|---|---|---|
| [`synthe_hybride_etape1.md`](synthe_hybride_etape1.md) | Architecture, décisions, BOM, bilan de puissance USB (v4) | ✅ Validée |
| [`synthe_hybride_etape2.md`](synthe_hybride_etape2.md) | Simulation ngspice : ladder, expo converter, VCA, distorsion, bruit, Monte-Carlo | ✅ Validée |
| [`synthe_hybride_bom_v1.md`](synthe_hybride_bom_v1.md) | BOM détaillée + estimation des coûts (version tableur : `synthe_hybride_BOM_couts.xlsx`) | ✅ |
| [`synthe_hybride_etape3.md`](synthe_hybride_etape3.md) | Schéma KiCad : 5 feuilles, 97 nets, 171 éléments, circuit re-simulé | ✅ Générée |
| [`synthe_hybride_etape4.md`](synthe_hybride_etape4.md) | Placement, face avant, plans de masse, règles de routage, gabarit | ✅ Générée |
| **Étape 5** | Firmware Arduino-ESP32 3.x sous PlatformIO (en dernier, comme demandé) | ❌ À faire |

## Structure du dépôt

```
├── synthe_hybride_etape1..4.md   Documents de conception (un par étape)
├── synthe_hybride_bom_v1.md      BOM et coûts
├── synthe_hybride_BOM_couts.xlsx Tableur de coûts (formules, nb de synthés modifiable)
├── DRC.rpt / ERC.rpt            Rapports KiCad (état « placé, non routé » du 07/12)
├── synthe_hybride_schema.pdf     Rendu du schéma (6 pages)
├── synthe_hybride_face_avant_gabarit.svg   Gabarit de perçage de la face avant
├── synthe_hybride_placement_avant.png / _arriere.png   Vues de placement
├── kicad/    Projet KiCad (schéma, PCB placé non routé, BOM/CPL JLCPCB, gabarits)
├── generateur/  Scripts Python : circuit.py = source unique, gen, placement, BOM, SPICE
└── simulation/  Netlists ngspice de l'Étape 2 et résultats
```

## État actuel (11/12/2026)

- **Étapes 1 à 4 faites.** Le PCB est **placé et auto-routé** (VCF regroupé en bloc compact) ; il reste **~37 liaisons ouvertes** (surtout dans le bloc VCF) + des violations d'isolement à corriger à la main.
- Détails dans la **section 11** de [`etape4.md`](synthe_hybride_etape4.md) : retour ERC/DRC de KiCad 10 (25 avertissements de version de symboles seulement), autoroutage Freerouting en deux temps (nets sensibles d'abord, couche arrière, sans via).
- DRC post-routage (`kicad/DRC.rpt`, 11/12) : 164 violations = 37 pads non connectés (attendus) + ~127 écarts d'isolement à nettoyer.
- Variantes de routage dans `kicad/variantes/` (libre : 25 liaisons, placée non routée : 348).
- Prochaines étapes : finir le routage du bloc VCF à la main dans KiCad 10 → nettoyer le DRC → remplir les plans de masse → corriger empreintes/pinouts avec les modules reçus → Gerber/BOM/CPL → **firmware (Étape 5)**.

Voir [`AGENTS.md`](AGENTS.md) pour l'analyse complète du projet, les risques par priorité et les contraintes à respecter.
