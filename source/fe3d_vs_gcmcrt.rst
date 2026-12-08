fe3d vs gCMCRT: the 3-D transport
==================================

The transit spectra of :doc:`prt_postprocessing` come from our own 3-D ray tracer ``fe3d``. The line list,
partition functions and continuum of fe3d are bounded against petitRADTRANS on :doc:`fe3d_vs_prt`. This page
checks the 3-D part of fe3d: the slant rays through the terminator, the per-cell Doppler shift from winds and
rotation, the phase-resolved exposures with the stellar disc, and the split into morning and evening limbs.
Both codes get the *same* per-cell opacity, so any difference comes from the 3-D transport alone.

**Answer.** fe3d's 3-D transport agrees with the independent public code gCMCRT, on the KELT-20b hydro dump
(130 rotations) and on the MHD 100 G dump (106 rotations).

- **Hydro.** The K\ :sub:`p`-marginalised v\ :sub:`sys` differs by **-0.036 to +0.021 km/s** (gCMCRT - fe3d) for
  Fe (all, strong, weak), V, Mg, Ca and Cr (all, strong). That is at most **0.10 sigma** of the De Lia+26 1-sigma
  errors (0.37-2.8 km/s); the largest is Mg, 0.036 km/s against 0.37 km/s. It is 10-100 times below the
  model-observation gaps of :doc:`kelt20b`.
- **MHD 100 G.** The differences are -0.034 to +0.031 km/s, at most **0.06 sigma**.
- **Weak subsets.** Cr weak (hydro), and Fe weak and Cr weak (MHD), have no CCF peak in either code within the
  spectral windows used (see the tables).
- **fe3d fix.** The comparison found one artefact in fe3d, the line-wing window. It is now fixed (see
  :ref:`gcmcrt-wingfix`) and the tables use the fixed fe3d. The fix moves the production v\ :sub:`sys` by less than
  0.01 km/s, so the KELT-20b RV table and Fig. 8 analogue are unchanged.

The reference code
------------------

gCMCRT (Lee et al. 2022, ApJ 929, 180) is a public GPU Monte Carlo radiative-transfer code for GCM output
(`github.com/ELeeAstro/gCMCRT <https://github.com/ELeeAstro/gCMCRT>`_, main c2180f9, AGPL-3.0). It was used
internally, and nothing is redistributed.

- **Mode** ``3D_sph_trans_hi``. Packets are sampled on the planet annulus and ray-traced exactly through a
  spherical (r, theta, phi) grid.
- **Doppler shift.** gCMCRT computes the per-cell line-of-sight velocity itself (winds plus solid-body
  rotation). It applies the shift by interpolating a rest-frame opacity table in wavelength.
- **Output.** One transmission value per wavelength and viewing phase.

Two small local patches (+40 lines; the transport is untouched):

1. **Stellar disc and limbs.**

   - A stellar-disc mask for the packet start. The planet centre is at x = a/R\ :sub:`*` sin 2 pi phi,
     y = b cos 2 pi phi on a uniform disc, as in fe3d.
   - A separate sum over the morning limb.
   - OpenMP on the CPU loops for the Doppler shift and the opacity set (same arithmetic per cell).

2. **Common random numbers.** The same Latin-hypercube packet set is used for every wavelength and phase.
   This reduces variance: without it the per-pixel Monte Carlo noise was about 50 % of a weak line.

Method
------

**Atmosphere.** The KELT-20b 1.0 M\ :sub:`J` hydro dump 00260 (130 rotations), the run of the RV table, read by
fe3d's own loader. That covers the EOS inversion, the Saha neutral fractions with the run's n\ :sub:`e`, local
condensation and the 10\ :sup:`-6` bar species cut.

**Grid for gCMCRT.**

- A 3-degree latitude-longitude grid (120 x 60) times the dump's own radial faces, 77 layers from about 1 bar
  (fe3d's annulus bottom) to 3 cells above the highest p >= 10\ :sup:`-6` bar cell.
- Each lat-lon cell takes the nearest cubed-sphere column, with values at the radial cell centre.

**Opacity.**

- Per cell, the opacity is fe3d's own line extinction: the same deposit arithmetic at v = 0 (thermal Gaussian
  plus radiative and van der Waals Lorentz wings) plus fe3d's continuum.
- It is written into gCMCRT's line-by-line table.
- Check: the per-cell extinction against fe3d's ray integration agrees to 4.5e-16 relative (200 random cells).

**Winds.** The planet-frame velocity without rotation is given to gCMCRT, which adds the rotation with the
run's omega = 2.093263e-5 s\ :sup:`-1`. The view angles match fe3d's observer direction in the orbital plane.
Check against fe3d's stored velocities: 0.06 cm/s.

**Spectra.**

- 29 MAROON-X exposures from T1 to T4, R = 10\ :sup:`6`, no scattering and no limb darkening (as in fe3d).
- 2.5x10\ :sup:`5` packets per wavelength and phase.
- Spectral windows: the 1320-pixel windows with the most CCF information. That is 4 for Fe, 3 for V, 2 for Mg,
  2 for Ca and 2 for Cr (for Fe and Cr, half from the strong and half from the weak mask).

**Analysis.** The production analysis functions are used unchanged, with the same baseline removal for both
codes:

- hipass, the 3.53 km/s line-spread function, and the CCF with the production pRT 2250 K templates;
- the strong/weak masks at 0.3 of the template maximum, +-4 FWHM;
- the K\ :sub:`p`-v\ :sub:`sys` map and the K\ :sub:`p`-marginalised posterior mean of v\ :sub:`sys`.

The values below are for the windows. The production full-range fe3d values are listed for reference.

Validation of the setup
-----------------------

- **Patches and threads.** The patched and upstream gCMCRT binaries, and runs on 1 and 18 threads, agree to
  3e-16 relative. They are not bitwise identical because of the GPU atomic-add order.
- **Uniform wind.** A uniform Cartesian wind V = (5, 3, 2) km/s, rotation off, shifts a line by -5.472 /
  -5.001 / -4.350 km/s at phase -0.03 / 0 / +0.03, against the expected -V.n = -5.474 / -5.000 / -4.349 km/s.
  This means 0.002 km/s or better; gCMCRT's wind mapping and signs match ours.
- **Monte Carlo noise.** A second packet seed moves the difference by 0.006-0.008 km/s (Fe window). Strong-line
  amplitudes gCMCRT/fe3d are 0.994-1.002 per phase.

Per-species result: hydro
-------------------------

KELT-20b hydro, 130 rotations, pRT 2250 K templates, windows only, fixed fe3d. The sigma column gives
\|gCMCRT - fe3d\| / sigma(De Lia+26 Table 1), with the 1-sigma error in brackets.

.. list-table::
   :header-rows: 1
   :widths: 11 9 9 9 10 11 14 14 11 8

   * - species
     - fe3d full range [km/s]
     - fe3d windows
     - gCMCRT windows
     - **gCMCRT - fe3d**
     - / sigma (sigma)
     - morning fe3d / gCMCRT
     - evening fe3d / gCMCRT
     - <K\ :sub:`p`> fe3d / gCMCRT
     - line depth G/F
   * - Fe (all)
     - -8.05
     - -8.353
     - -8.380
     - **-0.027**
     - -
     - -6.842 / -6.864
     - -9.685 / -9.703
     - 164.4 / 164.6
     - 1.000
   * - Fe strong
     - -8.27
     - -8.446
     - -8.475
     - **-0.029**
     - 0.05 (0.60)
     - -6.952 / -6.979
     - -9.803 / -9.823
     - 164.5 / 164.6
     - 1.000
   * - Fe weak
     - -7.54
     - -7.772
     - -7.751
     - **+0.021**
     - 0.05 (0.46)
     - -6.074 / -6.086
     - -9.075 / -9.079
     - 164.3 / 164.5
     - 1.000
   * - V
     - -7.24
     - -7.613
     - -7.615
     - **-0.002**
     - 0.004 (0.54)
     - -5.918 / -5.930
     - -9.207 / -9.197
     - 163.2 / 163.3
     - 0.994
   * - Mg
     - -8.27
     - -8.340
     - -8.376
     - **-0.036**
     - 0.10 (0.37)
     - -6.841 / -6.873
     - -9.744 / -9.769
     - 164.9 / 165.0
     - 1.002
   * - Ca
     - -7.43
     - -7.448
     - -7.456
     - **-0.008**
     - 0.01 (0.94)
     - -5.635 / -5.652
     - -9.047 / -9.044
     - 162.9 / 163.0
     - 0.996
   * - Cr (all)
     - -7.89
     - -8.549
     - -8.573
     - **-0.023**
     - -
     - -7.081 / -7.095
     - -9.951 / -9.969
     - 164.6 / 164.7
     - 1.000
   * - Cr strong
     - -8.12
     - -8.634
     - -8.658
     - **-0.023**
     - 0.01 (2.8)
     - -7.140 / -7.154
     - -10.078 / -10.095
     - 164.5 / 164.6
     - 1.000
   * - Cr weak
     - -6.94
     - no peak
     - no peak
     - -
     - (1.91)
     -
     -
     -
     -

Notes on the table:

- **Cr weak.** The two Cr windows hold only 6 % of the weak-line CCF information. Both codes give the same
  spurious peak (+22.99 km/s), so this is a non-detection in the windows, not a code difference.
- **Limbs.** Morning and evening agree to 0.01-0.04 km/s. The evening-minus-morning asymmetry is -2.8 to
  -3.4 km/s in both codes, the same to 0.03 km/s.
- **K**\ :sub:`p`. <K\ :sub:`p`> agrees to 0.2 km/s.
- **Line shapes.** With the fixed fe3d the rms of the spectrum difference is 0.1 % of the line peak (0.2-0.5 %
  before the fix).

.. figure:: figures/fe3d_vs_gcmcrt/dvsys.png
   :alt: v_sys gCMCRT minus fe3d per species for both limbs, morning and evening
   :width: 90%

   v\ :sub:`sys`\ (gCMCRT) - v\ :sub:`sys`\ (fe3d) per species and subset, for both limbs together and for
   the morning and evening limbs. KELT-20b hydro, 130 rotations, spectral windows, production pRT templates.
   Read: every difference is within -0.04 to +0.02 km/s.

.. figure:: figures/fe3d_vs_gcmcrt/ccf_vs_phase.png
   :alt: per-exposure CCF centre against orbital phase for fe3d and gCMCRT and their difference
   :width: 100%

   CCF centre of each of the 29 exposures against orbital phase: fe3d (lines) and gCMCRT (dots), for both limbs,
   the morning and the evening limb. The bottom row shows the difference. Read: the codes agree to 0.055 km/s
   or better in transit. The only exceptions are the two outermost, nearly off-disc exposures of one limb, which
   differ by up to 0.17 km/s.

.. figure:: figures/fe3d_vs_gcmcrt/kpvsys_Fe.png
   :alt: Fe Kp-vsys maps of fe3d, gCMCRT and their difference
   :width: 100%

   Fe K\ :sub:`p`-v\ :sub:`sys` maps: fe3d, gCMCRT and the difference. The peak of the difference map is 0.5 %
   of the map peak.

.. figure:: figures/fe3d_vs_gcmcrt/spec_mid.png
   :alt: mid-transit excess spectra of fe3d and gCMCRT around each species' strongest window line
   :width: 100%

   Mid-transit excess transit depth around the strongest window line of each species, fe3d and gCMCRT, and
   their difference (fixed fe3d). Strong-line depths agree to 0.994-1.002; the difference has no steps at
   +-45 km/s from the line centres (:ref:`gcmcrt-wingfix`).

Per-species result: MHD 100 G
-----------------------------

The same comparison on the KELT-20b 1.0 M\ :sub:`J` MHD 100 G dump 00197 (106 rotations, about 6 MHD rotations
after the field was switched on). It uses the same windows, the 29 phases and the common-random-number packets, with
the fixed fe3d on both sides. The gCMCRT grid has 87 layers.

.. list-table::
   :header-rows: 1
   :widths: 11 9 9 9 10 11 14 14 11 8

   * - species
     - fe3d full range [km/s]
     - fe3d windows
     - gCMCRT windows
     - **gCMCRT - fe3d**
     - / sigma (sigma)
     - morning fe3d / gCMCRT
     - evening fe3d / gCMCRT
     - <K\ :sub:`p`> fe3d / gCMCRT
     - line depth G/F
   * - Fe (all)
     - -0.64
     - -0.391
     - -0.405
     - **-0.013**
     - -
     - +1.005 / +1.010
     - -1.712 / -1.724
     - 167.0 / 167.1
     - 1.014
   * - Fe strong
     - -0.49
     - -0.336
     - -0.348
     - **-0.012**
     - 0.02 (0.60)
     - +1.076 / +1.081
     - -1.673 / -1.684
     - 167.0 / 167.1
     - 1.014
   * - Fe weak
     - -1.11
     - no peak
     - no peak
     - -
     - (0.46)
     -
     -
     -
     -
   * - V
     - -1.68
     - -1.132
     - -1.101
     - **+0.031**
     - 0.06 (0.54)
     - +0.089 / +0.150
     - -2.350 / -2.335
     - 167.6 / 168.3
     - 1.026
   * - Mg
     - -0.35
     - -0.315
     - -0.324
     - **-0.008**
     - 0.02 (0.37)
     - +1.112 / +1.116
     - -1.666 / -1.671
     - 167.0 / 167.1
     - 1.012
   * - Ca
     - -1.46
     - -1.391
     - -1.425
     - **-0.034**
     - 0.04 (0.94)
     - -0.178 / -0.175
     - -2.586 / -2.640
     - 166.1 / 166.2
     - 0.996
   * - Cr (all)
     - -0.93
     - -0.358
     - -0.366
     - **-0.008**
     - -
     - +1.013 / +1.017
     - -1.671 / -1.679
     - 167.6 / 167.7
     - 1.018
   * - Cr strong
     - -0.80
     - -0.378
     - -0.386
     - **-0.008**
     - 0.003 (2.8)
     - +1.007 / +1.012
     - -1.682 / -1.690
     - 167.5 / 167.7
     - 1.018
   * - Cr weak
     - -1.66
     - no peak
     - no peak
     - -
     - (1.91)
     -
     -
     -
     -

Notes on the table:

- **v**\ :sub:`sys`. The differences are -0.034 to +0.031 km/s, at most 0.06 sigma of De Lia+26.
- **Limbs.** Morning and evening agree to 0.06 km/s or better; the largest differences are V morning +0.06 and
  Ca evening -0.05 km/s. The evening-minus-morning asymmetry is -2.4 to -2.8 km/s in both codes.
- **K**\ :sub:`p`. <K\ :sub:`p`> agrees to 0.2 km/s, except V at 0.7 km/s.
- **Fe weak and Cr weak.** Neither code finds a CCF peak in the windows; both give spurious maxima at +27 and
  +28 km/s. The windows were chosen on the hydro dump and hold little weak-line information, and the MHD weak lines
  are weaker. This is not a code difference.
- **Open point: line depths.** gCMCRT's lines are 1-3 % deeper than fe3d's on the MHD dump, against 0.6 % or better
  on the hydro dump. The cause was not tested. Candidates are the 3-degree latitude-longitude regrid and gCMCRT's
  piecewise-constant cells, which may matter more for the sharper structure of the MHD atmosphere. The
  v\ :sub:`sys` agreement above is not affected at the quoted level.

.. figure:: figures/fe3d_vs_gcmcrt_mhd/dvsys.png
   :alt: v_sys gCMCRT minus fe3d per species, MHD 100 G
   :width: 100%

   v\ :sub:`sys`\ (gCMCRT) - v\ :sub:`sys`\ (fe3d) per species and subset, both limbs, morning and evening. KELT-20b
   MHD 100 G, 106 rotations, spectral windows, production pRT templates, fixed fe3d.

.. figure:: figures/fe3d_vs_gcmcrt_mhd/ccf_vs_phase.png
   :alt: per-exposure CCF centre against phase, MHD 100 G
   :width: 100%

   CCF centre of each of the 29 exposures against orbital phase, fe3d (lines) and gCMCRT (dots), and the
   difference (bottom row). KELT-20b MHD 100 G, 106 rotations.

.. figure:: figures/fe3d_vs_gcmcrt_mhd/kpvsys_Fe.png
   :alt: Fe Kp-vsys maps, MHD 100 G
   :width: 100%

   Fe K\ :sub:`p`-v\ :sub:`sys` maps, fe3d, gCMCRT and the difference. KELT-20b MHD 100 G, 106 rotations.

.. figure:: figures/fe3d_vs_gcmcrt_mhd/spec_mid.png
   :alt: mid-transit excess spectra, MHD 100 G
   :width: 100%

   Mid-transit excess transit depth around the strongest window line of each species, fe3d and gCMCRT, and
   their difference. KELT-20b MHD 100 G, 106 rotations. gCMCRT's lines are 1-3 % deeper here.

.. _gcmcrt-wingfix:

The fe3d wing-window fix
------------------------

**The artefact.** fe3d computed each line's Lorentz wings inside a fixed window of +-45 km/s (+-150 pixels) around
the *rest-frame* line centre, and only the profile inside the window was Doppler-shifted. This left a step of about
5 % of a strong line's peak at +-45 km/s, which gCMCRT, with its per-cell shifted opacity, does not have.

**The fix.**

- The velocity grid is now +-320 pixels.
- The Lorentz wings are cut at +-45 km/s (+-150 pixels) around the *Doppler-shifted* line centre, in both the CPU
  and the GPU code. At v = 0 the result is identical to before.
- The gCMCRT input uses the same cut per cell.

**Effect.**

- The steps are gone, and the rms of the gCMCRT - fe3d spectrum difference drops from 0.2-0.5 % to 0.1 % of the
  line peak.
- The production v\ :sub:`sys` (pRT templates, K\ :sub:`p`-marginalised, full 480-930 nm range) moves by less
  than 0.01 km/s for every species:

  - hydro 130 rotations: at most 0.005 km/s, except Cr weak -0.0075 km/s;
  - MHD 106 rotations: at most 0.0007 km/s, except Cr weak -0.0036 km/s.

  The KELT-20b RV table and the Fig. 8 analogue on :doc:`kelt20b` were therefore not regenerated.
- The window-only fe3d v\ :sub:`sys` moved by at most 0.006 km/s.
- Before the fix, the hydro differences were: Fe -0.029, Fe strong -0.030, Fe weak +0.018, V -0.002, Mg -0.043,
  Ca -0.010, Cr -0.028 and Cr strong -0.023 km/s.

Caveats
-------

- **Small common blueshift.** gCMCRT is about 0.03 km/s bluer than fe3d for Fe, Mg and Cr, in both limbs. A
  second packet seed shows this is systematic, not noise, but it is tiny. **The cause was not tested.**
  Candidates:

  - gCMCRT's log-log interpolation of the opacity in wavelength for the Doppler shift;
  - its piecewise-constant cells against fe3d's linear radial interpolation;
  - the 3-degree regrid of the C32 cubed sphere.

- **gCMCRT and inclined views.** In gCMCRT's wind projection, the terms in cos(view theta) have the opposite
  sign to its own ray geometry when the theta index runs from +z. They are consistent with GCM data ordered from
  south to north. This does not matter at the edge-on view used here (view theta = 90 degrees) and would matter
  only for inclined views. **(From reading the code; not tested.)**

- **Shared assumptions.** Both codes share these geometry choices: the line of sight in the orbital plane, a
  uniform stellar disc, no refraction, no scattering, the 10\ :sup:`-6` bar species cut and the same annulus
  bottom.

- **Scope.** Two dumps (hydro 130 rotations, MHD 100 G 106 rotations) and spectral windows only. Line-list and
  chemistry differences are excluded by construction; they are covered on :doc:`fe3d_vs_prt`.
