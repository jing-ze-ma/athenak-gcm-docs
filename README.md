# AthenaK GCM documentation

User documentation for running [AthenaK](https://github.com/IAS-Astrophysics/athenak) as a 3-D
general circulation model for hot-Jupiter atmospheres (problem generator `deep_hot_jupiter_rt`):
potentials and the well-balanced reference, correlated-k two-stream radiative transfer, stellar
irradiation, the cubed sphere, Ohmic and ambipolar diffusion, the general equation of state and
the electron fraction, tests with figures, and the production runs. Every code statement links to
the code at commit `c3ee3a77c` of [jing-ze-ma/athenak](https://github.com/jing-ze-ma/athenak).

Written by Jing-Ze Ma with Claude Opus 5.5. Layout, theme and style follow
athenak-vet-docs, itself modelled on the
[IAS AthenaK documentation](https://github.com/IAS-Astrophysics/athenak-docs).

The published site is hosted on GitHub Pages:
<https://jing-ze-ma.github.io/athenak-gcm-docs/>.

## Building locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
sphinx-build -W --keep-going -b html source build/html
```

Then open `build/html/index.html`. The figures in `source/figures` are made by scripts kept
with the test runs; `tools/` holds the plot style (`mesa2.mplstyle`, `idort_style.py`).
