MHD runs: maps
==============

*Jing-Ze Ma with Claude Opus 5.5.*

Temperature and winds in the ``deep_hot_jupiter_rt`` MHD runs, in the same format as the hydro maps on
:doc:`hydro_runs`. Each run starts from a hydro state with a dipole field aligned with the rotation axis; B is its polar
strength at the planet radius (:doc:`runs`). The magnetic Reynolds number and the drag are on :doc:`mhd_drag`.

**What the maps show.** The stronger the field, the weaker and the more confined the winds. TOI-1518b keeps its
equatorial jet up to 30 G and WASP-76b keeps a weak one at 30 G. In WASP-178b and WASP-189b at 30 G, and in all
100 G runs, the jet is gone, and the upper atmosphere flows from day to night. Runs differ in planet, in field and in
how long the field has been on, so they are not one clean sequence in B.

How the figures are made
------------------------

The method is that of :doc:`hydro_runs`: the same script, EOS table, levels, averaging and arrows.

- **Colour scales.** Identical to the hydro page: T from 937 to 4648 K, u\ :sub:`phi` from -18.6 to +18.6 km/s. Values outside
  are clipped. On this common scale most strong-field panels at 1 bar look empty; the table below gives the largest
  wind speed at each level.
- **Velocity.** The dump holds the contravariant pair (v\ :sup:`xi`, v\ :sup:`eta`) on unit, non-orthogonal tangents,
  as in the hydro dumps. Checks on every run: the speed from the east and north components equals the speed from the
  metric to round-off, and the typical gradient of u\ :sub:`phi` at 10\ :sup:`-2` bar across the panel edges is 0.6 to 1.2 times
  that along them. Reading the pair as orthonormal would raise this ratio to 1.6 to 3.1. No steps at panel edges are seen in
  the maps.
- **Longitude** 0 is the substellar point, and east is the direction of rotation.

.. list-table:: Dumps used ("field" = rotations since the field was switched on)
   :header-rows: 1

   * - run
     - dump
     - rotation
     - field
     - md5
     - binary (commit)
   * - WASP-76b, 30 G (``wasp76b_mhd30_hyd_1113``)
     - ``dhj.mhd_w_bcc.00867``
     - 432.6
     - 127.6
     - ``0fa15e5dfff1``
     - e74a3239c (MI300A)
   * - TOI-1518b, 1 G (``toi1518b_mhd1g_hyd_1112``)
     - ``dhj.mhd_w_bcc.00408``
     - 203.0
     - 12.0 (young)
     - ``f50c257ef081``
     - 44cef352 (A100)
   * - TOI-1518b, 10 G (``toi1518b_mhd10_1111``)
     - ``dhj.mhd_w_bcc.00205``
     - 102.0
     - 11.6 (young)
     - ``8a7a7404c74a``
     - 44cef352 (A100)
   * - TOI-1518b, 20 G (``toi1518b_mhd20_hyd_1113``)
     - ``dhj.mhd_w_bcc.00516``
     - 256.9
     - 65.9
     - ``135fe15f5b73``
     - e74a3239c (MI300A)
   * - TOI-1518b, 30 G (``toi1518b_mhd30_hyd_1112``)
     - ``dhj.mhd_w_bcc.00408``
     - 203.0
     - 12.0 (young)
     - ``003f1c4c71c5``
     - d3b3f2e5 (A100)
   * - WASP-178b, 30 G (``wasp178b_mhd30_hyd_1113``)
     - ``dhj.mhd_w_bcc.00268``
     - 131.9
     - 39.9
     - ``5f3a7597e51e``
     - e74a3239c (MI300A)
   * - WASP-189b, 30 G (``wasp189b_mhd30_hyd_1113``)
     - ``dhj.mhd_w_bcc.00290``
     - 142.8
     - 33.8
     - ``d74a36125392``
     - e74a3239c (MI300A)
   * - WASP-189b, 100 G (``wasp189b_mhd100_hyd_1115``)
     - ``dhj.mhd_w_bcc.00272``
     - 134.1
     - 25.1
     - ``bacdeb9e9ae5``
     - e74a3239c (MI300A)
   * - WASP-189b, 100 G, v\ :sub:`A` cap 10\ :sup:`7` cm/s (``wasp189b_mhd100_va1e7_1116``)
     - ``dhj.mhd_w_bcc.00254``
     - 126.0
     - 17.0 (young)
     - ``d5fb7c78e240``
     - c3ee3a77c (A100)
   * - KELT-20b, 1.0 M\ :sub:`J`, 100 G (``kelt20b_m10_mhd100``)
     - ``dhj.mhd_w_bcc.00241``
     - 127.5
     - 27.5
     - ``e91be420e114``
     - c3ee3a77c (A100)

The commit is that of the newest segment's command line. For TOI-1518b 1 and 10 G no command line was kept, and it is the
one named in the run's configuration file.

.. list-table:: Largest horizontal wind speed, and highest temperature at 10\ :sup:`-4` bar
   :header-rows: 1

   * - run
     - max abs(u\ :sub:`h`) at 10\ :sup:`-4` / 10\ :sup:`-2` / 1 bar [km/s]
     - max T at 10\ :sup:`-4` bar, day / night [K]
   * - WASP-76b, hydro
     - 20.4 / 10.3 / 2.2
     - 3705 / 3246
   * - TOI-1518b, hydro
     - 20.4 / 14.5 / 5.9
     - 4210 / 3573
   * - WASP-178b, hydro
     - 16.5 / 9.3 / 4.7
     - 4377 / 3497
   * - WASP-189b, hydro
     - 16.8 / 10.5 / 5.4
     - 4413 / 3502
   * - KELT-20b, 1.0 M\ :sub:`J`, hydro
     - 14.7 / 7.7 / 4.4
     - 3927 / 3372
   * - WASP-76b, 30 G
     - 12.2 / 6.0 / 0.5
     - 3460 / 5073
   * - TOI-1518b, 1 G
     - 18.8 / 14.9 / 5.7
     - 4267 / 3534
   * - TOI-1518b, 10 G
     - 16.9 / 14.7 / 4.3
     - 4226 / 5256
   * - TOI-1518b, 20 G
     - 18.0 / 14.3 / 4.0
     - 4267 / 5201
   * - TOI-1518b, 30 G
     - 17.2 / 13.5 / 2.3
     - 4266 / 4180
   * - WASP-178b, 30 G
     - 14.4 / 8.7 / 1.3
     - 4379 / 4085
   * - WASP-189b, 30 G
     - 15.5 / 9.0 / 1.5
     - 4439 / 4850
   * - WASP-189b, 100 G
     - 14.1 / 10.1 / 0.8
     - 4646 / 5131
   * - WASP-189b, 100 G, v\ :sub:`A` cap 10\ :sup:`7` cm/s
     - 14.3 / 9.4 / 1.0
     - 4918 / 5076
   * - KELT-20b, 1.0 M\ :sub:`J`, 100 G
     - 9.9 / 6.5 / 0.5
     - 3971 / 4208

Hot spots on the nightside
--------------------------

In several MHD runs, small parts of the nightside at 10\ :sup:`-4` bar are hotter than any point of the dayside at that level:
WASP-76b 30 G, TOI-1518b 10 and 20 G, WASP-189b 30 and 100 G, and one column of KELT-20b. They cover 0.02 to 0.5 % of the
sphere. No hydro run has them; at the WASP-76b spots the hydro temperature is 1800 to 2000 K. In WASP-178b 30 G similar
rims stay below the dayside maximum.

We followed the flow into the spots of WASP-76b (longitude -142 to -146, latitude -54 and +55) and TOI-1518b 20 G. Gas
leaves the dayside at 11 to 12 km/s, 2.4 to 2.7 times the fast magnetosonic speed (sound speed from Gamma\ :sub:`1` of the run EOS, 1.12 to 1.17 there). It stops within about 10 to 15 degrees
of longitude (a few cells), where abs(B) rises from 10-20 G to 100-115 G. T rises from about 2600 K to 4600-5200 K there. Behind
the spot the gas is cold and still.

- *The Alfvén-speed cap does not act in the spots.* The density in the spots is at least 5 times the value the cap would impose, and the tracer
  of added mass is zero there (at most 3x10\ :sup:`-11`). Where the cap does act it turns some kinetic energy into heat, and gas heated that
  way further upstream is not excluded.
- *Not resolved Ohmic or ambipolar heating.* Computed from the dump's currents, both together would need more than
  10\ :sup:`7` s to supply the spots' internal energy.
- *The stopped flow carries a comparable energy.* From the gas just ahead of the front (3 to 5 cells from the spot, on the same
  shell) to the spot, the kinetic energy drops by 5.0 to 9.0x10\ :sup:`11` erg/g, and the enthalpy rises by 3.0 to
  9.1x10\ :sup:`11` erg/g. The result depends on which upstream gas is compared with the spot, so it does not settle the cause.
- *Not excluded:* dissipation of the magnetic field at the grid scale, which the total-energy scheme turns into heat, or
  errors of the internal energy where the magnetic energy is large. The magnetic pressure in the spots is mostly 2 to 10
  times the gas pressure.

**The cause of the peak temperatures is not known.** The place, where a supersonic stream runs into the magnetised
nightside, suggests a shock, but one dump per run and a structure only a few cells wide cannot settle it. The peak
temperatures should not be taken as converged.

All runs
--------

.. figure:: figures/mhd_runs/zonal_u_all.png
   :alt: zonal-mean zonal wind versus latitude and pressure for ten MHD runs
   :width: 100%

   Zonal-mean u\ :sub:`phi` (colour, the scale of :doc:`hydro_runs`) against latitude and log p; the black line is u\ :sub:`phi` = 0. TOI-1518b
   1, 10 and 30 G and WASP-189b with the higher cap are young: 12 to 17 rotations with the field. WASP-76b and TOI-1518b keep an eastward equatorial jet. In the
   others the zonal mean aloft is weak or westward, partly because the eastward and westward branches of the day-to-night
   flow cancel in it.

WASP-76b, 30 G
------------------------------------------------------------

The eastward jet survives but is much weaker and shallower than in the hydro run: its zonal-mean peak within
6 degrees of the equator is 4.8 km/s near 3x10\ :sup:`-3` bar (hydro 13.9 km/s at 10\ :sup:`-4` bar). At 10\ :sup:`-4` bar the
jet covers only the evening side and part of the nightside, and gas leaves the dayside westward across the other
terminator at up to 12 km/s. At 1 bar the winds stay below 0.5 km/s. Two night-side spots are hotter than the dayside
(see "Hot spots on the nightside" above).

.. figure:: figures/mhd_runs/maps_w76_b30.png
   :alt: temperature and zonal wind maps of the MHD run wasp76b_mhd30_hyd_1113 at three pressure levels
   :width: 100%

   WASP-76b, 30 G, dump ``dhj.mhd_w_bcc.00867`` at 432.6 rotations, 127.6 with the field. Top: T at 10\ :sup:`-4`, 10\ :sup:`-2` and
   1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s). Largest wind speed: 12.2 / 6.0 / 0.5 km/s.

.. figure:: figures/mhd_runs/sections_w76_b30.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for the MHD run wasp76b_mhd30_hyd_1113
   :width: 100%

   WASP-76b, 30 G at 432.6 rotations. Top: zonal means of u\ :sub:`phi` and T against latitude and log p. Bottom: the equatorial slice
   (abs(latitude) < 6 degrees) against longitude and log p.

TOI-1518b, 1 G
------------------------------------------------------------

Close to the hydro run at all three levels: the same equatorial jet (peak 12.7 km/s, hydro 13.8 km/s) and
the same temperature pattern. The field has been on for only 12 rotations, so this is not evidence that 1 G has no
effect in the long run.

.. figure:: figures/mhd_runs/maps_toi1518_b1.png
   :alt: temperature and zonal wind maps of the MHD run toi1518b_mhd1g_hyd_1112 at three pressure levels
   :width: 100%

   TOI-1518b, 1 G, dump ``dhj.mhd_w_bcc.00408`` at 203.0 rotations, 12.0 with the field. Young: only 12 rotations with the field, not relaxed. Top: T at 10\ :sup:`-4`, 10\ :sup:`-2` and
   1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s). Largest wind speed: 18.8 / 14.9 / 5.7 km/s.

.. figure:: figures/mhd_runs/sections_toi1518_b1.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for the MHD run toi1518b_mhd1g_hyd_1112
   :width: 100%

   TOI-1518b, 1 G at 203.0 rotations. Young: only 12 rotations with the field, not relaxed. Top: zonal means of u\ :sub:`phi` and T against latitude and log p. Bottom: the equatorial slice
   (abs(latitude) < 6 degrees) against longitude and log p.

TOI-1518b, 10 G
------------------------------------------------------------

The jet is nearly unchanged (peak 12.3 km/s). Patches of almost still gas with hot rims appear on the
nightside at 10\ :sup:`-4` bar, poleward of the jet. This run started from an earlier hydro state (90 rotations) than
the other three.

.. figure:: figures/mhd_runs/maps_toi1518_b10.png
   :alt: temperature and zonal wind maps of the MHD run toi1518b_mhd10_1111 at three pressure levels
   :width: 100%

   TOI-1518b, 10 G, dump ``dhj.mhd_w_bcc.00205`` at 102.0 rotations, 11.6 with the field. Young: only 12 rotations with the field, not relaxed. Top: T at 10\ :sup:`-4`, 10\ :sup:`-2` and
   1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s). Largest wind speed: 16.9 / 14.7 / 4.3 km/s.

.. figure:: figures/mhd_runs/sections_toi1518_b10.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for the MHD run toi1518b_mhd10_1111
   :width: 100%

   TOI-1518b, 10 G at 102.0 rotations. Young: only 12 rotations with the field, not relaxed. Top: zonal means of u\ :sub:`phi` and T against latitude and log p. Bottom: the equatorial slice
   (abs(latitude) < 6 degrees) against longitude and log p.

TOI-1518b, 20 G
------------------------------------------------------------

The jet keeps 88 % of its hydro peak speed (12.2 against 13.8 km/s) after 66 rotations with the field, but
it is narrower in latitude. Outside it the nightside gas at 10\ :sup:`-4` bar is almost still and cold, with sharp hot
edges where the flow from the dayside stops.

.. figure:: figures/mhd_runs/maps_toi1518_b20.png
   :alt: temperature and zonal wind maps of the MHD run toi1518b_mhd20_hyd_1113 at three pressure levels
   :width: 100%

   TOI-1518b, 20 G, dump ``dhj.mhd_w_bcc.00516`` at 256.9 rotations, 65.9 with the field. Top: T at 10\ :sup:`-4`, 10\ :sup:`-2` and
   1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s). Largest wind speed: 18.0 / 14.3 / 4.0 km/s.

.. figure:: figures/mhd_runs/sections_toi1518_b20.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for the MHD run toi1518b_mhd20_hyd_1113
   :width: 100%

   TOI-1518b, 20 G at 256.9 rotations. Top: zonal means of u\ :sub:`phi` and T against latitude and log p. Bottom: the equatorial slice
   (abs(latitude) < 6 degrees) against longitude and log p.

TOI-1518b, 30 G
------------------------------------------------------------

The jet is weaker (peak 10.4 km/s) and narrower than at 20 G. Most of the nightside away from the equator is
still at 10\ :sup:`-4` bar.

.. figure:: figures/mhd_runs/maps_toi1518_b30.png
   :alt: temperature and zonal wind maps of the MHD run toi1518b_mhd30_hyd_1112 at three pressure levels
   :width: 100%

   TOI-1518b, 30 G, dump ``dhj.mhd_w_bcc.00408`` at 203.0 rotations, 12.0 with the field. Young: only 12 rotations with the field, not relaxed. Top: T at 10\ :sup:`-4`, 10\ :sup:`-2` and
   1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s). Largest wind speed: 17.2 / 13.5 / 2.3 km/s.

.. figure:: figures/mhd_runs/sections_toi1518_b30.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for the MHD run toi1518b_mhd30_hyd_1112
   :width: 100%

   TOI-1518b, 30 G at 203.0 rotations. Young: only 12 rotations with the field, not relaxed. Top: zonal means of u\ :sub:`phi` and T against latitude and log p. Bottom: the equatorial slice
   (abs(latitude) < 6 degrees) against longitude and log p.

WASP-178b, 30 G
------------------------------------------------------------

The hydro jet (peak 7.2 km/s) is gone. At 10\ :sup:`-4` bar gas flows from the dayside to the nightside across both
terminators, and the equatorial zonal mean is westward (-3.4 km/s). Only a weak eastward flow of 1.0 km/s is left near
0.1 bar. Large cold, still patches cover the mid-latitude nightside. The magnetic energy still rose by 3.6 % per
rotation at the end.

.. figure:: figures/mhd_runs/maps_w178_b30.png
   :alt: temperature and zonal wind maps of the MHD run wasp178b_mhd30_hyd_1113 at three pressure levels
   :width: 100%

   WASP-178b, 30 G, dump ``dhj.mhd_w_bcc.00268`` at 131.9 rotations, 39.9 with the field. Top: T at 10\ :sup:`-4`, 10\ :sup:`-2` and
   1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s). Largest wind speed: 14.4 / 8.7 / 1.3 km/s.

.. figure:: figures/mhd_runs/sections_w178_b30.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for the MHD run wasp178b_mhd30_hyd_1113
   :width: 100%

   WASP-178b, 30 G at 131.9 rotations. Top: zonal means of u\ :sub:`phi` and T against latitude and log p. Bottom: the equatorial slice
   (abs(latitude) < 6 degrees) against longitude and log p.

WASP-189b, 30 G
------------------------------------------------------------

As WASP-178b at 30 G: day-to-night flow across both terminators instead of the hydro jet (6.9 km/s), a westward
zonal mean aloft, and a weak eastward flow (1.5 km/s) near 0.1 bar. The magnetic energy still rose by 2.8 % per rotation
at the end.

.. figure:: figures/mhd_runs/maps_w189_b30.png
   :alt: temperature and zonal wind maps of the MHD run wasp189b_mhd30_hyd_1113 at three pressure levels
   :width: 100%

   WASP-189b, 30 G, dump ``dhj.mhd_w_bcc.00290`` at 142.8 rotations, 33.8 with the field. Top: T at 10\ :sup:`-4`, 10\ :sup:`-2` and
   1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s). Largest wind speed: 15.5 / 9.0 / 1.5 km/s.

.. figure:: figures/mhd_runs/sections_w189_b30.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for the MHD run wasp189b_mhd30_hyd_1113
   :width: 100%

   WASP-189b, 30 G at 142.8 rotations. Top: zonal means of u\ :sub:`phi` and T against latitude and log p. Bottom: the equatorial slice
   (abs(latitude) < 6 degrees) against longitude and log p.

WASP-189b, 100 G
------------------------------------------------------------

Away from the equator the winds are almost stopped. Fast flow (up to 14 km/s at 10\ :sup:`-4` bar) is left only within
about 20 degrees of the equator, where it runs from the dayside to the nightside in both directions. The day-night
contrast is larger than at 30 G, and the dayside shows radial streaks at all three levels, whose cause was not examined.
The run had not settled: the kinetic energy still fell by 2.1 % per rotation. In the sections the blank
corners are isobars that lie above the top of the grid.

.. figure:: figures/mhd_runs/maps_w189_b100.png
   :alt: temperature and zonal wind maps of the MHD run wasp189b_mhd100_hyd_1115 at three pressure levels
   :width: 100%

   WASP-189b, 100 G, dump ``dhj.mhd_w_bcc.00272`` at 134.1 rotations, 25.1 with the field. Top: T at 10\ :sup:`-4`, 10\ :sup:`-2` and
   1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s). Largest wind speed: 14.1 / 10.1 / 0.8 km/s.

.. figure:: figures/mhd_runs/sections_w189_b100.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for the MHD run wasp189b_mhd100_hyd_1115
   :width: 100%

   WASP-189b, 100 G at 134.1 rotations. Top: zonal means of u\ :sub:`phi` and T against latitude and log p. Bottom: the equatorial slice
   (abs(latitude) < 6 degrees) against longitude and log p.

WASP-189b, 100 G, v\ :sub:`A` cap 10\ :sup:`7` cm/s
------------------------------------------------------------

The twin of the run above with a higher Alfvén-speed cap, so with less mass added aloft. The pattern is the same:
day-to-night flow confined to the equator, and still gas elsewhere.

.. figure:: figures/mhd_runs/maps_w189_b100va.png
   :alt: temperature and zonal wind maps of the MHD run wasp189b_mhd100_va1e7_1116 at three pressure levels
   :width: 100%

   WASP-189b, 100 G, v\ :sub:`A` cap 10\ :sup:`7` cm/s, dump ``dhj.mhd_w_bcc.00254`` at 126.0 rotations, 17.0 with the field. Young: only 17 rotations with the field, not relaxed. Top: T at 10\ :sup:`-4`, 10\ :sup:`-2` and
   1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s). Largest wind speed: 14.3 / 9.4 / 1.0 km/s.

.. figure:: figures/mhd_runs/sections_w189_b100va.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for the MHD run wasp189b_mhd100_va1e7_1116
   :width: 100%

   WASP-189b, 100 G, v\ :sub:`A` cap 10\ :sup:`7` cm/s at 126.0 rotations. Young: only 17 rotations with the field, not relaxed. Top: zonal means of u\ :sub:`phi` and T against latitude and log p. Bottom: the equatorial slice
   (abs(latitude) < 6 degrees) against longitude and log p.

KELT-20b, 1.0 M\ :sub:`J`, 100 G
------------------------------------------------------------

The strongest braking of the set. The hydro jet (6.8 km/s) is reduced to 0.35 km/s near 0.3 bar. Winds at 10\ :sup:`-4`
and 10\ :sup:`-2` bar are confined to about 20 degrees around the equator and blow from day to night. The temperature
follows the irradiation, with sharp terminators. The run was still going when this dump was written.

.. figure:: figures/mhd_runs/maps_k20m10_b100.png
   :alt: temperature and zonal wind maps of the MHD run kelt20b_m10_mhd100 at three pressure levels
   :width: 100%

   KELT-20b, 1.0 M\ :sub:`J`, 100 G, dump ``dhj.mhd_w_bcc.00241`` at 127.5 rotations, 27.5 with the field. Top: T at 10\ :sup:`-4`, 10\ :sup:`-2` and
   1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s). Largest wind speed: 9.9 / 6.5 / 0.5 km/s.

.. figure:: figures/mhd_runs/sections_k20m10_b100.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for the MHD run kelt20b_m10_mhd100
   :width: 100%

   KELT-20b, 1.0 M\ :sub:`J`, 100 G at 127.5 rotations. Top: zonal means of u\ :sub:`phi` and T against latitude and log p. Bottom: the equatorial slice
   (abs(latitude) < 6 degrees) against longitude and log p.
