Ohmic dissipation vs Knierim et al. (2022)
==========================================

Knierim, Batygin & Bitsch (2022, A&A 658, L7; arXiv:2201.08209, "KBB22") estimate the Ohmic dissipation in hot
Jupiters with a kinematic model. The wind is prescribed and decays exponentially with depth; the conductivity is
an exponential profile and the field a dipole. They solve for the current driven by v x B and integrate
j\ :sup:`2`/sigma over the convective zone below the radiative-convective boundary (RCB, 100 bar). This page
measures the same quantities in our MHD runs (:doc:`runs`, :doc:`planets`) and compares them with the model.

The analysis uses existing dumps only and post-processes them; no new runs were made.

**Results**

- KBB22's closed form (their Eq. A.3), evaluated at our wind speed, field and conductivity, **over-predicts our
  deep Ohmic heating by 10-50 times** for the strong-drag runs and by **10\ :sup:`2`-10\ :sup:`5` times** for
  the fast-jet runs (TOI-1518b, WASP-76b). In those runs the prediction reaches about 20 L\ :sub:`irr`, which is
  energetically impossible.
- Our runs have **Rm >> 1**: log Rm = 1.7-4.2 at 1 mbar and 0.3-2.0 at 100 bar. The field is wound up and frozen
  in rather than a small correction to a prescribed flow, so the kinematic assumption does not hold. The total
  Joule power saturates near **1 % of L**\ :sub:`irr` (about 3x10\ :sup:`28` erg/s). It is almost independent of
  B from 10 to 100 G.
- Ambipolar heating, which KBB22 do not include, is 3-13 % of the Ohmic heating, all of it above about 1 bar.

The model of KBB22
------------------

Their definitions, transcribed from the TeX source of the paper:

- **Wind.** v(r, theta) = v\ :sub:`max` (e\ :sup:`xi r` - e\ :sup:`xi r_RCB`) / (e\ :sup:`xi R` -
  e\ :sup:`xi r_RCB`) sin theta, along phi.

  - r\ :sub:`RCB` is at 100 bar, and R is the insulating top of the dissipation region.
  - delta\ :sub:`half` = (r\ :sub:`half` - r\ :sub:`RCB`)/(R - r\ :sub:`RCB`) is the fractional depth where the
    wind is v\ :sub:`max`/2.
  - Equivalently v ~ P\ :sup:`-beta` with beta = xi H.
  - For HD 209458b they infer delta\ :sub:`half` 0.82, xi 51/R\ :sub:`J`, P\ :sub:`half` 0.34 bar, beta about
    0.52.

- **Conductivity.** sigma = sigma\ :sub:`RCB` exp((r - r\ :sub:`RCB`)/2H) above the RCB and sigma\ :sub:`RCB`
  exp((r\ :sub:`RCB` - r)/H\ :sub:`fit`) below it, capped at 10\ :sup:`6` S/m.
- **Field and current.** A dipole field and an l = 2 potential with j\ :sub:`r` = 0 at R.
- **Dissipation.** P = integral of j\ :sup:`2`/sigma dV over the convective zone only, which gives their Eq. A.3:
  P = v\ :sub:`max`\ :sup:`2` B\ :sup:`2` sigma\ :sub:`RCB` f(r\ :sub:`RCB`, R, R\ :sub:`p`, H, H\ :sub:`fit`,
  xi), with B the equatorial field.

**Checks of our implementation.**

- Our numerical finite-volume l = 2 solve, for any sigma(r) and v(r), reproduces the closed form of Eq. A.3 to
  10\ :sup:`-3` for HD 209458b-like profiles.
- Both reproduce their Fig. 3 within about 20 %. For 30 G and delta\ :sub:`half` 0.82 we get 7.6x10\ :sup:`20` W;
  their curve crosses 8x10\ :sup:`20` W at 0.84.
- In their own model the dissipation in the radiative zone is 40-60 times the convective-zone value; they do not
  count it.

Runs and method
---------------

**Runs.** The hydro runs and the MHD runs (polar dipole, B given at R\ :sub:`p`) of :doc:`planets`, one snapshot
each:

- WASP-76b 30 G;
- TOI-1518b 1, 10, 20 and 30 G (10 and 30 G only 12 MHD rotations old);
- WASP-178b 30 G;
- WASP-189b 30 G, 100 G, and 100 G with v\ :sub:`A` cap 10\ :sup:`7` (17 MHD rotations);
- KELT-20b 1.0 M\ :sub:`J` 100 G (the running run, dump at 127.5 rotations).

WASP-121b is not included, because its production dumps cannot be reached from here.

**Winds.**

- u\ :sub:`phi` is formed from the contravariant tangential velocity on the unit tangents (as on
  :doc:`hydro_runs`) and interpolated per column to isobars every 0.05 dex.
- From it, the area-weighted mean over \|lat\| < 6 degrees, u\ :sub:`eq`, is taken.
- The fits use u\ :sub:`eq`:

  - v\ :sub:`max` is the largest eastward u\ :sub:`eq` above 100 bar;
  - p\ :sub:`half` is the first level below the peak with u <= v\ :sub:`max`/2;
  - beta comes from log u against log p;
  - xi comes from a least-squares fit of the KBB22 profile between the peak and 100 bar.

**Heating.**

- B is the cell-centred field of the dump. J = curl B per cell (second order inside a MeshBlock, first order at
  its edges).
- The diffusivities are those of the code at c3ee3a77c (:doc:`nonideal_mhd`):

  - eta\ :sub:`O` = 230 sqrt(T)/x\ :sub:`e` + Spitzer, with the x\ :sub:`e` floor and the cap
    max_eta = 10\ :sup:`15` cm\ :sup:`2`/s;
  - eta\ :sub:`A` with m\ :sub:`ion` 30 amu and <sigma v> 1.9x10\ :sup:`-9`.

- They use the run's own advected x\ :sub:`e` tracer and T from the EOS table.
- q\ :sub:`O` = eta\ :sub:`O` \|J\|\ :sup:`2`, q\ :sub:`A` = eta\ :sub:`A` \|J\ :sub:`perp`\|\ :sup:`2`.
- The same curl applied to the analytic initial dipole gives 10\ :sup:`-5`-10\ :sup:`-7` of Q\ :sub:`O`, which is
  the noise floor.

**Magnetic Reynolds number.** Rm = \|u\ :sub:`h`\| H\ :sub:`p`/eta\ :sub:`O` per cell.

Wind depth
----------

.. list-table::
   :header-rows: 1
   :widths: 22 6 9 9 9 7 9 12 9

   * - run
     - B [G]
     - v\ :sub:`max` [km/s]
     - log p(v\ :sub:`max`) [bar]
     - log p\ :sub:`half`
     - beta
     - xi [1/R\ :sub:`J`]
     - delta\ :sub:`half` fit / direct
     - v\ :sub:`max` / hydro
   * - WASP-76b hydro
     - 0
     - 13.9
     - -3.95
     - -0.95
     - 0.16
     - 0.9
     - 0.53 / 0.46
     - 1
   * - WASP-76b
     - 30
     - 4.83
     - -2.55
     - -0.75
     - 0.31
     - 13.7
     - 0.74 / 0.65
     - 0.35
   * - TOI-1518b hydro
     - 0
     - 13.85
     - -2.95
     - -0.40
     - 0.19
     - 1.4
     - 0.52 / 0.49
     - 1
   * - TOI-1518b
     - 1
     - 12.74
     - -2.30
     - -0.35
     - 0.27
     - 8.7
     - 0.61 / 0.57
     - 0.92
   * - TOI-1518b (young)
     - 10
     - 12.26
     - -2.25
     - -0.45
     - 0.30
     - 12.9
     - 0.65 / 0.60
     - 0.89
   * - TOI-1518b
     - 20
     - 12.23
     - -2.35
     - -0.45
     - 0.29
     - 12.9
     - 0.65 / 0.60
     - 0.88
   * - TOI-1518b (young)
     - 30
     - 10.45
     - -2.05
     - -0.75
     - 0.41
     - 29.6
     - 0.77 / 0.72
     - 0.75
   * - WASP-178b hydro
     - 0
     - 7.15
     - -2.55
     - +0.20
     - 0.15
     - 3.8
     - 0.54 / 0.46
     - 1
   * - WASP-178b
     - 30
     - 0.98
     - -0.90
     - -0.35
     - 1.11
     - 112
     - 0.90 / 0.85
     - 0.14
   * - WASP-189b hydro
     - 0
     - 6.89
     - -2.45
     - +0.30
     - 0.17
     - -9.4
     - 0.42 / 0.40
     - 1
   * - WASP-189b
     - 30
     - 1.53
     - -0.85
     - -0.20
     - 1.12
     - 139
     - 0.88 / 0.81
     - 0.22
   * - WASP-189b
     - 100
     - 1.02
     - -0.70
     - -0.10
     - 1.27
     - 159
     - 0.88 / 0.82
     - 0.15
   * - WASP-189b v\ :sub:`A` 1e7 (young)
     - 100
     - 0.68
     - -0.50
     - +0.10
     - 1.59
     - 168
     - 0.88 / 0.81
     - 0.10
   * - KELT-20b 1.0 M\ :sub:`J` hydro
     - 0
     - 6.81
     - -2.90
     - +0.05
     - 0.14
     - 0.9
     - 0.52 / 0.47
     - 1
   * - KELT-20b 1.0 M\ :sub:`J`
     - 100
     - 0.35
     - -0.50
     - -0.20
     - -
     - 144
     - 0.94 / 0.92
     - 0.05
   * - KELT-20b 3.4 M\ :sub:`J` hydro
     - 0
     - 6.24
     - -1.40
     - +0.35
     - 0.33
     - 36
     - 0.64 / 0.60
     - -
   * - TOI-2109b hydro (21 rot)
     - 0
     - 3.92
     - -0.65
     - +1.15
     - 0.32
     - -128
     - 0.30 / 0.32
     - -

**Hydro runs.**

- The jet peaks at 10\ :sup:`-4`-3x10\ :sup:`-3` bar, stays nearly uniform in log p down to about 0.1-1 bar, then
  collapses within about 1 dex.
- p\ :sub:`half` is 0.1-2 bar.
- In KBB22's normalisation this gives delta\ :sub:`half` about 0.5, but only because the peak sits 5-6 dex above
  the RCB. Their exponential form fits poorly (rms 11-18 % of v\ :sub:`max`).

**Weak field (TOI-1518b, 1-20 G).** v\ :sub:`max` drops by only 8-12 % and the peak moves 0.6 dex deeper.

**Strong drag (30 G on WASP-178b and WASP-189b, and 100 G).**

- The upper atmosphere turns westward.
- What stays eastward is a weak (0.35-1.5 km/s) deep jet peaking at 0.1-0.3 bar: delta\ :sub:`half` 0.88-0.94,
  beta 1.1-1.6.
- These numbers are close to KBB22's HD 209458b inference, but for a different reason: the field moves the jet
  peak down, while p\ :sub:`half` (0.4-1.3 bar) stays similar to the hydro runs.

.. figure:: figures/ohmic_dissipation/winds_eq.png
   :alt: equatorial zonal wind against pressure for every run, with the KBB profile fits
   :width: 100%

   Equatorial (\|lat\| < 6 degrees) zonal-mean wind u\ :sub:`eq`\ (p) for the hydro and MHD runs of each planet,
   coloured by the dipole strength. Dotted: the KBB22 exponential profile fitted between the peak and 100 bar.

.. figure:: figures/ohmic_dissipation/dhalf_beta_vs_B.png
   :alt: delta_half, beta and p_half against the dipole strength
   :width: 100%

   delta\ :sub:`half` (fit), log p\ :sub:`half` and beta of the equatorial wind against the dipole strength at
   R\ :sub:`p` (hydro runs plotted at 0.3 G), one marker per planet, coloured by B.

Ohmic and ambipolar heating
---------------------------

Q is in erg/s (10\ :sup:`7` erg/s = 1 W). L\ :sub:`irr` = 4 pi R\ :sub:`p`\ :sup:`2` sigma\ :sub:`SB`
T\ :sub:`eq`\ :sup:`4`. The inner wall of the MHD runs is at 250-330 bar.

.. list-table::
   :header-rows: 1
   :widths: 22 9 9 7 9 9 9 12 9

   * - run
     - Q\ :sub:`O`
     - Q\ :sub:`A`
     - Q\ :sub:`A`/Q\ :sub:`O`
     - Q\ :sub:`O`, p > 100 bar
     - Q\ :sub:`O`, p > 10 bar
     - Q\ :sub:`O`/L\ :sub:`irr`
     - log Rm, 1 mbar / 100 bar
     - <\|B\|> at 100 bar [G]
   * - WASP-76b 30 G
     - 3.02e28
     - 3.31e27
     - 0.11
     - 6.0e26
     - 1.5e27
     - 1.0e-2
     - 2.75 / 1.10
     - -
   * - TOI-1518b 1 G
     - 1.14e28
     - 1.21e27
     - 0.11
     - 3.3e26
     - 1.5e27
     - 2.1e-3
     - 4.16 / 2.01
     - 128
   * - TOI-1518b 10 G
     - 4.10e28
     - 4.75e27
     - 0.12
     - 2.2e27
     - 6.3e27
     - 7.6e-3
     - 4.00 / 1.68
     - -
   * - TOI-1518b 20 G
     - 4.04e28
     - 3.74e27
     - 0.09
     - 1.1e27
     - 4.8e27
     - 7.5e-3
     - 3.83 / 1.42
     - -
   * - TOI-1518b 30 G
     - 7.40e28
     - 4.04e27
     - 0.05
     - 3.7e27
     - 1.1e28
     - 1.4e-2
     - 3.46 / 1.60
     - 685
   * - WASP-178b 30 G
     - 3.52e28
     - 3.31e27
     - 0.09
     - 1.0e27
     - 2.6e27
     - 8.5e-3
     - 3.68 / 1.15
     - 249
   * - WASP-189b 30 G
     - 3.60e28
     - 4.64e27
     - 0.13
     - 5.1e26
     - 1.6e27
     - 7.8e-3
     - 3.86 / 0.72
     - -
   * - WASP-189b 100 G
     - 3.34e28
     - 2.86e27
     - 0.09
     - 5.5e26
     - 1.5e27
     - 7.2e-3
     - 2.27 / 0.28
     - 303
   * - WASP-189b 100 G v\ :sub:`A` 1e7
     - 3.26e28
     - 3.33e27
     - 0.10
     - 7.3e26
     - 2.0e27
     - 7.1e-3
     - 2.25 / 0.34
     - -
   * - KELT-20b 1.0 M\ :sub:`J` 100 G
     - 3.17e28
     - 1.06e27
     - 0.03
     - 9.9e26
     - 2.0e27
     - 9.1e-3
     - 1.73 / 0.97
     - 223

**Where the heat goes.**

- Q\ :sub:`O` peaks at 0.03-0.2 bar (median deposition pressure). 10-90 % of it lies between about 3 mbar and
  1-20 bar.
- Only 1.5-5 % of Q\ :sub:`O` (0.3-4x10\ :sup:`27` erg/s) is deposited between 100 bar and the wall.

**Ohmic against ambipolar.**

- Ambipolar heating equals or exceeds Ohmic above about 10\ :sup:`-3` bar, where eta\ :sub:`A` > eta\ :sub:`O`.
  Ohmic dominates below.
- Below 100 bar Q\ :sub:`A` is 10\ :sup:`-9`-10\ :sup:`-8` of Q\ :sub:`O`, so ambipolar diffusion plays no role
  in heating the interior.

**Total.** The total Joule power is about 3x10\ :sup:`28` erg/s, about 1 % of L\ :sub:`irr`, and almost
independent of B from 10 to 100 G (1.1x10\ :sup:`28` at 1 G). In the saturated Rm >> 1 state the dissipation
equals the Lorentz-drag work on the flow, which the forcing bounds, so it does not scale as B\ :sup:`2`.

**Conductivity.**

- eta\ :sub:`O` is about 10\ :sup:`10` cm\ :sup:`2`/s at 100 bar (sigma\ :sub:`RCB` 0.5-1.1 S/m, about 1000 times
  KBB22's HD 209458b value).
- It peaks near 10\ :sup:`12` cm\ :sup:`2`/s around 1 bar and falls again in the hot, Saha-ionised upper layers.
- KBB22's exponential forms do not describe it. The closed form with our fitted H\ :sub:`fit` is invalid, so
  H = H\ :sub:`p` at 100 bar is used for both scale heights.

.. figure:: figures/ohmic_dissipation/heating_profiles.png
   :alt: Ohmic and ambipolar heating against pressure for every MHD run
   :width: 100%

   Ohmic (q\ :sub:`O`) and ambipolar (q\ :sub:`A`) heating per shell against pressure for every MHD run. Dotted:
   the noise floor (the same curl applied to the analytic initial dipole).

.. figure:: figures/ohmic_dissipation/coefficients.png
   :alt: eta_O, eta_A, Rm and |B| against pressure
   :width: 100%

   Shell means against pressure, one line per MHD run: log eta\ :sub:`O` (solid) and eta\ :sub:`A` (dashed), log Rm,
   \|B\| and the advected x\ :sub:`e`. Dashed horizontal line: 100 bar. The induced field at 100 bar is 5-100 times
   the initial dipole.

Comparison with KBB22
---------------------

Evaluated with our v\ :sub:`max`, B\ :sub:`eq` = B\ :sub:`pole`/2, sigma\ :sub:`RCB`, xi and H = H\ :sub:`p`:

.. list-table::
   :header-rows: 1
   :widths: 24 16 16 22 22

   * - run
     - measured Q\ :sub:`O` + Q\ :sub:`A`, p > 100 bar (to the wall)
     - Eq. A.3 (convective zone to the centre)
     - KBB22 kinematic, our sigma, v = 0 below 100 bar, p > 100 bar (to the wall)
     - KBB22 kinematic, our winds, whole domain
   * - WASP-76b 30 G
     - 6.0e26
     - 9.1e31
     - 8.7e29
     - 2.1e33
   * - TOI-1518b 1 G
     - 3.3e26
     - 3.1e29
     - 8.8e27
     - 1.4e31
   * - TOI-1518b 10 G
     - 2.2e27
     - 2.4e31
     - 1.0e29
     - 2.2e33
   * - TOI-1518b 20 G
     - 1.1e27
     - 9.8e31
     - 3.3e29
     - 8.0e33
   * - TOI-1518b 30 G
     - 3.7e27
     - 6.0e31
     - 9.8e30
     - 2.8e33
   * - WASP-178b 30 G
     - 1.0e27
     - 1.5e28
     - 5.3e30
     - 3.9e33
   * - WASP-189b 30 G
     - 5.1e26
     - 9.4e27
     - 5.2e30
     - 4.8e33
   * - WASP-189b 100 G
     - 5.5e26
     - 2.6e28
     - 4.3e30
     - 6.3e32
   * - WASP-189b 100 G v\ :sub:`A` 1e7
     - 7.3e26
     - 8.7e27
     - 1.7e30
     - 7.4e31
   * - KELT-20b 100 G
     - 9.9e26
     - 1.9e28
     - 1.7e27
     - 6.5e31

**Strong-drag runs.** Eq. A.3 is 10-50 times our deep value, about equal to our total Joule power.

**Fast-jet runs.** For TOI-1518b and WASP-76b it is 10\ :sup:`2`-10\ :sup:`5` times our deep value, up to about
20 L\ :sub:`irr` (TOI-1518b 20 G: 9.8x10\ :sup:`31` against L\ :sub:`irr` 5.4x10\ :sup:`30` erg/s), which is
energetically impossible.

**Matching the volume.** Eq. A.3 integrates the whole interior, while our domain stops 0.1-0.5 dex below 100 bar.
The like-for-like kinematic solve in our domain (fourth column) is still 2-5000 times the measured value, and the
whole-domain kinematic estimate is 3-1500 L\ :sub:`irr`.

.. figure:: figures/ohmic_dissipation/kbb_compare.png
   :alt: KBB prediction against the measured deep heating, and the wind reduction against B
   :width: 100%

   Left: KBB22 prediction against the measured Q\ :sub:`O` + Q\ :sub:`A` below 100 bar. Open markers: Eq. A.3.
   Filled markers: the kinematic solve with our conductivity and v = 0 below 100 bar, in our domain. Dashed: the
   1:1 line. Right: v\ :sub:`max`\ (MHD)/v\ :sub:`max`\ (hydro) against the dipole strength. Open markers:
   equatorial v\ :sub:`max`. Filled markers: the sin(theta) amplitude of the wind.

   Markers by planet: circle WASP-76b, square TOI-1518b, triangle WASP-178b, diamond WASP-189b, down-triangle
   KELT-20b. Colours by B: 1 G light blue, 10 G green, 20 G orange, 30 G red, 100 G dark blue.

Why the kinematic model fails here
----------------------------------

- **Rm >> 1** (log Rm 1.7-4.2 at 1 mbar, 0.3-2.0 at 100 bar). The induced field is not a small correction:
  E ~ -v x B is cancelled by the frozen-in, wound-up field instead of driving j = sigma v x B. The kinematic
  estimate therefore overshoots by orders of magnitude, while the actual dissipation saturates near 1 % of
  L\ :sub:`irr`.
- **Induced fields.** The mean \|B\| at 100 bar is 128 G for a 1 G dipole (TOI-1518b) and 220-690 G for 30-100 G,
  against an area-mean dipole at the wall of about 25-95 G. Deep shear amplifies the toroidal field 5-100 times.
- **Lorentz-drag feedback.** The same planet's v\ :sub:`max` falls, MHD relative to hydro, by a factor of:

  - 0.92 / 0.89 / 0.88 / 0.75 for TOI-1518b at 1 / 10 / 20 / 30 G;
  - 0.35 for WASP-76b at 30 G;
  - 0.14 for WASP-178b at 30 G;
  - 0.22 / 0.15 / 0.10 for WASP-189b at 30 G / 100 G / 100 G with the 10\ :sup:`7` cap;
  - 0.05 for KELT-20b at 100 G.

  In the strong-drag runs the equatorial upper flow also turns westward. KBB22 prescribe v.
- **Ambipolar heating** (not in KBB22) is 3-13 % of the total, all above about 1 bar.

Caveats
-------

- **Inner boundary.** Our inner boundary is a closed wall at 250-330 bar, only 0.4-0.5 dex below KBB22's RCB, with
  no convective interior. "Below 100 bar" here means from 100 bar to the wall.
- **Field geometry and boundaries.** Ours: a polar dipole set at the wall, the ``top_bc_bt = sourcesurface`` top
  boundary and wall boundary conditions. KBB22: a dipole, an insulating top and an interior down to the centre.
  B\ :sub:`eq` = B\ :sub:`pole`/2 is used for Eq. A.3.
- **Current.** J is the cell-centred curl of the cell-centred field, not the code's edge current of the face
  field, so grid-scale currents are underestimated.
- **Snapshots.** One snapshot per run. TOI-1518b 10 and 30 G and WASP-189b v\ :sub:`A` 10\ :sup:`7` are young
  (12-17 MHD rotations); KELT-20b 100 G was still running.
- **Strong-drag v**\ :sub:`max`. In the strong-drag runs, v\ :sub:`max` belongs to a weak deep jet under a westward
  upper flow, which KBB22's single eastward jet does not describe.
- **WASP-121b.** Not included.
