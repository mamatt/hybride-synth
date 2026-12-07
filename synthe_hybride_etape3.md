# Synthé hybride — Étape 3 : schéma KiCad (document de reprise)

> Date : 05/12/2026. À coller avec `synthe_hybride_etape1.md` (v4), `synthe_hybride_etape2.md` et `synthe_hybride_bom_v1.md`.
> **En cas de contradiction, ce document prévaut** pour le schéma, les valeurs de composants analogiques et la BOM.
> Fichiers : `synthe_hybride_etape3_kicad.zip` (projet KiCad + générateur), `synthe_hybride_schema.pdf` (rendu des 6 pages), `synthe_hybride_BOM_couts.xlsx` (v2, quantités issues du schéma).
> Légende : ✅ vérifié · ⚠️ hypothèse ou point à valider · ❌ non fait.

**Décision prise dans ce tour** : les LM13700 sont achetés sur AliExpress (risque de contrefaçon accepté, support DIP-16 prévu, test à la réception).

---

## 1. Résumé

1. **Schéma complet généré** : 5 feuilles hiérarchiques (Alimentation, MCU_UI, Expo_Ladder, Sortie_VCA, Commande_Iabc), 171 éléments (dont drapeaux d'alimentation et trous de fixation), 97 nets, format KiCad 7 (`.kicad_sch`), lisible par KiCad 10 qui le convertit à l'ouverture. ⚠️ Non testé avec KiCad 10.
2. **Connectivité vérifiée** : le netlist exporté par `kicad-cli` (KiCad 7.0.11) est **identique** au circuit prévu : 97 nets, 0 écart. ✅
3. **ERC officiel non exécuté** ❌ : `kicad-cli` 7 n'a pas de commande ERC. J'ai fait des contrôles de types de broches maison (0 remarque), qui **ne remplacent pas l'ERC de KiCad**. À lancer dans KiCad 10.
4. **Le circuit a été simulé** à partir de la même définition (SPICE généré automatiquement) : gain, cutoff, résonance, VCA, distorsion, auto-oscillation. ✅ section 5.
5. **BOM issue du schéma** : 122 composants CMS par carte, 305 pads, **0 référence Extended**, 2 références Basic à chercher (330 Ω et 68 kΩ). Coût estimé inchangé : **≈ 81 € TTC** pour 1 synthé (fourchette 70 à 107 €).
6. **Cinq corrections de conception** découvertes pendant l'étape (section 2), dont une qui aurait empêché le montage : la tension d'alimentation du MCP4728.

---

## 2. Changements par rapport aux Étapes 1 et 2

| # | Problème détecté | Correction retenue |
|---|---|---|
| 1 | **MCP4728 alimenté en 3,3 V** : sa sortie ne peut pas dépasser VDD, donc la plage 0 à 4,096 V (référence 2,048 V × 2) est impossible. À 5 V, les niveaux I2C du 3,3 V de l'ESP32 sont hors spécification | **VDD = 3,3 V, référence interne 2,048 V, gain × 1** : pleine échelle **2,048 V**. Diviseur du cutoff **10 kΩ / 1 kΩ** (÷ 11) au lieu de ÷ 25. Chaîne Iabc au **gain 6** au lieu de 3 |
| 2 | Charge du ladder : à cutoff minimal (2,7 µA), l'impédance de sortie d'un étage atteint 2·re ≈ 19 kΩ. Un ampli différentiel à 10 kΩ ou l'entrée de l'OTA B (≈ 40 kΩ de mode différentiel) la chargeraient lourdement | **Deux tampons TL072** sur les sorties A4 et B4, qui alimentent à la fois l'OTA B et l'ampli de gain. **5 TL072** au lieu de 4 |
| 3 | Le courant de sortie de l'OTA B arrive directement dans le noeud d'entrée du ladder : la valeur de la résistance vers 3 V fixe le gain de boucle | **R 330 Ω** vers 3 V, **R 68 kΩ** d'entrée audio. Gain de boucle **k = 12 690 × Iabc_B** (seuil à Iabc ≈ 315 µA) |
| 4 | Gain du VCA : la chaîne Iabc à gain 3 de l'Étape 2 demandait un DAC de 4,096 V | Référence Vr = −V−/5 = **+2,4 V** (AOP inverseur 100 kΩ / 20 kΩ), AOP non inverseur G = 6 (Rg 20 kΩ, Rf 100 kΩ), Rs 22 kΩ. **Seuil de conduction 0,233 V** (au lieu de 0,48 V) |
| 5 | Condensateurs de réserve et perles : le schéma compte **2 × 100 µF 16 V** (5 V), **2 × 47 µF 25 V** (±12 V) et **3 perles de ferrite** | Mise à jour de la BOM AliExpress (ferrites 3 au lieu de 1) |

**Effet sur les valeurs de l'Étape 2** : cutoff −3 dB ≈ 35 Hz à 0 V (valeur de l'Étape 2) et ≈ 32 kHz à 2,048 V (le firmware limite à 20 kHz, soit environ 1,87 V). Le seuil d'auto-oscillation se situe à **CV_RES ≈ 1,39 V**.

---

## 3. Architecture du schéma

```
 USB-C (J1) ─► PTC F1 ─► ferrite FB1 ─► +5V_IN ─┬─► D1 (1N5819) ─► +5V_DK ─► broche 5V du DevKit (J3)
        │ D+/D− ─► GPIO20/19                       └─► Q1 (AO3401A) ─► +5V_SW ─► module DC-DC (J2) ─► ±12V_RAW ─► ferrites ─► +12V / −12V
        │                                              ▲ grille pilotée par Q2 (MMBT3904) ◄ GPIO21 (EN_RAIL)
 DevKit (J3 + J4) ── I2S ─► PCM5102A (J9/J10) ─► AUDIO_L ─► C 1µF ─► R 68k ─► N_SUM ─► U3A ─► ladder (A0/B0)
                  ── I2C ─► MCP4728 (J7/J8) : A = cutoff, B = VCA, C = résonance, D = libre
                  ── ADC ◄─ 4 potentiomètres (RV1..RV4) + NTC (RT1)      ── I2C ─► OLED (J6)
 Ladder (Q12..Q19 + 4 × 47 nF film) ─► tampons U4 ─► ampli diff ×10 (U5A) ─► ×4 (U5B) ─► C 10µF ─► OTA A (VCA) ─► U2B ─► jack J11
 OTA B (résonance) lit les sorties tamponnées et injecte son courant dans N_SUM
 Commande Iabc : U7 (VCA) et U8 (résonance), Vr = +2,4 V produit par U7B
```

### Repères des références principales
| Réf. | Rôle |
|---|---|
| J1 | Connecteur USB-C |
| J2 | Module DC-DC (VIN, GND, +12V, GND, −12V) |
| J3 / J4 | DevKit ESP32-S3-DevKitC-1 : J1 et J3 Espressif (embases 2×22) |
| J5 | Extension : GPIO9, 15, 16, 11, 12, 13, 14 + GND |
| J6 / J7 / J8 | OLED / MCP4728 entrée / MCP4728 sorties |
| J9 / J10 | PCM5102A entrée / sortie |
| J11 | Jack 6,35 mm |
| RV1 à RV4 | Potentiomètres Cutoff (grand), Résonance, Mix, Macro |
| RT1 | NTC 10 kΩ (à coller près des transistors du ladder) |
| Q1 / Q2 | Interrupteur ±12 V (AO3401A) / son pilote |
| Q3 | Référence de l'expo converter |
| Q4 à Q11 | 8 queues de courant (4 étages × côtés a et b) |
| Q12 à Q19 | 8 transistors du ladder (4 étages × côtés a et b) |
| U1 | TL072 : expo converter (A) et tampon de CV (B) |
| U2 | TL072 : référence 3 V (A) et tampon de sortie (B) |
| U3 | TL072 : suiveur A0 (A) et inverseur B0 (B) |
| U4 | TL072 : tampons des sorties A4 et B4 |
| U5 | TL072 : ampli différentiel × 10 (A) et non inverseur × 4 (B) |
| U6 | LM13700 (DIP-16, support) : OTA A = VCA, OTA B = résonance |
| U7 / U8 | LM358 : Iabc VCA + inverseur Vr / Iabc résonance + spare |
| C27 à C30 | 4 × 47 nF film (ladder) |
| NT1 | Net-tie GND ↔ GNDA (point de jonction unique des masses) |

### Attribution des GPIO (confirmée avec la documentation Espressif du DevKitC-1 v1.1)
Pots : GPIO1 (Cutoff), 2 (Résonance), 4 (Mix), 10 (Macro). I2S : GPIO5 (BCK), 6 (LRCK), 7 (DIN). I2C : GPIO17 (SDA), 18 (SCL). NTC : GPIO8. Activation ±12 V : GPIO21. USB : GPIO19 (D−), 20 (D+). Extension J5 : GPIO9, 11, 12, 13, 14, 15, 16. Laissés non connectés : RST, TX, RX, GPIO0, 3, 35 à 42, 45, 46, 47 et 48 (broches de strapping et de PSRAM octale évitées).

---

## 4. Valeurs retenues (rappel, version finale)

| Bloc | Valeur |
|---|---|
| Expo | Rref 10 MΩ (+12 V vers collecteur de Q3), Cf 1 nF, Rbuf 100 Ω, diviseur CV 10 kΩ / 1 kΩ + 100 nF |
| Ladder | 8 transistors, 8 queues de courant, 4 × 47 nF film entre émetteurs, mode commun +3 V |
| Référence 3 V | 3 × 10 kΩ + 10 kΩ, 10 µF, tampon U2A |
| Entrée | C 1 µF, 68 kΩ, 330 Ω vers V3, U3A (suiveur) et U3B (inverseur 10 kΩ / 10 kΩ) |
| Gain | U5A : 10 kΩ / 100 kΩ (× 10). U5B : 10 kΩ + 3 × 10 kΩ (× 4). Total × 40 |
| VCA | C 10 µF, diviseur 10 kΩ / 100 Ω, entrée − via 100 Ω, RL 10 kΩ, Diode Bias des OTA laissées ouvertes ⚠️ |
| Sortie | tampon U2B, C 10 µF, 1 kΩ série, 100 kΩ vers la masse, jack |
| Iabc | Rg 20 kΩ, Rf 100 kΩ, Rs 22 kΩ ; inverseur 100 kΩ (depuis −12 V) / 20 kΩ |
| Interrupteur ±12 V | Q1 AO3401A, rappel de grille 100 kΩ, 1 µF (démarrage progressif), 4,7 kΩ vers le collecteur de Q2, base 10 kΩ (GPIO21), pull-down 100 kΩ |

---

## 5. Simulation du circuit généré ✅ (OTA et AOP comportementaux, modèle de transistor générique)

| Mesure | Résultat |
|---|---|
| Gain audio → sortie du gain (AUDIO_FILT), bande passante | **0,383 (−8,3 dB)**, conforme au calcul (0,386) |
| Niveau d'entrée du ladder pour 2,5 V crête d'audio | 24 mV crête différentiels (cible 25 mV) |
| Tensions de repos | E_BUS −0,49 V, V3 3,00 V, Vr 2,40 V, sorties du ladder ≈ +0,68 V |
| Cutoff −3 dB (résonance nulle) | CV 0,5 V : 203 Hz · 1,0 V : 1 156 Hz · 1,5 V : 6 340 Hz · 2,0 V : 29 575 Hz |
| Résonance (CV_RES) | 0,6 V : +3,6 dB · 1,0 V : +12,4 dB · 1,2 V : +19,9 dB · 1,3 V : +27 dB · **1,4 V : +40,8 dB (seuil, k ≈ 4)** |
| Perte de gain en bande passante près du seuil | −14 dB (1/(1+k)) |
| VCA (gain OUT_BUF / AUDIO_FILT) | CV ≤ 0,2 V : 0 · 0,3 V : 0,035 · 0,5 V : 0,14 · 1,0 V : 0,40 · 1,5 V : 0,66 · 2,048 V : **0,948** |
| Chaîne complète, 1 kHz, pleine échelle (2,5 V crête) | **0,90 V crête en sortie, THD 0,28 %** |
| THD à 1 V / 2 V / 3 V crête d'entrée | 0,04 % / 0,18 % / 0,39 % |
| Auto-oscillation (CV cutoff 1,0 V, CV_RES 1,7 V) | **2,0 kHz, 1,28 V crête en sortie**, 34 mV crête différentiels dans le ladder |

**Erreur de modélisation trouvée et corrigée** : mon premier modèle d'AOP plaçait l'écrêtage avant le pôle dominant, ce qui plafonnait la sortie à 0,25 V et faussait la distorsion. Corrigé en plaçant le limiteur en sortie.

---

## 6. Limites et points à valider

1. **ERC de KiCad ❌** : à lancer dans KiCad 10 (Inspection → Contrôle des règles électriques). Attendre des avertissements sur les broches non connectées volontaires et les étiquettes globales à usage unique.
2. **Format KiCad 7 ⚠️** : KiCad 10 doit l'ouvrir et le convertir. Si l'ouverture échoue, la voie de secours est le netlist `synthe.net` ou la régénération par `gen.py`.
3. **Placement automatique** : les pièces sont rangées par groupes et reliées par étiquettes, sans fils de liaison. La connectivité est correcte, le dessin est lisible mais à retoucher. Quelques textes se chevauchent.
4. **Symboles et empreintes** : tirés des bibliothèques KiCad 7. Les empreintes de composants achetés sur AliExpress sont **génériques** : USB-C (HRO TYPE-C-31-M-12), jack (Neutrik NJ2FD-V), potentiomètres (Alps RK09K et Alpha RD901F), condensateurs film (pas 5 mm), perles (empreinte de résistance axiale), fusible PTC (empreinte de condensateur disque). **À remplacer par les pièces réellement reçues avant le routage.**
5. **Brochages des modules ⚠️** : OLED (ordre GND, VCC, SCL, SDA), MCP4728, PCM5102A et module DC-DC varient selon les fournisseurs. Chaque embase est une simple ligne de broches : **vérifier l'ordre sur le module reçu**. Les configurations du PCM5102A (FLT, DEMP, XSMT, FMT) sont des ponts sur le module.
6. **LM13700 ⚠️** : broches Diode Bias, entrées et sorties de tampon laissées non connectées. À confirmer avec la fiche technique (modèle du fabricant non utilisé). La tension de la broche Iabc (V− + 1,4 V) reste une hypothèse.
7. **Stabilité réelle ❌** : boucle de l'expo converter (Cf = 1 nF) et tampons capacitifs non validés avec de vrais modèles TL072 et LM358.
8. **Démarrage de l'interrupteur ±12 V ⚠️** : constante de temps estimée à ≈ 5 ms (4,7 kΩ × 1 µF), non simulée. À mesurer sur le prototype avec le testeur USB.
9. **Références à chercher** : 330 Ω et 68 kΩ en 0603 Basic. Les 7 références ⚠️ de la BOM (voir le tableur) sont de mémoire.
10. **Masses** : GND (numérique) et GNDA (analogique) sont reliées par un net-tie NT1. Les modules PCM5102A et MCP4728 sont référencés à GNDA. À matérialiser au placement (Étape 4).
11. **Fichiers de bibliothèque** : le projet n'embarque pas de table de bibliothèques ; les empreintes `Resistor_SMD:`, `Capacitor_SMD:`, etc. viennent des bibliothèques standard de KiCad 10. Vérifier qu'aucun nom n'a changé (rien constaté en KiCad 7).

---

## 7. Étape suivante : Étape 4 (placement et règles de routage)

Ce que je peux faire : plan de placement de la carte 100 × 100 mm (positions des potentiomètres, du jack, du connecteur USB-C, du DevKit et des modules), règles de routage et de séparation des masses, largeurs de pistes, emplacement de la NTC, consignes pour le plan de masse.
Ce que je ne peux pas faire : routage, DRC, Gerber, fichier de position (CPL).

**Décisions à prendre avant l'Étape 4**
1. Le PCB sert de face avant : les potentiomètres, l'OLED et le jack sont-ils sur la **face visible**, avec le DevKit et les modules enfichés sur la **face arrière** ? Ou tout sur la même face ?
2. Disposition souhaitée de la face avant (par exemple Cutoff au centre, jack à droite, OLED en haut), ou je propose une disposition ?

---

## 8. Prompt de reprise (à coller dans une nouvelle conversation)

```
Je reprends un projet de synthétiseur hybride (ESP32-S3 + ladder Moog et VCA analogiques).
Documents joints : synthe_hybride_etape1.md (v4), etape2.md, bom_v1.md, etape3.md,
synthe_hybride_BOM_couts.xlsx (v2) et synthe_hybride_etape3_kicad.zip (projet KiCad généré, source : circuit.py).
Décisions figées : PCB 2 couches ≤ 100×100 mm, CMS Basic JLCPCB une face, modules et traversants AliExpress soudés à la main
(dont LM13700 sur AliExpress), USB-C unique sur la carte (MIDI + alimentation), ±12 V activés par GPIO21, KiCad 10,
compensation en température logicielle (NTC GPIO8), condensateurs du ladder en film 47 nF, jack 6,35 mm, firmware Arduino-ESP32 en dernier.
Étape 3 faite : 5 feuilles, 97 nets, netlist vérifié identique au circuit prévu, circuit simulé (gain 0,383, THD 0,28 %, seuil de résonance à CV_RES 1,39 V).
MCP4728 alimenté en 3,3 V avec référence 2,048 V (pleine échelle 2,048 V).
Je n'ai pas de MCP KiCad : ne génère pas de PCB routé. Commence par l'Étape 4 (plan de placement et règles de routage)
après m'avoir posé les deux questions de la section 7 du document étape 3.
```
