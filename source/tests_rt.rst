Radiative-transfer tests
========================

Tests of the correlated-k two-stream (:doc:`ck_two_stream`) and the stellar beam
(:doc:`irradiation`): the start-up self-tests, a grey irradiated column in radiative
equilibrium against the analytic solution of Guillot (2010) at three stellar zenith angles,
the energy budget of those columns, and the energy budget of a production run.

The new tests use a CPU build of commit ``c3ee3a77c`` (``PROBLEM=deep_hot_jupiter_rt``,
gcc 13, OpenMP); the production run is a GPU build of the same commit.

Start-up self-tests
-------------------

Every correlated-k run checks two exact limits of the layer recurrence of the chain kernel on
the device before the first step
(:src:`correlated_k.hpp:716 <src/utils/correlated_k.hpp#L697-L803>`):

+-------------------------+------------------------------------------+-------------+----------------+
| test                    | criterion                                | abort above | measured       |
+=========================+==========================================+=============+================+
| isothermal column       | net flux :math:`|F|/\sigma T^4` at every | 1e-12       | 4.1e-17        |
| (40 layers, 2000 K,     | level of a column bathed in its own      |             |                |
| dtau 0.3)               | Planck field                             |             |                |
+-------------------------+------------------------------------------+-------------+----------------+
| transparent slab        | emergent :math:`F/\sigma T^4` over a     | 1e-10 from  | 1 (to print    |
| (dtau 1e-12)            | blackbody floor                          | 1           | precision)     |
+-------------------------+------------------------------------------+-------------+----------------+

Measured values: the run log of the grey-column runs below (``ck_nquad = 2``). The first test
checks the recurrence coefficients, the second the g-weights, the band Planck fractions and
the flux prefactor :math:`\pi`. Neither exercises the face-6 network of the production
closure; the grey column below does.

Grey irradiated column in radiative equilibrium
-----------------------------------------------

**Setup.** The problem generator's test mode ``rt_test_freeze`` freezes the hydro: after each
step the state is reset and only the radiation is applied, once per cycle with the time step
``rt_test_dt``, so density and velocity never change and the internal energy changes by the
radiation alone (:src:`deep_hot_jupiter_rt.hpp:877
<src/pgen/deep_hot_jupiter_rt.hpp#L873-L892>`). ``ck_test_kgrey`` replaces the continuum of
every band by one constant opacity and the line opacities are scaled by 1e-40, which makes the
correlated-k sweep grey; ``rt_test_mu0`` gives every column the same :math:`\mu_0`
(:src:`two_stream_rt.hpp:804 <src/utils/two_stream_rt.hpp#L804-L812>`).

+---------------------+---------------------------------------------------------------------+
| grid                | spherical polar, r = 9.44e9 .. 9.46e9 cm (L/r = 0.2 %, plane-       |
|                     | parallel limit), 256 uniform radial cells, 4 x 8 columns            |
+---------------------+---------------------------------------------------------------------+
| medium              | uniform :math:`\rho = 10^{-6}` g cm\ :sup:`-3`, grey                |
|                     | :math:`\kappa = 1.5` cm\ :sup:`2` g\ :sup:`-1`: optical depth 30    |
|                     | from top to wall, 0.12 per cell; initial T = 1500 K; general EOS    |
+---------------------+---------------------------------------------------------------------+
| irradiation         | ``Teq = 1500``, ``albedo = 0``, :math:`\mu_0` = 1, 0.5, 0.25;       |
|                     | :math:`T_{\rm int}` = 581.6 K (Thorngren fit)                       |
+---------------------+---------------------------------------------------------------------+
| RT keys             | the KELT-20b production set: ``ck_nquad = 2``, ``ck_sph_face = 6``, |
|                     | ``ck_sph_top = 1``, ``ck_beam_sph``, ``ck_implicit`` with the T4    |
|                     | Newton, tol 1e-8, maxit 16; ``ck_vef_every = 10``,                  |
|                     | ``ck_impl_every = 1``                                               |
+---------------------+---------------------------------------------------------------------+
| steps               | 2000 calls of ``rt_test_dt`` = 1e4 s (2e7 s); one arm at            |
|                     | :math:`\mu_0 = 0.5` with 1e5 s                                      |
+---------------------+---------------------------------------------------------------------+

**Reference.** Guillot (2010, eq. 27) for a grey atmosphere (:math:`\gamma =
\kappa_{\rm v}/\kappa_{\rm th} = 1`) in the Eddington approximation, with the incident flux
:math:`\sigma T_{\rm irr}^4 \mu_0`, :math:`\sigma T_{\rm irr}^4 = (1-A) F_\star = 4 \sigma
T_{\rm eq}^4`:

.. math::

   T^4 = \frac{3 T_{\rm int}^4}{4}\left(\frac{2}{3} + \tau\right)
       + \frac{3 T_{\rm irr}^4 \mu_0}{4}\left[\frac{2}{3} + \mu_0
       + \left(\frac{1}{3\mu_0} - \mu_0\right) e^{-\tau/\mu_0}\right],

with :math:`\tau = \kappa\rho\,(r_{\rm top} - r)` at the cell centres. The code is not an
Eddington solver (two Gauss angles, Eddington factors from a formal solution, vacuum top), so
agreement to a few per cent is the expectation, with the largest differences in the
optically thin layers where the closures differ most.

**Results** after 2000 calls (2e7 s; the deep thermal time of the column is a few 1e5 s):

+--------------------+--------------+--------------+--------------+------------------+
| quantity           | mu0 = 1      | mu0 = 0.5    | mu0 = 0.25   | mu0 = 0.5, 10 dt |
+====================+==============+==============+==============+==================+
| max                | 2.1e-2       | 2.7e-2       | 3.1e-2       | 2.7e-2           |
| :math:`|T/T_G-1|`  |              |              |              |                  |
+--------------------+--------------+--------------+--------------+------------------+
| at the top cell    | +8.3e-3      | +1.7e-2      | +2.4e-2      | +1.7e-2          |
| (tau = 0.06)       |              |              |              |                  |
+--------------------+--------------+--------------+--------------+------------------+
| at tau ~ 1         | +1.6e-2      | +1.4e-2      | +5.5e-3      | +1.4e-2          |
+--------------------+--------------+--------------+--------------+------------------+
| at the wall cell   | +1.1e-3      | -7.1e-4      | -2.3e-3      | -7.1e-4          |
| (tau = 30)         |              |              |              |                  |
+--------------------+--------------+--------------+--------------+------------------+
| drift per call     | 0            | 0            | 0            | 0                |
| (last 20 calls)    |              |              |              |                  |
+--------------------+--------------+--------------+--------------+------------------+
| budget             | 1.2e-6       | 4.6e-7       | 3.0e-7       | 4.6e-7           |
| (L_IR,top -        |              |              |              |                  |
| L_sw,abs -         |              |              |              |                  |
| L_rad,bot)/L_IR    |              |              |              |                  |
+--------------------+--------------+--------------+--------------+------------------+
| L_sw,abs / L_sw,in | 0.99986      | 1.00003      | 1.00023      | 1.00003          |
+--------------------+--------------+--------------+--------------+------------------+
| L_rad,bot /        | 1.828        | 1.829        | 1.830        | 1.829            |
| sigma T_int^4 A    |              |              |              |                  |
+--------------------+--------------+--------------+--------------+------------------+

:math:`T_G` is the Guillot profile with the interior flux the wall actually delivered
(:math:`L_{\rm rad,bot}/A`, last row); with the nominal :math:`\sigma T_{\rm int}^4` the
maximum differences are 2.2e-2, 4.4e-2 and 7.7e-2. Drift 0 means the temperatures of the
last 20 calls are identical to the printed digits (17).

.. figure:: figures/tests_rt/grey_guillot.png
   :width: 80%

   Top: temperature against optical depth of the grey frozen-hydro column in radiative
   equilibrium (call 2000, reference column) for :math:`\mu_0` = 1, 0.5 and 0.25 and for
   :math:`\mu_0 = 0.5` with a ten times larger RT step (cyan dashed, on top of blue), against
   Guillot (2010) eq. 27 with :math:`\gamma = 1` (grey dashed). Bottom: relative difference.
   Commit ``c3ee3a77c``, CPU build, production RT keys; work directory ``rt/guillot`` (deck
   ``grey_col.athinput``, script ``ana_guillot.py``). Read: the solver follows the analytic
   profile to 3 % at all three zenith angles, including the temperature inversion of
   :math:`\mu_0 = 1` and the temperature minimum near :math:`\tau \sim 1` at grazing
   incidence; the differences sit at :math:`\tau \lesssim 1`, where the code's Gauss angles
   and formal-solution Eddington factors differ from Guillot's Eddington closure; below
   :math:`\tau \approx 3` they are under 0.5 %. The steady state does not depend on the step (the two
   :math:`\mu_0 = 0.5` arms agree to all printed digits).

.. figure:: figures/tests_rt/grey_budget.png
   :width: 80%

   Energy budget of the same runs per RT call,
   :math:`|L_{\rm IR,top} - L_{\rm sw,abs} - L_{\rm rad,bot}|/L_{\rm IR,top}`, from the
   ``flux_hst`` history columns. Read: the budget closes as the column relaxes and stays at
   3e-7 to 1.2e-6 once it is in equilibrium (the Newton stops at a residual of 1e-8 of the
   cell energies, which leaves this level in the fluxes).

**Findings.**

* Zenith-angle dependence: the absorbed stellar power equals the incident
  :math:`F_\star \mu_0\, 4\pi r_{\rm top}^2` of this uniform-:math:`\mu_0` setup to 2.3e-4 or
  better for all three angles.
* Implicit step: RT steps of 1e4 s and 1e5 s reach the same equilibrium. The Newton reached
  its 16-pass cap without meeting ``ck_impl_tol = 1e-8`` on 834-1792 of the 2000 calls,
  during the transient; in equilibrium a call takes 1 pass.
* **The inner wall delivered 1.83** :math:`\sigma T_{\rm int}^4` **here**, not
  :math:`\sigma T_{\rm int}^4`. The wall cell of this column is optically thin (0.12 per
  cell); the wall condition treats the interior as isotropic radiation at the wall cell's own
  Planck function plus :math:`I_{\rm int}`, so the temperature gradient of the column adds to
  the flux through the wall. In the WASP-189b production run below the wall delivers
  :math:`\sigma T_{\rm int}^4` to 2e-10, with optically thick deepest cells. The wall carries
  exactly :math:`\sigma T_{\rm int}^4` only with an optically thick bottom cell
  **(inferred from these two cases, not derived)**.

Production energy budget
------------------------

The flux history of the WASP-189b 100 G MHD run (cubed sphere, MI300A; the run notes give the binary as a
build of ``c3ee3a77c``, keys of :doc:`ck_two_stream` with ``ck_impl_every = 14``, ``ck_impl_xstep = 28``,
``ck_vef_every = 520``, ``albedo = 0.10``), 109-134 rotations, i.e. from the restart of the
relaxed hydro run with the magnetic field switched on.

.. figure:: figures/tests_rt/w189_budget.png
   :width: 80%

   Top: luminosities from the history columns: stellar power on the domain-top sphere
   :math:`L_{\rm sw,in}`, absorbed :math:`L_{\rm sw,abs}`, reflected :math:`L_{\rm sw,refl}`,
   thermal emission through the top :math:`L_{\rm IR,top}` and the radiative luminosity
   through the inner wall :math:`L_{\rm rad,bot}`. Bottom:
   :math:`(L_{\rm IR,top} - L_{\rm sw,abs} - L_{\rm rad,bot})/L_{\rm sw,abs}`. Run notes:
   ``wasp189b_mhd100_hyd_1115``; script ``rt/guillot/ana_guillot.py``. Read: the reflected
   fraction is exactly the albedo (0.1000); :math:`L_{\rm rad,bot}` is
   :math:`\sigma T_{\rm int}^4 \cdot 4\pi r_{\rm wall}^2` to 2e-10 (:math:`T_{\rm int}` =
   490.5 K) and 1.2e-3 of the absorbed power; the radiative imbalance (the net heating of the
   gas plus the fluid energy flux through the boundaries) jumps to 5 % when the field is
   switched on and decays to 0.4 % after 25 rotations as the atmosphere returns to
   equilibrium.

:math:`L_{\rm sw,abs} + L_{\rm sw,refl} = 0.536\, L_{\rm sw,in}`: the star illuminates
:math:`\pi r_{\rm top}^2`, and the light that crosses the optically thin shell above the
absorbing radius leaves the domain (:doc:`irradiation`).

Earlier checks (older code)
---------------------------

These were made with earlier versions of the scheme (diffusivity-factor angle, Eddington
face) and were not repeated at ``c3ee3a77c``; they are listed for the record.

* **Against Exo-FMS_column_ck** (Lee et al. 2021), same tables, 2026-08: on the column
  Exo-FMS converged to, the outgoing longwave flux agreed to 2.4 % and the net flux at the
  base was :math:`\sigma T_{\rm int}^4` to 0.04 %; on an identical column dumped from the
  production kernel (``ck_dump_file``) the longwave agreed to 1.7 % at the top. This
  comparison found that the stellar deposit lost 26 % of the insolation (heating evaluated at
  the lower face of thick cells); it was fixed by the flux-difference deposit now in the code
  (:doc:`irradiation`), after which the column absorbed 98.8 % of the analytic incident flux.
* **Restart**: the KELT-20b decks at ``c3ee3a77c`` were gated on a straight 40-cycle run
  against 20 + restart + 20 (restart data and hydro history bitwise identical), with the
  implicit solver's restart block (:doc:`ck_two_stream`).

Gaps
----

* No test against an independent non-grey reference at ``c3ee3a77c`` (the Exo-FMS
  comparison above predates the face-6 closure and the pseudo-spherical beam).
* The regression tests ``tst/test_suite/rad/test_rad_dhj_ck_cpu.py`` and
  ``test_rad_dhj_ck_mpicpu.py`` (self-tests, band-fraction sum, chain count, the base flux
  against :math:`\sigma T_{\rm int}^4` and the dayside shortwave against
  :math:`\mu_0 \sigma T_{\rm irr}^4`, decomposition independence) skip when the
  third-party tables are absent, and they run the older ``ck_nquad = 1`` configuration, not
  the production keys. They were not run for this page.
