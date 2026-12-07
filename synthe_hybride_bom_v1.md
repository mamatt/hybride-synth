# Synthé hybride — BOM préliminaire v1 et estimation des coûts (document de reprise)

> Date : 04/12/2026. À coller avec `synthe_hybride_etape1.md` (v4) et `synthe_hybride_etape2.md`.
> Version tableur (avec formules, nombre de synthés modifiable) : `synthe_hybride_BOM_couts.xlsx`.
> Légende : ✅ Basic vérifié sur la page JLCPCB pendant la session · ⚠️ référence de mémoire ou statut non confirmé · prix JLCPCB relevés = « relevé », sinon « estimé ».

**Décision prise dans ce tour** : condensateurs du ladder = **film (option b)**, 4 × 47 nF soudés à la main.

---

## 1. Résultat en cinq lignes

| | Estimation typique | Fourchette |
|---|---|---|
| **Total, 1 synthé, 2 cartes JLCPCB, TVA 20 % incluse** | **≈ 81 €** (≈ 90 $) | **≈ 70 à 107 €** |
| Dont JLCPCB (fabrication + assemblage + transport) | ≈ 39 $ | dominé par le transport (20 $, hypothèse) et les frais fixes (≈ 10 $) |
| Dont AliExpress (modules + traversants + port) | ≈ 36 $ | 26 à 60 $ |
| Composants CMS posés par JLCPCB | ≈ 1,47 $ par carte (127 pièces, 308 pads) | |
| Références Extended | **0** (objectif tenu sur le papier) | 10 références à confirmer en Basic |

**Lecture** : le coût est dominé par les **modules AliExpress** (≈ 30 $ par synthé) et par les **frais fixes et le transport JLCPCB** (≈ 30 $ pour une commande de 2 cartes). Les composants CMS ne pèsent presque rien. Commander **plus de 2 cartes ne coûte presque rien de plus** côté JLCPCB (≈ 1,50 $ de composants et 0,50 $ de soudure par carte supplémentaire, hors PCB et AliExpress).

---

## 2. Tarifs JLCPCB retenus (Economic PCBA, une face)

Source : pages JLCPCB consultées, prix du 9 au 13 octobre 2026 (varient avec le taux de change).

| Poste | Valeur |
|---|---|
| Frais de montage (setup) | 8,18 $ par commande |
| Pochoir | 1,53 $ |
| Confirmation du placement | 0,45 $ |
| Référence Extended | 3,07 $ par référence (les Basic et les Preferred Extended sont gratuites) |
| Soudure SMT | 0,0016 $ par pad |
| Minimum | 2 cartes. Economic : une seule face, petites séries |
| PCB 100 × 100 mm, 2 couches | ⚠️ « à partir de 2 $ pour 5 pcs » annoncé, **5 $ retenu** (non vérifié) |
| Transport vers la France | ⚠️ **20 $ retenu** (non vérifié) |

---

## 3. BOM JLCPCB — CMS, une face (par carte)

Quantités estimées avant schéma (±30 % sur les passifs). Les désignateurs viendront à l'Étape 3.

| Fonction | Description | Boîtier | LCSC | Statut | Qté | Prix unit. |
|---|---|---|---|---|---|---|
| Actif | NPN MMBT3904 | SOT-23 | C20526 | ✅ Basic | 17 | 0,015 $ estimé |
| Actif | AOP double TL072CDT | SO-8 | C6961 | ✅ Basic | 4 | 0,1102 $ relevé (0,0882 $ dès 50 pcs) |
| Actif | AOP double LM358DR2G | SOIC-8 | C7950 | ✅ Basic | 2 | 0,08 $ estimé |
| Actif | MOSFET P AO3401A | SOT-23 | C15127 | ✅ Basic | 1 | 0,03 $ estimé |
| R | 5,1 kΩ (CC USB-C) | 0603 | C23186 | ✅ Basic | 2 | 0,002 $ |
| R | 10 MΩ (Rref expo) | 0603 | C7250 | ✅ Basic | 1 | 0,0016 $ relevé |
| R | 10 kΩ | 0603 | C25804 | ✅ Basic | 24 | 0,002 $ |
| R | 2,4 kΩ (diviseur CV) | **0805** | C17526 | ✅ Basic | 1 | 0,003 $ |
| R | 100 Ω | 0603 | C22775 | ⚠️ | 4 | 0,002 $ |
| R | 1 kΩ | 0603 | C21190 | ⚠️ | 6 | 0,002 $ |
| R | 20 kΩ | 0603 | C4184 | ⚠️ | 6 | 0,002 $ |
| R | 22 kΩ | 0603 | C31850 | ⚠️ | 2 | 0,002 $ |
| R | 510 Ω (Rfb, 520 Ω simulé) | 0603 | C23193 | ⚠️ | 1 | 0,002 $ |
| R | 100 kΩ | 0603 | C25803 | ⚠️ | 8 | 0,002 $ |
| R | 47 kΩ | 0603 | C25819 | ⚠️ | 4 | 0,002 $ |
| R | 4,7 kΩ | 0603 | C23162 | ⚠️ | 4 | 0,002 $ |
| C | 100 nF X7R 50 V | 0603 | C14663 | ✅ Basic | 24 | 0,0105 $ estimé |
| C | 1 µF X5R 50 V | 0603 | C15849 | ✅ Basic | 4 | 0,012 $ |
| C | 10 µF X5R 25 V | 0805 | C15850 | ✅ Basic | 6 | 0,0215 $ relevé |
| C | 1 nF (Cf expo) | 0603 | C1588 | ⚠️ | 2 | 0,005 $ |
| C | 100 pF C0G | 0603 | C14858 | ⚠️ | 4 | 0,004 $ |

**Pièges relevés** :
- Le 100 nF Samsung **C1591 est Extended** ; il faut le YAGEO **C14663** (Basic).
- Le 2,4 kΩ en 0603 (C22940) n'est pas confirmé Basic ; la version 0805 (C17526) l'est.
- Un seul nom de pièce peut exister en Basic et en Extended chez des fabricants différents (déjà vu pour l'AO3401A).
- L'accès au fichier CSV public des pièces Basic (cdfer.github.io) est bloqué dans mon environnement. Tu peux vérifier les 10 lignes ⚠️ d'un coup avec le filtre « Basic » de la bibliothèque JLCPCB.

---

## 4. BOM AliExpress — modules et traversants (par synthé, soudés à la main)

Prix en USD **hors port**, **estimations** (aucune page produit AliExpress lisible ici). « Vu » = ordre de grandeur lu dans des résultats de recherche.

| Bloc | Article | Qté | Prix typique | Fourchette | Origine du prix |
|---|---|---|---|---|---|
| Cerveau | ESP32-S3-DevKitC-1 N16R8 (clone) | 1 | 6,00 $ | 4,4 à 9 | Vu : 4,35 à 5,44 $ en gros, ~7,4 $ + port sur eBay |
| Audio | Module PCM5102A (GY-PCM5102) | 1 | 3,50 $ | 2,5 à 6 | Vu : revendeurs 2,8 à 10 $ |
| Contrôle | Module MCP4728 | 1 | 4,00 $ | 3 à 7 | Estimé |
| Interface | OLED SSD1306 0,96" | 1 | 2,20 $ | 1,8 à 3 | Estimé |
| Alim. | DC-DC 5 V vers ±12 V | 1 | 3,50 $ | 2 à 6 | Estimé |
| Analogique | LM13700N DIP-16 | 1 | 2,00 $ | 1 à 4 | Estimé, risque de contrefaçon |
| Analogique | Support DIP-16 | 1 | 0,15 $ | | Estimé |
| Analogique | Condensateur film 47 nF 63 V, pas 5 mm | 4 | 0,10 $ pièce | 0,05 à 0,30 | Estimé |
| Alim. | Connecteur USB-C femelle | 1 | 0,20 $ | | Estimé |
| Alim. | Fusible PTC 0,5 à 0,75 A | 1 | 0,15 $ | | Estimé |
| Alim. | Diode Schottky 1N5819 | 1 | 0,05 $ | | Estimé |
| Alim. | Perle de ferrite | 1 | 0,05 $ | | Estimé |
| Alim. | Électrolytique 100 µF 16 V | 4 | 0,10 $ pièce | | Estimé |
| Compensation | NTC 10 kΩ | 1 | 0,10 $ | | Estimé |
| Interface | Potentiomètre B10K grand (Cutoff) | 1 | 1,50 $ | 1 à 3 | Estimé |
| Interface | Potentiomètre B10K petit (×3) | 3 | 0,60 $ pièce | | Estimé |
| Interface | Boutons de potentiomètre | 4 | 0,40 $ pièce | | Estimé |
| Sortie | Jack 6,35 mm mono, montage carte | 1 | 0,70 $ | | Estimé |
| Connectique | Barrettes 2,54 mm (lot) | 1 | 1,50 $ | | Estimé |
| | **Total par synthé, hors port** | | **≈ 29,80 $** | **19,9 à 53,6 $** | |

**Port AliExpress** : 6 $ retenu (non vérifié).

**Points d'attention** :
- Sur certains clones de DevKit, la broche 5V n'est pas reliée tant qu'un pad n'est pas soudé. Un message de forum parle même d'un VIN qui ne fournit pas 5 V. À contrôler au multimètre.
- **LM13700, PCM5102A, MCP4728** sont les trois puces les plus exposées aux contrefaçons.
- **Le LM13700 coûte 2 à 4 $ chez un distributeur** : fiabilité contre prix, à toi de trancher.

---

## 5. Hors BOM

- Testeur USB en ligne (type UM25C), environ 10 à 15 $ (estimation) : conseillé pour valider le bilan de puissance.
- Boîtier et face avant, vis et entretoises, outils de soudure : non comptés.
- Remises et coupons JLCPCB (ils existent) : non modélisés.

---

## 6. Hypothèses à mettre à jour avant de commander

1. Taux USD → EUR : 0,90 retenu (non vérifié).
2. TVA et droits d'importation : 20 % retenu (non vérifié).
3. Prix du PCB (5 $) et du transport JLCPCB (20 $).
4. Statut Basic des 10 références ⚠️.
5. Tous les prix AliExpress.

---

## 7. Prompt de reprise (à ajouter à celui de l'Étape 2)

```
Documents joints : synthe_hybride_etape1.md (v4), synthe_hybride_etape2.md, synthe_hybride_bom_v1.md
et synthe_hybride_BOM_couts.xlsx (BOM JLCPCB Basic + AliExpress, coûts avec formules).
Décision : condensateurs du ladder en film, 4 × 47 nF soudés à la main.
Estimation actuelle : ≈ 81 € pour 1 synthé (2 cartes JLCPCB, TVA incluse), fourchette 70 à 107 €.
Prochaine action : Étape 3 (schéma KiCad 10 par blocs). À l'Étape 3, remplacer les quantités estimées de la BOM
par celles du schéma, attribuer les désignateurs, et revérifier en Basic les 10 références marquées ⚠️.
```
