MHD runs: magnetic Reynolds number and magnetic drag
====================================================

*Jing-Ze Ma with Claude Opus 5.5.*

Many GCMs of hot Jupiters treat the magnetic field as a drag on the winds, a Rayleigh friction
-u/tau\ :sub:`mag` with the time scale of Perna, Menou & Rauscher (2010). This page shows the magnetic Reynolds
number R\ :sub:`m` of our MHD runs and explains why the derivation of that time scale does not
apply to them.

**Answer.** R\ :sub:`m` is far above 1 in the upper atmosphere of every run (median 80 to 6x10\ :sup:`4` at
1 mbar). It stays above ~1 down to 100 bar, except for a dip to 0.1 to 0.6 near 1 bar in WASP-76b 30 G and the 100 G runs. The tau\ :sub:`mag` estimate assumes R\ :sub:`m` << 1. In our runs the
field is instead carried and wound up by the flow, to 2 to 110 times the imposed dipole, and the drag is set by
the tension of that wound-up field. The tau\ :sub:`mag` estimate is
then used outside its range of validity. How far the resulting winds depart from the drag scaling v ~ 1/B is not
settled by the equatorial jet speeds given here (see below).

Runs and method
---------------

The runs are the MHD runs on :doc:`runs` (polar dipole aligned with the rotation axis, see "Magnetic field" there). Their temperature and wind maps are on :doc:`mhd_runs`.
We use one dump per run: WASP-76b 30 G (433 rotations), TOI-1518b 1, 10, 20 and 30 G (203, 102, 257 and 203
rotations), WASP-178b 30 G (132), WASP-189b 30 G (143), 100 G (134), 100 G with v\ :sub:`A` cap 10\ :sup:`7` cm/s
(126), and KELT-20b 1.0 M\ :sub:`J` 100 G (128). TOI-1518b 1, 10 and 30 G and WASP-189b 100 G (v\ :sub:`A` cap
10\ :sup:`7`) had run only 12 to 17 rotations with the field on. WASP-121b is not included (its runs cannot be
reached from the machines used here).

Each quantity is computed per cell and then interpolated per column onto isobars, 0.1 dex apart:

- T and p come from the dump's density and internal energy through the runs' 1x EOS table. The horizontal velocity
  u\ :sub:`h` is taken on the local unit tangents.
- eta\ :sub:`O` is the Ohmic diffusivity the code itself uses (``ohmic_resistivity = eos``, :doc:`nonideal_mhd`),
  with the run's own advected electron-fraction tracer.
- R\ :sub:`m` = abs(u\ :sub:`h`) H\ :sub:`p`/eta\ :sub:`O`. H\ :sub:`p` = -dr/d ln p comes from the horizontal-mean
  p(r).
- Isobar statistics are area weighted: the median and the 16 to 84 % range, plus separate means over the dayside
  (within 90 deg of the substellar longitude) and the nightside.

Magnetic Reynolds number
------------------------

.. figure:: figures/mhd_drag/rm_profiles.png
   :alt: magnetic Reynolds number against pressure for ten MHD runs
   :width: 100%

   log\ :sub:`10` R\ :sub:`m` against pressure for every MHD run: the isobar median (black), the 16 to 84 % range
   (grey), and the dayside (red dashed) and nightside (blue dotted) means. The dashed grey line is R\ :sub:`m` = 1.

- **Upper atmosphere.** The median log R\ :sub:`m` at 1 mbar is 1.9 (KELT-20b 100 G) to 4.8 (WASP-189b 30 G).
  At 10 mbar it is 1.5 to 3.2 in every run except KELT-20b 100 G (0.6). The gas there is hot and thermally ionised, so
  eta\ :sub:`O` is small, while the winds are fast.
- **0.1 to 10 bar.** eta\ :sub:`O` peaks here (isobar median 10\ :sup:`11.4` to 10\ :sup:`12.8` cm\ :sup:`2`/s
  at 1 bar). The median R\ :sub:`m` has
  its minimum here, near 1 bar. That minimum is still 5 to 20 in TOI-1518b (all four fields) and 1.3 to 1.6 in
  WASP-178b and WASP-189b at 30 G. It drops to 0.1 to 0.6 in WASP-76b 30 G and in the 100 G runs, whose winds the
  field has already slowed (R\ :sub:`m` uses the actual wind).
- **Deep layer.** R\ :sub:`m` rises again to 2 to 90 at 100 bar (median log R\ :sub:`m` 0.26 to 1.97).
- **Day and night.** Above 0.1 bar, the nightside mean of log R\ :sub:`m` is 0.6 to 4.6 dex below the dayside
  mean. It stays above 0 in TOI-1518b (all fields) and WASP-189b 30 G. It falls below 0 near 0.1 to 1 bar in
  WASP-76b and WASP-178b, from ~3 mbar down in WASP-189b 100 G, and from ~0.3 mbar down in KELT-20b 100 G.

**Share of each side with** R\ :sub:`m` **> 1.** Medians and means hide the spread over the nightside. The table gives the
share of the area with R\ :sub:`m` > 1 for WASP-76b, in the hydro run (306 rotations) and the 30 G run (433). On the dayside
it is 88 % or more down to 0.1 bar. With equilibrium ionisation, about half of the 30 G nightside or more is below 1 from
1 mbar down. The advected electrons raise the nightside share at pressures of 10 mbar and lower, but hardly at 0.1 and 1 bar.

.. list-table:: WASP-76b: area with R\ :sub:`m` > 1 [%], dayside / nightside
   :header-rows: 1

   * - p [bar]
     - hydro, equilibrium electrons
     - 30 G, equilibrium electrons
     - 30 G, advected electrons
   * - 10\ :sup:`-4`
     - 100 / 82
     - 100 / 58
     - 100 / 82
   * - 10\ :sup:`-3`
     - 99 / 58
     - 100 / 49
     - 100 / 73
   * - 10\ :sup:`-2`
     - 96 / 52
     - 97 / 35
     - 98 / 61
   * - 0.1
     - 89 / 52
     - 88 / 32
     - 88 / 33
   * - 1
     - 64 / 69
     - 17 / 10
     - 17 / 10

R\ :sub:`m` is defined differently in this table than in the rest of the page: abs(u\ :sub:`phi`) H/eta, with the zonal wind instead of
abs(u\ :sub:`h`), and the local H = p/(rho g) of each cell instead of the H\ :sub:`p` of the horizontal-mean p(r). The
diffusivity is eta = 230 T\ :sup:`1/2`/x\ :sub:`e` cm\ :sup:`2`/s, without the code's Spitzer term and cap. The equilibrium
x\ :sub:`e` is the Saha ionisation of the run's EOS, with condensation; a Saha sum over H to Ni without condensation
changes the shares by less than 3 points. The advected x\ :sub:`e` is the run's tracer, as in the rest of the page. Using abs(u\ :sub:`h`) raises the shares
by up to 9 points, and using the horizontal-mean H\ :sub:`p` raises the nightside shares by 2 to 8 points.

.. figure:: figures/mhd_drag/rm_latp.png
   :alt: zonal-mean magnetic Reynolds number versus latitude and pressure for two runs
   :width: 85%

   Zonal-mean log\ :sub:`10` R\ :sub:`m` against latitude and pressure for a weak-field run (TOI-1518b 1 G, left)
   and a strong-field run (WASP-189b 100 G, right). The white contour is R\ :sub:`m` = 1. Blank cells at the
   top and bottom are isobars that a column does not reach.

Wind implied by Beltz+22 Fig. 1
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Fig. 1 of Beltz et al. (2022) plots R\ :sub:`m` = U H/eta and the drag time tau\ :sub:`mag` = 4 pi rho eta/(B\ :sup:`2` abs(sin lambda))
for the same cells; each point is one grid cell (their caption: one T and p has a range of tau\ :sub:`mag` because of the latitude).
Their product does not contain eta, so the two panels together give the wind they imply:
U\ :sub:`fig` = R\ :sub:`m` tau\ :sub:`mag` B\ :sup:`2` g abs(sin lambda)/(4 pi p), with B = 3 G and both colour bars read as natural logs.
Beltz et al. give eta in cm\ :sup:`2` s\ :sup:`-1` and tau\ :sub:`mag` in Gaussian form, so U\ :sub:`fig` is evaluated in cgs
(their Table 1 values converted from SI). The latitude of a point is not known, so abs(sin lambda) enters as its geometric mean over
the cells of their T31 grid (48 Gaussian latitudes, the same number of cells on each), 10\ :sup:`-0.30`; the area-weighted mean over
abs(lambda) > 5 degrees gives 10\ :sup:`-0.35` and the median cell 10\ :sup:`-0.15`.
U\ :sub:`fig` falls by about 3 to 3.6 dex from 10\ :sup:`-5` to 10-100 bar, while their own 3 G winds (Table 2, Fig. 4) are near
zero above 0.01 bar and peak at 0.1-1 bar. Its level is about 10\ :sup:`-6.2` of their Table 2 maximum winds (10\ :sup:`-6.0` to
10\ :sup:`-6.2` with the other latitude means, 10\ :sup:`-5.9` with abs(sin lambda) = 1), 0.3 to 0.5 dex below a wind in GCM units
(1/(Omega R\ :sub:`p`) = 10\ :sup:`-5.7` s/cm, Omega R\ :sub:`p` = 5.3 km/s); even then a factor of about p\ :sup:`-1/2` stays unexplained.

.. figure:: figures/mhd_drag/beltz_Ufig.png
   :alt: wind implied by the two panels of Beltz et al. 2022 Fig. 1, in the temperature-pressure plane and against pressure
   :width: 100%

   (a) Each read pixel of Beltz et al. (2022) Fig. 1 in the T-p plane, coloured by U\ :sub:`fig`. (b) U\ :sub:`fig` against pressure
   (median and 16 to 84 % range), U\ :sub:`fig` x Omega R\ :sub:`p` (U read as GCM units), their Table 2 maxima and Fig. 4 zonal-mean
   winds for 3 G, and the area-weighted median abs(u\ :sub:`phi`) of our WASP-76b hydro and 30 G runs.

The conventional drag time scale
--------------------------------

Perna et al. (2010) estimate the drag from the current that a zonal wind drives through an imposed dipole. If the
induced field is small, the current is j = sigma (E + v x B/c), with B the imposed field. The Lorentz force j x B/c
then acts on the wind as a linear friction, -u/tau\ :sub:`mag`, with (their Eq. 14, Gaussian units, theta the
colatitude)

.. math::

   \tau_{\rm mag} \simeq \frac{4\pi\rho\,\eta}{B^2\,|\cos\theta|}
   = \frac{\eta}{v_A^2\,|\sin\lambda|},
   \qquad v_A^2 = \frac{B^2}{4\pi\rho},

where lambda is the latitude. The derivation needs R\ :sub:`m` << 1 ("it is important that R\ :sub:`m` << 1 in
the model atmosphere"). It also assumes that there is no self-induced field, so that the dipole is the only
field. The time scale is then a property of the local gas (rho, eta) and of the imposed B alone, and it scales as
B\ :sup:`-2`.

The two assumptions are one statement. For a flow u over a length L, the steady induction equation gives an
induced field b ~ R\ :sub:`m` B. Only if R\ :sub:`m` << 1 is b small and E + v x B/c fixed by the imposed B. The
expression can also be written as tau\ :sub:`mag`/t\ :sub:`A` = eta/(v\ :sub:`A` L) = 1/S, where
t\ :sub:`A` = L/v\ :sub:`A` is the Alfvén crossing time and S the Lundquist number. For S >> 1, tau\ :sub:`mag` is
shorter than the time the field needs to respond to the flow at all. The formula is then outside its range of
validity, not a strong drag.

Why it does not apply to our runs
---------------------------------

**The field is frozen in and wound up.** At R\ :sub:`m` >> 1, the flow carries the field lines. The jet shears the
poloidal dipole into a toroidal field until diffusion and the back-reaction stop the winding. The motional field
v x B/c is then mostly cancelled by the electric field of the induced currents (E ≈ -v x B/c). j is set by the
curl of the induced field, not by sigma v x B with the dipole. At 1 bar, the median abs(B) is 2 to 110 times the
local dipole (table below). The amplification is largest where R\ :sub:`m` is largest (TOI-1518b 1 G: 78 G from a
0.7 G dipole) and smallest in the 100 G runs, where R\ :sub:`m` ~ 1. It also saturates: in TOI-1518b, a dipole 30
times stronger (1 to 30 G) gives a field only 4.7 times stronger at 1 bar (78 to 362 G). The Lorentz force is then
the Maxwell stress of this field, (B·∇)B/4π - ∇(B\ :sup:`2`/8π). Its tension moves angular momentum between
latitudes and depths. It is not a local friction with a fixed time scale. It can even reverse the flow: in
WASP-178b and WASP-189b at 30 G and in WASP-189b 100 G, the upper equatorial flow (10\ :sup:`-6` to
10\ :sup:`-3` bar) turns westward. Rogers & Komacek (2014) found westward mean equatorial flows in their hotter MHD
models too. Rogers & Showman (2014) found induced fields much larger than the imposed one. They traced the
difference from drag-based models to the treatment of the field geometry and its evolution.

**tau\ :sub:`mag` against the runs.** The figure and table compare tau\ :sub:`mag` with the advection time
t\ :sub:`adv` = R\ :sub:`p`/abs(u\ :sub:`h`), using the runs' own rho, eta\ :sub:`O` and latitude (cells with
abs(latitude) > 10 deg). We use either the imposed dipole at that radius or the actual abs(B) of the dump.

.. figure:: figures/mhd_drag/tau_mag.png
   :alt: Perna et al. drag time with the imposed dipole and the actual field, against the advection time
   :width: 100%

   Isobar medians and 16 to 84 % ranges of tau\ :sub:`mag` = 4 pi rho eta\ :sub:`O`/(B\ :sup:`2` abs(sin lambda))
   for B = the imposed dipole (blue) and B = the actual field (red dashed), against
   t\ :sub:`adv` = R\ :sub:`p`/abs(u\ :sub:`h`) (black). Runs: TOI-1518b 1 and 30 G, WASP-189b 30 and 100 G.

.. list-table::
   :header-rows: 1
   :widths: 20 8 12 12 10 14 14 10

   * - run
     - B [G]
     - v\ :sub:`max` hydro [km/s]
     - v\ :sub:`max` MHD [km/s]
     - MHD/hydro
     - log tau\ :sub:`mag`/t\ :sub:`adv`, dipole, 0.1 bar
     - log tau\ :sub:`mag`/t\ :sub:`adv`, actual B, 0.1 bar
     - abs(B)/B\ :sub:`dip`, 1 bar
   * - TOI-1518b
     - 1
     - 13.85
     - 12.74
     - 0.92
     - +2.46
     - -0.93
     - 109
   * - TOI-1518b
     - 10
     - 13.85
     - 12.26
     - 0.89
     - +0.10
     - -2.39
     - 41
   * - TOI-1518b
     - 20
     - 13.85
     - 12.23
     - 0.88
     - -0.51
     - -2.64
     - 19
   * - TOI-1518b
     - 30
     - 13.85
     - 10.45
     - 0.75
     - -0.95
     - -2.88
     - 17
   * - WASP-76b
     - 30
     - 13.90
     - 4.83
     - 0.35
     - -0.29
     - -1.76
     - 6
   * - WASP-178b
     - 30
     - 7.15
     - 0.98
     - 0.14
     - -0.94
     - -2.74
     - 10
   * - WASP-189b
     - 30
     - 6.89
     - 1.53
     - 0.22
     - -1.37
     - -3.15
     - 14
   * - WASP-189b
     - 100
     - 6.89
     - 1.02
     - 0.15
     - -1.44
     - -2.67
     - 3.1
   * - WASP-189b (v\ :sub:`A` 10\ :sup:`7`)
     - 100
     - 6.89
     - 0.68
     - 0.10
     - -1.56
     - -2.80
     - 3.1
   * - KELT-20b 1.0 M\ :sub:`J`
     - 100
     - 6.81
     - 0.35
     - 0.05
     - -0.76
     - -1.55
     - 2.0

v\ :sub:`max` is the largest eastward zonal-mean wind within 6 deg of the equator above 100 bar. In the
strong-field runs it is a weak deep jet below a westward upper flow. The tau\ :sub:`mag`/t\ :sub:`adv` columns are
the differences of the isobar medians of log tau\ :sub:`mag` and log t\ :sub:`adv`. abs(B)/B\ :sub:`dip` is the
ratio of the isobar medians of abs(B) and of the local dipole strength.

- **Expected scaling with B.** tau\ :sub:`mag` scales as B\ :sup:`-2`, but the wind does not. Where drag balances the
  forcing, the heat-engine estimate of Koll & Komacek (2018) gives v ~ tau\ :sub:`mag`\ :sup:`1/2`, so v ~ 1/B.
- **The equatorial jet changes less than 1/B.** In TOI-1518b, the dipole tau\ :sub:`mag` at 0.1 bar is ~300 times longer
  than t\ :sub:`adv` at 1 G (negligible drag), about equal at 10 G and ~9 times shorter at 30 G. From 10 to 30 G, 1/B
  allows a slowdown of up to 3; the jet slows by 1.2. In WASP-189b from 30 to 100 G, 1/B gives 3.3; the jet slows by 1.5.
- **This is a weak test.** v\ :sub:`max` is measured within 6 deg of the equator, where abs(sin lambda) goes to 0 and
  this drag vanishes, while the tau\ :sub:`mag` medians are for abs(latitude) > 10 deg. TOI-1518b at 1, 10 and 30 G had also
  run only about 12 rotations with the field on. Winds away from the equator and at the terminator are needed to test 1/B.
- **Planets differ at the same** tau\ :sub:`mag`\ **/t**\ :sub:`adv`. TOI-1518b 30 G and WASP-178b 30 G have the same
  dipole-based ratio at 0.1 bar (10\ :sup:`-0.95` and 10\ :sup:`-0.94`), but keep 75 % and 14 % of their hydro jets. The
  same caveat on the equatorial jet applies.
- **With the actual field**, tau\ :sub:`mag` is shorter than t\ :sub:`adv` at 0.1 bar in every run, by 1 to 3 dex. Above
  10 mbar it is at most ~10 minutes (isobar median), against t\ :sub:`adv` of 3 hours to 2 weeks. This does not by
  itself mean that the jets should stop, because a forced wind settles at a finite speed and the drag vanishes at the
  equator.

*Correction (December 2026):* an earlier version compared the jet speeds with the B\ :sup:`2` scaling of the drag rate and
concluded that tau\ :sub:`mag` gives the wrong trend and that every jet should stop. That did not follow, since the wind
scales as 1/B.

At R\ :sub:`m` >> 1 the drag is a property of the coupled flow and field: how far the jet can wind the field
before diffusion, reconnection or the back-reaction stop it, and where the tension of that field moves the
momentum. It depends on the planet's rotation, heating and conductivity profile together, not on B alone. A GCM
with R\ :sub:`m` >~ 1 needs the induction equation (as here, or Rogers & Komacek 2014). A Rayleigh drag with
tau\ :sub:`mag` is only safe where R\ :sub:`m` << 1 throughout. That holds in cooler atmospheres, not in these
ultra-hot Jupiters.

Caveats
-------

- R\ :sub:`m` depends on the length scale. H\ :sub:`p` (several hundred km) is the vertical scale of the shear;
  a horizontal scale (~R\ :sub:`p`) would make R\ :sub:`m` about 2 dex larger.
- One snapshot per run. Four runs are young (12 to 17 rotations with the field on), and KELT-20b 100 G was still
  running.
- eta\ :sub:`O` uses the code's caps (10\ :sup:`15` cm\ :sup:`2`/s). Where the Alfvén-speed cap adds mass in the
  upper atmosphere, rho there is the capped value, which lengthens tau\ :sub:`mag` there.
- Ambipolar diffusion (larger than Ohmic above ~1 mbar) is not included in R\ :sub:`m`. It lowers the effective
  R\ :sub:`m` in the uppermost layers only.

References
----------

- Perna, R., Menou, K., & Rauscher, E. 2010, ApJ, 719, 1421, "Magnetic Drag on Hot Jupiter Atmospheric Winds",
  `arXiv:1003.3838 <https://arxiv.org/abs/1003.3838>`_.
- Koll, D. D. B., & Komacek, T. D. 2018, ApJ, 853, 133, "Atmospheric Circulations of Hot Jupiters as Planetary Heat
  Engines", `arXiv:1712.07643 <https://arxiv.org/abs/1712.07643>`_.
- Menou, K. 2012, ApJ, 745, 138, "Magnetic Scaling Laws for the Atmospheres of Hot Giant Exoplanets",
  `arXiv:1108.3592 <https://arxiv.org/abs/1108.3592>`_.
- Rogers, T. M., & Showman, A. P. 2014, ApJL, 782, L4, "Magnetohydrodynamic Simulations of the Atmosphere of
  HD 209458b", `arXiv:1401.5815 <https://arxiv.org/abs/1401.5815>`_.
- Rogers, T. M., & Komacek, T. D. 2014, ApJ, 794, 132, "Magnetic Effects in Hot Jupiter Atmospheres",
  `arXiv:1409.0519 <https://arxiv.org/abs/1409.0519>`_.
- Beltz, H., Rauscher, E., Roman, M. T., & Guilliat, A. 2022, AJ, 163, 35, "Exploring the Effects of Active Magnetic Drag in a
  GCM of the Ultra-Hot Jupiter WASP-76b", `arXiv:2109.13371 <https://arxiv.org/abs/2109.13371>`_.
