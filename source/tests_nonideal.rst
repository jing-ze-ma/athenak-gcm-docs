Tests: non-ideal MHD
====================

Tests of the Ohmic and ambipolar terms of :doc:`nonideal_mhd` against analytic solutions.
All runs below are new, small CPU runs of the built-in problem generators at commit
c3ee3a77c (one MPI rank, a few seconds each); decks, logs, data and the plot script are
kept in the run directory (``gcm_work/mhd``: ``decks/``, ``runs/``, ``figs.py``).

+------------------------+----------------------------+----------------------------------+------------------------------+
| test                   | deck (pgen)                | what                             | result                       |
+========================+============================+==================================+==============================+
| Ohmic Alfvén wave      | ``ohmic_alfven``           | damping rate of a linear Alfvén  | rel. error 2.8e-2, 3.0e-3,   |
|                        | (``linear_wave``)          | wave, :math:`\eta_O = 0.02`,     | 2.7e-4 at N = 32, 64, 128;   |
|                        |                            | explicit and RKG2                | RKG2 2.4e-4 at N = 128       |
+------------------------+----------------------------+----------------------------------+------------------------------+
| ambipolar Alfvén wave  | ``ambipolar_alfven``       | the same with                    | 2.8e-2, 3.0e-3, 2.7e-4;      |
|                        | (``linear_wave``)          | :math:`\eta_A = 0.02 B^2`        | RKG2 2.4e-4                  |
+------------------------+----------------------------+----------------------------------+------------------------------+
| current sheet          | ``current_sheet``          | diffusion of a field reversal    | L1 5.4e-4, 1.4e-4, 3.7e-5 at |
|                        | (``shock_tube``)           | against the erf profile          | N = 64, 128, 256 (order 1.9- |
|                        |                            |                                  | 2.0); RKG2 1.8e-4 at 128     |
+------------------------+----------------------------+----------------------------------+------------------------------+
| :math:`x_e` through    | ``mhd_eos_electrons``      | Alfvén-wave damping with         | :doc:`tests_eos`             |
| the fluid              | (``linear_wave``)          | ``ohmic_resistivity = eos``      |                              |
+------------------------+----------------------------+----------------------------------+------------------------------+

Alfvén-wave damping (Ohmic and ambipolar)
-----------------------------------------

A 1-D linear Alfvén wave (``wave_flag = 5``, amplitude 1e-6) in a periodic box of length 1,
background :math:`\rho = 1`, :math:`\mathbf B_0 = (1, \sqrt2, 0.5)`, :math:`k = 2\pi`, 2 wave
periods, PLM + HLLD, RK2, CFL 0.3. The deck ``ambipolar_alfven`` is the repository's
regression deck (``tst/inputs``); ``ohmic_alfven`` is the same deck with
``ohmic_resistivity = constant``, ``eta_ohm_const = 0.02`` in place of the ambipolar keys.

For this wave :math:`\mathbf J` is perpendicular to :math:`\mathbf k` and :math:`\delta\mathbf B`
and lies in the :math:`(\mathbf k, \mathbf B_0)` plane, so the ambipolar EMF
:math:`\eta_A(\mathbf J - (\mathbf J\cdot\hat{\mathbf b})\hat{\mathbf b})` damps it with
:math:`\eta_{eff} = \eta_A\cos^2(\mathbf k, \mathbf B_0) = \eta_{ad} B_x^2 = 0.02`, the same
as the Ohmic run. The exact linear system for the amplitudes along
:math:`\mathbf e = \mathbf k\times\mathbf B_0`,

.. math::

   \dot v = \frac{ik B_x}{\rho} B,\qquad \dot B = ik B_x v - \eta_{eff}k^2 B,

has a dominant mode decaying at :math:`\Gamma = \eta_{eff}k^2/2` (0.3948). Every dump is
projected onto this mode and :math:`\Gamma` is fitted over the 41 dumps.

.. figure:: figures/tests_nonideal/alfven_damping.png
   :alt: Alfven wave damping
   :width: 100%

   Top: amplitude of the decaying eigenmode against time for N = 32, 64, 128 (circles),
   N = 128 with RKG2 super-time-stepping (``use_rkg_sts = true``, red crosses) and the exact
   decay (dashed); Ohmic (left), ambipolar (right). The dotted line on the right is the decay an
   EMF :math:`\eta_A\mathbf J` without the projection along :math:`\mathbf B` would give
   (:math:`\eta_A = 0.065`). Bottom: relative error of the fitted :math:`\Gamma` against N,
   with :math:`N^{-2}` (dashed). Decks ``ohmic_alfven``, ``ambipolar_alfven``, commit
   c3ee3a77c. Read: the error falls faster than second order (orders 3.2 and 3.5 between
   successive pairs, the same for both terms); the super-stepped run is as accurate as the
   explicit one; the projection is right (the unprojected EMF would damp 3.25 times faster).

The errors agree with those recorded for the repository's regression test of this deck
(``tst/test_suite/mhd/test_ambipolar_alfven_cpu.py``: 2.76e-2, 2.96e-3, 2.67e-4, measured
from two dumps instead of a fit).

Current-sheet diffusion (Ohmic)
-------------------------------

The built-in ``shock_tube`` generator with a field reversal and no jump in the gas:
:math:`B_y = B_z = \pm1` for :math:`x \lessgtr 0`, :math:`B_x = 0`, :math:`v = 0`,
:math:`\rho = p = 10^4`, outflow boundaries on :math:`[-0.5, 0.5]`,
``ohmic_resistivity = constant``, :math:`\eta_O = 0.01`. The total pressure is uniform, so the
sheet diffuses as

.. math::

   B_y(x, t) = -\operatorname{erf}\!\left(\frac{x}{2\sqrt{\eta_O t}}\right).

The large :math:`\rho` and :math:`p` keep the flow driven by the Joule heating small
(:math:`|v_x| \le 1.8\times10^{-5}`).

.. figure:: figures/tests_nonideal/current_sheet.png
   :alt: current sheet
   :width: 100%

   Left: :math:`B_y(x)` at t = 0.1, 0.2, 0.3 for N = 128, explicit (circles) and RKG2
   (crosses), with the erf solution (dashed). Right: L1 error of :math:`B_y` at t = 0.3
   against N, with :math:`N^{-2}`. Deck ``current_sheet`` (in the run directory), commit
   c3ee3a77c. Read: second-order convergence (orders 1.98, 1.88); the super-stepped run
   (operator split, Strang with fused halves, the fresh-start defaults) has a 28 % larger
   error than the explicit run at the same N.

Tests in the repository not re-run here
---------------------------------------

These need a binary built with their own problem generator, which was not available for this
page. They are listed with what they check; their recorded results are not reproduced here.

+----------------------------------+----------------------------------------------------------+
| test (problem generator, deck)   | what it checks                                           |
+==================================+==========================================================+
| ``cs_test`` iprob 11,            | resistive EMF on the cubed sphere / spherical polar      |
| ``cubed_sphere_resist``,         | against the analytic :math:`\eta\mathbf J` of            |
| ``sp_test``,                     | :math:`\mathbf B = b_0(-y, x, 0) + \mathbf B_u`, and the |
| ``spherical_polar_resist``       | uniform Joule heating; also run with RKG2. Used as       |
|                                  | layout-invariance decks (``tst/layout_invariance``)      |
+----------------------------------+----------------------------------------------------------+
| ``ohm_drag``, ``ohm_drag_cs``    | Ohmic (Lorentz) drag of a rotating shell threaded by a   |
|                                  | dipole with a steep :math:`\eta(r)`, cubed sphere,       |
|                                  | against a 1-D reference; B_phi L1, torque, order, RKG2   |
|                                  | (``tst/test_suite/mhd/test_ohm_drag_cpu.py``)            |
+----------------------------------+----------------------------------------------------------+
| ``ambipolar_test`` iprob 1-3     | force-free fields (AD EMF vanishes), nonlinear AD        |
|                                  | diffusion against the Barenblatt solution, AD edge EMF   |
|                                  | against the exact one on cs/sp                           |
+----------------------------------+----------------------------------------------------------+
| ``xe_tracer_test``,              | advection and backward-Euler recombination of the        |
| ``xe_tracer_box``                | :math:`x_e` tracer (``test_xe_tracer_cpu.py``)           |
+----------------------------------+----------------------------------------------------------+

The built-in ``cshock`` test (``tst/inputs/cshock.athinput``) tests the separate two-fluid
ion-neutral module, which the hot-Jupiter runs do not use; it is not a test of the
single-fluid ambipolar term.
