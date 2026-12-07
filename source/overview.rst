Overview and equations
======================

What the GCM path is
--------------------

The exoplanet GCM in AthenaK is one problem generator, ``deep_hot_jupiter_rt`` (below
"dhj"), built with ``-D PROBLEM=deep_hot_jupiter_rt``
(:src:`CMakeLists.txt:278-279 <src/CMakeLists.txt#L278-L279>`) and switched on in the deck by
``problem/hot_jupiter = true`` (:src:`pgen.cpp:114-135 <src/pgen/pgen.cpp#L114-L135>`). It
models the deep atmosphere of a tidally locked hot or ultra-hot Jupiter, from a closed inner
wall at a few kbar to an open top near :math:`10^{-6}`-:math:`10^{-7}` bar, in 3-D, with

- a planet-centred frame that corotates with a circular, synchronous orbit (Coriolis,
  centrifugal and the host star's Roche tide; :doc:`potentials_wb`);
- a well-balanced (WB) scheme that keeps the hydrostatic atmosphere at rest
  (:doc:`potentials_wb`, :doc:`tests_wb`);
- correlated-k two-stream radiative transfer along radial columns, with the stellar beam from
  a fixed substellar point (:doc:`ck_two_stream`, :doc:`irradiation`);
- a tabulated general equation of state with H\ :sub:`2` dissociation and thermal ionization
  of H, He and the electron-donor metals, which also gives the electron fraction
  :math:`x_e` (:doc:`general_eos`);
- hydrodynamics or MHD; the MHD runs carry Ohmic and ambipolar diffusion with diffusivities
  from :math:`x_e` (:doc:`nonideal_mhd`);
- the cubed-sphere mesh in production; spherical polar and a Cartesian box are also supported
  (:doc:`cubed_sphere`).

The production runs ("dhj runs": WASP-76b, WASP-121b, WASP-178b, WASP-189b, TOI-1518b,
KELT-20b) are listed on :doc:`runs` and :doc:`kelt20b`.

Equations
---------

All ``<problem>`` keys are CGS, and the code units must be CGS
(:src:`deep_hot_jupiter_rt.cpp:1665-1677 <src/pgen/deep_hot_jupiter_rt.cpp#L1665-L1677>`).
The magnetic field is in Heaviside-Lorentz form, :math:`B = B_\mathrm{G}/\sqrt{4\pi}`, so the
magnetic pressure is :math:`B^2/2`. With the production keys (MHD, ``etotgrav``,
``rot_potential``, ``roche``) the solved system in the corotating frame is

.. math::

   \partial_t \rho + \nabla\cdot(\rho\mathbf v) &= 0,\\
   \partial_t(\rho\mathbf v) + \nabla\cdot\left[\rho\mathbf v\mathbf v
     + \left(p + \tfrac12 B^2\right)\mathsf I - \mathbf B\mathbf B\right]
     &= -\rho\nabla\Phi_\mathrm{tot} - 2\rho\,\boldsymbol\Omega\times\mathbf v,\\
   \partial_t E + \nabla\cdot\left[\left(E + p + \tfrac12 B^2\right)\mathbf v
     - \mathbf B(\mathbf v\cdot\mathbf B) + \mathbf E_\mathrm{nid}\times\mathbf B\right]
     &= -\nabla\cdot\mathbf F_\mathrm{rad},\\
   \partial_t \mathbf B + \nabla\times\left(-\mathbf v\times\mathbf B
     + \mathbf E_\mathrm{nid}\right) &= 0,

with :math:`E = e + \tfrac12\rho v^2 + \tfrac12 B^2 + \rho\Phi_\mathrm{tot}` and a static
:math:`\Phi_\mathrm{tot}`. Term by term:

- **Potential.** :math:`\Phi_\mathrm{tot} = \Phi_\mathrm{p} - \tfrac12\Omega^2 \varpi^2 +
  \Phi_\mathrm{tide}`: the planet's point mass (or constant :math:`g`), the centrifugal
  potential (:math:`\varpi` = distance from the rotation axis) and the host star's Roche tide
  (:src:`deep_hot_jupiter_rt.hpp:663-698 <src/pgen/deep_hot_jupiter_rt.hpp#L663-L698>`;
  each part has its own key, :doc:`potentials_wb`).
- **Energy and the potential** (``<fluid>/etotgrav = true``). :math:`E` includes
  :math:`\rho\Phi_\mathrm{tot}`, so the energy flux is :math:`(E + p + \tfrac12 B^2)\mathbf v -
  \dots`, which contains :math:`\rho\mathbf v\Phi_\mathrm{tot}`. Discretely the Riemann solver
  returns the flux of :math:`E - \rho\Phi_\mathrm{tot}` and the code adds the potential part as
  the mass flux times the face potential, :math:`F_\rho\,\Phi_f`, on every face
  (:src:`hydro_etotgrav.cpp:24-56 <src/hydro/hydro_etotgrav.cpp#L24-L56>`; MHD
  :src:`mhd_tasks.cpp:288 <src/mhd/mhd_tasks.cpp#L288>`); :math:`\rho\Phi` is removed before
  and added back after the primitive recovery
  (:src:`mhd_tasks.cpp:871-873 <src/mhd/mhd_tasks.cpp#L871-L873>`). The work of gravity, of
  the centrifugal force and of the tide is therefore a flux, and no energy source term remains:
  with ``etotgrav`` and ``rot_potential`` the centrifugal work source is skipped
  (:src:`deep_hot_jupiter_rt_src.cpp:457-466 <src/pgen/deep_hot_jupiter_rt_src.cpp#L457-L466>`),
  and the gravity work source :math:`\rho\mathbf g\cdot\mathbf v` is added only without
  ``etotgrav``
  (:src:`deep_hot_jupiter_rt_src.cpp:313-318 <src/pgen/deep_hot_jupiter_rt_src.cpp#L313-L318>`).
- **Momentum sources.** :math:`-2\boldsymbol\Omega\times\mathbf v` and the centrifugal
  acceleration :math:`+\Omega^2\boldsymbol\varpi` are formed in Cartesian components and projected
  on the panel basis
  (:src:`deep_hot_jupiter_rt_src.cpp:442-455 <src/pgen/deep_hot_jupiter_rt_src.cpp#L442-L455>`);
  the Coriolis force does no work and has no energy term. The radial part of
  :math:`-\rho\nabla\Phi_\mathrm{tot}` is not applied as :math:`-\rho\,\partial_r\Phi`: the
  well-balanced scheme applies the hydrostatic background's own pressure difference across the
  cell, :math:`[A_{i+1}(p^\mathrm{bg}_{i+1/2} - p_i) + A_i(p_i - p^\mathrm{bg}_{i-1/2})]/V_i`,
  so that the flux difference of the hydrostatic background is balanced to round-off, and the plain
  :math:`-\rho\,\Delta\Phi/\Delta r` only above the L1 equipotential
  (:src:`deep_hot_jupiter_rt_src.cpp:319-340 <src/pgen/deep_hot_jupiter_rt_src.cpp#L319-L340>`).
  With ``wb_dirs = all`` (production) the tangential centrifugal and tidal forces are the
  well-balanced source too, and this kernel keeps only the tangential Coriolis force
  (:src:`deep_hot_jupiter_rt_src.cpp:204-209 <src/pgen/deep_hot_jupiter_rt_src.cpp#L204-L209>`;
  :doc:`potentials_wb`).
- **Non-ideal MHD.** :math:`\mathbf E_\mathrm{nid} = \eta_O\mathbf J + \eta_A\left[\mathbf J -
  (\mathbf J\cdot\hat{\mathbf b})\hat{\mathbf b}\right]`, :math:`\mathbf J = \nabla\times\mathbf B`,
  is added to the edge EMF (Ohmic and ambipolar on the same edges,
  :src:`ambipolar.cpp:6-12 <src/diffusion/ambipolar.cpp#L6-L12>`), and its Poynting flux
  :math:`\mathbf E_\mathrm{nid}\times\mathbf B` is added to the energy flux
  (:src:`resistivity.cpp:1103-1115 <src/diffusion/resistivity.cpp#L1103-L1115>`, the
  :math:`x_1` component :math:`E_2B_3 - E_3B_2`). Together with the induction equation this
  moves :math:`\mathbf J\cdot\mathbf E_\mathrm{nid} = \eta_O J^2 + \eta_A J_\perp^2 \ge 0` from the
  magnetic to the internal energy (Ohmic and ambipolar heating) while :math:`E` stays conserved;
  there is no separate heating term. In production this is done in the RKG2 super-step, operator
  split from the ideal step (:doc:`nonideal_mhd`). The Hall term is not implemented.
- **Radiation.** :math:`\mathbf F_\mathrm{rad} = F_\mathrm{net}\,\hat{\mathbf r}`, the net
  (thermal plus stellar) correlated-k two-stream flux, radial only. Its divergence is the
  spherical one, :math:`-\nabla\cdot\mathbf F_\mathrm{rad} = -r^{-2}\partial_r(r^2F_\mathrm{net})`,
  discretised with the face areas and the cell volume,
  :math:`-(A_{i+1}F_{i+1} - A_iF_i)/V_i`
  (:src:`two_stream_column_implicit.hpp:449-490 <src/utils/two_stream_column_implicit.hpp#L449-L490>`),
  and applied as an operator-split, implicit update of :math:`E`
  (:src:`two_stream_column_implicit.hpp:1771 <src/utils/two_stream_column_implicit.hpp#L1771>`;
  :doc:`ck_two_stream`). The radiation force (``rt_rad_force``) is off by default
  (:src:`two_stream_rt.hpp:547 <src/utils/two_stream_rt.hpp#L547>`) and in production.
- **EOS.** :math:`p = p(\rho, e)` from the general EOS table. The electron fraction (local Saha
  value, or the advected tracer :math:`\rho y`, :math:`y = n_e/n_H`) enters only the
  diffusivities, not :math:`E` or :math:`p`
  (:src:`xe_tracer.hpp:8-15 <src/mhd/xe_tracer.hpp#L8-L15>`; :doc:`general_eos`).

What does not conserve :math:`E` exactly: the velocity sponges (top layer, ``problem/sponge_top``,
default true; ``sponge_bottom``, default false) and the start-up Rayleigh drag remove momentum but
leave :math:`E` unchanged, so the kinetic energy they remove becomes heat
(:src:`deep_hot_jupiter_rt_src.cpp:520-558 <src/pgen/deep_hot_jupiter_rt_src.cpp#L520-L558>`;
the top sponge damps the radial momentum only by default); the density, pressure and temperature
floors; and the guard of the radiative update, which never removes more than 99.9 % of a cell's
internal energy (counted,
:src:`two_stream_column_implicit.hpp:1767-1770 <src/utils/two_stream_column_implicit.hpp#L1767-L1770>`).
The Alfvén-speed floor ``valfven_max_cgs`` adds mass but leaves the momentum and :math:`E`
unchanged (:src:`eos.hpp:111-123 <src/eos/eos.hpp#L111-L123>`).

A hydro run drops :math:`\mathbf B` and the induction equation. Two numerical
damping terms act at the domain edges: a velocity sponge in the top layer
(``problem/sponge_top``, default true, :math:`10^{-7}`-:math:`10^{-6}` bar by default) and an
optional one at the bottom (``sponge_bottom``, default false)
(:src:`deep_hot_jupiter_rt.hpp:171-183 <src/pgen/deep_hot_jupiter_rt.hpp#L171-L183>`;
the top sponge damps the radial momentum only by default).

Variables
---------

Conserved: :math:`(\rho, \rho\mathbf v, E)` (+ face-centred :math:`\mathbf B` and the
:math:`x_e` passive scalar under MHD). Primitive: :math:`(\rho, \mathbf v, e)`, plus the
temperature and :math:`(p, \Gamma_1)` cached by the general EOS. On the cubed sphere the
stored momentum is covariant and the primitive velocity contravariant on the
non-orthogonal gnomonic basis :math:`(\hat r, e_\xi, e_\eta)`; the primitive recovery
converts between them with the metric
(:src:`hydro_tasks.cpp:976-995 <src/hydro/hydro_tasks.cpp#L976-L995>`; :doc:`cubed_sphere`).

Coordinates
-----------

.. list-table::
   :header-rows: 1
   :widths: 22 30 48

   * - Mesh
     - Deck keys
     - Use
   * - Cubed sphere
     - ``mesh/use_cubed_sphere = true``, :math:`x_1 = r`, :math:`x_2, x_3\in[-1,1]` per panel
     - All production runs. No poles. The substellar point lies along :math:`-x`
       (:src:`atm_column.hpp:46-66 <src/utils/atm_column.hpp#L46-L66>`).
   * - Spherical polar
     - ``mesh/use_spherical_polar = true``
     - Supported for all potentials (``stellar_tide`` only here); test deck
       ``inputs/tests/dhj_ck_spherical.athinput``.
   * - Cartesian box
     - neither
     - Plane-parallel box, :math:`x_1` = height, constant :math:`g`, equatorial beta plane
       Coriolis; ``grav_point_mass``, ``roche``, ``stellar_tide`` and ``wb_dirs = all`` are
       refused.

The radial grid may be stretched (``use_grid_stretch_r_poly``); the problem generator maps
every radius it rebuilds through the same stretch as the coordinates
(:src:`deep_hot_jupiter_rt.cpp:1707-1717 <src/pgen/deep_hot_jupiter_rt.cpp#L1707-L1717>`).

Source map
----------

.. list-table::
   :header-rows: 1
   :widths: 42 58

   * - File
     - Role
   * - :src:`pgen/deep_hot_jupiter_rt.cpp <src/pgen/deep_hot_jupiter_rt.cpp>`
     - ``UserProblem``: keys, potentials, initial condition on equipotentials, potential
       arrays, boundary set-up, ck and diagnostics set-up
   * - :src:`pgen/deep_hot_jupiter_rt.hpp <src/pgen/deep_hot_jupiter_rt.hpp>`
     - private header: ``TotPotAt``, ``ZEffFromPot``, IC column helpers, file-scope state
   * - :src:`pgen/deep_hot_jupiter_rt_src.cpp <src/pgen/deep_hot_jupiter_rt_src.cpp>`
     - ``SourceFunc``: gravity (WB or plain), Coriolis, centrifugal and tidal forces, sponges;
       the ck RT split steps
   * - :src:`pgen/deep_hot_jupiter_rt_hse.cpp <src/pgen/deep_hot_jupiter_rt_hse.cpp>`
     - ``HydrostaticEquilibrium``: inner wall and top boundaries (hydro and field)
   * - :src:`pgen/deep_hot_jupiter_rt_diag.cpp <src/pgen/deep_hot_jupiter_rt_diag.cpp>`
     - energy budget, flux and angular-momentum history columns, photosphere/OLR dumps
   * - :src:`pgen/deep_hot_jupiter_rt_defaults.cpp <src/pgen/deep_hot_jupiter_rt_defaults.cpp>`
     - fresh-start defaults of keys read before the problem generator
   * - :src:`pgen/roche_common.hpp <src/pgen/roche_common.hpp>`,
       :src:`utils/atm_column.hpp <src/utils/atm_column.hpp>`
     - Roche tidal potential, L1; :math:`g(r)`, :math:`\Phi_p(r)`, cubed-sphere cell angles
   * - :src:`utils/wb_background.hpp <src/utils/wb_background.hpp>`,
       :src:`hydro/hydro_wball.hpp <src/hydro/hydro_wball.hpp>`,
       :src:`hydro/hydro_wball.cpp <src/hydro/hydro_wball.cpp>`,
       :src:`hydro/wellbalance_impl.hpp <src/hydro/wellbalance_impl.hpp>`,
       :src:`mhd/mhd_wball.cpp <src/mhd/mhd_wball.cpp>`
     - dynamic WB scheme: local hydrostatic background, x1 and x2/x3 reconstruction, WB
       gravity source
   * - :src:`reconstruct/wb_plm_blend.hpp <src/reconstruct/wb_plm_blend.hpp>`,
       :src:`reconstruct/wb_wall.hpp <src/reconstruct/wb_wall.hpp>`
     - WB fallback blend and range bound; one-sided wall cell
   * - :src:`hydro/hydro_etotgrav.cpp <src/hydro/hydro_etotgrav.cpp>`
     - :math:`\rho\Phi` in the energy flux and the conserved energy
   * - :src:`utils/two_stream_rt.hpp <src/utils/two_stream_rt.hpp>`,
       ``utils/two_stream_*``, :src:`utils/correlated_k.hpp <src/utils/correlated_k.hpp>`,
       :src:`utils/ck_2nd.hpp <src/utils/ck_2nd.hpp>`
     - two-stream column solver, correlated-k opacities, implicit ck step
   * - :src:`eos/eos_composition.hpp <src/eos/eos_composition.hpp>`,
       :src:`eos/eos_table.cpp <src/eos/eos_table.cpp>`
     - general EOS model (H\ :sub:`2`, Saha H/He/metals) and its table
   * - :src:`diffusion/resistivity.cpp <src/diffusion/resistivity.cpp>`,
       :src:`diffusion/ambipolar.cpp <src/diffusion/ambipolar.cpp>`,
       :src:`mhd/xe_tracer.hpp <src/mhd/xe_tracer.hpp>`
     - Ohmic and ambipolar EMF (RKG super-time-stepping), advected :math:`x_e`
   * - :src:`coordinates/cubed_sphere.hpp <src/coordinates/cubed_sphere.hpp>`,
       ``coordinates/gnomonic_*``, ``bvals`` (seams)
     - cubed-sphere geometry, metric, panel seams
