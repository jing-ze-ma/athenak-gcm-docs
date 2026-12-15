Post-processing with petitRADTRANS
==================================

This page explains how the KELT-20b synthetic transits of :doc:`kelt20b` were made from the ``deep_hot_jupiter_rt``
dumps. Two codes are involved, and they do different jobs:

- **The 3-D spectra** come from our own line-by-line ray tracer (``fe3d``, with its GPU port ``fe3d_gpu``). It
  traces rays through each dump with the Kurucz ``gfall`` line lists of the neutral species. It does not call
  petitRADTRANS at run time.
- **petitRADTRANS 3.4.0** (pRT) is used for the cross-correlation templates and for a 1-D velocity-pressure
  calibration. The comparison with De Lia et al. (2026) uses only the templates; the calibration, which yields
  probed pressures, is not part of it.

A step-by-step walk through the whole chain, with flowcharts, is on :doc:`line_rv_pipeline`.

The post-processing code lives outside AthenaK. Its files are named below by their file name. The numbers on
this page were checked against that code unless they are marked **(unverified)**.

Which code does what
--------------------

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * - quantity
     - 3-D synthetic spectra (``fe3d``)
     - templates and 1-D calibration (pRT 3.4.0)
   * - atmosphere
     - the 3-D dump: rho, internal energy and velocity per cell; T and p from the run's EOS table
     - 1-D, 200 layers, 10\ :sup:`-10` to 100 bar; isothermal 2250 K for the templates
   * - line opacity
     - every Kurucz ``gfall`` line of Fe I, V I, Cr I, Ca I or Mg I (one species per pass) between 480 and 930 nm
       (vacuum): exact thermal Gaussian core per sample, radiative and van der Waals Lorentz wings, lower-level
       energy dependence on a 0.05 eV grid (``fe_core.py``, ``fe3d.py``)
     - pRT line-by-line cross sections (Kurucz, R = 10\ :sup:`6`) of 56Fe, 51V, 52Cr, 24Mg and 40Ca, cropped to
       0.469-0.941 micron; pRT clamps T above 4000 K and p below 10\ :sup:`-6` bar to its grid edges
   * - neutral fraction
     - Saha for the species with the run's electron density, read from a composition table built from AthenaK's
       ``EOSCompositionModel`` at the run's X and Y (``comptab.cpp``); partition functions from Kurucz level sums
     - own equilibrium solver (``chem.py``): Saha for H and 11 metals (singly ionised), H\ :sub:`2`
       dissociation, H\ :sup:`-`, charge balance, NIST partition functions, Asplund+09 solar. easyCHEM 2.1.0 was used
       only as a cross-check (it lacks Cr and the Mg, V and Cr ions)
   * - condensation
     - local (no rain-out): gas fraction 0.5[1 + tanh((T - T\ :sub:`c`)/0.05 T\ :sub:`c`)], with the T\ :sub:`c`(p)
       curves of the AthenaK EOS for Fe, Mg and Ca; V and Cr use the Fe slope with Lodders (2003) 50 %
       temperatures (``fe_core.fcond``)
     - none (metal molecules and condensates neglected)
   * - species cut
     - line species removed at p < 10\ :sup:`-6` bar (``pcut_bar``), the model top
     - none
   * - continuum
     - H\ :sup:`-` bound-free and free-free, Rayleigh scattering by H\ :sub:`2`, He (pRT's Rayleigh values, cached
       at 9 wavelength nodes) and H; **no CIA** (``fe_core.alpha_cont``)
     - pRT: CIA H\ :sub:`2`-H\ :sub:`2` and H\ :sub:`2`-He, H\ :sup:`-` bound-free and free-free, Rayleigh
       H\ :sub:`2` and He
   * - geometry
     - rays through the 3-D dump (below)
     - pRT transmission integral, g = 1780 cm s\ :sup:`-2` at R\ :sub:`p` = 1.735 R\ :sub:`J`, reference pressure
       10\ :sup:`-2` bar, R\ :sub:`*` = 1.561 R\ :sub:`sun`, pRT variable gravity
   * - spectral grid
     - uniform in ln lambda, step 10\ :sup:`-6` (R = 10\ :sup:`6`, 0.2998 km/s per pixel)
     - pRT native line-by-line grid (also 10\ :sup:`-6` in ln nu); the template is resampled onto the ``fe3d`` grid
       from 480 nm, 661 399 pixels

Dumps used
----------

All dumps are binary ``hydro_w`` or ``mhd_w_bcc`` outputs. The rotation is t omega/2 pi, with omega the run's
``problem/omega``.

.. list-table::
   :header-rows: 1
   :widths: 34 30 36

   * - run
     - dump number
     - rotation
   * - KELT-20b 1.0 M\ :sub:`J` hydro
     - 00200, 00260
     - 100.0, 130.0
   * - KELT-20b 1.0 M\ :sub:`J` MHD 100 G
     - 00187, 00189, 00191, 00193, 00195, 00197
     - 101, 102, 103, 104, 105, 106
   * - KELT-20b drag arms t5a0, t5a05, t5a1, t5a2, t4a1, t4a2
     - 00280 (and 00270 for t5a2)
     - 140.0 (135.0)
   * - WASP-178b hydro / 30 G
     - 00185 / 00268
     - 92.5 / about 132
   * - WASP-189b hydro / 30 G / 100 G (cap 5e6) / 100 G (cap 1e7)
     - 00218 / 00290 / 00272 / 00254
     - about 109 / 143 / 134 / 126
   * - TOI-1518b hydro / 1 G / 20 G
     - 00382 / 00408 / 00516
     - 191 / 203 / 257
   * - WASP-76b hydro / 30 G
     - 00611 / 00867
     - 305 / 433

The analogue planets are traced with the KELT-20b transit geometry. Their dump rotations are those of the
pipeline notes **(unverified)**; the KELT-20b rotations come from the dump headers.

Reading the dump and tracing rays
---------------------------------

``fe3d.load`` reads one dump:

- **Thermodynamics.** T and p come from (rho, e) through the run's EOS table, the same 1x composition and flags
  as the run's in-code table. Number densities of the line species, H, H\ :sub:`2`, He and electrons come from
  the composition table.
- **Depth range.** Only cells from one cell below the shallowest column's 1-bar level outward are traced.
- **Velocity.** The radial velocity and the contravariant tangential components of the dump are turned into a
  Cartesian vector with the cubed-sphere unit vectors: V = v\ :sub:`r` **r** + v\ :sup:`xi` **e**\ :sub:`xi` +
  v\ :sup:`eta` **e**\ :sub:`eta`. The solid-body rotation omega **z** x **r** is added, so the Doppler shift
  includes both winds and rotation.

``fe3d.one_phase`` computes one exposure:

- **Orbital phase.** At phase phi the observer direction in the planet frame is (cos 2 pi phi, -sin 2 pi phi, 0).
  The planet is tidally locked, with the substellar point on -x of the mesh. The planet centre sits at
  (a/R\ :sub:`*` sin 2 pi phi, b cos 2 pi phi) on the sky relative to the star centre, in stellar radii.
- **Rays.** Rays are cast on a polar grid around the planet: position angles every 2 degrees and two impact
  parameters per radial cell. Rays that miss the stellar disc are skipped. The disc is uniform, since no limb
  darkening was set for KELT-20b.
- **Sampling.** Along each ray the path is sampled every 5 x 10\ :sup:`7` cm. Each sample takes the nearest
  column by direction (KD-tree on the unit vectors) and is interpolated linearly in radius.
- **Doppler shift.** Each sample's line profile is shifted by its line-of-sight velocity v = -V . n\ :sub:`obs`
  (planet rest frame, + = redshift). The out-of-orbital-plane component of V is not used, which treats the orbit
  as edge-on for the velocity projection **(simplification)**.
- **Spectrum.** Each ray adds exp(-tau\ :sub:`c`)(1 - exp(-tau\ :sub:`line`)) x (ray area) to the excess
  absorption, separately for the morning and evening limbs. The sum is normalised by pi R\ :sub:`*`\ :sup:`2`.

The exposures are 29 phases equally spaced between first and fourth contact, as in the paper. The transit
geometry is R\ :sub:`*` = 1.561 R\ :sub:`sun`, R\ :sub:`p` = 1.735 R\ :sub:`J`, a/R\ :sub:`*` = 7.466, b = 0.504 and
P = 3.47410042 d. K\ :sub:`p0` = 2 pi a/P sqrt(1 - (b/a)\ :sup:`2`) = 169.3 km/s. The spectra carry no noise, no
stellar lines, no Rossiter-McLaughlin effect and no telluric residuals. The GPU path gives bitwise the same
spectra as the CPU path **(unverified here; from the pipeline notes)**.

Cross-correlation and velocities
--------------------------------

``ana.py`` and ``rvload.py`` turn the spectra into one velocity per species:

1. **Per exposure.** The excess-absorption spectrum is high-pass filtered (``fe_core.hipass``, 1001 pixels) and
   convolved with the MAROON-X line-spread function, a Gaussian of FWHM 3.53 km/s.
2. **Template.** The pRT template is the 2250 K isothermal transit depth with the species minus without it. It
   gets the same high-pass filter and line-spread function.
3. **Weak and strong subsets.** For Fe and Cr, the template pixels above 0.3 of the template maximum define the
   strong lines. The mask is widened by +-4 line-spread FWHM, and the strong template keeps only the masked
   pixels; the weak template keeps the rest. This is what the run scripts use (``DHJ_TTHR=0.3``,
   ``DHJ_TWID=4``); the code default (0.1, +-2) was not used.
4. **CCF.** CCF(v) = sum F(lambda) T(lambda/(1 + v/c)) / sum T, on lags of +-60 km/s in steps of one pixel.
5. **K**\ :sub:`p` **- v**\ :sub:`sys` **map.** Each exposure's CCF is shifted by (K\ :sub:`p0` - K\ :sub:`p`) sin 2 pi phi
   and the exposures are summed with equal weights. K\ :sub:`p` runs over K\ :sub:`p0` +- 100 km/s in 1 km/s steps,
   and v\ :sub:`sys` over -40 to +40 km/s in 0.1 km/s steps. The result is in the planet rest frame, so the
   systemic velocity is zero.
6. **v**\ :sub:`sys` **per species.** A 2-D Gaussian plus offset is fitted to the map, as in the paper, within
   +-60 km/s in K\ :sub:`p` and +-15 km/s in v\ :sub:`sys` of the map maximum (searched at abs(v) < 35 km/s).
   Its centre in v\ :sub:`sys` is the model velocity. The K\ :sub:`p`-marginalised median of the earlier tables
   agrees with it to 0.0-0.3 km/s.

Templates built with our own line list (a static 2250 K isothermal ``fe3d`` run) were used as a check. They give
the same ranking but lose the Fe weak and Cr weak peaks for the KELT-20b runs, so the results use the pRT
templates.

.. figure:: figures/prt_postprocessing/kpmaps.png
   :alt: Kp-v_sys maps of the Fe weak and Fe strong cross-correlation for KELT-20b hydro, MHD and drag runs
   :width: 100%

   K\ :sub:`p` - v\ :sub:`sys` maps (pRT templates, 29 noise-free exposures, normalised to the map maximum) for Fe
   weak (top) and Fe strong (bottom). Columns: KELT-20b 1.0 M\ :sub:`J` hydro at 130 rotations (dump 00260), MHD
   100 G at 106 rotations (00197), and drag arm t5a2 at 140 rotations (00280). Runs at commit c3ee3a77c; the drag
   arm at 4b7bcb0e5. Cross: the 2-D Gaussian centre, the v\ :sub:`sys` quoted in each panel. Dotted:
   K\ :sub:`p0` = 169.3 km/s. Dashed: De Lia+26's measured v\ :sub:`sys` (Fe weak -5.81, Fe strong -0.63 km/s).
   What to read: the hydro run puts both subsets at -7.5 to -8.2 km/s. The damped runs move both towards rest,
   but they stay within 1 km/s of each other, while the observed signals are 5.2 km/s apart. The fitted
   K\ :sub:`p` is 163-167 km/s.

Comparison with De Lia et al. (2026)
------------------------------------

Only the per-species velocities are compared (``rvcmp.py``), not the vertical wind shear or the probed
pressures of the paper's Fig. 8.

- The observed v\ :sub:`sys` of the paper's Table 1 are taken relative to its reference systemic velocity of
  -24.6 +- 0.7 km/s.
- chi\ :sup:`2`\ :sub:`ref` sums over six species (Fe weak, V, Ca, Cr strong, Fe strong and Mg). It includes one
  common offset with a 0.7 km/s Gaussian prior. The model velocities carry no error.
- The ranking table, the amplitude fit and the conclusions are on :doc:`kelt20b`.

.. figure:: figures/prt_postprocessing/kelt20b_rv_species.png
   :alt: model and observed v_sys per species for every run family, the chi^2 ranking and the drag fit
   :width: 100%

   Model v\ :sub:`sys` per species (pRT templates, 2-D Gaussian) against De Lia+26 (squares, 1 sigma), the
   chi\ :sup:`2`\ :sub:`ref` ranking of all runs, and chi\ :sup:`2`\ :sub:`ref` against the drag exponent (the
   same figure as on :doc:`kelt20b`).

The 1-D pRT calibration
-----------------------

``prtcalib.calib`` injects a known velocity profile, v(p) = -50 (2 - log10 p)/12 km/s, into a 1-D pRT spectrum and
reads back the CCF peak to map velocity to pressure. It was used to check the probed pressures quoted in the
paper (it agrees within 0.15 dex, with Cr weak 0.5 dex deeper). A 3-D version of the same calibration, with the
LOS velocity replaced by v(log p), was run through ``fe3d``. Neither enters the RV comparison.

fe3d against petitRADTRANS
--------------------------

On the same 1-D columns the two codes give per-species v\ :sub:`sys` within 0.05 km/s of each other (Cr weak:
+0.2 to +0.3 km/s), 5-50 times below the De Lia+26 errors: :doc:`fe3d_vs_prt`. The 3-D transport of fe3d (slant rays,
per-cell Doppler shift, phases, limbs) agrees with the independent code gCMCRT to -0.04 to +0.02 km/s in
v\ :sub:`sys`: :doc:`fe3d_vs_gcmcrt`.

Limitations
-----------

- **Chemistry.** Saha neutral fractions with the run's electron density, local condensation, solar abundances,
  a species cut above 10\ :sup:`-6` bar, no photoionisation and no non-LTE.
- **Opacity.** The 3-D spectra have no CIA. The pRT templates have it, along with their own equilibrium chemistry.
- **Templates.** Static, isothermal, 2250 K. The weak/strong split uses a fixed threshold (0.3 of the template
  maximum, +-4 line-spread FWHM). The paper's threshold may differ.
- **Observation model.** One dump per run and time. No noise, no Rossiter-McLaughlin effect, no telluric or
  stellar residuals, a uniform stellar disc, and the orbit treated as edge-on in the velocity projection.
- **K**\ :sub:`p`. The model fits K\ :sub:`p` in the 2-D Gaussian, while the paper fits it per species.
- **Analogue planets.** They keep their own atmospheres; only the transit geometry is KELT-20b's.
