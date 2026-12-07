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
   \partial_t E + \nabla\cdot\left[\left(E - \rho\Phi_\mathrm{tot} + p
     + \tfrac12 B^2\right)\mathbf v - \mathbf B(\mathbf v\cdot\mathbf B)
     + \rho\mathbf v\,\Phi_\mathrm{tot} + \mathbf E_\mathrm{nid}\times\mathbf B\right]
     &= \rho\,\dot q_\mathrm{rad},\\
   \partial_t \mathbf B - \nabla\times\left(\mathbf v\times\mathbf B
     - \mathbf E_\mathrm{nid}\right) &= 0,

with

- :math:`E = e + \tfrac12\rho v^2 + \tfrac12 B^2 + \rho\Phi_\mathrm{tot}`, the total energy
  including the potential energy (``<fluid>/etotgrav = true``). The potential enters the
  energy only as the face flux :math:`\rho\mathbf v\,\Phi_f`, so the work of gravity, the
  centrifugal force and the tide is exact and :math:`E` is conserved for the static potential
  (:src:`hydro_etotgrav.cpp:24-79 <src/hydro/hydro_etotgrav.cpp#L24-L79>`). Without
  ``etotgrav``, :math:`E` has no :math:`\rho\Phi` and the work is a source term
  :math:`\rho\mathbf g\cdot\mathbf v`
  (:src:`deep_hot_jupiter_rt_src.cpp:314-318 <src/pgen/deep_hot_jupiter_rt_src.cpp#L314-L318>`).
- :math:`\Phi_\mathrm{tot}` = planet point mass + centrifugal + Roche tide (each term has its
  own key; :doc:`potentials_wb`). The Coriolis term is an explicit source
  (:src:`deep_hot_jupiter_rt_src.cpp:401-470 <src/pgen/deep_hot_jupiter_rt_src.cpp#L401-L470>`
  on the cubed sphere). The radial part of :math:`-\rho\nabla\Phi` is the WB source; the
  tangential part is the WB source too with ``wb_dirs = all``, else an analytic force.
- :math:`\mathbf E_\mathrm{nid} = \eta\,\mathbf J + \eta_A\left[\mathbf J - (\mathbf J\cdot
  \hat{\mathbf b})\hat{\mathbf b}\right]`, :math:`\mathbf J = \nabla\times\mathbf B`: the Ohmic
  and ambipolar EMF added on the cell edges
  (:src:`ambipolar.cpp:6-12 <src/diffusion/ambipolar.cpp#L6-L12>`;
  :src:`resistivity.hpp:6-9 <src/diffusion/resistivity.hpp#L6-L9>`). The Hall term is not
  implemented. Details and the diffusivities: :doc:`nonideal_mhd`.
- :math:`\rho\dot q_\mathrm{rad} = -\partial F_\mathrm{net}/\partial r`, the heating by the
  correlated-k two-stream radiation, solved column by column along :math:`r` and applied as an
  operator-split, implicit energy update in production (:doc:`ck_two_stream`). The radiation force
  (``rt_rad_force``) is off by default
  (:src:`two_stream_rt.hpp:547 <src/utils/two_stream_rt.hpp#L547>`) and in production.
- :math:`p = p(\rho, e)` from the general EOS table; :math:`x_e` from the same model, or the
  advected tracer ``<mhd>/xe_tracer`` that relaxes towards it
  (:src:`xe_tracer.hpp:8-15 <src/mhd/xe_tracer.hpp#L8-L15>`; :doc:`general_eos`).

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
