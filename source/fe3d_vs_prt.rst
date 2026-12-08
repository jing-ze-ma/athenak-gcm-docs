fe3d vs petitRADTRANS on the same 1-D column
============================================

The 3-D transit spectra of :doc:`prt_postprocessing` come from our own line-by-line ray tracer
``fe3d`` (Kurucz ``gfall`` lines). The cross-correlation templates come from petitRADTRANS 3.4.0
(pRT). This page measures how large the line-list, partition-function and continuum differences between
the two codes are, and whether they bias the per-species v\ :sub:`sys` used in the KELT-20b RV comparison
(:doc:`kelt20b`).

**Answer.** They do not bias v\ :sub:`sys` at a level that matters.

- With the production pRT 2250 K templates, the fe3d and pRT spectra of the same atmosphere recover an
  injected velocity to within **+0.05 km/s** for Fe (all, strong, weak), V, Mg, Ca and Cr strong.
  For Cr (all lines) the agreement is within **+0.07 km/s**.
- The one exception is **Cr weak: +0.19 km/s (2250 K) to +0.29 km/s (KELT-20b columns)**.
- The De Lia+26 1-sigma errors are 0.37-2.8 km/s (Cr weak: 1.91 km/s). The bias is therefore 5-50 times
  below the observational errors, and far below the model-observation gaps of several km/s. It does not
  change the RV ranking or chi\ :sup:`2`.

Method
------

**Atmospheres.** Each is a 1-D column on the 200 pRT calibration layers (1e-10 to 100 bar), with r(P)
from pRT's own hydrostatic integration (g 1780 cm s\ :sup:`-2`, R\ :sub:`p` 1.735 R\ :sub:`J`,
P\ :sub:`ref` 10\ :sup:`-2` bar):

- ``iso2250``: the 2250 K isothermal template atmosphere;
- ``k20h260``: the terminator area-mean T(P) (+-15 degrees, both limbs) of the KELT-20b 1.0 M\ :sub:`J`
  hydro dump 00260 (130 rotations);
- ``k20m197``: the same for the MHD 100 G dump 00197 (106 rotations).

T is held constant beyond the dump's range, whose top is near 1e-9 bar.

**Codes.**

- fe3d: the unchanged production code (line setup, ray integration, kernels). It runs on one column with
  v = 0, and only the absorber accumulation is replaced by a recorder of the line optical depth. The
  transit depth is formed as pRT forms it: [r\ :sub:`bot`\ :sup:`2` + sum 2 b db (1 - e\ :sup:`-tau`)] /
  R\ :sub:`*`\ :sup:`2`.
- pRT: the stock setup of the templates. It includes line-by-line Kurucz opacities, CIA, H\ :sup:`-` and
  Rayleigh scattering by H\ :sub:`2` and He. Two further pRT runs were made, one without CIA and one with
  H\ :sup:`-` only.

**Chemistry modes.**

- **Matched.** Both codes get identical neutral number densities n(X I) and identical
  H/H\ :sub:`2`/He/e\ :sup:`-`/H\ :sup:`-`. There is no species cut and no condensation. This isolates the
  line list, the line profile and the continuum.
- **Native.** Each code uses its own chemistry, as in production.

  - fe3d uses the composition table's n\ :sub:`e`, Saha with Kurucz partition functions, condensation, and
    the 10\ :sup:`-6` bar cut.
  - pRT uses its template chemistry: Saha with NIST partition functions.

**Velocity bias.** A velocity is injected (-5.0, -1.3 and +2.7 km/s give the same bias). The spectrum is
hipass-filtered and convolved with the 3.53 km/s MAROON-X line-spread function. It is then cross-correlated
with the production pRT 2250 K template of each species and subset. The CCF peak comes from a Gaussian fit
within +-10 km/s. The reported bias is fe3d minus pRT.

Strong and weak subsets use the production mask: 0.3 of the template maximum, +-4 FWHM.

Results per species
-------------------

KELT-20b hydro, 130 rotations. Each cell gives matched / native.

- **Line ratios** are fe3d/pRT at the pRT line peaks (R = 10\ :sup:`6`), each spectrum with its own
  running-minimum baseline removed.
- **Missing lines** are pRT lines with a fe3d/pRT ratio below 0.1. The bracket gives their share of the
  summed line depth.
- The **continuum ratio** is the same for all species.

.. list-table::
   :header-rows: 1
   :widths: 12 22 16 14 12 12 14

   * - species
     - strong-line ratio, median [16, 84 %]
     - weak-line ratio (lines in both)
     - pRT lines missing in fe3d
     - continuum ratio
     - log P\ :sub:`fe3d` - log P\ :sub:`pRT` [dex]
     - **v\ :sub:`sys` bias [km/s]**
   * - Fe (all)
     - 1.024 [1.000, 1.045] / 0.998 [0.975, 1.035]
     - 0.89 [0.46, 1.48] / 0.89
     - 14 % (2 %)
     - 1.009 / 1.004
     - +0.09 / +0.11
     - **+0.040 / +0.040**
   * - Fe strong
     -
     -
     -
     -
     -
     - **+0.048 / +0.047**
   * - Fe weak
     -
     -
     -
     -
     -
     - **+0.026 / +0.026**
   * - V
     - 1.007 [0.991, 1.033] / 1.001
     - 0.70 [0.35, 1.02] / 0.56
     - 23 % (3 %)
     - (same)
     - -0.14 / -0.28
     - **-0.010 / -0.012**
   * - Cr (all)
     - 1.006 [0.904, 1.046] / 0.995
     - 0.76 [0.33, 1.03] / 0.77
     - 23 % (6 %)
     - (same)
     - -0.38 / -0.34
     - **+0.072 / +0.073**
   * - Cr strong
     -
     -
     -
     -
     -
     - **+0.001 / +0.001**
   * - Cr weak
     -
     -
     -
     -
     -
     - **+0.285 / +0.284**
   * - Mg
     - 1.014 [0.999, 1.017] / 0.966 (3 lines)
     - 1.17 [0.88, 2.37] / 1.08 (40)
     - 33 % (1.5 %)
     - (same)
     - +0.11 / +0.15
     - **-0.011 / -0.011**
   * - Ca
     - 1.062 [1.054, 1.097] / 1.050
     - 1.14 [0.61, 4.24] / 1.08
     - 20 % (1.3 %)
     - (same)
     - +0.21 / -0.10
     - **+0.007 / +0.005**

The other two atmospheres give the same picture:

- 2250 K isothermal: v bias Fe all / strong / weak +0.025 / +0.022 / +0.034; V / Cr / Cr strong / Cr weak /
  Mg / Ca -0.004 / +0.037 / +0.003 / +0.194 / -0.011 / +0.009 km/s.
- MHD 100 G, 106 rotations: Fe +0.031 / +0.033 / +0.026; V / Cr / Cr strong / Cr weak / Mg / Ca -0.011 /
  +0.070 / +0.002 / +0.289 / -0.011 / +0.008 km/s.
- Strong-line ratios are 0.97-1.06 in matched mode for all three atmospheres.

**Reverse check.** Cross-correlating with the fe3d 2250 K template instead of the pRT one gives the same
bias to 0.002 km/s. The bias is a property of the spectra, not of the template.

.. figure:: figures/fe3d_vs_prt/summary_bias_logp.png
   :alt: v_sys bias fe3d minus pRT per species and subset, and the probed log P difference, for three atmospheres
   :width: 100%

   Left: v\ :sub:`sys` bias fe3d - pRT per species and strong/weak subset, recovered with the production
   pRT 2250 K templates. Three atmospheres: 2250 K isothermal, and the KELT-20b hydro (130 rot) and MHD
   100 G (106 rot) terminator columns, each in matched (open) and native (filled) chemistry. Right: the
   difference of the probed log P (log P at R\ :sub:`eff`, weighted by the hipassed line excess). Read: every
   bias is below 0.08 km/s except Cr weak (+0.19 to +0.29 km/s).

.. figure:: figures/fe3d_vs_prt/ccf_k20h260.png
   :alt: CCFs of the fe3d and pRT spectra of the KELT-20b hydro column per species
   :width: 100%

   CCFs of the fe3d and pRT spectra of the KELT-20b hydro column (130 rot, native chemistry) at an injected
   v = -5 km/s, per species and subset, with the pRT 2250 K templates.

What differs and why
--------------------

1. **Line list (the main difference).** The pRT spectra have 12-33 % more lines, by number, above 10\ :sup:`-3`
   of the maximum.

   - Every one of these extra lines falls within 2 pixels of a line in the Kurucz *computed* list
     ``gfXX00.pos`` (100 % for Fe, V, Cr and Mg; 93 % for Ca). fe3d reads only ``gfall``. pRT's Kurucz
     opacities therefore appear to include the computed (predicted) lines. **(Inferred from the wavelength
     match; the provenance of the pRT data was not checked.)**
   - These lines carry 1.3-6 % of the summed pRT line depth, the most for Cr (6 %). This is why Cr weak, whose
     CCF weights them, is the only subset with a visible shift.
   - Weak lines present in both codes scatter widely (16-84 %: 0.3-1.5). Their medians are 0.56-0.89 for Fe,
     V and Cr and about 1.1 for Mg and Ca. The causes are blends, the different line profiles, and a few
     gf / E\ :sub:`low` differences.

2. **Strong lines agree to 0-6 %** when n(X I) is the same (matched medians 0.97-1.06). Ca is the highest,
   with fe3d 5-6 % stronger in the KELT-20b columns.

3. **Line wings.**

   - fe3d computes each line only within +-45 km/s, so its wings end sharply (spectrum figure below).
   - pRT keeps the full Lorentz wings and carries a smooth pseudo-continuum of 5.8e-5 to 1.2e-4 in transit
     depth. The hipass removes it before the CCF.
   - The far wing of the Mg I UV resonance lines matches the size of that pseudo-continuum.
     **(Order-of-magnitude identification.)**

4. **Continuum.** fe3d's continuum (H\ :sup:`-` bound-free and free-free, Rayleigh by H\ :sub:`2`, He and H, no
   CIA) is 0.3-0.9 % above pRT's in annulus area in the KELT-20b columns: 10-29 km, 0.02-0.04 scale heights.

   - **CIA is negligible** in the optical here: pRT with and without CIA differs by at most 2 km.
   - In the 2250 K atmosphere fe3d is 5.5 % (181 km) higher. This is probably fe3d's H\ :sup:`-` free-free
     term, which is clamped at T >= 2500 K, while pRT sets it to 0 below that. **(Unverified: fe3d's
     continuum was not split by component.)**

5. **Partition functions and neutral fractions.**

   - The partition functions of X I and X II agree to better than 10\ :sup:`-5` for all five species at
     2000-4000 K. Both codes use full level sums.
   - The neutral fractions differ only through the electron density. fe3d's composition-table n\ :sub:`e` is
     1.3-1.4 times higher at 10\ :sup:`-3` bar and 0.82-0.85 times lower at 10\ :sup:`-5` bar. This gives
     fe3d/pRT neutral fractions of 1.00-1.03, 0.94-0.99 and 0.83-0.90 at 10\ :sup:`-3`, 10\ :sup:`-4` and
     10\ :sup:`-5` bar.
   - This moves no v bias by more than 0.005 km/s.

6. **Numerics.**

   - fe3d step 10\ :sup:`7` against 5x10\ :sup:`7` cm: max absolute difference 9e-10.
   - Optical-depth floor 10\ :sup:`-8` against 10\ :sup:`-4`: line ratios change by 0.001 or less.
   - The 10\ :sup:`-6` bar species cut changes the KELT-20b results by 0.01 or less, and every v bias by
     0.007 km/s or less.

.. figure:: figures/fe3d_vs_prt/spec_k20h260.png
   :alt: excess transit depth spectra of fe3d and pRT around each species' strongest line
   :width: 100%

   Excess transit depth at R = 85 000 of the fe3d and pRT spectra of the KELT-20b hydro column, around each
   species' strongest line and for all species combined. The fe3d line wings stop at +-45 km/s, and pRT
   carries the smooth far-wing pseudo-continuum.

.. figure:: figures/fe3d_vs_prt/line_ratio.png
   :alt: fe3d over pRT line depth per line against line depth
   :width: 90%

   fe3d/pRT ratio of each line's peak depth against the pRT line depth, per species (matched chemistry). The
   strong lines cluster at 0.97-1.06, the weak lines scatter, and the lines missing in fe3d sit at the
   bottom.

.. figure:: figures/fe3d_vs_prt/cont_reff.png
   :alt: continuum effective radius of pRT full, no CIA, H- only and fe3d
   :width: 80%

   Continuum effective radius: pRT full, without CIA and with H\ :sup:`-` only, against fe3d in matched and
   native chemistry. CIA changes it by at most 2 km.

.. figure:: figures/fe3d_vs_prt/neutral_fraction.png
   :alt: neutral fraction x(X I) against pressure from the pRT chemistry and from fe3d
   :width: 80%

   Neutral fraction x(X I)(P) of the five species: pRT template chemistry (NIST partition functions, its own
   n\ :sub:`e`) against fe3d (Kurucz partition functions, the composition table's n\ :sub:`e`).

Caveat
------

This test is 1-D and has no velocity field. In 3-D, a velocity gradient weights the probed layers
differently, so the 0.1-0.4 dex differences in probed pressure between the codes could add a term that
depends on the wind profile. That term was not measured. For a wind gradient of about 2 km/s per dex it
would be at most about 0.4 x 2 = 0.8 km/s. It is likely much smaller, because the strong lines, which
dominate the CCF, agree in depth. **(Estimate, not run.)**
