Application: KELT-20b and De Lia et al. (2026)
==============================================

De Lia et al. (2026, arXiv:2612.05441) observed one transit of the ultra-hot Jupiter KELT-20b with MAROON-X and
measured the velocity shift v\ :sub:`sys` of seven neutral-species signals (their Table 1). The shifts span about
6 km/s. The weak Fe I lines and V I are blue-shifted by about 6 km/s, and Mg I and the strong Fe I lines sit near
rest. This page compares those shifts with synthetic MAROON-X transits computed from the 3-D runs of
:doc:`runs` (parameters and decks: :doc:`planets`; post-processing:
:doc:`prt_postprocessing`; fe3d against petitRADTRANS: :doc:`fe3d_vs_prt`; fe3d against gCMCRT:
:doc:`fe3d_vs_gcmcrt`).

The comparison uses only the measured shifts. The probed pressures that the paper infers for each species are not
used here, and neither is the wind-vs-pressure profile built from them.

Observed shifts
---------------

The shifts are relative to the reference systemic velocity -24.6 +- 0.7 km/s; blue is negative. Errors are
1 sigma. All values were checked against the paper's Table 1.

.. list-table::
   :header-rows: 1

   * - Fe weak
     - V
     - Cr weak (tentative)
     - Ca
     - Cr strong
     - Fe strong
     - Mg
   * - -5.81 +- 0.46
     - -5.80 +- 0.54
     - -4.76 +- 1.91
     - -4.07 +- 0.94
     - -2.3 +- 2.8
     - -0.63 +- 0.60
     - +0.61 +- 0.37

The paper also reports Ca II, Na I, K I and Fe II, which it leaves out of its further analysis, and tentative Ni and
Mn. We have no model spectra for these species, so they are left out. The cleanest number in the
table is the same-species contrast Fe weak - Fe strong = -5.18 +- 0.76 km/s. It has no offset, and the two
signals share the element and the template; only the line depth differs.

Pipeline
--------

The synthetic transits use a separate post-processing code, not AthenaK. It reads the binary dumps of the runs. The chain from dump to
v\ :sub:`sys`, with flowcharts, is on :doc:`line_rv_pipeline`.

1. **3-D ray tracing.** For each exposure the tidally locked planet is rotated to its orbital phase, and rays are
   cast through the cubed-sphere dump. The line list holds every Kurucz line of the neutral species (Fe, V, Cr,
   Ca, Mg) between 480 and 930 nm. Each line has a thermal Gaussian core and radiative and van der Waals Lorentz
   wings, and is Doppler-shifted by the local line-of-sight velocity (winds plus solid-body rotation). The neutral
   fractions come from Saha with the run's electron density, using the composition table of the run's EOS (1x
   solar). Condensation is local, with no rain-out. The continuum is H\ :sup:`-` bound-free and free-free plus
   Rayleigh scattering. The species are removed above 10\ :sup:`-6` bar, the model top. T and p come from the
   run's EOS table. For the KELT-20b hydro dump this table gives T(p) within 0.03 to 0.25 % of the run's own
   initial adiabat at 120 to 240 bar **(unverified)**.
2. **Observation.** 29 equally spaced exposures from first to fourth contact, as in the paper. The KELT-20b
   geometry (R\ :sub:`*` 1.561 R\ :sub:`sun`, R\ :sub:`p` 1.735 R\ :sub:`J`, a/R\ :sub:`*` 7.466, b 0.504), the
   MAROON-X line-spread function (FWHM 3.53 km/s), and no noise.
3. **Cross-correlation.** Each exposure is cross-correlated with a species template (petitRADTRANS 3.4, isothermal
   2250 K, KELT-20b gravity and radius) and summed into a K\ :sub:`p` - v\ :sub:`sys` map. The weak and strong Fe and
   Cr subsets mask template values above 0.3 of the maximum, with +-4 line-spread widths of wing; the paper also
   masks the strong lines with a threshold and widened wings. A second set of templates, computed with this same
   line list, gives the same ranking. It loses the weak-line peaks of the KELT-20b runs, so the pRT set is used
   below.
4. **Velocity.** v\ :sub:`sys` comes from a 2-D Gaussian plus offset fit to the map, as in the paper, in the
   planet rest frame. The K\ :sub:`p`-marginalised median of the map agrees with it to 0.0 to 0.3 km/s.

The model shifts carry no noise, so only the observed errors enter the statistics. With six species (S6 = Fe
weak, V, Ca, Cr strong, Fe strong, Mg; the tentative Cr weak changes chi\ :sup:`2` by less than 2), the ranking
uses

.. math::

   \chi^2_{\rm ref} = \min_d \left[ \sum_{s \in S6} \frac{(v_{{\rm obs},s} - v_{{\rm mod},s} - d)^2}{\sigma_s^2}
   + \frac{d^2}{(0.7\ {\rm km\,s^{-1}})^2} \right],

with one common offset d whose 0.7 km/s prior is the error of the reference systemic velocity, which the paper
does not propagate. The amplitude a of the fit v\ :sub:`obs` = a v\ :sub:`mod` + d tells how much the model
spread would have to be stretched.

Runs compared
-------------

- **KELT-20b 1.0 M**\ :sub:`J` **hydro** at 100 and 130 rotations, and the **100 G MHD** run at 101 to 106
  rotations, 1 to 6 rotations after the field was switched on. The 3.4 M\ :sub:`J` run was not relaxed and is not
  used.
- **Imposed drag.** Six arms restart from the 1.0 M\ :sub:`J` hydro at 130 rotations and run to 140 rotations
  (one A100 each). They add a horizontal Rayleigh drag
  (opt-in key ``problem/hdrag_tau0`` with ``hdrag_p0_bar``, ``hdrag_alpha``, ``hdrag_ptop_bar``):

  .. math::

     \tau(p) = \tau_0 \left(\frac{p}{p_0}\right)^{\alpha} \quad (p < p_{\rm top}), \qquad
     m_{2,3} \rightarrow m_{2,3} - m_{2,3}\,\frac{\Delta t}{\tau + \Delta t},

  applied to the two tangential momentum components in the user source term. The energy is left unchanged, so
  the removed kinetic energy becomes heat. All arms use p\ :sub:`0` = 10\ :sup:`-3` bar and p\ :sub:`top` =
  10\ :sup:`-2` bar. The arms are t5a0, t5a05, t5a1 and t5a2 (tau\ :sub:`0` = 10\ :sup:`5` s, alpha = 0, 0.5, 1,
  2) and t4a1, t4a2 (tau\ :sub:`0` = 10\ :sup:`4` s, alpha = 1, 2). The key is **not in the reference commit
  c3ee3a77c and not on GitHub**. It is local commit 4b7bcb0e5 on branch dhjdrag-1206, c3ee3a77c plus 25 lines in
  ``deep_hot_jupiter_rt.cpp`` (key reading), ``deep_hot_jupiter_rt.hpp`` (defaults: off, p\ :sub:`0` = 10\ :sup:`-3`
  bar, alpha = 0, no p\ :sub:`top`) and ``deep_hot_jupiter_rt_src.cpp`` (the update above). With the key off,
  restart files are bitwise identical to c3ee3a77c; with the key on, restarts are bitwise **(unverified)**. The limb winds of all
  arms change by less than 2 % per rotation between 132 and 140 rotations **(unverified)**.
- **Metallicity.** [M/H] = +0.5 and +1.0 applied in post-processing only, to the hydro, MHD (106 rotations) and t5a2
  dumps. The line abundances scale by 10\ :sup:`[M/H]`, the condensation curves shift, and the donor-metal electrons
  scale with Z in the composition table. rho, T and v are those of the solar run.
- **Analogue planets** with the KELT-20b transit geometry: WASP-76b, WASP-178b, WASP-189b and TOI-1518b hydro and
  their 20 to 100 G MHD runs (:doc:`runs`).

Results
-------

.. figure:: figures/kelt20b/kelt20b_rv_species.png
   :alt: model and observed v_sys per species for each run family, the chi^2 ranking, and the drag fit
   :width: 100%

   Model v\ :sub:`sys` per species (pRT templates, 2-D Gaussian fit) against De Lia+26 (squares, 1 sigma; Cr weak
   in grey, tentative). Panels: KELT-20b hydro and MHD 100 G; drag arms at 140 rotations; [M/H] post-processing
   (dashed +0.5, dotted +1.0); analogue planets. Bottom middle: chi\ :sup:`2`\ :sub:`ref` of every run (dashed line:
   N = 6). Bottom right: chi\ :sup:`2`\ :sub:`ref` against the drag exponent alpha for tau\ :sub:`0` = 10\ :sup:`5` s,
   with the species shifts interpolated linearly between arms. Runs at commit c3ee3a77c (drag arms 4b7bcb0e5).

Ranking with pRT templates (S6, chi\ :sup:`2`\ :sub:`ref`, N = 6). Shifts in km/s.

.. list-table::
   :header-rows: 1
   :widths: 25 7 7 7 7 7 7 9 6 9

   * - run
     - Fe w
     - V
     - Ca
     - Cr s
     - Fe s
     - Mg
     - chi\ :sup:`2`\ :sub:`ref`
     - a
     - Fe w - Fe s
   * - observed
     - -5.81
     - -5.80
     - -4.07
     - -2.30
     - -0.63
     - +0.61
     -
     - 1
     - -5.18 +- 0.76
   * - drag t5a2
     - -2.48
     - -3.22
     - -2.80
     - -2.18
     - -1.70
     - -1.33
     - 103.9
     - 2.7
     - -0.78
   * - drag t5a2, [M/H] +0.5
     - -1.98
     - -2.71
     - -2.23
     - -1.73
     - -1.38
     - -0.81
     - 106.6
     - 3.1
     - -0.59
   * - drag t5a1
     - -3.92
     - -4.22
     - -4.13
     - -3.38
     - -2.93
     - -2.71
     - 108.1
     - 1.8
     - -0.99
   * - drag t5a2, [M/H] +1.0
     - -1.50
     - -2.16
     - -1.68
     - -1.30
     - -1.10
     - -0.44
     - 115.3
     - 3.7
     - -0.40
   * - MHD 100 G, 101 rot
     - -1.88
     - -2.43
     - -2.30
     - -1.71
     - -1.28
     - -0.95
     - 117.6
     - 3.5
     - -0.59
   * - MHD 100 G, 106 rot
     - -1.18
     - -1.75
     - -1.55
     - -0.92
     - -0.59
     - -0.41
     - 126.7
     - 4.7
     - -0.60
   * - WASP-189b 100 G
     - -0.92
     - -1.57
     - -1.31
     - -0.77
     - -0.47
     - -0.28
     - 132.9
     - 5.0
     - -0.44
   * - drag t4a2
     - -1.06
     - -1.75
     - -1.41
     - -1.00
     - -0.74
     - -0.51
     - 135.4
     - 4.8
     - -0.32
   * - drag t4a1
     - -1.27
     - -1.92
     - -1.67
     - -1.29
     - -0.99
     - -0.79
     - 138.2
     - 4.3
     - -0.28
   * - drag t5a05
     - -5.57
     - -5.32
     - -5.59
     - -5.32
     - -5.10
     - -5.04
     - 163.0
     - 0.7
     - -0.46
   * - WASP-76b 30 G
     - -4.08
     - -3.97
     - -4.25
     - -4.23
     - -4.16
     - -4.06
     - 178.6
     - 0.6
     - +0.08
   * - drag t5a0 (uniform)
     - -6.74
     - -6.20
     - -6.61
     - -7.21
     - -7.43
     - -7.44
     - 265.5
     - 0.07
     - +0.69
   * - hydro, 130 rot
     - -7.52
     - -7.04
     - -7.31
     - -7.95
     - -8.17
     - -8.17
     - 274.9
     - 0.11
     - +0.65

The other runs rank below these. The 30 G analogues of WASP-178b and WASP-189b give chi\ :sup:`2`\ :sub:`ref`
218 and 230. The KELT-20b hydro gives 268 to 275 at any [M/H]. The analogue hydro runs give 243 to 343.

What the shifts say:

- **Undamped flows have the wrong pattern.** In the hydro, 30 G and uniform-drag runs the whole species set is
  blue-shifted by 4 to 10 km/s. Mg and Fe strong are among the bluest lines, and a is 0.6 or less. Mg alone is
  off by +13 to +28 sigma and Fe strong by +6 to +15 sigma.
- **Damped flows have the right sign but too small a spread.** In MHD 100 G, the tau\ :sub:`0` = 10\ :sup:`4` s
  arms and t5a1/t5a2, the weak and deep species are the bluest and Mg and Fe strong sit near rest. But the largest
  spread over the six species is 1.1 to 1.9 km/s, against 6.4 km/s observed, so a = 1.8 (t5a1) to 4.8. Fe weak is
  still 4 (t5a1) to 10 sigma too slow and V 3 to 7.5 sigma. Even with a free amplitude, chi\ :sup:`2` stays at 34 or more for
  six points.
- **Drag fit.** For tau\ :sub:`0` = 10\ :sup:`5` s, chi\ :sup:`2`\ :sub:`ref` falls from 266 at alpha = 0 to 163,
  108, 105 and 104 at alpha = 0.5, 1, 1.5 and 2. It is flat above alpha = 1. A bilinear fit over
  log tau\ :sub:`0` = 4 to 5 and alpha = 1 to 2 has its minimum at the corner (10\ :sup:`5` s, 2), at the edge of
  the grid. A drag that is stronger at 10\ :sup:`-3` bar (tau\ :sub:`0` = 10\ :sup:`4` s) is worse by about 30.
- **Super-solar metallicity does not help.** In the damped runs it moves every shift toward rest and raises
  chi\ :sup:`2`\ :sub:`ref`: t5a2 by 2.7 at +0.5 and 11.4 at +1.0, MHD by 12.4 and 27.0. In the hydro run it lowers
  chi\ :sup:`2`\ :sub:`ref` by at most 7, to 268.
- **The young MHD dumps fit better.** The MHD 100 G fit worsens from 117.6 at 101 rotations to 126.7 at
  106 rotations as the winds keep decaying.

.. figure:: figures/kelt20b/kelt20b_drag_contrast.png
   :alt: drag time vs pressure for the six arms, and the Fe weak minus Fe strong contrast of every run
   :width: 100%

   (a) Imposed drag time of the six arms, tau = tau\ :sub:`0` (p/10\ :sup:`-3` bar)\ :sup:`alpha` for
   p < 10\ :sup:`-2` bar (commit 4b7bcb0e5; dotted: one rotation). (b) Fe weak - Fe strong v\ :sub:`sys` of each run
   (pRT templates; blue hydro, red MHD, orange imposed drag) against De Lia+26, -5.18 +- 0.76 km/s (dashed, grey
   band). No run goes below -1 km/s.

**The same-species contrast is the main miss.** Every hydro and weak-field run gives Fe weak - Fe strong between
-0.13 and +1.52 km/s, and every damped run between -0.16 and -0.99 km/s. The most negative values are -0.99 (t5a1) and
-0.78 (t5a2), so every run misses the observed -5.18 +- 0.76 by at least 5.5 sigma. The two
line sets do probe different layers: the velocity-pressure calibration of the CCF peak (:doc:`prt_postprocessing`) puts
Fe weak 0.7 dex deeper than Fe strong in the hydro run (log p = -3.85 and -4.52), 1.1 dex in MHD 100 G (-3.89 and
-4.95) and 0.6 dex in t5a2 (-3.74 and -4.33), against 1.0 dex in De Lia+26 (-3.2 and -4.2). The small contrast is
therefore a result of the model winds seen through the CCF, not of the two sets probing the same pressure.

*Correction (December 2026):* an earlier version explained the small contrast by contribution functions of the weak
and strong lines that overlap over 2 dex. That argument is withdrawn. The CCF peak, not the classical contribution
function, sets the measured shift, and the quoted range had not been computed separately for the two line sets.

Conclusion
----------

Only damped flows reproduce the sign of the observed pattern: Mg and Fe strong near rest, the weak and deep
species blue-shifted. None reproduces its size. The best run, the imposed drag t5a2 (tau = 10\ :sup:`5` s at
10\ :sup:`-3` bar, falling as p\ :sup:`2`), has chi\ :sup:`2`\ :sub:`ref`/N = 17 and a model spread 2.7 times too
small. Its Fe weak - Fe strong contrast is -0.78 km/s against the observed -5.2 km/s. The 100 G MHD run ranks just
behind it and damps all levels, including 10\ :sup:`-3` bar. Going beyond the drag grid (alpha > 2 or
tau\ :sub:`0` > 10\ :sup:`5` s) is estimated to lower chi\ :sup:`2` by at most a few, judged from how little it
changes between alpha = 1 and 2. It cannot reach the Fe contrast, which
no arm pushes beyond -1 km/s.

Possible non-dynamical contributors were not tested: a different weak/strong mask threshold in the paper, noise or
systematics in the Fe weak detection (S/N about 6), and non-LTE or photoionisation, which would change which Fe
lines form high.

Caveats
-------

- One dump per run and time. The model maps have no noise, no Rossiter-McLaughlin residual and no telluric
  residual.
- K\ :sub:`p` is fitted in the 2-D Gaussian; the paper fits K\ :sub:`p` per species. The model K\ :sub:`p` lies at
  162 to 168 km/s (163 to 167 km/s refitted for the hydro, MHD and t5a2 maps on :doc:`prt_postprocessing`) and the observed at 145 to 172 km/s.
- Chemistry: Saha neutral fractions with the run's electron density, local condensation, solar abundances, the
  cut above 10\ :sup:`-6` bar, Kurucz lines only, no photoionisation, no non-LTE. The templates are static
  isothermal (2250 K).
- The MHD run is young (1 to 6 rotations of field in these dumps) and still decaying. The drag is imposed Rayleigh
  drag, not MHD. Only one mass (1.0 M\ :sub:`J`) and one p\ :sub:`0`, p\ :sub:`top` were tried.
- The analogue planets have their own atmospheres (T\ :sub:`eq`, gravity); only the transit geometry is KELT-20b's.
- [M/H] is applied in post-processing only: X and Y are not reduced, the templates stay solar, and the dynamics
  are those of the solar run.
