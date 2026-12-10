Production runs
===============

The problem generator ``deep_hot_jupiter_rt`` has been run for five ultra-hot Jupiters: WASP-76b, TOI-1518b,
WASP-178b, WASP-189b and KELT-20b (two masses). Each planet first runs as hydrodynamics from a radiative-convective
equilibrium column until the winds have spun up. MHD runs then restart from a hydro state with a dipole field of
1 to 100 G. This page lists the meshes, keys, run lengths and costs, and shows how the runs relax. The KELT-20b
runs are compared with observations on :doc:`kelt20b`. Every planet's parameters and the complete deck of each
run are on :doc:`planets`; maps of every hydro run are on :doc:`hydro_runs`, those of the MHD runs on :doc:`mhd_runs`; the
spectral post-processing is on :doc:`prt_postprocessing`.

The MHD runs use binary c3ee3a77c on NVIDIA A100 GPUs, or the same code built for AMD MI300A at e74a3239c (that
build differs from c3ee3a77c only in two comment and line wraps). The exceptions are TOI-1518b 1 and 10 G (44cef352)
and 30 G (d3b3f2e5), which ran on other builds; whether these give the same physics was not checked **(unverified)**. The hydro spin-ups of WASP-76b, TOI-1518b,
WASP-178b, WASP-189b and TOI-2109b ran on commit 4f6a6ba60 of the same branch up to their last dumps (the
newest segment command lines). Its commit messages describe speed changes only. That these builds give the same physics as c3ee3a77c was not
checked **(unverified)**. Continuing a run on the other GPU type is not bitwise, because the compiler, FMA
contraction and reduction order differ. The run is still the same physics.

Common setup
------------

All runs share one recipe. The planet keys change from run to run, and so do the radial grid and how often the
expensive radiation steps run.

.. list-table::
   :header-rows: 1
   :widths: 28 72

   * - item
     - setting
   * - mesh
     - Cubed sphere, 32 x 32 cells per panel face (C32), so 6 x 32 x 32 columns. nx1 = 112 to 128 radial cells on a
       polynomial stretch, with x1min at the anchor radius ``problem/ap``. One MeshBlock of nx1 x 32 x 32 per panel.
       See :doc:`cubed_sphere`.
   * - time integration
     - ``rk2``, ``plm`` reconstruction, ``cfl_number = 0.5``. Hydro uses ``rsolver = lhllc``; MHD uses
       ``rsolver = lhlld`` with ``emf_scheme = uct_hlld`` and the low-Mach switches of the production decks.
   * - gravity and rotation
     - Point-mass gravity with g = ``grav`` at ``ap`` (``grav_point_mass``). The frame rotates at ``omega`` = 2 pi/P,
       with ``rot_potential``. The host star's tide is in the Roche potential (``problem/roche``). The pgen takes
       G M\ :sub:`*` = omega\ :sup:`2` a\ :sup:`3` - g ap\ :sup:`2` from ``roche_a``
       (:src:`deep_hot_jupiter_rt.cpp:1760-1761 <src/pgen/deep_hot_jupiter_rt.cpp#L1760-L1761>`), so the stellar
       mass is Kepler-consistent. For WASP-189b this is 14 % above the literature value. Well-balanced
       reconstruction on the level surfaces (``wb_dirs = all``, ``wb_lobe_cut``). See :doc:`potentials_wb`.
   * - equation of state
     - ``eos = general``, an in-code table with H\ :sub:`2` dissociation, Saha ionisation of H and He, and the metal
       electron donors Na, K, Ca, Al, Mg and Fe with condensation. Composition 1x solar (``eos_xh = 0.7381``,
       ``eos_yhe = 0.2485``). See :doc:`general_eos`.
   * - radiation
     - Correlated-k two-stream (``rt_ck``) with the 1x premixed table and FastChem CE table. Spherical thermal
       two-stream (``ck_spherical``), pseudo-spherical stellar beam (``ck_beam_sph``), ``ck_nquad = 2``, implicit
       coupling (``ck_implicit``). The stellar band fluxes come from the planet's ``ck_swflux`` file. See
       :doc:`ck_two_stream` and :doc:`irradiation`.
   * - stellar input
     - ``problem/Teq`` (read at :src:`deep_hot_jupiter_rt.cpp:1678 <src/pgen/deep_hot_jupiter_rt.cpp#L1678>`) and
       ``problem/albedo``. The albedo replaces the Parmentier+2015 fit
       (:src:`deep_hot_jupiter_rt.cpp:1324-1335 <src/pgen/deep_hot_jupiter_rt.cpp#L1324-L1335>`,
       :src:`two_stream_rt_pass.cpp:558 <src/utils/two_stream_rt_pass.cpp#L558>`).
   * - boundaries
     - Top: ``top_bc = outflow1``
       (:src:`deep_hot_jupiter_rt.cpp:435-445 <src/pgen/deep_hot_jupiter_rt.cpp#L435-L445>`) with the top
       velocity sponge (``sponge_top``). There is no bottom sponge and no start-up drag (``relax_drag = false``).
   * - radiation cadence
     - Hydro: ``ck_impl_every = 4``, ``ck_impl_xstep = 8``, ``ck_vef_every = 120``. MHD: 14, 28 and 520, because
       the MHD step is about 5 to 7 times shorter.
   * - MHD
     - Ohmic resistivity from the EOS electron fraction, eta = 230 sqrt(T)/x\ :sub:`e` + 5.2e11 x 20/T\ :sup:`1.5`
       cm\ :sup:`2`/s, capped at ``max_eta = 1e15``
       (:src:`resistivity.hpp:257-286 <src/diffusion/resistivity.hpp#L257-L286>`). Ambipolar diffusion from the EOS
       (``ambipolar = eos``), with the electron fraction carried as a tracer (``xe_tracer``), applied with RKG2
       super-time-stepping (``use_rkg_sts``). See :doc:`nonideal_mhd`.
   * - Alfven-speed floor
     - ``mhd/valfven_max_cgs`` raises rho to B\ :sup:`2`/v\ :sub:`A,max`\ :sup:`2` where v\ :sub:`A` would exceed the
       cap (:src:`eos.cpp:85-100 <src/eos/eos.cpp#L85-L100>`, :src:`eos.hpp:109-123 <src/eos/eos.hpp#L109-L123>`).
       With ``valfven_noinfall_fac = 4``, inward radial momentum is removed in floor-supported gas
       (:src:`eos.hpp:125-135 <src/eos/eos.hpp#L125-L135>`). The decks use 5e6 cm/s, and two TOI-1518b runs and one
       WASP-189b twin use 1e7. The fresh-start default is 2e6
       (:src:`deep_hot_jupiter_rt_defaults.cpp:101-106 <src/pgen/deep_hot_jupiter_rt_defaults.cpp#L101-L106>`).

The command line repeats the keys that differ from the deck. AthenaK gives command-line keys priority, so the table
values come from the run configuration where the two differ.

Planets and meshes
------------------

.. list-table::
   :header-rows: 1
   :widths: 16 10 8 9 7 16 34

   * - planet
     - ``Teq`` [K]
     - ``albedo``
     - P [d]
     - nx1
     - x1min / x1max [1e10 cm]
     - notes
   * - WASP-76b
     - 2215.6
     - 0.20
     - 1.810
     - 112
     - 1.1747 / 2.4000
     - package grid ``roche_x240``
   * - TOI-1518b
     - 2546.1
     - 0.10
     - 1.903
     - 120
     - 1.2571 / 2.0309
     - package grid ``roche_1x``
   * - WASP-178b
     - 2452.3
     - 0.15
     - 3.345
     - 120
     - 1.1813 / 1.9392
     - refit grid (same cells per scale height as WASP-121b)
   * - WASP-189b
     - 2637.5
     - 0.10
     - 2.724
     - 124
     - 1.0977 / 1.6001
     - refit grid
   * - KELT-20b, 1.0 M\ :sub:`J`
     - 2328.6
     - 0.32
     - 3.474
     - 120
     - 1.1608 / 2.9177
     - refit grid; x1max at 0.65 of the L1 distance
   * - KELT-20b, 3.4 M\ :sub:`J`
     - 2328.6
     - 0.32
     - 3.474
     - 128
     - 1.2490 / 1.5462
     - refit grid

P = 2 pi/``omega``. For KELT-20b, ``Teq`` = T\ :sub:`eff` (2 a/R\ :sub:`*`)\ :sup:`-1/2` is the zero-albedo,
full-redistribution value (T\ :sub:`eff` 8980 K, a/R\ :sub:`*` 7.4359).
For KELT-20b the planet mass is only an upper limit (< 3.4 M\ :sub:`J`). The two runs bracket it: 3.4 M\ :sub:`J` is
the 3-sigma radial-velocity limit, and 1.0 M\ :sub:`J` is a low-mass anchor.

Magnetic field
--------------

Every MHD run starts from a hydro state. The hydro restart is remapped onto the MHD deck's grid and read as a
fresh start (``problem/remap_file``;
:src:`deep_hot_jupiter_rt.cpp:2118-2136 <src/pgen/deep_hot_jupiter_rt.cpp#L2118-L2136>`), with ``start_time``
equal to the hydro time. B is then a dipole aligned with the rotation axis, built from the vector potential
A\ :sub:`phi` = (1/2) b r\ :sub:`0` sin(theta) (r\ :sub:`0`/r)\ :sup:`2`, with r\ :sub:`0` = x1min. This gives
B\ :sub:`r` = b cos(theta) (r\ :sub:`0`/r)\ :sup:`3` and div B = 0 to round-off
(:src:`deep_hot_jupiter_rt.cpp:3040-3046 <src/pgen/deep_hot_jupiter_rt.cpp#L3040-L3046>`,
:src:`deep_hot_jupiter_rt.cpp:3131-3153 <src/pgen/deep_hot_jupiter_rt.cpp#L3131-L3153>`). b is ``problem/bbot_gauss``
in Gauss, converted to Heaviside-Lorentz code units by sqrt(4 pi p\ :sub:`unit`)
(:src:`pgen.cpp:74-100 <src/pgen/pgen.cpp#L74-L100>`). The decks set ``bbot_gauss`` so that the polar field at
R\ :sub:`p` has the quoted value. For example, WASP-189b 100 G uses ``bbot_gauss = 117.2`` at x1min = 1.0977e10 cm,
and KELT-20b 100 G uses 137.2 at 1.1608e10 cm (R\ :sub:`p` = 1.804 R\ :sub:`J`).

Runs
----

Rotations are t omega/2 pi from the last row of each run's history file. "MHD rot" counts the rotations since the
field was switched on.

.. list-table::
   :header-rows: 1
   :widths: 22 14 14 12 38

   * - run
     - B (pole, R\ :sub:`p`)
     - rotations
     - v\ :sub:`A` cap [cm/s]
     - status
   * - WASP-76b hydro
     - -
     - 305.5
     - -
     - stopped; MHD boot at 305.0
   * - WASP-76b MHD
     - 30 G
     - 305.0 - 432.6 (127.6)
     - 5e6
     - stopped
   * - TOI-1518b hydro
     - -
     - 191.3
     - -
     - stopped; MHD boot at 191.0
   * - TOI-1518b MHD
     - 1 G / 20 G / 30 G
     - 191.0 - 203.0 / 256.9 / 203.0 (12.0 / 65.9 / 12.0)
     - 1e7 / 5e6 / 5e6
     - stopped
   * - TOI-1518b MHD (early boot)
     - 10 G
     - 90.4 - 102.2 (11.7)
     - 1e7
     - stopped
   * - WASP-178b hydro
     - -
     - 93.0
     - -
     - stopped; MHD boot at 92.0
   * - WASP-178b MHD
     - 30 G
     - 92.0 - 131.9 (39.9)
     - 5e6
     - stopped
   * - WASP-189b hydro
     - -
     - 109.4
     - -
     - stopped; MHD boot at 109.0
   * - WASP-189b MHD
     - 30 G / 100 G / 100 G
     - 109.0 - 142.8 / 134.1 / 126.0 (33.8 / 25.1 / 17.0)
     - 5e6 / 5e6 / 1e7
     - stopped
   * - KELT-20b 1.0 M\ :sub:`J` hydro
     - -
     - 130.0
     - -
     - done; MHD boot at 100.0, drag arms at 130 (:doc:`kelt20b`)
   * - KELT-20b 1.0 M\ :sub:`J` MHD
     - 100 G
     - 100.0 - 116.0 (16.0)
     - 5e6
     - running (target 130)
   * - KELT-20b 3.4 M\ :sub:`J` hydro
     - -
     - 77.6
     - -
     - running

Smoke runs of a few thousand cycles measured the cost of 30 G and 100 G MHD for both KELT-20b masses. They are not
production runs.

Relaxation
----------

A hydro run counts as relaxed when the total kinetic energy E\ :sub:`K` in the history file reaches a plateau:
the means over consecutive 10-rotation windows stop rising. This criterion is applied by eye, with no fixed
threshold. KELT-20b 1.0 M\ :sub:`J` was extended from 100 to 130 rotations because E\ :sub:`K` was still rising
by 0.4 % per rotation at 100. The table gives the measured change of E\ :sub:`K` between the last two 10-rotation
windows of each hydro run.

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - hydro run
     - E\ :sub:`K` change, last 10 rot vs the 10 before
     - comment
   * - WASP-76b (305.5 rot)
     - -3.0 %
     - E\ :sub:`K` peaked near 270 rot, then fell; the drop was not examined
   * - TOI-1518b (191.3 rot)
     - +2.0 %
     -
   * - WASP-178b (93.0 rot)
     - +5.7 %
     - still rising when the MHD run was started
   * - WASP-189b (109.4 rot)
     - +7.8 %
     - still rising when the MHD run was started
   * - KELT-20b 1.0 M\ :sub:`J` (130.0 rot)
     - +0.6 %
     - plateau; the drag arms start here
   * - KELT-20b 3.4 M\ :sub:`J` (77.6 rot)
     - +3.8 %
     - running

When the field is switched on, E\ :sub:`K` falls and the magnetic energy E\ :sub:`M` grows for about one rotation.
Both then settle over 10 to 50 rotations (figure below). Over the last two rotations of each MHD run,
E\ :sub:`K` changed by -1.0 (WASP-76b 30 G), 0.0 (TOI-1518b 20 G), +0.9 (WASP-178b 30 G), -0.2 (WASP-189b 30 G),
-2.1 (WASP-189b 100 G) and -1.8 (KELT-20b 100 G) % per rotation. E\ :sub:`M`/E\ :sub:`K` at the end is 0.17 to
0.53 for 20-30 G and 1.5 to 2.0 for 100 G.

.. figure:: figures/runs/runs_relax.png
   :alt: kinetic energy of the hydro runs vs rotation, and kinetic and magnetic energy of the MHD runs
   :width: 100%

   Relaxation from the history files (commit c3ee3a77c for the MHD runs; the hydro spin-ups also used the earlier
   commits named above). (a) Hydro: total kinetic energy vs rotation, divided by its mean over the last 10
   rotations. A run has relaxed when its curve flattens at 1. (b) MHD: kinetic (solid) and magnetic (dashed) energy
   vs rotations since the field was switched on, both divided by the kinetic energy at that moment. Both are
   integrals over the whole domain. Where a run restarted from an earlier dump, the last history row for each time is used.

.. figure:: figures/runs/runs_maps.png
   :alt: temperature and wind maps of KELT-20b hydro and MHD at 1e-3 bar, and B_r and B_phi of the MHD run
   :width: 100%

   KELT-20b (1.0 M\ :sub:`J`) at p = 10\ :sup:`-3` bar, commit c3ee3a77c. Top: temperature with horizontal wind arrows
   for the hydro run at 130 rotations and the 100 G MHD run at 116 rotations (16 MHD rotations). Bottom:
   B\ :sub:`r` and the eastward component B\ :sub:`phi` of the MHD run. Longitude 0 is the substellar point. East
   is the direction of rotation. T and p come from the run's 1x EOS table. Each column is interpolated linearly in
   log p to the level, then regridded to 1 degree. The wind and B\ :sub:`phi` use the dump's two tangential
   components on the local unit tangent vectors, as the transit pipeline of :doc:`kelt20b` does; B\ :sub:`phi` uses
   the orthonormal cell-centred field triple. The field brakes
   the day-to-night flow: the peak wind at this level drops from 11.4 to 8.7 km/s, most of the flow becomes weak,
   and the nightside cools from about 1100 K to below 900 K.

Cost
----

The time per cycle is the mean over the last 2000 logged cycles of the newest segment of each run. dt is the step
at the end of that window. The KELT-20b runs use 3 A100 (40 GB) per run, and one A100 for a drag arm. The other
planets use one MI300A per run, one rank each.

.. list-table::
   :header-rows: 1
   :widths: 30 18 12 12 14 14

   * - run
     - GPU
     - s/cycle
     - dt [s]
     - cycles/rot
     - rot/h
   * - WASP-76b hydro
     - 1 MI300A
     - 0.0665
     - 25.4
     - 6 160
     - 8.8
   * - TOI-1518b hydro
     - 1 MI300A
     - 0.0603
     - 16.4
     - 10 000
     - 6.0
   * - WASP-178b hydro
     - 1 MI300A
     - 0.0594
     - 14.3
     - 20 200
     - 3.0
   * - WASP-189b hydro
     - 1 MI300A
     - 0.0625
     - 12.1
     - 19 500
     - 2.9
   * - KELT-20b 1.0 M\ :sub:`J` hydro
     - 3 A100
     - 0.0260
     - 21.6
     - 13 900
     - 9.9
   * - KELT-20b 3.4 M\ :sub:`J` hydro
     - 3 A100
     - 0.0267
     - 5.65
     - 53 100
     - 2.5
   * - KELT-20b drag arm (hydro + drag)
     - 1 A100
     - 0.0567
     - 21.1
     - 14 200
     - 4.5
   * - WASP-76b MHD 30 G
     - 1 MI300A
     - 0.0564
     - 5.21
     - 30 000
     - 2.1
   * - TOI-1518b MHD 20 G
     - 1 MI300A
     - 0.0649
     - 3.43
     - 47 900
     - 1.2
   * - WASP-178b MHD 30 G
     - 1 MI300A
     - 0.0647
     - 2.51
     - 115 300
     - 0.48
   * - WASP-189b MHD 30 G
     - 1 MI300A
     - 0.0724
     - 1.72
     - 136 500
     - 0.36
   * - WASP-189b MHD 100 G (cap 5e6)
     - 1 MI300A
     - 0.0697
     - 1.88
     - 125 100
     - 0.41
   * - KELT-20b 1.0 M\ :sub:`J` MHD 100 G
     - 3 A100
     - 0.0474
     - 3.55
     - 84 600
     - 0.90

What sets the cost:

- The MHD step is limited by the Alfven speed, which is capped by ``valfven_max_cgs``. dt drops 5 to 7 times from
  hydro to MHD.
- The 3.4 M\ :sub:`J` KELT-20b run has a 3.4 times smaller scale height, so a finer radial grid (dr\ :sub:`min`
  5.0e6 vs 1.9e7 cm). Its dt is 4 times smaller than at 1.0 M\ :sub:`J`.
- On one A100 the KELT-20b hydro ran at 0.0625-0.0654 s/cycle (1.0 M\ :sub:`J`) and 0.069-0.075 s/cycle
  (3.4 M\ :sub:`J`). For the 3.4 M\ :sub:`J` run, 1/2/3 A100 gave 0.0608/0.0352/0.0264 s/cycle (2.3 times on 3 GPUs)
  with bitwise identical restart files.
- The deck's default 24 MeshBlocks of 16 x 16 per panel ran out of memory on a 40 GB A100. The production decks use
  one 32 x 32 MeshBlock per panel.
- Single-GPU timing on Raven: WASP-189b 30 G at 0.0916 s/cycle and WASP-178b 30 G at 0.0897 s/cycle on one A100,
  against 0.067 and 0.061 s/cycle on two MI300A.
