Correlated-k two-stream radiative transfer
==========================================

The radiation of the ``deep_hot_jupiter_rt`` problem generator is a correlated-k two-stream
solver: 11 spectral bands, 8 g-points per band, a two-point angular quadrature, solved
column by column along the radial direction of the mesh and coupled implicitly to the gas
internal energy. This page describes the thermal (longwave) part, the opacities and the
time integration. The stellar beam is on :doc:`irradiation`; the tests are on :doc:`tests_rt`.

Everything here is the code at commit ``c3ee3a77c`` with the keys of the production decks
(WASP-76b, WASP-178b, WASP-189b, TOI-1518b, KELT-20b). The key names are in
``<problem>``.

Overview
--------

+---------------------------+------------------------------------------------------------------+
| item                      | production setting                                               |
+===========================+==================================================================+
| spectral grid             | 11 bands, 0.26-324.68 um (Kataria et al. 2013 grid), 8 g-points  |
+---------------------------+------------------------------------------------------------------+
| opacity                   | premixed equilibrium k-table (Exo-FMS, 1x solar) + CIA +         |
|                           | Rayleigh (as absorption) + H- bound-free and free-free           |
+---------------------------+------------------------------------------------------------------+
| angular treatment         | two-point Gauss, ``ck_nquad = 2`` (176 column solves per cell)   |
+---------------------------+------------------------------------------------------------------+
| closure                   | variable Eddington factors from a formal solution along          |
|                           | impact-parameter rays, solved as a passive ladder network        |
|                           | (``ck_sph_face = 6``), spherical geometry (``ck_spherical``)     |
+---------------------------+------------------------------------------------------------------+
| top / bottom              | vacuum top (``ck_sph_top = 1``), Auer's H = hJ; Marshak-type     |
|                           | wall at the inner boundary carrying sigma T_int^4                |
+---------------------------+------------------------------------------------------------------+
| vertical extent           | the whole column, top to inner wall (``ck_pcut_bar = 1e8``, no   |
|                           | radiative diffusion below: ``isotropic_conduction = none``)      |
+---------------------------+------------------------------------------------------------------+
| gas coupling              | backward Euler in the cell internal energy, Newton per column    |
|                           | (``ck_implicit``), once per hydro step after the RK stages       |
|                           | (``ck_impl_once``)                                               |
+---------------------------+------------------------------------------------------------------+
| cadence                   | full solve every ``ck_impl_every`` cycles (4 on KELT-20b, 14 on  |
|                           | the WASP-189b MHD run), linearised implicit step in between      |
+---------------------------+------------------------------------------------------------------+
| scattering                | none (absorption only, Bond albedo as a scalar)                  |
+---------------------------+------------------------------------------------------------------+

The RT is switched on by ``rt_ck = true``
(:src:`deep_hot_jupiter_rt.cpp:527 <src/pgen/deep_hot_jupiter_rt.cpp#L527>`); it forces the
split (chain-parallel) kernel path
(:src:`deep_hot_jupiter_rt.cpp:1432 <src/pgen/deep_hot_jupiter_rt.cpp#L1432-L1440>`), so the
``rt_split = false`` line of the production decks has no effect. The problem generator runs in
3-D only and needs the whole radial extent in one MeshBlock
(:src:`deep_hot_jupiter_rt.cpp:1545 <src/pgen/deep_hot_jupiter_rt.cpp#L1545-L1554>`): a
radial column is never split between MeshBlocks or ranks. The code at ``c3ee3a77c`` has no
multi-block radial column (no column map across MeshBlocks).

Bands and g-points
------------------

The band count and g-point count are compile-time constants, ``CK_NB = 11`` and
``CK_NG = 8``
(:src:`correlated_k.hpp:74 <src/utils/correlated_k.hpp#L74-L75>`); the reader refuses any
other table
(:src:`correlated_k.hpp:317 <src/utils/correlated_k.hpp#L317-L336>`). The band edges and the
g-weights are read from the table.

+------+---------------+--------+---------------+
| band | lambda [um]   | band   | lambda [um]   |
+======+===============+========+===============+
| 0    | 20 - 324.68   | 6      | 1.32 - 2.02   |
+------+---------------+--------+---------------+
| 1    | 8.7 - 20      | 7      | 0.85 - 1.32   |
+------+---------------+--------+---------------+
| 2    | 4.4 - 8.7     | 8      | 0.61 - 0.85   |
+------+---------------+--------+---------------+
| 3    | 3.5 - 4.4     | 9      | 0.42 - 0.61   |
+------+---------------+--------+---------------+
| 4    | 2.5 - 3.5     | 10     | 0.26 - 0.42   |
+------+---------------+--------+---------------+
| 5    | 2.02 - 2.5    |        |               |
+------+---------------+--------+---------------+

The table runs in descending wavelength; the band order is checked against the data
(:src:`correlated_k.hpp:357 <src/utils/correlated_k.hpp#L357-L368>`). The g quadrature is
split: four points with weights 0.1652, 0.3098, 0.3098, 0.1652 (sum 0.95) and four with
0.0087, 0.0163, 0.0163, 0.0087 (sum 0.05). The weights must sum to 1 to 1e-10, else the run
stops (:src:`correlated_k.hpp:418 <src/utils/correlated_k.hpp#L418-L422>`).

Each (band, g) pair is a separate column solve ("chain"); with ``ck_nquad = 2`` each chain is
solved for the two Gauss angles mu = 0.2113 and 0.7887, so a cell carries
11 x 8 x 2 = 176 solves
(:src:`deep_hot_jupiter_rt.cpp:1525 <src/pgen/deep_hot_jupiter_rt.cpp#L1525>`).
``ck_nquad = 1`` uses one stream at the diffusivity factor 1.66
(:src:`correlated_k.hpp:72 <src/utils/correlated_k.hpp#L66-L73>`); it is not used in
production because the production closure (face 6, below) needs ``ck_nquad = 2``
(:src:`deep_hot_jupiter_rt.cpp:875 <src/pgen/deep_hot_jupiter_rt.cpp#L872-L882>`).

The band Planck function is :math:`B_b(T) = f_b(T)\,\sigma T^4/\pi`. The fraction
:math:`f_b` is tabulated at start-up on 512 points uniform in log T over 50-20000 K from the
Chang & Rhee (1984) series and interpolated linearly in log T
(:src:`correlated_k.hpp:164 <src/utils/correlated_k.hpp#L152-L243>`). The Planck tail bluer
than 0.26 um is added to band 10 and the tail redder than 324.68 um to band 0, so that
:math:`\sum_b f_b = 1`; the run stops if the sum is off by more than 1e-12.

.. figure:: figures/ck_two_stream/bands.png
   :width: 100%

   Left: band Planck fractions :math:`f_b(T)` on the 11-band grid at 1000, 2500 and 5000 K
   (the two outer bands include the folded tails). Right: the 8 g-point weights of the
   table. Computed from the production table ``Premixed_1x_g8_11_hiT2.txt`` with the series
   of ``correlated_k.hpp`` (script ``rt/figs/figs_ck.py`` in the work directory). Read: at
   2500 K about 80 % of the thermal emission falls in bands 6-9 (0.42-2.02 um), and the
   g-quadrature puts 5 % of the weight on the strongest 5 % of each band.

Opacities
---------

Total opacity of chain (b, g) in a cell:

.. math::

   \kappa_{b,g} = \kappa^{\rm ck}_{b,g}(T, p) + \kappa^{\rm cont}_b(T, p, \rho).

**Line opacity.** A premixed correlated-k table from Exo-FMS_column_ck (Lee et al. 2021):
equilibrium chemistry with condensation at 1x solar, species list C2H2, C2H4, CaH, CH4, CO2,
CO, CrH, FeH, FeII, Fe, H2O, H2S, HCl, HCN, HF, K, MgH, Na, NH3, OH, SH, SiH, SiN, SiO, SiS,
TiH, TiO, VO, PH3, C2, CH, CN (first line of the table). The upstream table covers
100-6100 K and 1e-8-1000 bar. The production runs use the ``_hiT2`` extension to 10100 K
(``data/exo_fms_ck/HITEMP.md``): above 6100 K the line opacity follows the FastChem
abundance of its carriers, neutral H bound-free and free-free is added, and 6100-7100 K is a
smooth blend; rows at or below 6100 K are the upstream values. The table is not in git
(``data/exo_fms_ck/PROVENANCE.md``; the upstream has no licence file). ``kappa`` is
interpolated bilinearly in log kappa over (log T, log p)
(:src:`correlated_k.hpp:685 <src/utils/correlated_k.hpp#L674-L695>`) and clamped, not
extrapolated, at the table edges
(:src:`correlated_k.hpp:655 <src/utils/correlated_k.hpp#L644-L672>`).

**Continuum** (:src:`correlated_k.hpp:828 <src/utils/correlated_k.hpp#L805-L948>`), grey
within each band and added to every g-point of the band:

* collision-induced absorption of H2-H2, H2-He, H2-H and He-H, pre-binned on the 11 bands;
* Rayleigh cross sections of H2, He, H and e-, added as **absorption**;
* H- bound-free and free-free (John 1988), evaluated at the wavelength of the band's mean
  wavenumber.

The H2- and He- free-free files that ship with the data are not read
(:src:`correlated_k.hpp:825 <src/utils/correlated_k.hpp#L825>`).

**Composition.** The number densities of H2, He, H, e- and H- come from the FastChem
equilibrium table that belongs to the k-table (``ck_ce_table``, production
``CE_tables/FastChem_ck_1x_int_hiT2.txt``), interpolated at the cell's (T, p). The cell's own
density converts them to an opacity per gram. The gas EOS supplies
T and p from the conserved state; its composition is **not** passed to the opacities: the
opacity and the EOS each use their own equilibrium chemistry at the same (T, p). The two are
built for the same metallicity (1x solar).

**Opacity at the time of the solve.** The opacities are evaluated once per RT call at the
state the call starts from and held fixed over the Newton passes of that call (the
"frozen operator", ``ck_impl_frozen_op``); with ``ck_impl_xstep = k > 0`` the stored operator
is reused for up to k cycles
(:src:`two_stream_column_ck.hpp:326 <src/utils/two_stream_column_ck.hpp#L326-L335>`).

.. figure:: figures/ck_two_stream/kappa.png
   :width: 80%

   Line opacity of the production k-table (``_hiT2``) at 0.1 bar for 1500, 2500 and 3900 K.
   Lines: the g-weighted mean per band; shaded: the range from the weakest (g = 1) to the
   strongest (g = 8) g-point. Read: the optical bands (0.26-0.85 um) rise by orders of
   magnitude between 1500 and 2500 K (TiO, VO, Fe, Na and K out of condensation), and each
   band spans 3-6 decades in kappa across its g-points, which is what the correlated-k
   quadrature resolves and a grey or picket-fence scheme does not. Continuum not included.

The thermal two-stream
----------------------

**Geometry.** On the spherical-polar and cubed-sphere meshes the thermal solver uses the
spherical form (``ck_spherical``, default on curvilinear meshes, refused on Cartesian ones;
:src:`deep_hot_jupiter_rt.cpp:545 <src/pgen/deep_hot_jupiter_rt.cpp#L531-L546>`). Inside a
cell the frame area :math:`A_i = V_i/\Delta r_i` is constant and the layer is solved per
unit area; all of the geometry sits in the face conditions, so that the luminosity
:math:`\Phi = A F` is single-valued at every face and the deposit telescopes
(:src:`two_stream_rt.hpp:1145 <src/utils/two_stream_rt.hpp#L1145-L1203>`).

**Closure: variable Eddington factors, face 6.** The production closure is
``ck_sph_face = 6``, the default on a fresh spherical run
(:src:`deep_hot_jupiter_rt.cpp:797 <src/pgen/deep_hot_jupiter_rt.cpp#L784-L826>`,
:src:`two_stream_rt.hpp:1515 <src/utils/two_stream_rt.hpp#L1515-L1620>`). Per chain it
solves the moment equations

.. math::

   \frac{d(r^2 H)}{dr} = \kappa\rho\, r^2 (B - J), \qquad
   \frac{d(f q r^2 J)}{dr} = -q r^2 \kappa\rho H, \qquad
   \ln(q r^2) = \int \frac{3f - 1}{r f}\, dr,

with the Eddington factor :math:`f = K/J` and the surface factor :math:`h = H/J` from a
**formal solution** along straight impact-parameter rays through the shells of the column
(source :math:`S = B`, the wall as the bottom datum, vacuum at the top), per (band, g).
:math:`f` and :math:`h` are refreshed every ``ck_vef_every`` cycles (120 on KELT-20b, 520 on
the WASP-189b run) and held in between. For :math:`f = 1/3` the scheme is the Eddington
two-stream.

Face 6 discretises these equations as a passive network in :math:`K = \Phi f J`: inside each
cell the equations are solved exactly for constant coefficients and the cell's own
:math:`B`, which makes the cell a two-port (a series conductance between its faces and a
shunt from each face to the cell's emission); a contact resistance at each interior face
gives the Eddington diffusion flux for a linear :math:`B` at any cell optical depth. Every
element is a positive conductance and every source is the cell's own :math:`B`, so
:math:`J \ge 0`, :math:`J` is monotone in every :math:`B`, and a cell's heating does not grow
with its own temperature. The network is solved by a recursion from the top (no
subtractions) and the cell source is

.. math::

   V_i\, S_i = (A F)_i - (A F)_{i+1}

to round-off: the radiative heating is a flux divergence and the column total telescopes to
the top and bottom luminosities.

**Top boundary.** ``ck_sph_top = 1``: nothing comes down at the top face; the top condition is
Auer's :math:`H = hJ` with :math:`h` from the formal solution
(:src:`two_stream_rt.hpp:1485 <src/utils/two_stream_rt.hpp#L1485-L1493>`). There is no
unresolved column above the domain.

**Bottom boundary.** The inner wall is a Marshak-type condition
:math:`J + \beta H = (B_{\rm cut} + I_{\rm int})(1/2 + \beta/4)`, with :math:`B_{\rm cut}` the
Planck function of the deepest cell and :math:`I_{\rm int} = \sigma T_{\rm int}^4/\pi`. With
``ck_wall_flux_exact`` (default on fresh runs) the internal part of the wall flux is exactly
:math:`\sigma T_{\rm int}^4`
(:src:`two_stream_rt.hpp:1494 <src/utils/two_stream_rt.hpp#L1494-L1514>`). This is how the
interior flux enters (``ck_int_at_cut = true``); :math:`T_{\rm int}` is on
:doc:`irradiation`.

**Pressure cut.** With ``ck_pcut_bar = 1e8`` (or ``none``) the two-stream covers the whole
column to the inner wall
(:src:`deep_hot_jupiter_rt.cpp:1348 <src/pgen/deep_hot_jupiter_rt.cpp#L1341-L1376>`). The
code can instead hand the deep layers to a radiative diffusion operator with a Rosseland
mean of the same table (``isotropic_conduction = radiative``, ``rad_tau_lo/hi``,
``rad_kappa_src = table``); the production runs do not use it.

**Scattering.** There is no scattering solver: Rayleigh scattering is counted as absorption
and the Bond albedo is a scalar that scales the stellar deposit (:doc:`irradiation`). Clouds
and hazes are not modelled.

**Start-up self-tests** (every run,
:src:`correlated_k.hpp:716 <src/utils/correlated_k.hpp#L697-L803>`): an isothermal column
in its own Planck field must carry zero net flux (abort above 1e-12 of
:math:`\sigma T^4`), and an optically thin column over a blackbody floor must emit exactly
:math:`\sigma T^4` (abort outside 1e-10). They check the layer recurrence of the chain kernel,
the g-weights, the band fractions and the flux normalisation; they do not exercise the face-6
network. The numbers are on :doc:`tests_rt`.

Coupling to the gas energy
--------------------------

**What is solved.** Per column, with the internal energy :math:`e_i` of each cell as the
unknown, the RT solves the backward-Euler balance

.. math::

   R_i(e) = e_i - e^*_i - \Delta t\, S_i(e) = 0,

with :math:`S_i` the full source (thermal flux divergence plus the stellar deposit) and
:math:`e^*` the state before the RT
(:src:`two_stream_column_ck.hpp:20 <src/utils/two_stream_column_ck.hpp#L20-L30>`). The
residual is evaluated with the full solver at every iterate. The Jacobian is the exact
tridiagonal (i-1, i, i+1) part of :math:`dS/dB` of the network times :math:`dB_b/dT` and
divided by a heat capacity; the heat capacity is the secant of the cell's last two iterates
(``ck_impl_cvsec``,
:src:`two_stream_column_ck.hpp:610 <src/utils/two_stream_column_ck.hpp#L610-L618>`). The
heat capacity and any dropped Jacobian terms change only the number of passes, not the root.
The stellar deposit is temperature-independent at frozen opacity and has no Jacobian term.

Production tolerances: ``ck_impl_tol = 1e-8`` (max residual relative to
:math:`e_i + 10^{-3} e_{\max}`), ``ck_impl_dtol = 1e-8`` (step), at most
``ck_impl_maxit = 16`` passes; a per-pass step cap ``ck_impl_dtmax = 0.5`` and a total
excursion cap ``ck_impl_demax = 0.5`` of :math:`e`; ``ck_impl_floorbound`` keeps the solve
above the EOS floor state as a bound-constrained (KKT) solve
(:src:`two_stream_column_ck.hpp:94 <src/utils/two_stream_column_ck.hpp#L94-L150>`). The
converged increment :math:`e - e^*` is added to the conserved total energy; density and
momentum are not changed by the RT.

**Energy conservation.** At convergence the gas receives exactly
:math:`\Delta t\, S(e^{n+1})`, with no relaxation factor or clip, and :math:`S` is a
telescoping flux divergence. The energy budget of the planet is therefore
:math:`L_{\rm IR,top} = L_{\rm sw,abs} + L_{\rm rad,bot}` plus the change of the gas
energy, to the Newton tolerance; ``ck_impl_conserve = 2`` makes the reported face fluxes
consistent with the applied energy in every cell
(:src:`two_stream_column_ck.hpp:216 <src/utils/two_stream_column_ck.hpp#L216-L220>`). The
luminosities are written to the history file (``flux_hst``, :doc:`tests_rt`).

**When it is called.** ``ck_impl_once = true``: the RT runs once per hydro step, after the
last RK stage, with the full step :math:`\Delta t` (operator split, first order in time;
:src:`deep_hot_jupiter_rt_src.cpp:1080 <src/pgen/deep_hot_jupiter_rt_src.cpp#L1080-L1088>`,
:src:`deep_hot_jupiter_rt.cpp:1209 <src/pgen/deep_hot_jupiter_rt.cpp#L1205-L1210>`). The
thermodynamic state is read from the conserved variables (``rt_use_cons = true``).

**Cadence.** ``ck_impl_every = N``: the full solve runs on cycles with
``ncycle % N == 0``. It stores per cell the heating rate the gas received,
:math:`Q_0 = (e - e^*)/\Delta t`, the diagonal :math:`D = dQ/dT` and :math:`T_0, \rho_0`. On
the other cycles each cell takes the linearised backward-Euler step

.. math::

   \Delta T = \frac{\left(Q_0 + D (T - T_0)\right) \Delta t}{c_v - D\, \Delta t},

with its own :math:`\Delta t`
(:src:`two_stream_column_ck.hpp:393 <src/utils/two_stream_column_ck.hpp#L393-L409>`). What
is lagged on those cycles: the coupling between cells and the opacities (from the last full
solve), the stellar deposit and the VEF factors (from the last refresh). Production: N = 4
on KELT-20b, N = 14 on the WASP-189b MHD run (with ``ck_impl_xstep`` 8 / 28 and
``ck_vef_every`` 120 / 520).

Other levers of the production Newton (``ck_impl_jreuse = 0.2``, chord Jacobian;
``ck_impl_pred``, no confirmation pass; ``ck_impl_global_ctl``, rank-independent pass control
for bitwise layout invariance) change the cost, not the balance solved
(:src:`two_stream_column_ck.hpp:345 <src/utils/two_stream_column_ck.hpp#L345-L380>`).

Time step
---------

The RT sets no time-step limit: there is no RT term in the hydro/MHD time step. The implicit
solve is stable at the hydro step; the caps ``ck_impl_dtmax`` and ``ck_impl_demax`` bound
the per-call change of :math:`e`. The time-step limits of the dhj runs come from the
hydro/MHD Courant condition.

Restart
-------

The implicit solver's state that persists between calls is written to the restart file in
its own block (:src:`two_stream_ck_rst.hpp:14 <src/utils/two_stream_ck_rst.hpp#L14-L50>`):
the thin/thick verdict of the last call, the cadence data :math:`Q_0, D, T_0, \rho_0`, the
state the last stored operator was built from (it is rebuilt from that state on restart, not
written), and the state the last VEF refresh read (the factors are rebuilt the same way).
A restarted run continues bitwise. Keys whose defaults changed over time are recorded in the
restart file, so a restart keeps the values it was started with.

Cost
----

Per cell and call the solver does 176 column solves per Newton pass. The memory for the
solver scratch is significant: the KELT-20b deck with 24 MeshBlocks did not fit on a 40 GB
A100 (a 1 GiB scratch allocation failed) and runs with 6 MeshBlocks of 32 x 32 cells. The
GPU timings are on the run notes of each planet, not here.

Gaps
----

* No scattering (Rayleigh as absorption; no clouds, hazes or Toon et al. 1989 solver).
* No H2- or He- free-free continuum.
* Opacities from a fixed premixed equilibrium table: no disequilibrium chemistry,
  photochemistry or cold-trapping beyond the table's condensation.
* The opacity composition is not taken from the gas EOS (each has its own equilibrium).
* A radial column must lie in one MeshBlock.
