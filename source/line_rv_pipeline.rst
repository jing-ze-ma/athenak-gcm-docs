From a 3-D dump to a line RV
============================

This page follows one number, the velocity shift v\ :sub:`sys` of one species signal in the KELT-20b comparison
(:doc:`kelt20b`), back to the AthenaK dump it came from. It names the script and function behind each step, the
shape and units of what each step produces, and the approximations made along the way. The physics choices are
compared with petitRADTRANS on :doc:`prt_postprocessing` and :doc:`fe3d_vs_prt`, and with gCMCRT on
:doc:`fe3d_vs_gcmcrt`. This page is about the chain itself.

The post-processing code lives outside AthenaK, as on :doc:`prt_postprocessing`. Its files are named here by file
name and function. Every statement was checked against that code, its run scripts and its output files, unless it
is marked **(unverified)**. The flowcharts are made by ``tools/line_rv_flowcharts.py`` in this site's repository.

The whole chain
---------------

.. figure:: figures/line_rv_pipeline/overview.svg
   :alt: flowchart from the AthenaK dump through the cell state, the synthetic spectra, the CCFs and the Kp-v_sys map to v_sys per species, the RV table and the Fig. 8 analogue
   :width: 100%

   The chain for one run and one dump. Blue boxes are data products, with their shapes and units. Red monospace
   labels name the function that does each step. Amber boxes are external inputs and green boxes are results.
   The right-hand branch (vcal) gives the probed pressure of each signal. Only the Fig. 8 analogue uses it; the
   RV table does not.

.. list-table::
   :header-rows: 1
   :widths: 22 30 48

   * - stage
     - code
     - product
   * - 1. read the dump
     - ``fe3d.load``, ``csio.py``
     - T, p, Cartesian velocity and species densities per cell, on the cubed-sphere grid
   * - 2. opacities
     - ``fe_core.species``, ``fe_core.alpha_cont``, ``fe_core.lines``
     - line weight n(X I)/U(T) and continuum extinction per cell
   * - 3. geometry per exposure
     - ``fe3d.one_phase`` (GPU: ``fe3d_gpu._geom``)
     - observer direction, star position and ray list for each of 29 phases
   * - 4. ray tracing
     - ``fe3d.ray_one`` (GPU: ``fe3d_gpu.run_phases``)
     - ``spec_<tag>_pc6.npz``: excess absorption, 29 x 2 limbs x 661 399 pixels
   * - 5. processing and CCF
     - ``ana.ccf``, ``ana.template``
     - CCF per exposure and limb, 401 lags
   * - 6. K\ :sub:`p` - v\ :sub:`sys` map
     - ``ana.kpvsys``
     - 201 x 801 map in the planet rest frame
   * - 7. v\ :sub:`sys` per signal
     - ``rvload.g2d`` (table); ``ana.kpmarg`` (Fig. 8)
     - one velocity per species signal, km/s
   * - 8. comparison
     - ``rvcmp.stats``
     - ``figs/kelt20b_rv_table.txt``, chi\ :sup:`2`\ :sub:`ref`, amplitude a
   * - 9. probed pressure (optional)
     - ``fe3d`` key ``vcal=1``, ``ana``, ``fig8.py``
     - log p of each signal, used only in the Fig. 8 analogue
   * - 10. model limb wind (optional)
     - ``limbprof.py``
     - area-mean line-of-sight velocity at the terminator against log p

One fe3d job covers one dump, one species (Fe, V, Cr, Ca or Mg; env ``DHJ_SP``) and one mode (``wind`` or
``vcal``). The runs went through ``run/gstep.sh``, which calls ``run/prod.sh`` with ``gpu=1`` and ``NPH=29``.
``prod.sh`` traces with two pressure cuts at once (``pcuts=1e-6,0``) and keeps only the ``pc6`` spectra. The CCF
step was then rerun with the pRT templates by ``prtana.sh`` (``prtana_k20.sh`` for the KELT-20b runs; that script
was not available for checking **(unverified)**).

1. The dump
-----------

The input is one binary output of a ``deep_hot_jupiter_rt`` run, ``dhj.hydro_w.NNNNN.bin`` (hydro) or
``dhj.mhd_w_bcc.NNNNN.bin`` (MHD), read with AthenaK's ``bin_convert.py`` (``csio.read_dump``). The KELT-20b
runs use the cubed sphere with 32 x 32 cells per panel and 120 radial cells (deck ``k20m10_mhd100_run.athinput``).
That is 6144 columns. The fields used are:

- ``dens``: density, g cm\ :sup:`-3`;
- ``eint``: internal energy density, erg cm\ :sup:`-3`;
- ``velx``, ``vely``, ``velz``: the radial velocity v\ :sub:`r` and the tangential components along the two
  cubed-sphere directions xi and eta, in cm s\ :sup:`-1`, in the frame that rotates with the tidally locked
  planet;
- the radial faces and cell centres (``mb_x1f``, ``mb_x1v``; ``csio.radii``) and the block geometry
  (``mb_geometry``; ``csio.geometry``).

The rotation of the dump is t omega/2 pi with omega = 2.093263 x 10\ :sup:`-5` s\ :sup:`-1` (planet file
``k20b_m10.json``). The dumps used are listed on :doc:`prt_postprocessing`. Each RV comes from one dump. Nothing
is averaged in time.

2. Reading the dump: no remap
-----------------------------

``fe3d.load`` keeps the cubed-sphere grid. It does not interpolate onto a latitude-longitude grid.

- **T and p.** ``csio.EOS.invert`` turns (rho, eint) into T and p with the run's EOS table
  (``eos_1x_caltechgrid.txt``, 1x solar). For the KELT-20b hydro dump 00260 this table gives T(p) within 0.03 to
  0.25 % of the run's own initial adiabat at 120 to 240 bar (``k20/eoscheck.py``; the number is from the
  pipeline notes, the script was not rerun).
- **Depth range.** Cells from one cell below the shallowest column's 1-bar level out to the outer boundary are
  kept: index ``i0 = min(argmax(p < 1e6)) - 1``.
- **Velocity.** Each column's unit radial vector **r** and unit tangents **e**\ :sub:`xi`, **e**\ :sub:`eta` come
  from ``csio.panel_map``. The Cartesian velocity is V = v\ :sub:`r` **r** + v\ :sub:`xi` **e**\ :sub:`xi` +
  v\ :sub:`eta` **e**\ :sub:`eta`. Solid-body rotation is then added in the x-y plane: V\ :sub:`x` -= omega r y,
  V\ :sub:`y` += omega r x (omega **z** x **r**). Only V\ :sub:`x` and V\ :sub:`y` are stored, since only they
  enter the line-of-sight projection (stage 3).
- **Composition.** ``fe_core.Comp`` reads the electron fraction, H\ :sub:`2` fraction, H\ :sup:`+` fraction and
  mean molecular weight from a table built from AthenaK's ``EOSCompositionModel`` (``comptab.cpp``,
  ``comptab_1x.bin.gz``, X = 0.7381, Y = 0.2485). It is a bilinear lookup in (log rho, log T).

3. Geometry of each exposure
----------------------------

.. figure:: figures/line_rv_pipeline/geometry.svg
   :alt: left: the planet frame seen from the orbit normal with the observer directions at T1, mid-transit and T4; right: the 29 planet positions on the stellar disc and the ray annulus
   :width: 100%

   Left: the planet frame seen from +z. The substellar point is on -x. The observer direction turns with phase
   (shown six times larger than it really is). Right: the 29 planet positions on the stellar disc, in stellar
   radii, and the polar ray grid around the planet.

``fe3d.one_phase`` handles one exposure:

- **Phases.** 29 phases spaced evenly between first and fourth contact: phi = linspace(-phi\ :sub:`14`,
  +phi\ :sub:`14`) with phi\ :sub:`14` = arcsin(sqrt((1 + R\ :sub:`p`/R\ :sub:`*`)\ :sup:`2` - b\ :sup:`2`)/(a/R\ :sub:`*`))/2 pi
  = 0.02125 (``planet.load``). R\ :sub:`*` = 1.561 R\ :sub:`sun`, R\ :sub:`p` = 1.735 R\ :sub:`J`,
  a/R\ :sub:`*` = 7.466, b = 0.504 (``k20b_m10.json``, from De Lia+26 Table 2). The saved ``ana`` files hold 29
  phases.
- **Observer.** The direction to the observer in the planet frame is **n** = (cos 2 pi phi, -sin 2 pi phi, 0).
  The planet itself is not moved: orbital motion enters only later, through K\ :sub:`p` (stage 6).
- **Star.** The planet centre sits at (a/R\ :sub:`*` sin 2 pi phi, b cos 2 pi phi) from the stellar centre, in
  stellar radii. The disc is uniform (no ``limb_darkening`` key, so u\ :sub:`1` = u\ :sub:`2` = 0). The model
  has no stellar spectrum, no Rossiter-McLaughlin effect and no centre-to-limb variation.
- **Rays.** Position angles theta = 1, 3, ..., 359 degrees, and two impact parameters per radial cell (``bsub=2``)
  at the centres of the two half-cells. A ray counts if its centre falls on the stellar disc, with weight
  b db dtheta. Partial overlap of a ray with the stellar limb is not computed, although the ``fe3d.py`` docstring
  says it is. Rays with cos theta > 0 go into the morning-limb spectrum (+y at mid-transit, where rotation
  recedes from the observer); the others go into the evening-limb spectrum.

**The velocity projection is edge-on.** The rays run along **n**, which lies in the orbital plane. The impact
parameter enters only through where the star sits behind the planet. So the line-of-sight velocity is
v = -(V\ :sub:`x` n\ :sub:`x` + V\ :sub:`y` n\ :sub:`y`), and the z component of the wind (along the orbit normal)
never enters. For KELT-20b the inclination is arccos(b/(a/R\ :sub:`*`)) = 86.1 degrees. The neglected terms are
therefore sin 3.9 deg = 0.068 times the z velocity, plus a 0.2 % change in the projected rotation and in-plane
winds. The ray paths are edge-on in the same way.

4. Opacities and ray tracing
----------------------------

.. figure:: figures/line_rv_pipeline/raytrace.svg
   :alt: nested loops: jobs over dump, species and mode; 29 phases; rays; samples along each ray; line and continuum opacity per sample; per-ray excess absorption; normalisation
   :width: 100%

   The loops of one fe3d job. Each frame is one loop level. The spectrum of one exposure is the sum over rays of
   area x exp(-tau\ :sub:`c`)(1 - exp(-tau\ :sub:`line`)), divided by pi R\ :sub:`*`\ :sup:`2`.

**Per cell, before tracing** (``fe3d.load`` calling ``fe_core.species`` and ``fe_core.alpha_cont``):

- **Number densities.** n\ :sub:`H`, n\ :sub:`H2`, n\ :sub:`He` and n\ :sub:`e` come from rho and the composition
  table. The species' total abundance per H is its solar value (``fe_core.SPT``: Fe 3.2 x 10\ :sup:`-5`, Mg
  3.8 x 10\ :sup:`-5`, Ca 2.2 x 10\ :sup:`-6`, V 8.5 x 10\ :sup:`-9`, Cr 4.4 x 10\ :sup:`-7`).
- **Condensation.** It is local, with no rain-out: the gas fraction is 0.5[1 + tanh((T - T\ :sub:`c`)/0.05
  T\ :sub:`c`)] (``fe_core.fcond``).
- **Neutral fraction.** Saha (``fe_core.saha_fe``) with the cell's n\ :sub:`e` and partition functions from
  Kurucz level sums. The line weight is w = n(X I)/U(T).
- **Model top.** w is set to zero above 10\ :sup:`-6` bar (``pcut``; the ``pc6`` files).
- **Continuum.** H\ :sup:`-` bound-free and free-free plus Rayleigh scattering by H\ :sub:`2`, He and H, at 9
  nodes in ln lambda. There is no CIA.
- **No 3-D chemistry.** There is no transport of species and no photochemistry; every cell is in local
  ionisation and condensation equilibrium at its own (rho, T).

**Per sample along a ray** (``fe3d.ray_one``):

- **Sampling.** Samples are spaced ds = 5 x 10\ :sup:`7` cm. Each takes the nearest column by direction (a KD tree
  on the unit vectors) and is interpolated linearly in radius.
- **Lines.** Every Kurucz ``gfall`` line of the neutral species between 480 and 930 nm (vacuum) is used: Fe 7609,
  V 4099, Cr 4468, Ca 4407 and Mg 246 lines after the edge and E\ :sub:`low` < 6.2 eV cuts of
  ``fe3d.setup_lines``. Each line has a thermal Gaussian core (species mass, no microturbulence) and Lorentz wings
  (radiative damping and van der Waals damping scaled by n\ :sub:`P` (T/10\ :sup:`4` K)\ :sup:`0.3`). The wings are
  cut at +-45 km/s. All of it is shifted by the sample's line-of-sight velocity.
- **E**\ :sub:`low` **dependence.** The Boltzmann factor uses a 0.05 eV E\ :sub:`low` grid with linear
  interpolation.
- **Pruning.** A line whose peak optical depth along the ray is below 10\ :sup:`-4` is dropped for that ray. A ray
  whose continuum optical depth exceeds 15 at every wavelength contributes nothing.
- **Grid.** The spectral grid is uniform in ln lambda with step 10\ :sup:`-6` (R = 10\ :sup:`6`, 0.2998 km/s per
  pixel), 661 399 pixels from 480 to 930 nm.

**Output.** ``spec_<tag>_pc6.npz`` holds ``spec`` (29, 2, 661 399) in float32, plus the template-weighted
absorption ``W`` and the tangent log p of each ray (``ptan``). Its velocities are in the planet rest frame, and
it has no noise.

5. What is done to mimic the data processing
--------------------------------------------

The model spectra are already the planet's excess absorption. There is no stellar spectrum to divide out, no
telluric correction and no detrending. In ``ana.ccf`` they get only:

- ``fe_core.hipass``: subtract a running minimum over 1001 pixels (300 km/s), smoothed over the same width. This
  removes the broad continuum shape as the normalisation of real data would.
- Convolution with a Gaussian of FWHM 3.53 km/s, the MAROON-X line-spread function. The spectra stay on the
  R = 10\ :sup:`6` grid; they are not resampled to MAROON-X pixels.

Not mimicked: SYSREM or PCA detrending (and the signal it removes), photon noise, inverse-variance weighting of
exposures, exposure smearing (the 29 phases are instants), and RM or telluric residuals.

6. Templates, CCF and the K\ :sub:`p` - v\ :sub:`sys` map
---------------------------------------------------------

.. figure:: figures/line_rv_pipeline/ccf_rv.svg
   :alt: flowchart from one spectrum through hipass and LSF, the CCF with the pRT template (all lines, strong, weak), the Kp-v_sys map, to three velocity estimators
   :width: 100%

   The CCF stage. The template branches into all-line, strong-line and weak-line versions for Fe and Cr. The map
   is read with three estimators, and each feeds a different product.

- **Template.** The pRT 3.4.0 template of species X is the transit depth with X minus the depth without X:
  isothermal 2250 K, Saha neutral fraction, g = 1780 cm s\ :sup:`-2` at R\ :sub:`p` = 1.735 R\ :sub:`J`
  (``prtcalib.template_raw``, ``run_calib.py``). ``ana.template`` applies the same hipass and line-spread
  function and clips it at zero. The template files the runs used are ``data_sp/template_prt_<X>.npz`` (env
  ``DHJ_TMPL`` in ``prtana.sh``). That they equal ``prt/template_raw_<X>.npz`` is **(unverified)**.
- **Weak and strong lines** (Fe and Cr). The mask is template > 0.3 max(template), dilated by +-4 FWHM
  (+-14 km/s). The strong template is template x mask, the weak template is template x (1 - mask)
  (``DHJ_TMASK``, ``DHJ_TTHR=0.3``, ``DHJ_TWID=4`` in ``prod.sh`` and ``prtana.sh``; the code defaults 0.1 and +-2
  were not used).
- **CCF.** CCF(v) = sum F(lambda) T(lambda/(1 + v/c)) / sum T, over lags of +-200 pixels (+-60 km/s), computed by
  FFT. It is computed for each limb and the two are summed.
- **Map.** ``ana.kpvsys`` shifts each exposure's CCF by (K\ :sub:`p0` - K\ :sub:`p`) sin 2 pi phi and sums with
  equal weights. K\ :sub:`p0` = 2 pi a/P sqrt(1 - (b/a)\ :sup:`2`) = 169.3 km/s; K\ :sub:`p` runs over
  K\ :sub:`p0` +- 100 km/s in 1 km/s steps, and v\ :sub:`sys` over +-40 km/s in 0.1 km/s steps. The two exposures
  exactly at T1 and T4 have zero depth and are left out, so 27 exposures enter. Because the spectra are in the
  planet frame, the row K\ :sub:`p` = K\ :sub:`p0` is the planet rest frame and the model systemic velocity is
  zero.

7. One velocity per signal
--------------------------

Three estimators read the map. They differ by up to a few tenths of a km/s:

- ``g2d`` (``rvload.g2d``): a 2-D Gaussian plus offset fitted within +-60 km/s in K\ :sub:`p` and +-15 km/s in
  v\ :sub:`sys` of the map maximum (searched at abs(v) < 35 km/s). This is the paper's method, and the RV table
  and the ranking on :doc:`kelt20b` use it.
- ``kpm`` (``ana.kpmarg``): a Gaussian plus offset fitted to every K\ :sub:`p` row in K\ :sub:`p0` +- 50 km/s
  (119.3 to 219.3), weighted by exp(S\ :sup:`2`/2), with S the row peak in units of the map's noise-free scatter
  at abs(v) > 30 km/s. The median of the mixture is quoted. The Fig. 8 analogue and the shear tables in the
  pipeline notes use it.
- ``kp0`` (``ana.metrics``): a Gaussian plus offset within +-12 km/s of the maximum of the K\ :sub:`p0` row. Only
  the vcal calibration uses it.

Example, KELT-20b hydro at 130 rotations, Fe weak (pRT template): kpm -7.54 km/s
(``ana_k20h260_Fe_wind_pc6_weak.npz``), g2d -7.52 km/s (``figs/kelt20b_rv_table.txt``). A signal counts as having
no CCF peak, and is dropped, if abs(v\ :sub:`sys`) > 20 km/s or its vcal log p lies outside -7 to -1
(``rvload.load``, ``rvcmp.model``, ``fig8.py``).

**The sign and the frame.** Model velocities are in the planet rest frame; blue is negative. The observed values
(De Lia+26 Table 1) are relative to the reference systemic velocity -24.6 +- 0.7 km/s. The Fig. 8 analogue plots
"wind" = -v\ :sub:`sys`, so a blue shift appears as a positive wind.

8. The comparison and where the table numbers come from
-------------------------------------------------------

``rvcmp.py`` loads the g2d velocity of each signal and each run (pRT and own templates) and writes
``figs/kelt20b_rv_table.txt`` and ``kelt20b_rv_species.png``. ``rvcmp.stats`` computes:

- chi\ :sup:`2`\ :sub:`0` with no offset;
- chi\ :sup:`2`\ :sub:`ref`, with one common offset that carries a 0.7 km/s Gaussian prior (the reference
  systemic error); the ranking uses this one;
- the free-offset chi\ :sup:`2`;
- the amplitude a in v\ :sub:`obs` = a v\ :sub:`mod` + d;
- the weak - strong differences for Fe and Cr.

The sums run over Fe weak, Fe strong, V, Cr strong, Ca and Mg (the tentative Cr weak is in a separate column).
Every shift and chi\ :sup:`2` in the tables of :doc:`kelt20b` is a row of that file.

9. The two RV definitions and the probed pressure
-------------------------------------------------

.. figure:: figures/line_rv_pipeline/two_rv.svg
   :alt: three columns from the dump: the CCF peak v_sys, the vcal probed pressure and the limb wind profile, joined in the Fig. 8 analogue
   :width: 100%

   What the CCF measures (left), where it is said to measure it (middle), and what the flow at the limb actually
   is (right). The RV-only comparison uses only the left column.

- **The CCF peak** (stages 1 to 7) is the only quantity comparable with the data. It is a blend over both limbs,
  all 27 exposures and a range of heights, weighted by line depth and by how the CCF responds.
- **The probed pressure** comes from vcal, the paper's velocity-pressure calibration done in 3-D. The same fe3d
  trace is run with ``vcal=1``, which replaces each sample's line-of-sight velocity by
  v(log p) = -50 (2 - log p)/12 km/s (-50 km/s at 10\ :sup:`-10` bar, 0 at 100 bar). The rotation and the winds
  are dropped. The same ``ana`` step gives the K\ :sub:`p0`-row peak v\ :sub:`c`, and log p\ :sub:`probed` = 2 +
  12 v\ :sub:`c`/50 (``fig8.py``, ``rvload.load``). For the hydro run at 130 rotations this gives Fe weak -3.85 and
  Fe strong -4.52 (``figs/kelt20b_fig8_hyd130_mhd100_prt.txt``). The 1-D pRT version (``prtcalib.calib``) was used
  only to check the paper's pressures.
- **The model limb wind** (``limbprof.py``) needs no spectrum. It takes the columns within 15 degrees of the
  terminator at mid-transit (abs(x) < sin 15 deg). It then area-averages the line-of-sight velocity, rotation
  included, in 0.1-dex bins of log p, for the morning limb, the evening limb and both together. It also gives the
  rms horizontal wind.

.. figure:: figures/line_rv_pipeline/kelt20b_fig8_hyd130_mhd100_prt.png
   :alt: probed pressure against wind speed for seven species signals, with the model limb wind curves, for the KELT-20b hydro run and the MHD 100 G run
   :width: 100%

   Fig. 8 analogue for the KELT-20b 1.0 M\ :sub:`J` hydro run at 130 rotations (dump 00260, left) and the MHD 100 G
   run at 106 rotations (dump 00197, right); runs at commit c3ee3a77c. Filled symbols: model signals at
   (-v\ :sub:`sys` from kpm, log p from vcal), pRT templates. Solid line: -<v\ :sub:`LOS`> at the limb (both
   limbs); dashed: morning and evening; dotted: rms horizontal wind. Squares: De Lia+26 with 3 sigma velocity
   errors. What to read: a point lies on the solid line only if one CCF peak equals the local limb wind at one
   pressure. It is near the line for the hydro run, but in neither run does the CCF reproduce the observed spread
   (``plot/fig8.py``, ``k20/plot_k20.sh``).

Known approximations
--------------------

- **Velocity projection.** Edge-on: the out-of-orbital-plane wind component is not projected (stage 3), a 7 %
  effect on that component for KELT-20b.
- **Chemistry.** Local Saha and condensation equilibrium per cell at solar abundances, the cut above
  10\ :sup:`-6` bar, no transport, no photoionisation, no non-LTE. The templates use a different equilibrium
  solver (``chem.py``) at one temperature.
- **Opacity.** Kurucz lines only, no CIA in the 3-D spectra, no microturbulence.
- **Template mismatch.** Static, isothermal 2250 K templates with g = 1780 cm s\ :sup:`-2`, whereas the
  1.0 M\ :sub:`J` run has about 940 cm s\ :sup:`-2`; the CCF normalises by sum T, so only the relative line
  depths matter. The weak/strong split is a fixed threshold (0.3, +-4 FWHM); the paper's may differ.
- **Observation model.** One dump, 29 instantaneous exposures, uniform stellar disc, ray-centre stellar overlap,
  no noise, no detrending, no RM or telluric residuals, equal exposure weights.
- **Mixed estimators.** The RV table uses g2d, the Fig. 8 analogue uses kpm for the velocity, and vcal uses kp0
  for the pressure.
