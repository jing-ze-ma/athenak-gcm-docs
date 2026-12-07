General EOS and the electron fraction
=====================================

The hot-Jupiter runs use a tabulated equation of state for a partly dissociated, partly
ionised hydrogen-helium gas with trace metals. The same model gives the free-electron
fraction :math:`x_e = n_e/n_{tot}` that sets the Ohmic and ambipolar diffusivities
(:doc:`nonideal_mhd`). Keys: ``<mhd>/eos = general``, ``<mhd>/general_eos = table``.
Tests: :doc:`tests_eos`.

Composition model
-----------------

The physics is a host-side function of :math:`(\rho, T)` in cgs, evaluated only when the table
is built (:src:`eos_composition.hpp:1-40 <src/eos/eos_composition.hpp#L1-L40>`).

- **Species**: H\ :sub:`2`, H, H\ :sup:`+`, He, He\ :sup:`+`, He\ :sup:`++`, free electrons, an
  inert metal component (mass fraction :math:`Z = 1-X-Y`, mean atomic weight
  ``eos_a_metal`` = 16), and six singly ionising metal donors, Na, K, Ca, Al, Mg and Fe
  (:src:`eos_composition.hpp:17-23 <src/eos/eos_composition.hpp#L17-L23>`).
- **Equilibria**: H\ :sub:`2` :math:`\leftrightarrow` 2H with the dissociation constant from
  the H\ :sub:`2` rotational (ortho/para, nuclear spin included) and harmonic vibrational
  partition functions; Saha equations for H, He, He\ :sup:`+` and the donors with
  ground-state statistical weights
  (:src:`eos_composition.hpp:296-313 <src/eos/eos_composition.hpp#L296-L313>`,
  :src:`eos_composition.hpp:434-460 <src/eos/eos_composition.hpp#L434-L460>`).
- **Closure**: charge neutrality, solved as one root find on :math:`n_e` (bisection in
  :math:`\ln n_e` over 40 decades below :math:`n_H + 2n_{He}`, to :math:`10^{-13}` in
  :math:`\ln n_e`); hydrogen nuclei are conserved exactly
  (:src:`eos_composition.hpp:462-498 <src/eos/eos_composition.hpp#L462-L498>`). Below
  the 40-decade floor :math:`x_e` is returned as the floor (about :math:`10^{-40}`).
- **Energy**: translational :math:`\tfrac32 nkT` of all particles, H\ :sub:`2` rotation and
  vibration, and the chemical energy of dissociation and ionisation, measured from
  "all H in ground-state H\ :sub:`2`, He neutral"
  (:src:`eos_composition.hpp:500-538 <src/eos/eos_composition.hpp#L500-L538>`). Pressure
  :math:`p = n_{tot}kT`, :math:`\mu = \rho/(n_{tot}m_u)`.
- **Metal donors**: number abundance per H nucleus (solar, scaled by
  :math:`10^{[M/H]}`), first ionisation potential, statistical-weight factor
  (:src:`eos_composition.hpp:154-164 <src/eos/eos_composition.hpp#L154-L164>`). The donors
  are part of the inert lump already, so they add electrons but leave :math:`\mu`
  unchanged to about :math:`10^{-4}`. Only the first ionisation is tracked. Off by default
  (``eos_metal_ionization``); on in production. Below about 4000 K they supply
  essentially all free electrons.
- **Condensation** (``eos_metal_condensation``): each donor is removed from the gas below
  its own condensation temperature,
  :math:`10^4/T_{cond} = a - b\log p + d(\log p)^2 - c\,[M/H]` (p total pressure in bar,
  clamped to :math:`10^{-8}`-:math:`10^3` bar), with a tanh switch 5 % wide in T. Curves:
  Na\ :sub:`2`\ S and KCl (Morley et al. 2012), CaAl\ :sub:`4`\ O\ :sub:`7` and
  Al\ :sub:`2`\ O\ :sub:`3` (Wakeford et al. 2017), Mg\ :sub:`2`\ SiO\ :sub:`4` and Fe
  (Visscher, Lodders & Fegley 2010)
  (:src:`eos_composition.hpp:85-144 <src/eos/eos_composition.hpp#L85-L144>`,
  :src:`eos_composition.hpp:372-400 <src/eos/eos_composition.hpp#L372-L400>`). Only the
  electron donation is removed; the condensed mass stays in the gas mass and particle
  count. ``eos_metal_tcond`` > 0 replaces the curves by one temperature for all donors.
- **Metallicity**: ``eos_metal_mh`` ([M/H] in dex) defaults to ``<problem>/met`` when that
  exists, so the electron donors follow the opacity metallicity
  (:src:`eos_table.cpp:91-100 <src/eos/eos_table.cpp#L91-L100>`). It scales the donors
  only; :math:`X` and :math:`Y` are ``eos_xh``, ``eos_yhe`` (defaults 0.7381, 0.2485).

.. figure:: figures/general_eos/composition.png
   :alt: x_e and mu against T
   :width: 100%

   The composition model at c3ee3a77c (``eos_composition.hpp`` compiled on its own,
   gcm_work/mhd/eosmodel/eoscurves.cpp), on four isobars (10\ :sup:`-5`, 10\ :sup:`-3`,
   10\ :sup:`-1`, 10 bar). Left: :math:`x_e` with donors and condensation (solid, the
   production setting), donors without condensation (dashed) and H/He only (dotted).
   Right: :math:`\mu`. Crosses: an independent Python solution of the same equilibria
   (NIST ground-state weights, scipy root find; gcm_work/mhd/saha_indep.py). Read: the metals
   raise :math:`x_e` by many orders of magnitude below 4000 K; condensation changes
   :math:`x_e` only where it is already below about 10\ :sup:`-16` (at most 19 % above that on
   these isobars), because Na and K, which carry the electrons below 2000 K, condense last; :math:`\mu` falls from 2.33 (H\ :sub:`2`) to 1.26 (H) across
   dissociation and towards 0.6 with H ionisation. Agreement of the two solutions is given
   in :doc:`tests_eos`.

.. figure:: figures/general_eos/xe_map.png
   :alt: log x_e map
   :width: 80%

   :math:`\log_{10} x_e` of the production composition (solar, donors and condensation on)
   over temperature and pressure, with the condensation curves of Na\ :sub:`2`\ S (Na),
   KCl (K), Fe and Mg\ :sub:`2`\ SiO\ :sub:`4` (Mg) used by the model (white). Values below
   :math:`10^{-16}` are shown at :math:`10^{-16}`.

The table
---------

The model is sampled once at setup onto a uniform grid in
:math:`(x, y) = (\log_{10}\rho, \log_{10}T)` (cgs, K)
(:src:`eos_table.cpp:170-196 <src/eos/eos_table.cpp#L170-L196>`):

- **Surfaces**: :math:`\log_{10}(e_{gas}/\rho)`, :math:`\log_{10}(p_{gas}/\rho)`,
  :math:`\mu` and :math:`\log_{10}x_e`; each with its node derivatives
  :math:`\partial_x`, :math:`\partial_y`, :math:`\partial_{xy}` from central differences of
  the model itself (steps 1e-5 and 1e-3)
  (:src:`eos_table.cpp:223-277 <src/eos/eos_table.cpp#L223-L277>`).
- **Interpolation**: bicubic Hermite. :math:`\chi_\rho`, :math:`\chi_T`, :math:`c_v` are the
  derivatives of the interpolant, so :math:`\Gamma_1 = \chi_\rho + p\chi_T^2/(\rho T c_v)`
  holds on the interpolated surface (thermodynamic consistency)
  (:src:`eos_table.hpp:25-35 <src/eos/eos_table.hpp#L25-L35>`,
  :src:`eos.hpp:604-618 <src/eos/eos.hpp#L604-L618>`). The sound speed and the Riemann
  solvers use this :math:`\Gamma_1`.
- **Off the table**: linear extrapolation from the edge value and slope (C\ :sup:`1`,
  keeps :math:`p > 0` and :math:`e(T)` monotonic)
  (:src:`eos_table.hpp:37-43 <src/eos/eos_table.hpp#L37-L43>`).
- **Grid keys**: ``eos_logd_min/max``, ``eos_logt_min/max``, ``eos_dlog`` (default 0.05),
  ``eos_dlogd`` (default ``eos_dlog``), ``eos_dlogt`` (default ``0.2 eos_dlog``, five times
  finer in T, where dissociation and ionisation fronts are narrow). Production:
  :math:`\log\rho \in [-19, 0]`, :math:`\log T \in [1.5, 6]`, 0.05 x 0.01 dex,
  381 x 451 nodes.
- **Radiation** (``eos_radiation``, off in production) is added analytically on top of the
  tabulated gas part.
- ``eos_table_dump`` writes the :math:`e` and :math:`p` node values for post-processing
  (:src:`eos_table.cpp:348-376 <src/eos/eos_table.cpp#L348-L376>`).

Inversions and what the solver gets
-----------------------------------

- :math:`T(\rho, e)`: once per cell per stage in the primitive recovery, a Newton iteration on
  :math:`\log T` with bisection safeguard (bisect whenever the Newton step leaves the bracket
  or does not halve it), warm-started from the cached temperature of the cell, tolerance
  :math:`10^{-13}` in :math:`\log_{10}T` (double precision)
  (:src:`eos_table.hpp:370-424 <src/eos/eos_table.hpp#L370-L424>`). The result is clamped
  to the tabulated T range and the clamp is counted
  (:src:`eos_table.hpp:593-639 <src/eos/eos_table.hpp#L593-L639>`).
- :math:`T(\rho, p)` and :math:`\rho(p, T)` use the same solver (setup and floors).
- Per cell the solver then has :math:`T`, :math:`p`, :math:`\Gamma_1` (sound speed),
  :math:`\mu` (:src:`eos.hpp:904-918 <src/eos/eos.hpp#L904-L918>`), and, for the
  resistivity only, :math:`x_e` from its own Hermite patch
  (:src:`eos_table.hpp:695-708 <src/eos/eos_table.hpp#L695-L708>`).
  :math:`n_e = x_e\,n_{tot}`, :math:`n_{tot} = \rho/(\mu m_u)`.

How :math:`x_e` reaches the resistivities
-----------------------------------------

- **General EOS**: ``ohmic_resistivity = eos`` and ``ambipolar = eos`` read
  :math:`x_e(\rho, T)` from the table at the cell's cached temperature
  (:src:`resistivity.cpp:400-425 <src/diffusion/resistivity.cpp#L400-L425>`), unless the
  advected tracer is on (production), which relaxes towards this value
  (:doc:`nonideal_mhd`).
- **Ideal gas**: with ``ohmic_resistivity = eos`` the table is built for :math:`x_e` alone
  and the thermodynamics stay ideal; :math:`T = p/(R_{gas}\rho)` uses the fixed
  :math:`\mu` of ``<problem>/Rgas``. Where the real :math:`\mu` differs (across
  H\ :sub:`2` dissociation) the temperature, and so :math:`x_e`, is off
  (:src:`eos.cpp:611-664 <src/eos/eos.cpp#L611-L664>`).
- A run that asks for :math:`x_e` without a table stops with an error instead of running
  with zero electrons (:src:`resistivity.cpp:365-379 <src/diffusion/resistivity.cpp#L365-L379>`).

Limitations
-----------

- **Thermal equilibrium only.** The model is local thermodynamic (Saha) equilibrium at the
  gas temperature. The code has **no photoionisation**, **no non-LTE ionisation**, and **no
  chemical kinetics** beyond the one relaxation equation of the optional :math:`x_e`
  tracer (radiative recombination towards Saha; :doc:`nonideal_mhd`).
- **No other molecules or ions**: no H\ :sup:`-`, H\ :sub:`2`\ :sup:`+`, H\ :sub:`3`\ :sup:`+`,
  no metal-bearing molecules; metals do not change :math:`\mu` or the energy beyond their
  ionisation energy.
- **Ground-state weights** for the donors: accurate for the alkalis, less so for Fe
  (true partition function about 1.5-2x the ground-state value near 3000-5000 K)
  (:src:`eos_composition.hpp:83-87 <src/eos/eos_composition.hpp#L83-L87>`).
- **No Coulomb corrections, degeneracy or pressure ionisation**: valid for
  non-degenerate, weakly coupled gas (:src:`eos_composition.hpp:30-34 <src/eos/eos_composition.hpp#L30-L34>`).
- **Condensation is local**: no cloud formation, rain-out or depletion of the column; the
  condensed donors simply stop donating electrons.

Keys
----

+----------------------------+----------------+-----------------+-------------------------------------+
| key (``<mhd>``)            | default        | production      | meaning                             |
+============================+================+=================+=====================================+
| ``eos``                    |                | ``general``     |                                     |
+----------------------------+----------------+-----------------+-------------------------------------+
| ``general_eos``            | ``gamma``      | ``table``       | tabulated composition EOS           |
+----------------------------+----------------+-----------------+-------------------------------------+
| ``eos_xh``, ``eos_yhe``    | 0.7381, 0.2485 | 0.7381, 0.2485  | H and He mass fractions             |
+----------------------------+----------------+-----------------+-------------------------------------+
| ``eos_h2``                 | true           | true            | H\ :sub:`2` dissociation            |
+----------------------------+----------------+-----------------+-------------------------------------+
| ``eos_ionization``         | true           | true            | H, He Saha ionisation               |
+----------------------------+----------------+-----------------+-------------------------------------+
| ``eos_metal_ionization``   | false          | true            | Na K Ca Al Mg Fe donors             |
+----------------------------+----------------+-----------------+-------------------------------------+
| ``eos_metal_condensation`` | false          | true            | per-donor condensation curves       |
+----------------------------+----------------+-----------------+-------------------------------------+
| ``eos_metal_mh``           | ``problem/met``| run's [M/H]     | donor metallicity [dex]             |
+----------------------------+----------------+-----------------+-------------------------------------+
| ``eos_radiation``          | false          | false           | add :math:`aT^4` analytically       |
+----------------------------+----------------+-----------------+-------------------------------------+
| ``eos_logd_min/max``       | -14, 2         | -19, 0          | table range in log rho [cgs]        |
+----------------------------+----------------+-----------------+-------------------------------------+
| ``eos_logt_min/max``       | 1.5, 8         | 1.5, 6          | table range in log T [K]            |
+----------------------------+----------------+-----------------+-------------------------------------+
| ``eos_dlog``               | 0.05           | 0.05            | spacing; T spacing 0.2x by default  |
+----------------------------+----------------+-----------------+-------------------------------------+
