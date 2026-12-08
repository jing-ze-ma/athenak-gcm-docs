fe3d vs gCMCRT: the 3-D transport
==================================

The transit spectra of :doc:`prt_postprocessing` come from our own 3-D ray tracer ``fe3d``. The line list,
partition functions and continuum of fe3d are bounded against petitRADTRANS on :doc:`fe3d_vs_prt`. This page
checks the 3-D part of fe3d: the slant rays through the terminator, the per-cell Doppler shift from winds and
rotation, the phase-resolved exposures with the stellar disc, and the split into morning and evening limbs.
Both codes get the *same* per-cell opacity, so any difference comes from the 3-D transport alone.

**Answer.** fe3d's 3-D transport agrees with the independent public code gCMCRT.

- The K\ :sub:`p`-marginalised v\ :sub:`sys` differs by **-0.04 to +0.02 km/s** (gCMCRT - fe3d) for Fe (all,
  strong, weak), V, Mg, Ca and Cr (all, strong).
- The De Lia+26 1-sigma errors are 0.37-2.8 km/s, so the difference is at most **0.12 sigma** for every species
  (largest: Mg, 0.043 km/s against 0.37 km/s). It is 10-100 times below the model-observation gaps of
  :doc:`kelt20b`.
- Cr weak has no CCF peak in either code within the spectral windows used (see the table).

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

Per-species result
------------------

KELT-20b hydro, 130 rotations, pRT 2250 K templates, windows only. The sigma column gives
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
     - -8.04
     - -8.352
     - -8.380
     - **-0.029**
     - -
     - -6.838 / -6.864
     - -9.683 / -9.703
     - 164.4 / 164.6
     - 1.000
   * - Fe strong
     - -8.27
     - -8.445
     - -8.475
     - **-0.030**
     - 0.05 (0.60)
     - -6.951 / -6.979
     - -9.803 / -9.823
     - 164.5 / 164.6
     - 1.000
   * - Fe weak
     - -7.54
     - -7.768
     - -7.751
     - **+0.018**
     - 0.04 (0.46)
     - -6.077 / -6.086
     - -9.066 / -9.079
     - 164.3 / 164.5
     - 1.000
   * - V
     - -7.24
     - -7.613
     - -7.615
     - **-0.002**
     - 0.004 (0.54)
     - -5.918 / -5.930
     - -9.205 / -9.197
     - 163.3 / 163.3
     - 0.994
   * - Mg
     - -8.26
     - -8.334
     - -8.376
     - **-0.043**
     - 0.12 (0.37)
     - -6.839 / -6.873
     - -9.734 / -9.769
     - 164.9 / 165.0
     - 1.002
   * - Ca
     - -7.43
     - -7.446
     - -7.456
     - **-0.010**
     - 0.01 (0.94)
     - -5.635 / -5.652
     - -9.045 / -9.044
     - 162.9 / 163.0
     - 0.996
   * - Cr (all)
     - -7.89
     - -8.545
     - -8.573
     - **-0.028**
     - -
     - -7.085 / -7.095
     - -9.943 / -9.969
     - 164.8 / 164.7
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
- **Line shapes.** The rms of the spectrum difference is 0.2-0.5 % of the line peak.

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
   their difference. Strong-line depths agree to 0.994-1.002. A small step at +-45 km/s from a strong line is
   fe3d's fixed wing window (see Caveats).

Caveats
-------

- **Small common blueshift.** gCMCRT is about 0.03 km/s bluer than fe3d for Fe, Mg and Cr, in both limbs. A
  second packet seed shows this is systematic, not noise, but it is tiny. **The cause was not tested.**
  Candidates:

  - gCMCRT's log-log interpolation of the opacity in wavelength for the Doppler shift;
  - its piecewise-constant cells against fe3d's linear radial interpolation;
  - the 3-degree regrid of the C32 cubed sphere.

- **fe3d wing window.** fe3d computes each line's Lorentz wings within a fixed +-45 km/s window around the
  *rest-frame* line centre, and only the profile inside the window is Doppler-shifted. For strong lines this
  leaves a step of about 5 % of the line peak at +-45 km/s, which gCMCRT, with its per-cell shifted opacity,
  does not have. The CCF hipass suppresses it, and it does not move v\ :sub:`sys` at the level of this
  comparison. A Doppler-shifted or wider window would remove it.

- **gCMCRT and inclined views.** In gCMCRT's wind projection, the terms in cos(view theta) have the opposite
  sign to its own ray geometry when the theta index runs from +z. They are consistent with GCM data ordered from
  south to north. This does not matter at the edge-on view used here (view theta = 90 degrees) and would matter
  only for inclined views. **(From reading the code; not tested.)**

- **Shared assumptions.** Both codes share these geometry choices: the line of sight in the orbital plane, a
  uniform stellar disc, no refraction, no scattering, the 10\ :sup:`-6` bar species cut and the same annulus
  bottom.

- **Scope.** One hydro dump (130 rotations) and spectral windows only. The MHD dumps were not run. Line-list and
  chemistry differences are excluded by construction; they are covered on :doc:`fe3d_vs_prt`.
