# Synthé hybride — Étape 2 : simulation analogique (document de reprise)

> Date : 03/12/2026. À coller avec `synthe_hybride_etape1.md` (v4) dans une nouvelle conversation.
> En cas de contradiction, **ce document prévaut** sur l'Étape 1 pour tout ce qui touche au ladder, à l'expo converter, au VCA et à la résonance.
> Fichiers associés : `synthe_hybride_etape2_sim.zip` (netlists + scripts + résultats JSON), `synthe_hybride_etape2_resultats.png` (6 graphiques).
> Légende : ✅ simulé et cohérent avec la théorie · ⚠️ hypothèse ou modèle à revalider · ❌ non simulé.

---

## 1. Résumé en dix lignes

1. **Environnement** : ngspice 42 installé par `apt-get install ngspice`. Tout se rejoue avec `run_all.sh` (vérifié dans un dossier vierge, résultats identiques).
2. **Expo converter** (Q1 + AOP + 9 transistors MMBT3904) : 9,09 octaves sur 0 à 4,096 V du DAC, écart max −59 cents à la loi idéale. ✅
3. **Dérive en température sans compensation** : ≈ −34 cents/K en haut de plage, nulle en bas. Cela confirme le calcul théorique de l'Étape 1 et justifie l'option C (NTC + correction logicielle). ✅
4. **Ladder 4 étages** (17 MMBT3904, 4 × 47 nF) : cutoff −3 dB de **35 Hz à 16,7 kHz** sur la plage du DAC, 0,46 V par octave. ✅
5. **Résonance** : seuil d'auto-oscillation à k = 4, conforme à la théorie. Pic de +20 dB à k = 3,95. ✅
6. **Résonance par OTA B** (LM13700, Rfb = 520 Ω) : seuil à Iabc ≈ 400 µA, oscillation franche à 500 µA (≈ 34 mV crête, 2,9 kHz). ⚠️ OTA idéal.
7. **Niveau d'entrée du ladder** : **25 mV crête différentiels** donnent une distorsion ≤ 0,12 %. Bruit propre du ladder : 0,43 µV rms (≈ 92 dB de rapport signal/bruit). ✅
8. **VCA à OTA** : gain linéaire en tension DAC au-dessus d'un seuil de 0,48 V, **stable sur les rails ±5 %** après redessin de la chaîne de commande. ⚠️ OTA idéal.
9. **Changement important** : le mode commun du ladder est à **+3 V** (et non 0 V), et la commande Iabc demande un **LM358** (pas un TL072).
10. **Non fait** : modèles réels de TL072, LM358, LM13700 et MMBT3904 du fabricant, stabilité réelle de la boucle expo, bruit de la chaîne de commande.

---

## 2. Journal des actions de l'Étape 2

| # | Action | Résultat |
|---|---|---|
| 1 | Vérification de l'environnement : ngspice, matplotlib, numpy | ✅ disponibles (ngspice 42, matplotlib 3.11, numpy 2.5) |
| 2 | Écriture d'un modèle NPN générique type 2N3904 (`models.inc`) | ⚠️ paramètres de mémoire, pas le modèle du MMBT3904 JSCJ |
| 3 | Première version de l'expo converter avec référence de base à −6 V | ❌ **abandonnée** : le diviseur de CV était référencé à la masse, décalage de +240 mV (≈ 13 octaves). Passage à la base de Q1 à 0 V |
| 4 | Expo converter à 0 V + balayage de température 15/27/35/45 °C | ✅ voir section 4 |
| 5 | Mise au point du ladder : erreur de nommage (`T…` est une ligne de transmission en SPICE), renommage des queues en `QT…` | ✅ |
| 6 | Réponse AC du ladder pour 8 valeurs de CV, puis pour 7 valeurs de résonance | ✅ sections 5 et 6 |
| 7 | Premier calcul du −3 dB théorique faux (formule à 2 pôles), corrigé en 4 pôles : ratio sim/théorie 0,97 à 0,98 | ✅ |
| 8 | Auto-oscillation en transitoire (k = 4,3 / 4,6 / 5,0) | ✅ |
| 9 | Distorsion (2 conditions), bruit (3 conditions), Monte-Carlo d'appariement (30 tirages) | ✅ |
| 10 | Résonance réalisée par un OTA (tanh) au lieu du gain idéal | ⚠️ section 6 |
| 11 | VCA : première chaîne de commande (rappel vers +12 V) : fuite de 33 µA dans le coin de rails (11,4 V ; −12,6 V) | ❌ **remplacée** |
| 12 | VCA : chaîne redessinée (référence dérivée de V− par un AOP inverseur) : fuite nulle dans les 5 coins | ✅ section 7 |
| 13 | Échec du transitoire du VCA (AOP à limites dures non convergent) | Contourné : Iabc figé à la valeur du `.op` pour la mesure de distorsion |
| 14 | Génération de la figure de synthèse, empaquetage en zip, test de rejeu complet dans `/tmp/repro` | ✅ |

---

## 3. Architecture analogique retenue (valeurs issues de la simulation)

```
 MCP4728 ch.A ─► diviseur 2,4k/100Ω ─► tampon (Rbuf 100Ω) ─► bases des 8 queues QT (et non de Q1)
 Q1 (base 0 V, collecteur à 0 V via AOP A1, Rref 10 MΩ vers +12 V, Cf 1 nF) ─► noeud E (émetteurs communs, ≈ −0,49 V)
 Ladder : mode commun +3 V ; 4 étages ; chaque étage = 2 suiveurs d'émetteur (collecteurs à +12 V),
          Cs = 47 nF entre émetteurs, une queue QT par émetteur vers le noeud E
 Entrée : différentielle, ±12,5 mV de chaque côté de +3 V pour 25 mV crête différentiels
 Sortie : tension différentielle A4−B4 (≈ +0,73 V de mode commun) vers un étage différentiel TL072
 Résonance : sortie A4−B4 → entrées de l'OTA B (LM13700) → courant dans Rfb 520 Ω → somme avec l'entrée du ladder
 VCA : OTA A (LM13700), entrée via diviseur 9,9 kΩ / 100 Ω, charge 10 kΩ, tampon de sortie
 Commande Iabc (A et B) : DAC → LM358 non inverseur G = 3 (Rf 20k, Rg 10k) dont le rappel Rg va vers Vr,
          Vr = +6 V produit par un LM358 inverseur (20k depuis V−, 10k de contre-réaction) → Rs 22k → broche Iabc
```

**Allocation du MCP4728** (4 voies) : A = cutoff, B = VCA (Iabc A), C = résonance (Iabc B), D = libre.

### Paramètres retenus
| Bloc | Paramètre | Valeur | Statut |
|---|---|---|---|
| Expo | Rref | 10 MΩ (Iref = 1,2 µA) | ⚠️ valeur peu courante, référence Basic à chercher |
| Expo | Diviseur CV | 2,4 kΩ / 100 Ω (÷ 25) | ⚠️ à vérifier en Basic |
| Expo | Rbuf | 100 Ω | ✅ coûte ≈ 35 cents d'écart en haut de plage, calibrable |
| Expo | Cf (collecteur Q1 → E) | 1 nF | ⚠️ calé sur un AOP comportemental, pas sur un TL072 réel |
| Ladder | Cs | 4 × 47 nF | ⚠️ choix du diélectrique ouvert (section 9) |
| Ladder | Mode commun d'entrée | +3 V | ✅ impose un réseau de polarisation et un couplage d'entrée |
| Ladder | Transistors | 17 × MMBT3904 (C20526 ✅ Basic) | ✅ 8 de ladder + 8 queues + Q1 |
| Résonance | Rfb | 520 Ω | ⚠️ |
| VCA | Diviseur d'entrée | 9,9 kΩ / 100 Ω (÷ 100), RL = 10 kΩ | ⚠️ |
| Commande Iabc | Rf / Rg | 20 kΩ / 10 kΩ | ⚠️ |
| Commande Iabc | Inverseur | 20 kΩ / 10 kΩ | ⚠️ |
| Commande Iabc | Rs | 22 kΩ | ⚠️ |
| AOP de commande | LM358DR2G (C7950 ✅ Basic) | sa sortie basse descend jusqu'à V− | ✅ le TL072 ne descend qu'à environ V− + 1,5 V |

---

## 4. A. Expo converter ✅

| Mesure (27 °C) | Résultat |
|---|---|
| Courant de queue à CV = 0 | 1,216 µA |
| Courant de queue à CV = 4,096 V | 662 µA |
| Étendue | **9,09 octaves** (idéal 9,14) |
| Écart à la loi idéale | 0 cent en bas, **−59 cents** en haut |
| Origine de l'écart | ≈ 35 cents dus à Rbuf = 100 Ω, le reste à l'effet Early et au modèle |

| Température | Écart en haut de plage vs 27 °C | Écart en bas |
|---|---|---|
| 15 °C | **+437 cents** | −0,02 cent |
| 35 °C | **−275 cents** | +0,01 cent |
| 45 °C | **−602 cents** | +0,02 cent |

**Lecture** : environ −34 cents par kelvin en haut de plage, nul en bas. L'option C (NTC + correction logicielle) est donc **nécessaire**, pas seulement souhaitable.

**Résolution** : 1 LSB du MCP4728 (1 mV) vaut ≈ 40 µV après le diviseur, soit ≈ 2,7 cents. Suffisant, avec lissage logiciel.

**Sensibilité aux rails** : Iref = 12 V / Rref dépend de +12 V. ±5 % de rail donne ≈ ±70 cents de décalage constant et le bruit du rail module légèrement le cutoff. À calibrer, ou à alimenter Rref depuis une référence plus propre (décision d'Étape 3).

---

## 5. B. Ladder 4 étages ✅ (topologie à valider, voir section 9)

### Point de fonctionnement (CV = 2,0 V)
Noeud E = −0,49 V. Tensions d'émetteur des étages : 2,43 / 1,86 / 1,29 / 0,73 V. Courants de queue 26,4 à 27,0 µA (écart de ≈ 2 % entre étages par effet Early). Marge Vce minimale ≈ 1,2 V.

### Cutoff −3 dB (k = 0)
| CV (V) | Courant de queue | f −3 dB simulée | Rapport à la théorie |
|---|---|---|---|
| 0,5 | 2,7 µA | 75 Hz | 0,976 |
| 1,0 | 5,8 µA | 161 Hz | 0,977 |
| 1,5 | 12,5 µA | 349 Hz | 0,977 |
| 2,0 | 27,0 µA | 751 Hz | 0,977 |
| 2,5 | 57,9 µA | 1 610 Hz | 0,977 |
| 3,0 | 123 µA | 3 419 Hz | 0,976 |
| 3,5 | 257 µA | 7 133 Hz | 0,974 |
| 4,0 | 523 µA | 14 439 Hz | 0,970 |

**Extrapolation sur la plage du DAC** : ≈ **35 Hz** à 0 V, ≈ **16,7 kHz** à 4,096 V. Pente moyenne ≈ 0,46 V par octave. Le logiciel doit limiter le cutoff autour de 20 kHz.

**Formule théorique validée** : f_pôle = Itail / (2π · 2VT · Cs) pour chaque étage, soit f(−3 dB) = 0,435 × f_pôle pour quatre pôles identiques.

### Résonance par gain idéal k (CV = 2,0 V)
| k | Pic | Fréquence du pic | Gain en bande passante |
|---|---|---|---|
| 0 | 0 dB | — | 0 dB |
| 1 | −3,8 dB (pas de pic) | 1,07 kHz | −6,0 dB |
| 2 | −2,0 dB | 1,41 kHz | −9,5 dB |
| 3 | +3,0 dB | 1,62 kHz | −12,0 dB |
| 3,5 | +8,1 dB | 1,70 kHz | −13,1 dB |
| 3,8 | +14,0 dB | 1,74 kHz | −13,6 dB |
| 3,95 | **+20,5 dB** | 1,74 kHz | −13,9 dB |

Le seuil théorique est k = 4. La perte de gain en bande passante vaut 1/(1+k), soit −14 dB près du seuil : **le firmware ou l'étage de sortie devra compenser** (≈ +14 dB).

### Auto-oscillation (CV = 2,5 V ; fréquence de pôle théorique 3,79 kHz)
| k | Amplitude établie (crête, différentielle) | Fréquence | H3 |
|---|---|---|---|
| 4,3 | croissance très lente, pas établie en 60 ms | 3,8 kHz | — |
| 4,6 | **31 mV** | 2,9 kHz | −43 dB |
| 5,0 | **37 mV** | 2,7 kHz | −49 dB |

La fréquence d'oscillation **baisse avec l'amplitude** (saturation des paires), de 3,8 kHz à petit signal vers ≈ 2,8 kHz. Le suivi de la note en mode oscillateur nécessitera une table de correction.

### Distorsion
| Conditions | Entrée crête diff. | Sortie crête | THD |
|---|---|---|---|
| 1 kHz, CV = 3,5 V (f −3 dB 7,1 kHz) | 25 mV | 24,8 mV | 0,0016 % |
| idem | 100 mV | 99 mV | 0,026 % |
| 700 Hz, CV = 2,0 V (près du cutoff 751 Hz) | 5 mV | 3,7 mV | 0,006 % |
| idem | 10 mV | 7,4 mV | 0,020 % |
| idem | 25 mV | 18,4 mV | **0,12 %** |
| idem | 50 mV | 36,3 mV | **0,49 %** |

**Niveau d'entrée recommandé : 25 mV crête différentiels** (distorsion ≤ 0,12 % même près du cutoff). Au-delà, la distorsion croît vite. Les valeurs très basses de la première ligne approchent le plancher numérique de la mesure.

### Bruit propre du ladder (20 Hz à 20 kHz, sortie différentielle)
| CV | k | Bruit en sortie |
|---|---|---|
| 2,5 V | 0 | 0,43 µV rms |
| 3,5 V | 0 | 0,42 µV rms |
| 3,5 V | 3 | 0,59 µV rms |

Avec 25 mV crête (17,7 mV rms) en entrée : **≈ 92 dB** de rapport signal/bruit pour le ladder seul.

**Estimation hors simulation** : un étage différentiel TL072 après le ladder ajoute environ 2,5 µV rms (≈ 18 nV/√Hz de mémoire, ⚠️), soit ≈ 77 dB. C'est lui qui limite le système, pas le ladder. Le bruit de la commande (DAC, diviseur, tampon) module le cutoff et n'est **pas** simulé ❌.

### Dispersion (Monte-Carlo, 30 tirages, σ = 8 % sur les 8 queues ≈ 2 mV de Vbe)
À k = 3,5 et CV = 2,5 V : fréquence du pic 3 627 Hz avec σ = 124 Hz (**≈ 58 cents**), niveau du pic 7,8 dB avec σ = 0,3 dB (7,3 à 8,3 dB). **Le désappariement entre étages est donc tolérable**. Un décalage global (Q1 contre les queues) déplace le cutoff entier : il se corrige par calibration.

---

## 6. B bis. Résonance réalisée par l'OTA B ⚠️

Principe : l'OTA B lit directement la sortie différentielle A4−B4. Son courant Iout = Iabc_B · tanh(V/2VT) traverse Rfb = 520 Ω, ce qui donne k_eff = Iabc_B · Rfb / (2VT).

| Iabc_B | k_eff | Résultat (CV = 2,5 V) |
|---|---|---|
| 100 µA | 1,0 | pas de pic |
| 250 µA | 2,5 | gain ≈ 0 dB à 3,3 kHz |
| 350 µA | 3,5 | pic +8,6 dB |
| **400 µA** | **4,0** | **pic +20,2 dB : seuil** |
| 500 µA | 5,0 | oscillation établie : 33,8 mV crête à 2,9 kHz |

Les lignes à 450 et 500 µA de l'analyse AC ne sont pas significatives (circuit instable). La limitation en tanh de l'OTA fixe naturellement l'amplitude d'oscillation.

**Point important** : la transconductance d'un OTA est proportionnelle à 1/T, donc k dérive de ≈ −0,33 % par kelvin. **Le firmware doit multiplier Iabc_B par T/T0**, avec la même mesure NTC (option C).

---

## 7. C. VCA et commande Iabc ⚠️ (OTA idéal)

### Chaîne de commande
Vo − V− = 3 × Vdac, indépendant des rails (Vr = −V−/2 dérivé par l'AOP inverseur). Iabc = (Vo − (V− + 1,4 V)) / 22 kΩ.

**Hypothèse ⚠️** : la broche Iabc du LM13700 est à V− + 1,4 V. À vérifier avec la fiche technique ou le modèle officiel. Si elle est à V− + 1,2 V, le seuil descend d'environ 0,07 V.

| Vdac | Iabc | Gain linéaire (1 kHz, petit signal) |
|---|---|---|
| ≤ 0,25 V | 0 | 0 |
| 0,50 V | 4,6 µA | 0,009 |
| 1,00 V | 72,7 µA | 0,14 |
| 2,00 V | 209 µA | 0,40 |
| 3,00 V | 346 µA | 0,67 |
| 4,00 V | 482 µA | 0,93 |
| 4,096 V | 495 µA | ≈ 0,96 |

**Seuil de conduction** : Iabc > 1 µA à partir de **Vdac = 0,48 V, identique dans les 5 coins de rails ±5 %** (12/−12, 12,6/−12,6, 11,4/−11,4, 12,6/−11,4, 11,4/−12,6). **Fuite à Vdac = 0 : 0 µA dans les 5 coins.** La plage utile du DAC est donc ≈ 0,5 à 4,096 V. Le firmware applique une constante de seuil.

**Pourquoi LM358 et pas TL072** : un TL072 alimenté en ±12 V ne descend qu'à environ V− + 1,5 V. À Vdac = 0, la tension de sortie resterait au-dessus de V− + 1,4 V et fuirait dans la broche Iabc. Le LM358 descend jusqu'à V−.

### Distorsion de l'OTA seul (sans diodes de linéarisation), gain maximal
| Entrée crête | Tension à l'OTA | THD |
|---|---|---|
| 0,25 V | 2,5 mV | 0,10 % |
| 0,5 V | 5 mV | 0,14 % |
| **1,0 V** | 10 mV | **0,36 %** |
| 2,0 V | 20 mV | 1,24 % |
| 3,0 V | 30 mV | 2,63 % |

**Recommandation** : signal ≤ 1 V crête à l'entrée du diviseur 1/100, ou activer les diodes de linéarisation de l'OTA (polarisation à définir en Étape 3). Le gain unitaire maximal est de ≈ 0,96, il faudra un étage de sortie avec gain pour retrouver le niveau ligne.

---

## 8. Conséquences sur le reste du projet

| Sujet | Conséquence |
|---|---|
| **BOM Basic JLCPCB** | 17 × MMBT3904 (C20526). Ajout de 2 à 3 LM358DR2G (C7950, déjà Basic) pour la commande Iabc. TL072CDT (C6961) pour l'expo, l'étage différentiel et la sortie |
| **Consommation** | À cutoff maximal, les 8 étages et les 8 queues tirent ≈ 5,3 mA par rail (8 × 0,66 mA). Avec les LM13700, TL072 et LM358, le pire cas reste ≈ 20 mA par rail : **le bilan USB de l'Étape 1 (≈ 310 mA pire cas) est confirmé** |
| **Conditionnement du signal** | Du PCM5102A (≈ 2,8 V crête) vers le ladder (25 mV crête différentiels) : atténuation ≈ ÷ 113, conversion en différentiel, mode commun à +3 V, puis gain d'environ +40 à +54 dB après le ladder. À concevoir en Étape 3 |
| **Firmware (Étape 5)** | Table de calibration du cutoff (écart −59 cents), correction T/T0 sur le CV et sur Iabc_B, constante de seuil du VCA (≈ 0,48 V), table de correction de la fréquence d'oscillation, lissage des CV |
| **Plan de masse** | Le ladder travaille à 25 mV avec un mode commun de +3 V : séparation soignée des masses, plus important que prévu |

---

## 9. Points à revalider (ordre de priorité)

1. **Topologie du ladder** : j'ai simulé 4 étages de suiveurs d'émetteur avec condensateur entre émetteurs et queue de courant par émetteur. Il se comporte comme 4 pôles identiques avec seuil k = 4, ce qui correspond au ladder de Moog en petit signal. La distorsion et le comportement en saturation peuvent différer du circuit original, à comparer avec un schéma publié avant de figer le schéma.
2. **Modèles** : transistor générique de mémoire (pas le JSCJ), AOP comportementaux (pas de TL072 ou LM358 réel), OTA idéal (pas de LM13700, pas de diodes de linéarisation). À refaire avec les modèles fabricants si accessibles.
3. **Stabilité de la boucle expo** : Cf = 1 nF choisi sur un AOP comportemental. À revalider avec un modèle TL072 et un test en échelon de CV (temps d'établissement à 1,2 µA).
4. **Condensateurs de ladder** : 47 nF, trois options. (a) C0G/NP0 : rare à cette valeur en CMS. (b) Film (PET/PPS) soudé à la main : très stable, encombrant. (c) X7R : dérive de capacité avec la température qui s'ajoute à la dérive des transistors, non compensée.
5. **Référence Iref** : dépend de +12 V (≈ ±70 cents) et de son bruit. Option : référence stabilisée.
6. **Tension de la broche Iabc du LM13700** : hypothèse V− + 1,4 V.
7. **Effet Early** : écart de ≈ 2 % entre étages, tolérable mais présent.
8. **Non simulé** : étage d'entrée (single-ended → différentiel, mode commun +3 V), étage de sortie, bruit de la commande, comportement en température du ladder lui-même.

---

## 10. Étapes suivantes

| Étape | Contenu | Remarque |
|---|---|---|
| **3** | Schéma KiCad 10 par blocs : alimentation/USB-C, ESP32 + I2S + MCP4728 + OLED, conditionnement d'entrée, expo + ladder, résonance + VCA, commande Iabc, sortie. Format : `.kicad_sch` (SKiDL) + bibliothèques custom + BOM CSV | Décider d'abord le point 4 de la section 9 (condensateurs) |
| 4 | Plan de placement, règles de routage, séparation des masses | Pas de routage ni DRC possibles ici |
| 5 | Firmware Arduino-ESP32 3.x | **En dernier**, comme demandé |

---

## 11. Prompt de reprise (à coller dans une nouvelle conversation)

```
Je reprends un projet de synthétiseur hybride (ESP32-S3 + ladder Moog et VCA analogiques).
Documents joints : synthe_hybride_etape1.md (v4, décisions et BOM) et synthe_hybride_etape2.md (simulation ngspice),
avec synthe_hybride_etape2_sim.zip (netlists et scripts rejouables avec run_all.sh, prérequis : ngspice).
Décisions figées : PCB 2 couches ≤ 100×100 mm, CMS Basic JLCPCB sur une seule face, modules et traversants AliExpress soudés à la main,
un seul port USB (connecteur USB-C sur la carte), ±12 V activés par GPIO après énumération USB, KiCad 10,
compensation en température logicielle par NTC, jack 6,35 mm, firmware Arduino-ESP32 3.x en dernier.
Résultats clés de l'étape 2 : ladder 4 × 47 nF, mode commun +3 V, 17 MMBT3904, cutoff 35 Hz à 16,7 kHz sur 0 à 4,096 V,
entrée 25 mV crête diff., résonance par OTA B (Rfb 520 Ω, seuil à Iabc 400 µA), VCA à OTA avec commande Iabc par LM358
(Vo − V− = 3·Vdac, seuil 0,48 V), dérive expo sans compensation ≈ −34 cents/K en haut de plage.
Je n'ai pas de MCP KiCad : ne génère pas de PCB. Commence par l'Étape 3 (schéma par blocs au format KiCad 10)
en traitant d'abord les points à revalider de la section 9 du document étape 2, et signale-moi tout point à décider.
```
