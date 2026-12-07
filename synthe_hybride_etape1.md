# Synthé hybride ESP32-S3 + VCF Ladder / VCA analogiques — Synthèse Étape 1 (v4, Étape 1 validée)

> Document de reprise, version 2. Date : 02/12/2026. À coller en début de nouvelle conversation pour continuer le projet.
> v2 : décisions jack / framework / format KiCad, bilan de puissance USB.
> v4 : option C (compensation logicielle) validée, connecteur USB-C sur la carte principale validé. Plus aucune question ouverte pour l'Étape 1.
> v3 : MIDI + alimentation sur UN SEUL port USB, cible KiCad 10, firmware en dernier, options de compensation en température et impact BOM.
> Légende des statuts : ✅ vérifié (page JLCPCB/LCSC consultée) · ⚠️ à vérifier (donné de mémoire, ou non confirmé) · ❌ non disponible.

---

## 1. Objectif et décisions prises

Synthétiseur monophonique hybride : 2 oscillateurs numériques (ESP32-S3), filtre passe-bas Moog Ladder et VCA analogiques, USB-MIDI natif, écran OLED en oscilloscope, 4 potentiomètres (Cutoff gros, Résonance petit, Mix, Macro Timbre/Densité).

**Stratégie retenue (hybride JLCPCB + AliExpress)**
- PCB 2 couches, ≤ 100 × 100 mm.
- JLCPCB assemble uniquement du **CMS Basic, sur une seule face**.
- Tout le reste est **acheté sur AliExpress et soudé/enfiché à la main** : modules sur barrettes, circuits intégrés DIP, potentiomètres, jacks.
- Pas de puce ESP32 ni de connecteur USB-C sur la carte : on utilise un **module DevKit ESP32-S3**.

**Décisions d'architecture (modifiables)**
| Sujet | Choix | Raison |
|---|---|---|
| MCU | Module ESP32-S3 DevKitC-1 (ou SuperMini), enfiché | USB-C natif, régulateur 3,3 V, antenne déjà faits |
| Audio numérique | I2S → module **PCM5102A** | L'ESP32-S3 n'a **pas de DAC interne** |
| Mix OSC1/OSC2 | Fait en firmware (pot lu par ADC) | Moins de composants analogiques |
| CV analogiques | Module **MCP4728** (DAC I2C 4 voies, 12 bits) | Cutoff mod, résonance, VCA, 1 voie libre. Évite les filtres PWM |
| Pots | Lus par l'ADC du MCU, puis envoyés en CV via le MCP4728 | Un seul chemin de contrôle, compatible MIDI CC |
| Rails analogiques | Module DC-DC 5 V → **±12 V**, filtré | Un ladder à transistors est trop à l'étroit sur ±5 V |
| VCF | Ladder Moog à transistors CMS (MMBT3904) + paire appairée pour le convertisseur expo | Spécification de départ |
| VCA + commande de résonance | **LM13700 en DIP** (2 OTA : A = VCA, B = gain de réaction du ladder) | Traversant accepté, évite un VCA discret délicat |
| Sortie | Tampon TL072 → **jack mono 6,35 mm** (traversant, soudé à la main) | TL072CDT Basic confirmé |
| Framework firmware | **Arduino-ESP32 3.x** sous PlatformIO (fork pioarduino pour le core 3.x) + TinyUSB pour l'USB-MIDI. Repli : ESP-IDF | Pas de préférence de l'utilisateur. Plus simple à écrire sans pouvoir compiler. ⚠️ L'USB-MIDI exige le core 3.x, à valider à la compilation |
| Format de sortie KiCad | `.kicad_sch` généré par SKiDL (`generate_schematic`, via le paquet schematizer) + netlist + bibliothèques custom `.kicad_sym` / `.pretty` (kiutils) + BOM CSV JLCPCB | Voir section 10 |
| Alimentation ±12 V | Module DC-DC 5 V → ±12 V, **activable par le MCU** (interrupteur côté 5 V) | Bilan de puissance en section 8 : compatible USB 2.0 |
| USB | **Un seul port USB pour le MIDI ET l'alimentation : connecteur USB-C sur la carte principale** (validé) | Exigence utilisateur. D+/D− vers GPIO20/19 du DevKit, VBUS distribué par notre carte. Impose la mise sous tension différée des ±12 V (section 8) |
| Compensation en température | **Option C : NTC 10 kΩ sur GPIO8 + correction logicielle** (validée) | Aucune pièce Extended (section 9 bis) |
| Version KiCad | **KiCad 10** (10.0.x publiée en mars 2026) | SKiDL 3.0 supporte KiCad 5 à 10 |
| Ordre des étapes | 2 simulation → 3 schéma → 4 placement/routage (documentation) → **5 firmware en dernier** | Exigence utilisateur |

---

## 2. Environnement vérifié (session Claude)

| Outil | Statut |
|---|---|
| KiCad / MCP KiCad | ❌ Absent. Pas de schéma validé, pas d'ERC/DRC, pas de routage, pas de Gerber |
| ngspice | ✅ Installé (v42) par `apt-get install ngspice`. PySpice installable via pip |
| PlatformIO / ESP-IDF | ⚠️ Non installés, toolchains probablement bloquées par la liste de domaines autorisés. Le firmware sera écrit, pas compilé |
| kikit / jlcpcb-tools | ⚠️ Inutilisables sans KiCad. BOM/CPL au format JLCPCB possibles par script Python |
| SKiDL 3.0 | ✅ Installé. Génère un netlist `.net` sans bibliothèques KiCad (test réalisé). Selon sa documentation : supporte KiCad 5 à 10, et `generate_schematic()` produit un schéma pour KiCad 6+ (non testé ici) |
| kiutils 1.4.8 | ✅ Installé. Lecture/écriture de `.kicad_sch`, `.kicad_sym`, `.kicad_mod` |
| Recherche web (LCSC/JLCPCB) | ✅ |

**Conséquence** : je fournis architecture, BOM, simulations, firmware et notes de conception. Le schéma et le routage KiCad seront faits par toi (ou avec un MCP KiCad connecté).

---

## 3. Architecture (diagramme bloc)

```
 USB-C (DevKit ESP32-S3) ──5V──┬──► ESP32-S3 DevKit (3,3 V interne)
        │ USB-MIDI              │
        ▼                       ├──► PCM5102A, MCP4728, OLED (3,3 V du DevKit)
   [ESP32-S3]                   │
   ├─ I2S ──► PCM5102A ─► atténuation (~÷50) ─► LADDER (8×3904 + expo) ─► gain ─► LM13700 OTA A (VCA) ─► TL072 ─► Jack
   ├─ I2C ──► MCP4728 ─► CV cutoff (via diviseur + expo)
   │                  ─► CV résonance (LM13700 OTA B, réaction du ladder)
   │                  ─► CV VCA (enveloppe ADSR)
   │                  ─► 4e voie libre
   ├─ I2C ──► OLED SSD1306 (oscilloscope)
   └─ ADC ◄── 4 potentiomètres (Cutoff, Résonance, Mix, Macro)

 5V ──► module DC-DC ±12 V ──► filtre LC/RC ──► ladder, LM13700, TL072
```

Chaîne de signal : **OSC1 + OSC2 (firmware, mix + macro) → PCM5102A → ladder → VCA → sortie**.

---

## 4. Loi de contrôle Macro "Timbre / Densité" (à implémenter)

- Gauche : sinus / triangle, désaccord nul.
- Centre : dent de scie / carré.
- Droite : ondes riches, detune croissant entre OSC1 et OSC2, wavefolding / FM légère.
- Interpolation continue entre les trois zones, pas de commutation brusque.

---

## 5. Modules AliExpress (mots-clés de recherche, pas de liens garantis)

| Module | Mots-clés | Attention |
|---|---|---|
| ESP32-S3 DevKit | `ESP32-S3-DevKitC-1 N16R8` ou `ESP32-S3 SuperMini` | Les versions PSRAM octale bloquent GPIO 33-37. Utiliser le port USB **natif** (GPIO19/20) pour le MIDI |
| DAC audio | `PCM5102A I2S DAC module GY-PCM5102` | Beaucoup de contrefaçons possibles. Vérifier la marque sur le boîtier |
| DAC de contrôle | `MCP4728 12bit I2C DAC module` | Adresse I2C 0x60 par défaut |
| OLED | `SSD1306 0.96 I2C OLED 128x64` | Adresse 0x3C |
| Alimentation ±12 V | `DC-DC 5V to ±12V dual output module` | Commutation bruyante : prévoir filtrage et test |
| Paire appairée | `BCM847BS` (double NPN, SOT-363) ou `SSM2210` / `THAT340` | ⚠️ Disponibilité et prix à vérifier |
| OTA | `LM13700N DIP16` | Prévoir un support DIP |
| Potentiomètres | `B10K potentiometer 16mm` (petit), `B10K 24mm` ou gros format (cutoff) | Linéaire 10 kΩ |
| Jack de sortie | `6.35mm mono jack socket PCB` / `1/4 inch mono PCB jack` | Empreinte à relever sur la pièce reçue. Prévoir 3 broches (pointe, masse, commutateur) |

---

## 6. BOM — composants assemblés par JLCPCB (CMS)

### Confirmés par consultation des pages JLCPCB
| Fonction | Référence | LCSC | Type | Boîtier |
|---|---|---|---|---|
| AOP tampon / étages audio | TL072CDT (STMicro) | **C6961** | ✅ Basic | SO-8 |
| AOP utilitaire | LM358DR2G (onsemi) | **C7950** | ✅ Basic | SOIC-8 |
| NPN pour ladder et expo | MMBT3904 (JSCJ, "RANGE:100-300") | **C20526** | ✅ Basic | SOT-23 |

### Non confirmés Basic
| Fonction | Résultat de la recherche |
|---|---|
| **AO3401A (MOSFET canal P, SOT-23)** | ✅ **Basic** : AOS AO3401A, **C15127**, 30 V, 4 A. Utilisé comme interrupteur d'alimentation des ±12 V (section 8). Attention : d'autres fabricants vendent le même nom en Extended (C48678024, C347476…), prendre exactement C15127 |
| **MMBT3906 (PNP)** | ❌ Toutes les versions trouvées sont **Extended** (ex. C84105, C2833292, C51953475). **Éviter les PNP dans le design**, ou accepter 1 pièce Extended (≈ 3 $) |
| TL072 en traversant | Extended (C2879001, C110329), inutile ici |

### À vérifier (références données de mémoire)
| Fonction | Référence probable | Statut |
|---|---|---|
| Condensateur 100 nF 0603 | C14663 | ⚠️ |
| Condensateur 1 µF 0603 | C15849 | ⚠️ |
| Condensateur 10 µF 0805 | C15850 | ⚠️ |
| Condensateur 2,2 nF 0805 C0G | à chercher | ⚠️ Un forum PedalPCB le cite comme Basic. Utile pour les 4 condensateurs du ladder (en série/parallèle) |
| Résistances 0603 1 % (1 k, 4,7 k, 10 k, 100 k…) | Série Uniroyal | ⚠️ 0603 a le plus large choix Basic |
| Diode 1N4148W | à chercher | ⚠️ |

> Règle JLCPCB retenue : une pièce Basic n'a pas de frais d'installation ; chaque référence Extended ajoute ≈ 3 $. Les traversants sont toujours Extended, donc à souder à la main ici. Les valeurs de résistances et condensateurs manquantes peuvent être obtenues par association série/parallèle de valeurs Basic.

---

## 7. Attribution des broches ESP32-S3 (proposition à valider)

| Fonction | GPIO | Remarque |
|---|---|---|
| USB D− / D+ | 19 / 20 | Réservées au USB-MIDI natif |
| I2S BCK / LRCK / DIN | 5 / 6 / 7 | |
| I2C SDA / SCL | 17 / 18 | Bus partagé OLED (0x3C) + MCP4728 (0x60). Déplacé depuis 8/9 pour libérer des entrées ADC |
| NTC (compensation) | 8 | ADC1, diviseur 10 kΩ / NTC 10 kΩ |
| Activation des ±12 V (grille AO3401A via MMBT3904) | 21 | Niveau haut = rails activés, après énumération USB |
| Pot Cutoff / Résonance / Mix / Macro | 1 / 2 / 4 / 10 | ADC1 (éviter ADC2) |
| À éviter | 0, 3, 45, 46 (strapping) ; 26-37 si PSRAM octale | |

---

## 8. Bilan de puissance USB (alimentation ±12 V)

### Ce qui est établi par la documentation Espressif
- Le DevKitC-1 s'alimente par l'un ou l'autre de ses deux ports USB, ou par les deux, ou par les broches 5V/G. Ces modes d'alimentation sont mutuellement exclusifs entre USB, broche 5V et broche 3V3.
- Espressif recommande une source capable de **500 mA minimum** pour le domaine ESP32-S3, avec de la marge pour les périphériques.
- Le courant maximal admissible par la carte complète (régulateur, connecteurs, broches) est **non spécifié** par Espressif.
- Sur le DevKitC-1 d'origine, la broche 5V est présente. Sur des clones AliExpress observés, la broche 5V peut **ne pas être reliée** à l'USB tant qu'une pastille (pad) n'est pas soudée (témoignage de forum : on mesurait ~1,8 V avant soudure). **À contrôler au multimètre à la réception.**

### Estimation de consommation (⚠️ valeurs typiques de mémoire, à confirmer par mesure)
| Bloc | Typique | Pire cas |
|---|---|---|
| ESP32-S3 (Wi-Fi/BT coupés, 2 cœurs, I2S, USB) + LED + régulateur | ~100 mA | 130 mA |
| OLED SSD1306 | ~15 mA | 25 mA |
| PCM5102A (module) | ~20 mA | 25 mA |
| MCP4728 (module) | ~2 mA | 3 mA |
| **Sous-total numérique (côté 5 V)** | **~137 mA** | **~183 mA** |
| Analogique ±12 V : LM13700 + TL072 + ladder + divers | ~12 mA par rail | ~20 mA par rail |
| Puissance analogique | ~0,29 W | ~0,48 W |
| Courant 5 V du module DC-DC (rendement ~75 %) | ~77 mA | ~128 mA |
| **TOTAL côté 5 V** | **~215 mA** | **~310 mA** |

### Verdict
- **Compatible avec un port USB 2.0 (500 mA)** : marge d'environ 35 % dans le pire cas estimé.
- **Un module ±12 V qui délivre ≥ 50 mA par rail suffit largement.** Inutile de viser plus.
- **Point de vigilance 1, démarrage** : un convertisseur élévateur appelle un pic de courant en charge des condensateurs et peut faire chuter un port USB faible. Choisir un module avec démarrage progressif, ou limiter la capacité de sortie.
- **Point de vigilance 2, sources faibles** : un hub USB sans alimentation (500 mA pour tous les ports) ou un port de portable en économie d'énergie peut ne pas tenir. ~~Alimenter par le second port~~ : **abandonné**, l'utilisateur exige un port unique (voir ci-dessous).
- **Point de vigilance 3, chaîne de courant** : le chemin traversé par le courant du module DC-DC (broche 5V du DevKit) n'est pas spécifié par Espressif. Si possible, alimenter le DC-DC **directement par un connecteur d'entrée 5 V sur la carte principale** plutôt que par la broche 5V du DevKit. À décider.
- **Si la mesure dépasse ~400 mA** : passer les rails à ±9 V, ce qui réduit la puissance analogique.

### Contrainte « un seul port USB » (MIDI + alimentation)
- **Règle USB 2.0 (connaissance générale, non revérifiée ici)** : un périphérique ne doit tirer que ~100 mA avant énumération, jusqu'à 500 mA après configuration par l'hôte. Le DevKit seul (ESP32-S3 au démarrage) est proche de 100 mA : tolérable en pratique. Le convertisseur ±12 V (~80 à 130 mA côté 5 V, plus un pic de démarrage) **ne doit pas démarrer avant l'énumération**.
- **Solution retenue : interrupteur d'alimentation côté 5 V, piloté par un GPIO.** Le firmware active les ±12 V une fois l'USB énuméré, avec démarrage progressif.
  - Schéma : **AO3401A** (canal P, C15127 ✅ Basic) en interrupteur haut sur le 5 V vers le DC-DC ; **MMBT3904** (C20526 ✅ Basic) pour décaler le niveau 3,3 V → 5 V sur la grille ; résistance de rappel de grille vers le 5 V ; réseau RC sur la grille pour le démarrage progressif. Deux à trois résistances et un condensateur Basic (valeurs à vérifier). Nécessaire car un GPIO 3,3 V ne bloque pas seul un PMOS dont la source est à 5 V.
  - Au repos (GPIO bas ou en haute impédance), les ±12 V restent coupés.
- **Chemin du courant (décision validée : connecteur USB-C sur la carte principale)** :
  - **USB-C** : connecteur USB-C femelle sur la carte, acheté sur AliExpress et soudé à la main (mots-clés : `USB Type-C 16P female` ou `USB-C 6P`). USB 2.0 seulement.
  - **CC1 / CC2** : 2 résistances 5,1 kΩ vers la masse, **0603WAF5101T5E, C23186 ✅ Basic**.
  - **Protection** : fusible réarmable (PTC) sur VBUS, puis condensateur de réserve et perle ferrite, pour obtenir le rail **5V_IN**. Références à choisir ⚠️.
  - **D+ / D−** : reliées aux **GPIO20 (D+) et GPIO19 (D−)** du DevKit par les barrettes. Protection ESD optionnelle ⚠️.
  - **5V_IN** alimente directement le convertisseur ±12 V (via l'interrupteur AO3401A) et, via une **diode Schottky** (référence à choisir ⚠️), la broche 5V du DevKit utilisée en entrée. La diode évite un retour de courant vers notre rail si le DevKit est alimenté par son propre USB.
  - **Règle d'usage** : ne brancher qu'un seul USB à la fois. Les ports USB du DevKit partagent les mêmes lignes GPIO19/20. Programmation : soit par le port UART du DevKit avec le connecteur de la carte débranché, soit par le connecteur de la carte. Espressif indique que USB, broche 5V et broche 3V3 sont des modes d'alimentation exclusifs : à tester sur le prototype ⚠️.
- **Bruit** : avec un seul port, la masse audio est reliée à la masse de l'ordinateur (risque de ronflette et de bruit USB). Prévoir une perle ferrite et un filtre LC sur le 5 V avant le DC-DC, et un bon filtrage des ±12 V.
- **Cohérence USB-C** : le DevKit présente normalement des résistances de 5,1 kΩ sur CC (⚠️ non vérifié sur le port natif). Sur une source USB-C, l'hôte peut alors offrir 500 mA à 3 A selon le chargeur. Câble USB-A vers USB-C : 500 mA.

### Action avant de figer le design
Acheter un **testeur USB en ligne** (type UM25C ou équivalent) pour mesurer le courant réel du DevKit + modules à vide, puis avec le DC-DC chargé.

---

## 9. Points techniques et risques

1. **Dynamique du ladder** : un ladder à transistors n'accepte que quelques dizaines de mV en entrée sans distordre. Le signal du PCM5102A (~2 Vrms) doit être atténué d'environ 50 puis re-amplifié. Le rapport signal/bruit est limité (ordre de 70 à 80 dB, à confirmer en simulation).
2. **Dérive en température** : voir section 9 bis (options et impact BOM).
3. **Résolution du cutoff** : MCP4728 en 12 bits sur ~8 octaves ≈ 500 pas/octave. Prévoir un lissage logiciel pour éviter le zipper noise.
4. **Latence enveloppe** : l'ADSR est envoyée par I2C (≈ 1 kHz de mise à jour réaliste). Suffisant pour un VCA, à surveiller sur des attaques très courtes.
5. **Bruit de commutation** : le module ±12 V et l'OLED perturbent l'analogique. Plan de masse analogique séparé, point de jonction unique, filtrage LC sur les rails.
6. **Encombrement** : DevKitC-1 ≈ 69 × 28 mm, OLED ≈ 27 × 27 mm, plus PCM5102A, MCP4728, module DC-DC, DIP16, 4 potentiomètres, jack, sur 100 × 100 mm. Faisable mais serré. À valider sur un plan de placement avant de figer.
7. **Qualité AliExpress** : contrefaçons possibles (PCM5102A, LM13700, MCP4728). Prévoir un test de chaque module à la réception.

---

## 9 bis. Compensation en température de l'expo converter

**Le phénomène (calcul théorique, ⚠️ à confirmer par mesure)** : la tension base-émetteur d'un transistor varie avec la température (VT = kT/q). Pour la paire de l'expo converter, 1 octave correspond à ≈ 18 mV à 25 °C, et cette valeur croît d'environ **0,33 % par kelvin**. Conséquence : la dérive en cutoff vaut ≈ **4 cents par octave et par kelvin**, donc nulle en bas de plage et jusqu'à **≈ 30 cents/K en haut d'une plage de 8 octaves**. Une montée de 10 K à l'échauffement peut alors décaler le cutoff haut de plusieurs demi-tons. S'y ajoute un terme propre au ladder (gm ∝ 1/VT), d'environ 6 cents/K sur toute la plage, non compensé par la résistance de compensation classique.

| Option | Matériel ajouté (BOM) | Effet | Contreparties |
|---|---|---|---|
| **A. Aucune** | Rien | Dérive libre (voir ci-dessus) | Résonance auto-oscillante qui se désaccorde. Acceptable si le filtre est réglé à l'oreille |
| **B. Matérielle** | 1 résistance à coefficient de température positif (≈ 3 500 ppm/°C, ex. type 2 kΩ) **ou PT1000** (≈ 3 850 ppm/°C) dans l'atténuateur du CV, plus 2 à 3 résistances Basic de mise à l'échelle | Corrige l'échelle de l'expo converter. Reste le terme du ladder | Pièce **non Basic** : soit Extended (≈ 3 $ de frais d'installation chez JLCPCB, disponibilité à vérifier), soit **traversante soudée à la main** (AliExpress). Doit être **collée thermiquement** à la paire de transistors, donc contrainte de placement. Idéalement une paire en boîtier unique (BCM847BS) |
| **C. Logicielle (recommandée)** | 1 thermistance **NTC 10 kΩ** (traversante AliExpress, ou CMS) + 1 résistance de rappel 10 kΩ (Basic) sur une entrée ADC (GPIO8, section 7) | Le firmware multiplie le CV par T/T0 et corrige aussi le terme du ladder | Gratuit côté BOM Basic. Précision limitée par le placement de la thermistance près de la paire de transistors. Firmware écrit en dernier, donc à prévoir dans l'architecture dès maintenant |

**Décision (validée par l'utilisateur)** : **option C**, avec la NTC collée à côté de la paire de transistors. Elle n'ajoute aucune pièce Extended, elle corrige les deux termes de dérive, et elle utilise des ressources déjà prévues (ADC, DAC 12 bits). On pourra passer à l'option B plus tard si la mesure le justifie.

---

## 10. Étapes suivantes et livrables

| Étape | Contenu | Faisabilité dans Claude |
|---|---|---|
| 2 | Netlists ngspice : ladder (réponse AC, auto-oscillation), expo converter, LM13700 en VCA et en réaction, bruit | ✅ ngspice installable |
| 3 | Schéma : liste de nets, schémas de principe par bloc (texte/SVG), valeurs. Dessin KiCad à faire de ton côté | ⚠️ partiel |
| 4 | Plan de placement et règles de routage. Fichiers BOM/CPL JLCPCB par script quand le PCB existe | ⚠️ partiel, pas de routage ni DRC |
| 5 | Firmware C++ (PlatformIO ou Arduino-ESP32) : USB-MIDI, 2 DCO + Macro, ADSR, lecture pots, oscilloscope OLED | ✅ rédaction, ❌ compilation |

**Décisions prises depuis la v1** : jack 6,35 mm, framework Arduino-ESP32 3.x (choix de Claude, repli ESP-IDF), format KiCad multi-fichiers, ±12 V conditionné au bilan de puissance.

**Livrables prévus pour les étapes 3 et 4 (format lisible par KiCad)**
| Fichier | Contenu | Fiabilité |
|---|---|---|
| `synthe.net` (SKiDL) | Netlist avec empreintes. Génération testée. Le menu d'import d'un netlist dans l'éditeur PCB de KiCad 10 n'est pas vérifié : la documentation KiCad indique que l'écriture d'un netlist n'est plus nécessaire dans le flux normal | ⚠️ Secours |
| `synthe_lib.kicad_sym` + `synthe.pretty/*.kicad_mod` | Symboles et empreintes des modules AliExpress, pots, jack 6,35, DIP16 | ⚠️ Générés par script, vérifiés à l'ouverture dans KiCad |
| `*.kicad_sch` (SKiDL `generate_schematic`) | Schéma par blocs (alimentation, ESP32/I2S, ladder, VCA, UI), à ouvrir dans KiCad 10 puis **Outils → Mettre à jour le PCB depuis le schéma** | ⚠️ Voie principale. Non validé par l'ERC (KiCad absent ici). Placement automatique à retoucher, symboles génériques pour les modules |
| `bom_jlcpcb.csv` | Colonnes Comment / Designator / Footprint / LCSC Part # (CMS Basic uniquement) | ✅ Après sélection finale des pièces |
| `modules_manuels.csv` | Liste des pièces AliExpress à souder à la main | ✅ |
| Fichier CPL (positions) | Dépend du PCB routé | ❌ Impossible sans KiCad |

**Questions ouvertes restantes** : aucune pour l'Étape 1. Prochaine action : lancer l'**Étape 2 (simulation ngspice du ladder, de l'expo converter et du VCA)**.

---

## 11. Prompt de reprise (à coller dans une nouvelle conversation)

```
Je reprends un projet de synthétiseur hybride. Voici la synthèse de l'Étape 1 (document joint).
Contexte : PCB 2 couches ≤ 100×100 mm, CMS Basic JLCPCB sur une seule face, modules et traversants AliExpress soudés à la main.
ESP32-S3 DevKit (USB-MIDI natif) + PCM5102A (I2S) + MCP4728 (CV) + OLED SSD1306, rails ±12 V par module DC-DC,
VCF Ladder Moog à transistors MMBT3904 (JLCPCB C20526) + LM13700 (VCA et réaction de résonance), tampon TL072CDT (C6961).
Décisions : MIDI + alimentation sur UN SEUL port USB (±12 V activés par GPIO21 après énumération, AO3401A C15127 + MMBT3904), KiCad 10, firmware EN DERNIER (ordre : simulation, schéma, placement/routage, firmware), compensation en température logicielle par NTC sur GPIO8 (option C validée), connecteur USB-C sur la carte principale (CC 5,1 kΩ C23186, PTC, diode Schottky vers la broche 5V du DevKit, D+/D− vers GPIO20/19), jack 6,35 mm, framework Arduino-ESP32 3.x sous PlatformIO, ±12 V validé sur bilan de puissance USB (~215 mA typ, ~310 mA pire cas, voir section 8).
Sorties demandées au format KiCad : netlist SKiDL (.net), bibliothèques custom, .kicad_sch généré, BOM CSV JLCPCB.
Je n'ai pas de MCP KiCad : ne génère pas de PCB. L'Étape 1 est validée. Commence par l'Étape 2 (simulation ngspice du ladder et du VCA)
en partant des décisions du document, et signale-moi tout point à revalider.
```
