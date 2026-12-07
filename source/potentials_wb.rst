Gravity and the well-balanced reference
=======================================

This page lists the gravitational potentials the ``deep_hot_jupiter_rt`` (dhj) problem
generator supports, the keys that select them, and the well-balanced (WB) scheme that keeps
a hydrostatic atmosphere in each of them at rest. Tests: :doc:`tests_wb`.

Frame and sign convention
-------------------------

The grid is centred on the planet and corotates with the orbit: the planet is tidally
locked, its spin axis is the orbital axis :math:`\hat z`, and the frame turns at
:math:`\Omega =` ``problem/omega`` (production decks: :math:`2\pi/P_\mathrm{orb}`). All
dimensional ``<problem>`` keys are read as CGS, and the problem generator stops unless the
code units are CGS
(:src:`deep_hot_jupiter_rt.cpp:1665-1677 <src/pgen/deep_hot_jupiter_rt.cpp#L1665-L1677>`).
In the code the potential increases outward and ``grav_acc`` is :math:`-g_0`
(:src:`deep_hot_jupiter_rt.hpp:618-642 <src/pgen/deep_hot_jupiter_rt.hpp#L618-L642>`).

Potentials and their keys
-------------------------

The total potential is assembled by ``TotPotAt``:

.. math::

   \Phi_\mathrm{tot}(\mathbf r) = \Phi_p(r) \;-\; \tfrac12\,\Omega_c^2\,(r\sin\theta)^2
   \;+\; \Phi_\mathrm{tide}(\mathbf r),

(:src:`deep_hot_jupiter_rt.hpp:658-698 <src/pgen/deep_hot_jupiter_rt.hpp#L658-L698>`),
with each term switched on by its own key.

.. list-table::
   :header-rows: 1
   :widths: 22 30 48

   * - Term
     - Keys
     - What the code does
   * - Planet, constant :math:`g`
     - ``problem/grav`` (:math:`g_0`), ``problem/ap`` (:math:`r_0`)
     - Default. :math:`g = g_0`, :math:`\Phi_p = g_0 z`, :math:`z = r - r_0`
       (:src:`atm_column.hpp:68-77 <src/utils/atm_column.hpp#L68-L77>`).
       A thin-shell approximation.
   * - Planet, point mass
     - ``problem/grav_point_mass = true``
     - :math:`g = g_0 (r_0/r)^2`, :math:`\Phi_p = g_0 r_0 (1 - r_0/r)`, the same :math:`g_0`
       at :math:`r_0`; :math:`G M_p = g_0 r_0^2`. Needs a radial :math:`x_1` (spherical polar
       or cubed sphere)
       (:src:`deep_hot_jupiter_rt.cpp:1685-1693 <src/pgen/deep_hot_jupiter_rt.cpp#L1685-L1693>`).
       All production decks set it.
   * - Centrifugal
     - ``problem/rot_potential = true``
     - :math:`\Omega_c = \Omega`; the centrifugal potential joins :math:`\Phi` in the initial
       column, the ghosts and the WB arrays
       (:src:`deep_hot_jupiter_rt.cpp:1719-1722 <src/pgen/deep_hot_jupiter_rt.cpp#L1719-L1722>`).
       Off: :math:`\Omega_c = 0` in :math:`\Phi`, and the centrifugal force is an explicit
       source term.
   * - Host star, Roche tide
     - ``problem/roche = true``, ``problem/roche_a`` (:math:`a`, default 0.02571 AU)
     - :math:`\Phi_\mathrm{tide} = -GM_*/d + GM_*/a + (GM_*/a^2)\,r\mu` (companion plus
       indirect term, zero at the planet centre), :math:`d = |\mathbf r - a\hat e_*|`,
       :math:`\mu` the cosine to the substellar direction
       (:src:`roche_common.hpp:43-49 <src/pgen/roche_common.hpp#L43-L49>`).
       :math:`GM_* = \Omega^2 a^3 - G M_p` from Kepler
       (:src:`deep_hot_jupiter_rt.cpp:1760-1761 <src/pgen/deep_hot_jupiter_rt.cpp#L1760-L1761>`).
       With ``rot_potential`` this is the full Roche potential of a circular, synchronous
       orbit in the planet-centred corotating frame. ``roche_gms_scale`` (test only) scales
       :math:`GM_*`.
   * - Host star, linear tide (old)
     - ``problem/stellar_tide = true``
     - The Hill tidal acceleration :math:`\Omega^2(2x,-y,-z)` as an explicit force, not in
       :math:`\Phi`; spherical polar only, refused with ``roche``
       (:src:`deep_hot_jupiter_rt.cpp:1694-1705 <src/pgen/deep_hot_jupiter_rt.cpp#L1694-L1705>`,
       :src:`deep_hot_jupiter_rt_src.cpp:378-392 <src/pgen/deep_hot_jupiter_rt_src.cpp#L378-L392>`).
       Off by default and in production.

``problem/roche`` is refused unless ``rot_potential``, ``grav_point_mass``,
``<fluid>/wellbalance_dynamic`` + ``wb_x1``, ``etotgrav``, ``user_srcs`` and ``rt_ck`` are on,
the mesh is spherical polar or the cubed sphere, and ``stellar_tide`` and ``frame_omega`` are
off (:src:`deep_hot_jupiter_rt.cpp:1734-1758 <src/pgen/deep_hot_jupiter_rt.cpp#L1734-L1758>`).
At start-up it prints the L1 distance, :math:`\Phi(L_1)` and the area fraction of the top
shell that lies on open equipotentials (:math:`\Phi > \Phi(L_1)`), the guide for
``problem/top_bc``
(:src:`deep_hot_jupiter_rt.cpp:1775-1828 <src/pgen/deep_hot_jupiter_rt.cpp#L1775-L1828>`).

Production (the WASP-121b decks ``dhj_hyd`` and ``dhj_r1m_v8`` of ``tst/layout_invariance`` and the
WASP-189b production key set):
``grav_point_mass = true``, ``rot_potential = true``, ``roche = true``,
``stellar_tide = false``.

Coriolis and the other frame forces
-----------------------------------

The Coriolis force :math:`-2\boldsymbol\Omega\times\mathbf v` is always an explicit source
term in ``SourceFunc``. On the cubed sphere it is formed in Cartesian components and
projected on the covariant basis :math:`(\hat r, e_\xi, e_\eta)`
(:src:`deep_hot_jupiter_rt_src.cpp:401-470 <src/pgen/deep_hot_jupiter_rt_src.cpp#L401-L470>`);
in spherical polar coordinates it is written in :math:`(r,\theta,\phi)`
(:src:`deep_hot_jupiter_rt_src.cpp:344-400 <src/pgen/deep_hot_jupiter_rt_src.cpp#L344-L400>`).
A Cartesian box uses an equatorial beta plane
(:src:`deep_hot_jupiter_rt_src.cpp:477-482 <src/pgen/deep_hot_jupiter_rt_src.cpp#L477-L482>`).
The Coriolis force does no work, so it has no energy term. Every part of
:math:`-\nabla\Phi_\mathrm{tot}` that the WB scheme does not carry is added here as an
analytic force (next section).

Energy: ``etotgrav``
--------------------

With ``<fluid>/etotgrav = true`` (production) the conserved energy is
:math:`E = e + \tfrac12\rho v^2 [+ \tfrac12 B^2] + \rho\Phi_\mathrm{tot}`. The potential enters
only through the face fluxes: the energy flux gains :math:`F_\rho\,\Phi_f` on every face
(:src:`hydro_etotgrav.cpp:24-56 <src/hydro/hydro_etotgrav.cpp#L24-L56>`), and
:math:`\rho\Phi` is removed before and added back after the primitive recovery
(:src:`hydro_tasks.cpp:966-1001 <src/hydro/hydro_tasks.cpp#L966-L1001>`). The work of
gravity, centrifugal and tidal forces is therefore exact in the discrete sense, and
:math:`E` is conserved to round-off for the static potential. With ``rot_potential`` and
``etotgrav`` the centrifugal work is not added a second time by the source term
(:src:`deep_hot_jupiter_rt_src.cpp:370-373 <src/pgen/deep_hot_jupiter_rt_src.cpp#L370-L373>`).
``etotgrav`` is refused with mesh refinement
(:src:`hydro.cpp:309-319 <src/hydro/hydro.cpp#L309-L319>`).

The well-balanced scheme
------------------------

**Idea.** A stratified atmosphere at rest has :math:`\nabla p = -\rho\nabla\Phi`, with
pressure falling by many decades across the domain. A plain finite-volume step balances the
discrete pressure gradient against a discrete gravity source only to truncation error, and
the residual drives spurious winds. The dhj path uses the *dynamic*, deviation-based
WB scheme of Käppeli & Mishra (2014, 2016) for a general equation of state
(:src:`wb_background.hpp:12-61 <src/utils/wb_background.hpp#L12-L61>`):

1. Each cell :math:`i` builds a local hydrostatic background through its own state,
   :math:`dp/d\Phi = -\rho`, at the four neighbouring points
   :math:`\{i-1, i-\tfrac12, i+\tfrac12, i+1\}`, from the potential stored at the cell
   centres and faces (``phicc0``, ``phi0``). One thermodynamic closure is needed;
   ``wb_option = polytropic`` (production) lets :math:`T` vary linearly in :math:`\Phi` with
   the stencil's own slope :math:`dT/d\Phi`, so that the isothermal and the isentropic
   backgrounds are members
   (:src:`wb_background.hpp:312-330 <src/utils/wb_background.hpp#L312-L330>`,
   :src:`wb_background.hpp:452-462 <src/utils/wb_background.hpp#L452-L462>`). Other options:
   ``isothermal``, ``isentropic``, ``isodensity``, ``adaptive``, ``isentropic_dt``,
   ``adaptive_fast`` (:src:`hydro.cpp:520-541 <src/hydro/hydro.cpp#L520-L541>`).
2. The reconstruction limits only the *deviation* from this background and adds the
   background back at the faces: the internal energy always, the density only with
   ``wb_rho`` (default false, not set in the production decks), and the reconstructed
   pressure of a general EOS
   (:src:`hydro.hpp:936-949 <src/hydro/hydro.hpp#L936-L949>`). Velocities use plain PLM.
3. The gravity source is the background's own pressure difference across the cell, from
   the same cache:
   :math:`S_r = [A_+ (p_{\mathrm{bg},+} - p) + A_- (p - p_{\mathrm{bg},-})]/V`
   (:src:`deep_hot_jupiter_rt_src.cpp:322-342 <src/pgen/deep_hot_jupiter_rt_src.cpp#L322-L342>`).
   Together with the geometric source :math:`p(A_+-A_-)/V` this cancels the face pressure
   fluxes of a background state exactly, for any background, however accurately it was
   integrated.

So a state that *is* its own local hydrostatic background stays at rest to round-off, and a
state that is not feels the force :math:`-\rho\nabla\Phi + O(h^2)`.

**Directions.** Two forms are available.

.. list-table::
   :header-rows: 1
   :widths: 24 40 36

   * - Keys
     - Balanced directions
     - Remaining potential force
   * - ``wellbalance_dynamic = true``, ``wb_x1 = true``
       (``wb_dirs = x1``, default)
     - radial only (cache ``wbq0``)
     - the tangential part of :math:`-\nabla\Phi_\mathrm{tot}` (centrifugal, tide) as an
       explicit analytic force in ``SourceFunc``
       (:src:`deep_hot_jupiter_rt_src.cpp:356-400 <src/pgen/deep_hot_jupiter_rt_src.cpp#L356-L400>`,
       :src:`deep_hot_jupiter_rt_src.cpp:442-476 <src/pgen/deep_hot_jupiter_rt_src.cpp#L442-L476>`)
   * - ``+ wb_dirs = all`` (WASP-189b production key set)
     - radial and both tangential directions (caches ``wbq2``, ``wbq3``)
     - none: the tangential force is the shared WB source ``AddWbGravity``
       (:src:`deep_hot_jupiter_rt_src.cpp:566-569 <src/pgen/deep_hot_jupiter_rt_src.cpp#L566-L569>`);
       ``SourceFunc`` keeps only Coriolis

Under ``wb_dirs = all`` each cell and tangential direction carries a validity weight
:math:`w\in[0,1]` that ramps from 1 to 0 as the stencil departs from hydrostatic balance
(relative residual :math:`r` from ``wb_w_r0 = 0.1`` to ``wb_w_r1 = 0.3``) or as the flow
becomes fast (Mach from ``wb_w_m0 = 0.2`` to ``wb_w_m1 = 0.5``). A face takes the smaller
weight of its two cells, and the face state and the gravity source are the same convex
combination of the WB form and the plain form
(:src:`hydro_wball.hpp:9-30 <src/hydro/hydro_wball.hpp#L9-L30>`,
:src:`hydro.cpp:545-575 <src/hydro/hydro.cpp#L545-L575>`). The tangential source on the cubed
sphere uses the face areas and the face :math:`\sin` factor of the non-orthogonal gnomonic
basis, as the flux conversion does
(:src:`hydro_wball.cpp:314-364 <src/hydro/hydro_wball.cpp#L314-L364>`); the spherical polar
form is at :src:`hydro_wball.cpp:365-406 <src/hydro/hydro_wball.cpp#L365-L406>`. The dhj
problem generator refuses ``wb_dirs = all`` without ``rot_potential``, ``etotgrav``,
``user_srcs`` and a spherical mesh
(:src:`deep_hot_jupiter_rt.cpp:1878-1898 <src/pgen/deep_hot_jupiter_rt.cpp#L1878-L1898>`).
Hydro and MHD share one implementation (``hydro/wellbalance_impl.hpp``, ``mhd/mhd_wball.cpp``).

**Radial force bookkeeping.** With ``rot_potential`` and the dynamic WB scheme on, the radial
centrifugal force lives only in the potential (WB source), and the explicit radial term is
dropped (:src:`deep_hot_jupiter_rt_src.cpp:193 <src/pgen/deep_hot_jupiter_rt_src.cpp#L193>`).
Without WB the plain source is :math:`\rho g(r)` of the planet alone
(:src:`deep_hot_jupiter_rt_src.cpp:314-318 <src/pgen/deep_hot_jupiter_rt_src.cpp#L314-L318>`)
and the centrifugal force is explicit.

The hydrostatic reference: initial column and boundaries
--------------------------------------------------------

The WB scheme needs no stored reference state: the background is rebuilt from the current
state every stage. What is tied to the potential is the initial condition and the boundary
ghosts.

- **1-D column.** A :math:`T(p)` profile (picket-fence, or a tabulated RCE profile
  ``problem/ic_profile``, continued below the table along the adiabat of the deck's EOS with
  ``ic_adiabat_ext``) is integrated in hydrostatic balance with :math:`g(z)` of the planet
  alone (``get_init_eos_arr``,
  :src:`deep_hot_jupiter_rt.cpp:2018-2091 <src/pgen/deep_hot_jupiter_rt.cpp#L2018-L2091>`).
- **Level surfaces.** Each cell samples this column at the equivalent height of its total
  potential, :math:`z_\mathrm{eff}(\Phi_\mathrm{tot})`, the height at which
  :math:`\Phi_p` alone equals :math:`\Phi_\mathrm{tot}` (``ZEffFromPot``,
  :src:`deep_hot_jupiter_rt.hpp:668-680 <src/pgen/deep_hot_jupiter_rt.hpp#L668-L680>`;
  :src:`deep_hot_jupiter_rt.cpp:2240-2251 <src/pgen/deep_hot_jupiter_rt.cpp#L2240-L2251>`).
  The initial state is therefore barotropic, :math:`p = p(\Phi_\mathrm{tot})`, an exact
  equilibrium of the full potential in :math:`r` and in the tangential directions. With
  ``roche`` the column is extended to the largest :math:`z_\mathrm{eff}` in the domain (the
  tide raises :math:`\Phi` at the poles and terminators)
  (:src:`deep_hot_jupiter_rt.cpp:1967-1999 <src/pgen/deep_hot_jupiter_rt.cpp#L1967-L1999>`).
- **Potential arrays.** ``phicc0`` (centres) and ``phi0.x1f/x2f/x3f`` (faces) are filled with
  :math:`\Phi_\mathrm{tot}` over all cells and ghosts, on every start and restart
  (:src:`deep_hot_jupiter_rt.cpp:2789-2860 <src/pgen/deep_hot_jupiter_rt.cpp#L2789-L2860>`);
  under ``wb_dirs = all`` the tangential ghost faces as well, so two MeshBlocks see the same
  face potential (:src:`deep_hot_jupiter_rt.cpp:2718-2730 <src/pgen/deep_hot_jupiter_rt.cpp#L2718-L2730>`).
  The potential is static.
- **Inner wall.** The inner ghosts keep the initial column; with ``problem/wall_closed``
  (default true) the inner face flux uses the mirror of the first cell (zero mass flux)
  (:src:`deep_hot_jupiter_rt.cpp:357-372 <src/pgen/deep_hot_jupiter_rt.cpp#L357-L372>`).
  ``wall_wb_onesided`` (default true with the x1 WB scheme) reconstructs the wall cell's
  deviation with the one-sided slope towards the interior
  (:src:`wb_wall.hpp:6-24 <src/reconstruct/wb_wall.hpp#L6-L24>`,
  :src:`hydro.cpp:367-388 <src/hydro/hydro.cpp#L367-L388>`).
- **Top.** ``problem/top_bc = outflow1`` (fresh-start default; zero-gradient, one-way
  :math:`v_r`), ``outflow0``, or ``hse`` (ghosts walked hydrostatically from the last cell)
  (:src:`deep_hot_jupiter_rt.cpp:436-462 <src/pgen/deep_hot_jupiter_rt.cpp#L436-L462>`).

Where WB is switched off or smoothed
------------------------------------

- **Outside the Roche lobe** (``problem/wb_lobe_cut``, default true with ``roche``): every
  cell with :math:`\Phi > \Phi(L_1)` uses plain PLM and the plain force
  :math:`-\rho\,\Delta\Phi/\Delta r`, in all directions
  (:src:`deep_hot_jupiter_rt.cpp:1827-1856 <src/pgen/deep_hot_jupiter_rt.cpp#L1827-L1856>`,
  :src:`hydro.hpp:924-934 <src/hydro/hydro.hpp#L924-L934>`,
  :src:`deep_hot_jupiter_rt_src.cpp:334-338 <src/pgen/deep_hot_jupiter_rt_src.cpp#L334-L338>`).
  There is no hydrostatic state above :math:`\Phi(L_1)`. It needs an outflow top when part
  of the top shell is open, and it is refused with ``wb_seam``.
- **Fallback in x1.** Where a WB face value is negative or the data has an extremum, the x1
  reconstruction falls back to plain PLM; ``wb_plm_smooth`` replaces this switch by a
  :math:`C^1` blend and ``wb_plm_range`` bounds the faces by the stencil's data range
  (:src:`wb_plm_blend.hpp:6-30 <src/reconstruct/wb_plm_blend.hpp#L6-L30>`). Both are true in
  the WASP-189b production key set and keep a hydrostatic column bitwise balanced.
- **Radius limits.** ``wb_rmin`` / ``wb_rmax`` switch the x1 scheme off below / above a radius
  (:src:`hydro.cpp:389-395 <src/hydro/hydro.cpp#L389-L395>`); not used by dhj decks.

Cubed-sphere seams and poles
----------------------------

On the cubed sphere the tangential WB face states of the panel-edge cells are formed with
the same weights in the shared seam flux (``WbSeamBlend``,
:src:`hydro_wball.hpp:131-147 <src/hydro/hydro_wball.hpp#L131-L147>`). The seam ghosts
themselves are resampled from the neighbour panel without a WB correction unless
``<fluid>/wb_seam = true`` (opt-in, single-level mesh,
:src:`hydro.cpp:583-604 <src/hydro/hydro.cpp#L583-L604>`); production leaves it off, and it
is refused with ``wb_lobe_cut``. The cubed sphere has no poles. On the spherical polar grid
``wb_dirs = all`` needs the default polar momentum and source treatment
(:src:`hydro_wball.cpp:48-53 <src/hydro/hydro_wball.cpp#L48-L53>`). See :doc:`cubed_sphere`.

Other WB options in the code
----------------------------

- ``problem/roche_wb_tan``: the tangential centrifugal and tidal force taken as the code's
  own discrete residual of the stored equipotential equilibrium,
  :math:`S_t = -(\rho/\rho_\mathrm{eq}) R_t(W_\mathrm{eq})`
  (:src:`wbtan_common.hpp:6-38 <src/pgen/wbtan_common.hpp#L6-L38>`). Default false since
  November 2026, because it is wrong wherever the gas departs from that equilibrium
  (:src:`deep_hot_jupiter_rt.cpp:1859-1877 <src/pgen/deep_hot_jupiter_rt.cpp#L1859-L1877>`);
  refused with ``wb_dirs = all``. The older WASP-121b decks (``dhj_hyd``, ``dhj_r1m_v8``) set it
  true.
- ``<fluid>/wellbalance_static``: a fixed background handed over by the problem generator.
  It is refused with ``roche`` and ``wb_dirs = all`` on dhj.
- ``cs_wellbalanced_src``: a WB geometric source on the cubed sphere; false in production and
  refused with ``wb_dirs = all`` (:src:`hydro_wball.cpp:320-325 <src/hydro/hydro_wball.cpp#L320-L325>`).

What the code does not have
---------------------------

- **No self-gravity.** The dhj problem generator never uses the gravity module: the
  atmosphere's own mass does not contribute to :math:`\Phi`. (AthenaK has a Cartesian
  multigrid Poisson module, ``src/gravity``, that the dhj path does not call.)
- **No oblateness.** There is no :math:`J_2` or higher multipole of the planet; the planet is a
  point mass (or constant :math:`g`). The rotational flattening of the atmosphere itself is
  carried by the centrifugal term in :math:`\Phi`.
- **No time-dependent potential.** :math:`\Phi` is static: circular orbit, synchronous
  rotation, zero obliquity. There is no eccentric orbit, no non-synchronous rotation and no
  libration.
- **Roche tide only with point-mass gravity, rotation and the x1 WB scheme**, and the linear
  ``stellar_tide`` only on spherical polar grids.
- **No WB above** :math:`\Phi(L_1)` (by design, ``wb_lobe_cut``).
- **No mesh refinement with** ``etotgrav`` (refused).

Keys summary (production)
-------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 20 40

   * - Key
     - Value
     - Role
   * - ``problem/grav_point_mass``, ``rot_potential``, ``roche``
     - true
     - point mass + centrifugal + Roche tide in :math:`\Phi`
   * - ``problem/roche_a``
     - per planet
     - orbital separation [cm]
   * - ``<fluid>/etotgrav``
     - true
     - :math:`\rho\Phi` in the conserved energy
   * - ``<fluid>/wellbalance_dynamic``, ``wb_x1``
     - true
     - dynamic WB, radial
   * - ``<fluid>/wb_dirs``
     - all
     - dynamic WB, tangential
   * - ``<fluid>/wb_option``
     - polytropic
     - local polytrope closure
   * - ``<fluid>/wb_plm_smooth``, ``wb_plm_range``, ``wall_wb_onesided``
     - true
     - continuous fallback, range bound, wall cell
   * - ``problem/wb_lobe_cut``
     - true
     - no WB outside the Roche lobe
   * - ``problem/roche_wb_tan``
     - false
     - (old tangential WB tide)
   * - ``<fluid>/cs_wellbalanced_src``
     - false
     -
