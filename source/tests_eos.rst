Tests: general EOS and the electron fraction
============================================

Tests of the composition model, the table and the path from :math:`x_e` to the resistivity
(:doc:`general_eos`). New small CPU runs with the built-in problem generators at commit
c3ee3a77c, and the model source compiled on its own; everything is kept in the run
directory (``gcm_work/mhd``).

+------------------------------+---------------------------------+---------------------------------------+
| test                         | what                            | result                                |
+==============================+=================================+=======================================+
| composition vs independent   | :math:`x_e`, :math:`\mu` of the | max relative difference 2.4e-7 in     |
| Saha                         | model on four isobars against a | :math:`x_e` (where                    |
|                              | separate Python solution        | :math:`x_e > 10^{-30}`), 6e-9 in      |
|                              |                                 | :math:`\mu`                           |
+------------------------------+---------------------------------+---------------------------------------+
| :math:`x_e` through the      | Alfvén-wave damping with        | measured / predicted rate 0.995,      |
| fluid                        | ``ohmic_resistivity = eos``     | 0.993, 0.990 at [M/H] = 0, 0.5, 1     |
+------------------------------+---------------------------------+---------------------------------------+
| sound wave, tabulated EOS    | convergence of a linear sound   | order 1.96, 1.92 (N = 64-128-256)     |
|                              | wave at about 10\ :sup:`4` K    |                                       |
+------------------------------+---------------------------------+---------------------------------------+

Composition model against an independent Saha solution
------------------------------------------------------

``eos_composition.hpp`` is header-only host code, so it is compiled on its own
(``eosmodel/eoscurves.cpp``) and evaluated on four isobars (10\ :sup:`-5` to 10 bar,
300-31600 K) for three settings: donors with condensation, donors without, H/He only.
The check is a separate Python implementation of the same equilibria
(``saha_indep.py``): statistical weights from the NIST ground terms, the H\ :sub:`2`
partition function summed directly, charge neutrality solved with ``scipy.optimize.brentq``.
It verifies the solver and the bookkeeping of the C++ model, not the choice of physics.

Result (crosses in the first figure of :doc:`general_eos`): the largest relative difference
is 2.4e-7 in :math:`x_e` (over all points with :math:`x_e > 10^{-30}`; below that the C++
model returns its 40-decade floor) and 6e-9 in :math:`\mu`.

The model at the grid centre of the electron test below (:math:`\rho = 10^{-6}` g cm\ :sup:`-3`,
1985 K), from the startup report: :math:`x_e` = 3.99e-8 with the donors and 1.13e-17
without (hydrogen alone); [M/H] = +0.5 and +1 raise it by 1.84 and 3.33 (trace Saha:
close to :math:`\sqrt{10^{[M/H]}}`); :math:`\mu` = 2.3247 in all four.

:math:`x_e` through the fluid
-----------------------------

The repository's deck ``mhd_eos_electrons`` (``inputs/tests``): a 1-D Alfvén wave in cgs,
:math:`\rho = 10^{-6}` g cm\ :sup:`-3`, :math:`p = 7.1\times10^4` erg cm\ :sup:`-3`
(1985 K), :math:`B_x = 500` G, wavelength 1e8 cm, 3 periods (600 s), general EOS with
the donors on. The table's grid centre is placed on the wave's state so the startup
report gives the model's :math:`x_e` there. The magnetic energy of the wave decays as
:math:`\exp(-\eta_O k^2 t)` (the rate is :math:`\eta_O k^2` because only the magnetic half of
the wave energy is dissipated), with :math:`\eta_O` from the formula of
:doc:`nonideal_mhd` and the reported :math:`x_e`.

Runs: ``ohmic_resistivity = eos`` reading the table directly (deck copy with
``xe_tracer = false``, ``ambipolar = none``; ``mhd_eos_electrons_local``) at
[M/H] = 0, 0.5, 1; ``ohmic_resistivity = constant`` at the predicted
:math:`\eta_O = 2.567\times10^{11}` cm\ :sup:`2` s\ :sup:`-1`; the ideal gas with the table
built for :math:`x_e` alone (``eos = ideal``, :math:`R_{gas}` chosen for the same 1985 K);
:math:`\eta = 0`; and the deck as it is at c3ee3a77c, which on a fresh start also switches
on the :math:`x_e` tracer and ``ambipolar = eos`` (:doc:`nonideal_mhd`). With commit
``e8c9507bf`` (:ref:`ohmeos-1207`) the deck names ``xe_tracer = false`` and
``ambipolar = none``, so the repository test compares Ohmic-only runs with each other.

.. figure:: figures/tests_eos/xe_through_fluid.png
   :alt: x_e through the fluid
   :width: 80%

   Transverse magnetic energy of the wave against time. Circles: :math:`\eta_O` from the
   tabulated :math:`x_e` at [M/H] = 0, +0.5, +1; dashed: :math:`\exp(-\eta_O k^2 t)` with
   :math:`\eta_O` from the reported :math:`x_e`, times the scheme's own decay (the
   :math:`\eta = 0` run, solid). Red crosses: constant :math:`\eta_O` at the predicted value;
   green plus: ideal gas with the :math:`x_e` table; grey squares: the deck with the
   fresh-start defaults (tracer and ambipolar diffusion on). Deck ``mhd_eos_electrons``,
   commit c3ee3a77c. Read: the measured decay rates are 0.995, 0.993 and 0.990 of
   :math:`\eta_O k^2`; the tabulated, constant and ideal-gas runs end within 0.06 % of each
   other (magnetic energy 0.5396, 0.5392, 0.5396 of the start); the defaults decay faster
   (0.5223) because ambipolar diffusion is added.

Tabulated EOS: sound wave
-------------------------

The repository's deck ``linear_wave_hydro_geneos_table``: a linear sound wave (amplitude
1e-10) at :math:`\rho = 10^{-6}` g cm\ :sup:`-3`, :math:`p = 6.5\times10^5` erg cm\ :sup:`-3`
(about 10\ :sup:`4` K, partly ionised hydrogen, :math:`\Gamma_1 \approx 1.3`), one period,
PLM + HLLC, the full table (:math:`\log\rho \in [-14, 2]`, :math:`\log T \in [1.5, 8]`).
The wave is an eigenmode only if the sound speed, the eigenvector and the pressure seen by
the Riemann solver come from the same thermodynamics, so second-order convergence of the
error after one period tests the consistency of the interpolated surfaces
(:math:`\Gamma_1` from the derivatives of the interpolant) and the :math:`T(\rho, e)`
inversion in every cell and stage.

.. figure:: figures/tests_eos/geneos_sound_wave.png
   :alt: sound wave convergence
   :width: 70%

   L1 error of density and total energy after one period, normalised by the error at
   N = 64, against N, with :math:`N^{-2}` (dashed). Deck
   ``linear_wave_hydro_geneos_table``, commit c3ee3a77c. Read: second order (1.96, 1.92).

Not tested here
---------------

- The table interpolation of :math:`x_e` away from the grid centre (the electron test samples
  one node); the Hermite interpolant itself is not compared against the model on a dense grid.
- The repository's ``mhd_general_eos_table.py`` (MHD linear waves with the table) and
  ``restart_geneos_table`` (bitwise restart) were not re-run.
