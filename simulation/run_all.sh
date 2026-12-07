#!/bin/bash
# Reproduit toute l'etape 2. Prerequis : ngspice (apt-get install ngspice), python3 + numpy + matplotlib.
set -e
ngspice -b expo.cir > /dev/null 2>&1 ; python3 analyse_expo.py
python3 run_ladder.py       # balayage du cutoff (AC)
python3 run_ladder2.py      # resonance (AC)
python3 run_ladder3.py      # auto-oscillation (transitoire)
python3 run_ladder4.py      # THD et bruit
python3 run_ladder5.py      # THD pres du cutoff + Monte-Carlo
python3 run_otab.py         # resonance par OTA B (tanh)
python3 run_vca.py          # gain / fuite / seuil du VCA
python3 run_vca_thd.py      # THD de l'OTA
python3 plots.py            # figure de synthese
