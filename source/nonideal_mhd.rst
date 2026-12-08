Non-ideal MHD: Ohmic and ambipolar diffusion
============================================

This page describes the non-ideal MHD terms of the hot-Jupiter runs: Ohmic diffusion,
ambipolar diffusion, where their coefficients come from, how they are discretised and
integrated in time, and the caps that keep the time step finite. Tests:
:doc:`tests_nonideal`. The electron fraction they use: :doc:`general_eos`.

What is in the code
-------------------

- **Ohmic diffusion**, ``<mhd>/ohmic_resistivity = constant | perna | eos``.
- **Ambipolar diffusion**, ``<mhd>/ambipolar = none | constant | eos``
  (:src:`resistivity.cpp:41-58 <src/diffusion/resistivity.cpp#L41-L58>`).
- **No Hall effect.** The code has no Hall term
  (:src:`resistivity.hpp:9-11 <src/diffusion/resistivity.hpp#L9-L11>`).
- **No ion-neutral two-fluid model in the hot-Jupiter path.** The code contains a separate
  two-fluid ion-neutral module (used by the built-in ``cshock`` test); the hot-Jupiter runs
  do not use it. Ambipolar diffusion there is the single-fluid (strong-coupling) form below.

Both terms enter Ohm's law as an extra electric field on the cell edges,

.. math::

   \mathbf E = -\mathbf v\times\mathbf B + \eta_O\,\mathbf J
     + \eta_A\left(\mathbf J - \frac{(\mathbf J\cdot\mathbf B)\,\mathbf B}{B^2}\right),
   \qquad \mathbf J = \nabla\times\mathbf B,

in the code's Heaviside-Lorentz units (magnetic pressure :math:`B^2/2`). The diffusivities
:math:`\eta_O` and :math:`\eta_A` have units of cm\ :sup:`2` s\ :sup:`-1`.

Ohmic diffusivity
-----------------

``ohmic_resistivity = eos`` (the hot-Jupiter setting) adds two collision channels
(:src:`resistivity.hpp:257-285 <src/diffusion/resistivity.hpp#L257-L285>`):

.. math::

   \eta_O = \frac{230\,\sqrt{T}}{\max(x_e,\ x_{e,\min})}
          + \frac{5.2\times10^{11}\,\ln\Lambda}{T^{3/2}},
   \qquad x_{e,\min} = \frac{230\sqrt T}{\eta_{\max}},
   \qquad \ln\Lambda = 20,

then :math:`\eta_O \le \eta_{\max}` (``<mhd>/max_eta``). :math:`T` is in kelvin and
:math:`x_e = n_e/n_{tot}`. The first term is electron-neutral scattering (Blaes & Balbus
1994), the second electron-ion (Spitzer). ``max_eta`` is applied twice: first as a floor on
:math:`x_e`, then as a cap on the sum.

- **Default cap.** On a fresh hot-Jupiter start with ``ohmic_resistivity = eos`` and no
  ``max_eta``, the code sets ``max_eta = 1e15`` cm\ :sup:`2` s\ :sup:`-1`
  (:src:`deep_hot_jupiter_rt_defaults.cpp:94-100 <src/pgen/deep_hot_jupiter_rt_defaults.cpp#L94-L100>`).
  The production keys use 1e15.
- **Temperature.** With the general EOS, :math:`T` is the cached temperature of the
  primitive recovery; with an ideal gas, :math:`T = p/(R_{gas}\rho)` from
  ``<problem>/Rgas`` (:src:`resistivity.cpp:400-416 <src/diffusion/resistivity.cpp#L400-L416>`).
- **Units.** The coefficient is computed in cm\ :sup:`2` s\ :sup:`-1` and used as a code
  diffusivity, which is right for the hot-Jupiter runs because they run in cgs
  (``<units>`` length and time 1 cm, 1 s) (:src:`ambipolar.cpp:52-53 <src/diffusion/ambipolar.cpp#L52-L53>`).
- ``constant``: :math:`\eta_O` = ``<mhd>/eta_ohm_const`` everywhere.
  ``perna``: a potassium-only Saha fit (Perna et al. 2010), kept for old runs
  (:src:`resistivity.hpp:287-301 <src/diffusion/resistivity.hpp#L287-L301>`).

Ambipolar diffusivity
---------------------

:math:`\eta_A = \min(c_A\,B^2,\ \eta_{A,\max})` per cell
(:src:`resistivity.hpp:186-192 <src/diffusion/resistivity.hpp#L186-L192>`), with

- ``ambipolar = constant``: :math:`c_A` = ``<mhd>/eta_ad`` (the Athena++ convention
  :math:`\eta_A = \eta_{ad}B^2`);
- ``ambipolar = eos`` (:src:`ambipolar.cpp:47-118 <src/diffusion/ambipolar.cpp#L47-L118>`):

  .. math::

     \eta_A = \frac{B_G^2}{4\pi\,\gamma_{in}\,\rho_i\,\rho_n},\qquad
     \rho_i = \min(x_e n_{tot} m_{ion},\ \rho/2),\quad \rho_n = \rho-\rho_i,\quad
     \gamma_{in} = \frac{\langle\sigma v\rangle_{in}}{m_{ion} + \mu m_u},

  with :math:`B_G^2 = 4\pi p_{unit} B^2` the field in gauss,
  :math:`m_{ion}` = ``<mhd>/ad_mion_amu`` (default 30 amu, a Na\ :sup:`+`/K\ :sup:`+`/Fe\ :sup:`+`
  mix) and :math:`\langle\sigma v\rangle_{in}` = ``<mhd>/ad_sigv_in`` (default
  1.9e-9 cm\ :sup:`3` s\ :sup:`-1`, the Langevin rate of Draine, Roberge & Dalgarno 1983).
  :math:`\mu` is the mean molecular weight of the whole gas.
- **Cap.** :math:`\eta_{A,\max}` = ``<mhd>/max_eta_ad``; default ``max_eta`` when the Ohmic
  coefficient is ``eos`` or ``perna``, else none
  (:src:`resistivity.cpp:270-278 <src/diffusion/resistivity.cpp#L270-L278>`). Where
  :math:`x_e = 0` the coefficient is set to 1e300 so that the cap, not a division by zero,
  decides.
- **Default.** At c3ee3a77c, on a fresh start, ``ambipolar = eos`` is switched on when
  ``ohmic_resistivity = eos`` and the advected :math:`x_e` tracer (below) is on
  (:src:`mhd.cpp:86-99 <src/mhd/mhd.cpp#L86-L99>`); the choice is written to the start-up
  "defaults" log only. The production decks name ``ambipolar = eos`` explicitly. See
  :ref:`ohmeos-1207` for the change that makes these keys explicit.

.. figure:: figures/nonideal_mhd/eta_of_T.png
   :alt: eta_O and eta_A against T
   :width: 80%

   :math:`\eta_O` (solid) and :math:`\eta_A` for B = 10 G (dashed) and 100 G (dotted) against
   temperature on three isobars, from the code's formulas above with ``max_eta = 1e15``
   (grey line) and the default ``ad_mion_amu``, ``ad_sigv_in``. :math:`x_e` and :math:`\mu`
   are the composition model of :doc:`general_eos` (solar, donors and condensation on),
   evaluated with the model source at c3ee3a77c. Read: :math:`\eta_O` grows by orders of
   magnitude as the gas cools and reaches the cap below about 1000-1300 K; above about
   6000 K the Spitzer term takes over. :math:`\eta_A \propto B^2/(x_e\rho^2)` exceeds
   :math:`\eta_O` at low pressure (10\ :sup:`-5` bar for both fields, 10\ :sup:`-3` bar
   for 100 G) and is negligible at 0.1 bar.

Where :math:`x_e` comes from
----------------------------

Two sources, chosen by ``<mhd>/xe_tracer``:

- **Local Saha** (``xe_tracer = false``): :math:`x_e(\rho, T)` from the tabulated
  composition model of the EOS (:doc:`general_eos`), read through its own Hermite patch
  (:src:`eos_table.hpp:695-708 <src/eos/eos_table.hpp#L695-L708>`). An ideal-gas run can
  have the same table built for :math:`x_e` alone; its thermodynamics stay ideal
  (:src:`eos.cpp:611-664 <src/eos/eos.cpp#L611-L664>`).
- **Advected tracer** (``xe_tracer = true``, at c3ee3a77c the fresh-start default with an
  ``eos`` resistivity, and the production setting, named in the decks; :src:`mhd.cpp:71-85 <src/mhd/mhd.cpp#L71-L85>`).
  One passive scalar carries :math:`y = n_e/n_H` (electrons per H nucleus, so that
  :math:`\rho y` is conserved by advection). Once per cycle, operator split, :math:`n_e`
  relaxes towards the Saha value :math:`n_{eq} = x_{eq} n_{tot}` by radiative recombination,

  .. math::

     \frac{dn_e}{dt} = \alpha(T)\,(n_{eq}^2 - n_e^2),

  solved by backward Euler over the cycle (exact positive root, unconditionally stable),
  then capped at :math:`\max(n_{eq}, n_{don})` with :math:`n_{don}` all gas-phase donors
  singly ionised (:src:`mhd_tracers.cpp:116-195 <src/mhd/mhd_tracers.cpp#L116-L195>`,
  :src:`xe_tracer.hpp:9-35 <src/mhd/xe_tracer.hpp#L9-L35>`). :math:`\alpha` is the
  Verner & Ferland (1996) radiative recombination rate of Na\ :sup:`+` times
  ``<mhd>/xe_alpha_fac`` (default 1). Where recombination is fast (dayside) :math:`x_e`
  is the Saha value; where it is slow, ionised gas carried to the nightside keeps its
  electrons. The resistivities then read :math:`x_e = y\,n_H/n_{tot}`
  (:src:`resistivity.cpp:416-425 <src/diffusion/resistivity.cpp#L416-L425>`).
  Photoionisation is not in this source term (the code has none; :doc:`general_eos`).

The coefficients are refreshed from the current state at every RK stage (explicit path) or
once per super-step (RKG path) (:src:`mhd_tasks.cpp:895-904 <src/mhd/mhd_tasks.cpp#L895-L904>`)
and after the tracer source term (:src:`mhd_tracers.cpp:83-96 <src/mhd/mhd_tracers.cpp#L83-L96>`).

.. figure:: figures/nonideal_mhd/kelt20b_xe_eta.png
   :alt: x_e and eta in KELT-20b
   :width: 100%

   :math:`x_e` (left) and :math:`\eta_O` (right) against pressure in KELT-20b runs: hydro run
   at 130 rotations (black) and MHD run with a 100 G polar dipole at 106 rotations (red);
   dayside (solid; within 60 degrees of the substellar point) and terminator (dashed; within
   15 degrees of the limb) solid-angle-weighted means of the logarithms per 0.1 dex of pressure. Post
   processed from the dumps: :math:`x_e` is the local Saha value of the same composition
   model (solar, donors and condensation on) at each cell's :math:`(\rho, T)`, and
   :math:`\eta_O` the code's formula with the 1e15 cap (grey). It is the equilibrium
   value, not the run's advected tracer. Read: :math:`x_e` spans about 10\ :sup:`-9` to
   10\ :sup:`-3.4`, rising with height; the
   terminator is up to about two decades less ionised than the dayside between
   10\ :sup:`-3` and 10\ :sup:`-1` bar, and :math:`\eta_O` stays between 10\ :sup:`7.9` and
   10\ :sup:`12.7` cm\ :sup:`2` s\ :sup:`-1`, far below the 1e15 cap, in these horizontal
   means.

Discretisation
--------------

- **Edge EMFs and constrained transport.** :math:`\eta_O\mathbf J` and the ambipolar EMF are
  formed on the cell edges and added to the ideal edge EMF before the constrained-transport
  update (:src:`resistivity.cpp:913-1003 <src/diffusion/resistivity.cpp#L913-L1003>`), so
  the face-centred field keeps :math:`\nabla\cdot\mathbf B = 0` to round-off, as in ideal MHD.
  :math:`\mathbf J` is the discrete curl of the face field (Stokes theorem around each
  edge); :math:`\eta` on an edge is the mean of the cells around it.
- **Energy.** The resistive Poynting flux :math:`\mathbf E_{res}\times\mathbf B` is added to
  the energy flux on every face, built from the same edge EMFs
  (:src:`resistivity.cpp:1005-1115 <src/diffusion/resistivity.cpp#L1005-L1115>`). Total
  energy is therefore conserved, and Joule heating :math:`\eta J^2` appears as the gain of
  internal energy; there is no separate heating source.
- **Ambipolar stencil.** It follows Athena++ (``FieldDiffusion::AmbipolarEMF``): the
  component of :math:`\mathbf J` along the edge from the curl, the other two averaged from
  the neighbouring edges, :math:`\mathbf B` from the adjacent faces and cells
  (:src:`ambipolar.cpp:7-27 <src/diffusion/ambipolar.cpp#L7-L27>`).
- **Spherical polar.** Orthonormal :math:`(r,\theta,\phi)` components; at the poles the
  ghost row across the axis is the polar mirror (same file).
- **Cubed sphere.** The panel basis is not orthogonal, so the curl is taken in two passes:
  Stokes theorem around the loop of cell centres gives :math:`\mathbf J` in the face-normal
  frame, which is then rotated into the covariant edge frame of the EMFs
  (:src:`resistivity_gnomonic.cpp:6-31 <src/diffusion/resistivity_gnomonic.cpp#L6-L31>`);
  the Poynting flux rotates the edge EMF into the orthonormal frame of the cell-centred field
  (:src:`resistivity.cpp:1046-1052 <src/diffusion/resistivity.cpp#L1046-L1052>`). The
  ambipolar EMF has its own cubed-sphere routine
  (:src:`ambipolar.cpp:344 <src/diffusion/ambipolar.cpp#L344>`).
- **Walls.** ``<mhd>/wall_conducting`` and the hot-Jupiter ``wall_mhd_mirror`` keys set the
  tangential resistive EMF to zero on the wall faces, so the resistive Poynting flux through
  them is zero (:src:`resistivity.cpp:1025-1031 <src/diffusion/resistivity.cpp#L1025-L1031>`).

Time integration
----------------

Two paths, chosen by ``<mhd>/use_rkg_sts``.

**Explicit** (``use_rkg_sts = false``). The resistive EMF and Poynting flux are added inside
each stage of the RK integrator (:src:`mhd_tasks.cpp:283-285 <src/mhd/mhd_tasks.cpp#L283-L285>`,
:src:`mhd_tasks.cpp:551-553 <src/mhd/mhd_tasks.cpp#L551-L553>`), and the step obeys

.. math::

   \Delta t \le C\,f\,\min_{cells,d}\frac{\Delta x_d^2}{\eta_O + \eta_A},\qquad
   f = \tfrac16,\ \tfrac14,\ \tfrac12\ \text{in 3-D, 2-D, 1-D},

with :math:`C` the CFL number and :math:`\Delta x_d` physical lengths
(:src:`resistivity.cpp:1240-1320 <src/diffusion/resistivity.cpp#L1240-L1320>`,
:src:`mesh.cpp:1460-1471 <src/mesh/mesh.cpp#L1460-L1471>`).

**RKG2 super-time-stepping** (``use_rkg_sts = true``; the fresh-start default of a resistive
hot-Jupiter run, :src:`deep_hot_jupiter_rt_defaults.cpp:116-124 <src/pgen/deep_hot_jupiter_rt_defaults.cpp#L116-L124>`).
The resistive operator is split from the hydro RK stages and advanced by an explicit
Runge-Kutta-Gegenbauer super-step of :math:`s` stages
(:src:`resistivity_rkg_tasks.cpp:85-127 <src/diffusion/resistivity_rkg_tasks.cpp#L85-L127>`):

.. math::

   s = \max\!\left(3,\ \left\lceil -\tfrac12 + \sqrt{\tfrac94 + 4\,\Delta t/\Delta t_{diff}}\ \right\rceil\right),

i.e. :math:`s^2 + s - 2 \ge 4\,\Delta t/\Delta t_{diff}`. With the Gegenbauer parameter
:math:`\alpha = 1/2` used here the stage coefficients are those of RKL2 (Meyer, Balsara &
Aslam 2014): second order in :math:`\Delta t` for any :math:`s`. Nothing is implicit.

- The resistive limit does **not** cap the mesh step on this path; it only sets :math:`s`
  (:src:`mesh.cpp:1462-1470 <src/mesh/mesh.cpp#L1462-L1470>`).
- **"rkgdt"** (``<mhd>/rkg_dt_safety``, file
  :src:`resistivity_rkgdt.cpp:6-31 <src/diffusion/resistivity_rkgdt.cpp#L6-L31>`) is not an
  implicit solver: it replaces the isotropic :math:`\Delta t_{diff} = C\,\Delta x^2/(6\eta)`
  by safety :math:`\times` the forward-Euler limit :math:`2/\lambda_{max}` from a per-cell bound
  on the operator's largest eigenvalue (thin radial cells set it). Fresh-start default 0.8
  on the cubed sphere and spherical polar (:src:`resistivity.cpp:160-168 <src/diffusion/resistivity.cpp#L160-L168>`).
- **Splitting.** Default Lie (one super-step after the RK stages). ``rkg_strang = true``
  splits it into two halves around the RK stages (Strang, second order);
  ``rkg_strang_fuse = true`` merges the closing half of one cycle with the opening half of
  the next. Both are fresh-start defaults with STS on a single-level mesh
  (:src:`resistivity.cpp:109-155 <src/diffusion/resistivity.cpp#L109-L155>`,
  :src:`driver.cpp:655-700 <src/driver/driver.cpp#L655-L700>`).
- ``rkg_lean`` skips work the intermediate super-stages do not need (uniform cubed sphere
  only; :src:`resistivity.hpp:105-109 <src/diffusion/resistivity.hpp#L105-L109>`).

Caps and the Alfvén-speed floor
-------------------------------

- ``max_eta``, ``max_eta_ad``: caps on :math:`\eta_O` and :math:`\eta_A` (above). They bound
  :math:`\Delta t_{diff}` and so the stage count. The capped cells are cold, weakly ionised
  gas where the coupling is already negligible.
- ``<mhd>/valfven_max_cgs`` (cm s\ :sup:`-1`) is **not** a cap on a speed in the equations. It
  is a density floor: wherever :math:`B^2/\rho > v_{A,max}^2` the primitive recovery raises
  :math:`\rho` to :math:`B^2/v_{A,max}^2`, keeping momentum and total energy (so the
  velocity drops) (:src:`eos.hpp:111-123 <src/eos/eos.hpp#L111-L123>`,
  :src:`general_mhd.cpp:166-184 <src/eos/general_mhd.cpp#L166-L184>`,
  :src:`ideal_mhd.cpp:131-148 <src/eos/ideal_mhd.cpp#L131-L148>`). It keeps the tenuous,
  strongly magnetised top of the nightside from setting the time step. Fresh hot-Jupiter
  MHD default 2e6 cm s\ :sup:`-1`
  (:src:`deep_hot_jupiter_rt_defaults.cpp:101-107 <src/pgen/deep_hot_jupiter_rt_defaults.cpp#L101-L107>`);
  the production keys use 5e6 to 1e7.
- ``<mhd>/valfven_noinfall_fac`` (default 4 with the floor on a radial grid): where
  :math:`\rho \le` fac :math:`B^2/v_{A,max}^2`, inward radial momentum and its kinetic energy
  are removed, so floor gas does not rain into the atmosphere
  (:src:`eos.hpp:125-136 <src/eos/eos.hpp#L125-L136>`, :src:`mhd.cpp:58-67 <src/mhd/mhd.cpp#L58-L67>`).
  ``<mhd>/floor_tracer`` books the mass the floor adds.
- ``<mhd>/boris_c`` is a separate, optional Alfvén-speed limiter (Boris correction); it is
  off unless named (:src:`eos.hpp:138-156 <src/eos/eos.hpp#L138-L156>`).

Keys
----

+--------------------------+-------------------------------+------------------------------------------+
| key (``<mhd>``)          | production value              | meaning                                  |
+==========================+===============================+==========================================+
| ``ohmic_resistivity``    | ``eos``                       | :math:`\eta_O` from :math:`x_e`, T       |
+--------------------------+-------------------------------+------------------------------------------+
| ``max_eta``              | 1e15                          | cap on :math:`\eta_O` (and default for   |
|                          |                               | ``max_eta_ad``)                          |
+--------------------------+-------------------------------+------------------------------------------+
| ``ambipolar``            | ``eos``                       | :math:`\eta_A` from :math:`x_e`, B       |
+--------------------------+-------------------------------+------------------------------------------+
| ``ad_mion_amu``,         | 30, 1.9e-9 (defaults)         | ion mass, ion-neutral rate               |
| ``ad_sigv_in``           |                               |                                          |
+--------------------------+-------------------------------+------------------------------------------+
| ``xe_tracer``            | ``true``                      | advected :math:`x_e` with recombination  |
+--------------------------+-------------------------------+------------------------------------------+
| ``use_rkg_sts``          | ``true``                      | RKG2 super-time-stepping                 |
+--------------------------+-------------------------------+------------------------------------------+
| ``rkg_dt_safety``        | 0.8                           | forward-Euler :math:`\Delta t_{diff}`    |
+--------------------------+-------------------------------+------------------------------------------+
| ``rkg_strang``,          | ``true``, ``true``            | Strang splitting, fused halves           |
| ``rkg_strang_fuse``      |                               |                                          |
+--------------------------+-------------------------------+------------------------------------------+
| ``valfven_max_cgs``      | 5e6 - 1e7                     | Alfvén-speed density floor               |
+--------------------------+-------------------------------+------------------------------------------+
| ``valfven_noinfall_fac`` | 4                             | no infall in floor-dominated cells       |
+--------------------------+-------------------------------+------------------------------------------+


The Ohmic and ambipolar heating measured in the production MHD runs, and its comparison with the kinematic model
of Knierim et al. (2022), are on :doc:`ohmic_dissipation`.

.. _ohmeos-1207:

Explicit keys (ohmeos-1207)
---------------------------

Commit ``e8c9507bf`` (branch ``dhj-ohmeos-explicit-1207``, on top of c3ee3a77c; local, not yet
on GitHub) removes the implicit switch-on described above:

- On a **fresh start**, a run with ``ohmic_resistivity = eos`` (or ``ambipolar = eos``) and an
  EOS that carries :math:`x_e` stops with a FATAL error that names the missing keys unless
  ``<mhd>/xe_tracer`` and, with ``ohmic_resistivity = eos`` and the tracer on,
  ``<mhd>/ambipolar`` are given (``xe_tracer = true`` and ``ambipolar = eos`` as in the
  production decks, or ``false`` / ``none``).
- On a **restart** nothing changes: the keys stored in the restart file are used; a file
  without them keeps the earlier rule and the run prints one ``NOTE: restart without ...``
  line saying what was applied.
- The decks of the repository that relied on the default now name the values it gave; the
  test deck ``mhd_eos_electrons`` names ``xe_tracer = false``, ``ambipolar = none``, so its
  ``eos`` runs are Ohmic only, like its constant-:math:`\eta` runs (:doc:`tests_eos`).

Gate: the EOS and MHD regression tests of the repository pass (``mhd_eos_electrons``,
``mhd_general_eos``, ``mhd_general_eos_table``, ``hydro_general_eos``,
``hydro_general_eos_table``, ``xe_tracer``); the ambipolar Alfvén-wave runs and a 3-cycle
restart of the KELT-20b MHD 100 G production restart file give dumps and restart files
identical bit for bit to those of c3ee3a77c.
