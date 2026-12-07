Tests: gravity and well balance
===============================

Two tests check that a hydrostatic atmosphere in the potentials of :doc:`potentials_wb`
stays at rest: an idealised shell with an exact equilibrium (built-in problem generator
``wb_all``), and the production dhj deck itself on a small cubed sphere. Both ran on CPU
with the binaries of commit c3ee3a77c (:doc:`quickstart`). The run scripts, decks, data and
plot scripts are kept in the work directory ``gcm_work/wb`` of the documentation tree.

Tidally locked shell at rest (``wb_all``)
-----------------------------------------

**Set-up.** ``problem/pgen_name = wb_all``
(:src:`wb_all.cpp:6-30 <src/pgen/tests/wb_all.cpp#L6-L30>`), cubed sphere,
:math:`48\times 24^2` cells per panel, :math:`r\in[1, 1.5]`, ideal gas
:math:`\gamma = 1.4`, PLM + HLLC, RK2, CFL 0.3, run to :math:`t = 20` (about 10 radial
sound-crossing times of the shell). The potential is a point mass, the Hill tide and the
centrifugal term of a synchronous rotation,

.. math::

   \Phi = -\frac{GM}{r} - \frac{k_t}{2}\left(2x^2 - y^2 - z^2\right)
          - \frac{\Omega^2}{2}\left(x^2 + y^2\right),
   \qquad GM = 1,\; \Omega = 0.15,\; k_t = \Omega^2,

the Hill limit of the Roche potential of the dhj path (:math:`x` towards the star). The
atmosphere has :math:`T = T_0 e^{\beta\Phi}` (``strat = expT``, :math:`T_0 = 0.05`,
:math:`\beta = 1`), neither isothermal nor a polytrope, so the local polytropic background
of ``wb_option = polytropic`` is not exact. The initial state is the exact continuous
equilibrium in every cell and ghost, and the radial ghosts are held at it. Gravity with
``wb_dirs = all`` is ``AddWbGravity`` in all three directions; without WB it is the plain
central :math:`-\rho\nabla\Phi` (:src:`wb_all.cpp:397-438 <src/pgen/tests/wb_all.cpp#L397-L438>`).
Deck: ``wbcs.athinput``. Arms: WB in all directions, no WB, and WB in all directions without
tide and rotation (a spherical shell).

.. figure:: figures/tests_wb/wbcs.png
   :alt: wb_all cubed-sphere shell at rest
   :width: 100%

   ``wb_all`` shell on the cubed sphere (deck ``wbcs.athinput``, commit c3ee3a77c, 8 ranks).
   Left: kinetic over thermal energy against time. Right: largest :math:`|v_r|/c_s` on each
   radial shell at :math:`t = 20`. Black: no WB; red: WB in all directions; red dotted: WB in
   all directions, no tide and no rotation. What to read: with the tide and rotation, WB keeps
   the residual flow about 400 times below the plain scheme in max :math:`|v|/c_s` and 5 orders
   of magnitude below it in kinetic energy; :math:`|v_r|` stays within a factor of 2 of the
   spherical shell, the kinetic energy (mostly tangential) is a few hundred times that of the
   spherical shell.

The run's own diagnostic at :math:`t = 20` (``WBALL_DIAG``, exact solution as reference,
all 165,888 cells):

.. list-table::
   :header-rows: 1
   :widths: 40 20 20 20

   * - Arm
     - max :math:`|v|/c_s`
     - L1 :math:`|v|/c_s`
     - L1 :math:`|\delta\rho|/\rho`
   * - no WB
     - 1.1e-2
     - 1.5e-3
     - 6.5e-3
   * - WB all directions
     - 2.6e-5
     - 2.6e-6
     - 1.6e-5
   * - WB all, no tide/rotation
     - 1.6e-6
     - 7.0e-7
     - 2.3e-5

The WB residual is not round-off, because the discrete exact state is not the local
polytropic background of each cell (``expT`` profile); it is the truncation error of that
background and drops with resolution **(unverified: no resolution series was run)**.

dhj production deck at rest
---------------------------

**Set-up.** The WASP-189b MHD production deck (general EOS, correlated-k two-stream RT with
irradiation, 1x solar, the deck's seed field, the production keys of
:doc:`potentials_wb`), on a small cubed sphere: 48 radial cells (stretched,
:math:`r = 1.098`-:math:`1.600\times10^{10}` cm) and :math:`12^2` cells per panel, 6 ranks,
600 cycles (:math:`t = 6000` s, 1.7 h), fresh start from the deck's RCE column laid on the
equipotentials. Only the WB and potential keys differ between the arms:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Arm
     - Keys changed from the deck
   * - production
     - none (``roche``, ``wb_dirs = all``, ``wb_lobe_cut``)
   * - WB x1 + analytic tide
     - ``<mhd>/wb_dirs = x1``: tangential centrifugal and tidal force analytic
   * - WB all, no tide
     - ``problem/roche = false``
   * - no WB, no tide
     - ``problem/roche = false``, ``<mhd>/wellbalance_dynamic = false``, ``wb_x1 = false``
       (``roche`` requires the WB scheme)

The tide of WASP-189b is weak on this grid: :math:`x_\mathrm{1,max}/r_{L1} = 0.33`, and no
part of the top shell is on open equipotentials (start-up log), so ``wb_lobe_cut`` does not
act. The radiation acts in all arms, so the WB arms are not expected to stay at rest: they
show the start of the physical response to the irradiation on top of the WB residual.

.. figure:: figures/tests_wb/dhj_rest.png
   :alt: dhj WASP-189b deck at rest, WB arms
   :width: 100%

   dhj WASP-189b MHD deck on a :math:`48\times12^2`-per-panel cubed sphere (commit c3ee3a77c,
   ``deep_hot_jupiter_rt`` CPU binary). Left: total kinetic energy against time. Right:
   largest :math:`|v_r|` on each radial shell at :math:`t = 6000` s against the radial cell
   index (0 = inner wall). Black: no WB; blue: WB in x1 only with the analytic tangential
   tide; red: production (WB in all directions, Roche tide); red dotted: WB in all
   directions without the tide. What to read: without WB the column rings at
   :math:`10^{33}`-:math:`10^{34}` erg and up to 100 m/s within a few cells of the wall;
   with WB in all directions the kinetic energy is 70 times lower and the tide adds nothing
   to it (red solid on red dotted); with WB in x1 only, the analytic tangential force does not
   balance the discrete pressure gradient and the kinetic energy keeps growing (16 times the
   production value at 1.7 h).

Values at :math:`t = 6000` s: kinetic energy 1.4e33 erg (no WB), 3.1e32 (WB x1 + analytic
tide), 2.0e31 (production), 1.9e31 (WB all, no tide). In the deep atmosphere (cells 0-15)
the WB arms stay below 40 m/s against up to 600 m/s without WB. In the top 6-8 cells all
arms reach :math:`10^3`-:math:`10^4` m/s, with and without WB and tide alike; this is the
top boundary and the radiative response of the low-pressure layers, not the potential
**(unverified: not separated by a further arm)**.

Other tests in the code
-----------------------

- ``wb_column`` (``inputs/tests/wb_column.athinput``): a plane-parallel column with constant
  or point-mass gravity and a linear or radiative-equilibrium temperature profile, for hydro,
  MHD and resistive MHD (:src:`wb_column.cpp:6-30 <src/pgen/wb_column.cpp#L6-L30>`). Not
  re-run for this page.
- ``am_wb``: an isothermal shell in a point-mass potential on the cubed sphere or spherical
  polar grid, for the angular-momentum correction and the static WB variants
  (:src:`am_wb.cpp:6-27 <src/pgen/tests/am_wb.cpp#L6-L27>`). Not re-run.

Notes
-----

- In ``wb_all`` the x1-only WB arm (``wb_dirs = x1``) on the cubed sphere takes the radial
  source in planar form, :math:`(p_{+} - p_{-})/\Delta x_1`, not the area form the dhj source
  uses (:src:`wb_all.cpp:423-429 <src/pgen/tests/wb_all.cpp#L423-L429>`), so it does not test
  the dhj x1 scheme on that grid and is not shown. The dhj arm "WB x1 + analytic tide" above
  tests it.
