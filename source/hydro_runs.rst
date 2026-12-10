Hydro runs: maps
================

Two-dimensional views of the newest hydro dump of each ``deep_hot_jupiter_rt`` hydro run listed on :doc:`planets`.
The same figures for the MHD runs are on :doc:`mhd_runs`.
Every figure uses the same colour scales for all planets: T from 937 to 4648 K, u\ :sub:`phi` from -18.6 to
+18.6 km/s (the 0.5 and 99.5 percentiles of T and of abs(u\ :sub:`phi`) over all planets and panels). Each title gives
the planet, T\ :sub:`eq` (the deck's ``Teq``) and the rotation count t omega/2 pi of the dump.

WASP-121b is not shown. Its production runs were made on another cluster, and none of their dumps can be reached
from the machines used for this page.

How the figures are made
------------------------

- **Thermodynamics.** T and p come from the dump's density and internal energy through the 1x EOS table of the runs.
  All runs have the same EOS keys (:doc:`planets`).
- **Velocity.** The dump stores the primitive velocity: the radial component and the contravariant tangential
  components (v\ :sup:`xi`, v\ :sup:`eta`) on the unit, non-orthogonal panel tangent vectors (:doc:`cubed_sphere`).
  The horizontal velocity is v\ :sup:`xi` **e**\ :sub:`xi` + v\ :sup:`eta` **e**\ :sub:`eta`. Its eastward component
  u\ :sub:`phi` and northward component u\ :sub:`theta` are dot products with the local east and north unit vectors.
  East is the direction of rotation (+z). Longitude 0 is the substellar point.
- **Levels.** In each column every quantity is interpolated linearly in log p. Columns whose pressure range does not
  contain the level are left out.
- **Maps.** The column values at 10\ :sup:`-4`, 10\ :sup:`-2` and 1 bar are interpolated linearly (Delaunay) onto a
  2-degree longitude-latitude grid, with the longitudes repeated across +-180 degrees. Arrows: (u\ :sub:`phi`,
  u\ :sub:`theta`) on every sixth latitude and ninth longitude of that grid.
- **Zonal means.** Area-weighted means over all columns in 3-degree latitude bins, at log p steps of 0.1 from
  10\ :sup:`-6` to 100 bar.
- **Equatorial slice.** Area-weighted means over the columns with abs(latitude) < 6 degrees, in 4-degree longitude bins.
- **Panel-edge check.** The panel edges of the cubed sphere lie at longitudes +-45 and +-135 degrees and along the
  boundaries of the polar panels. The u\ :sub:`phi` maps were inspected for steps along these lines and none were
  found. The same check found a basis error in an earlier map of B\ :sub:`phi`, since fixed: the cell-centred field
  is an orthonormal triple, not contravariant (:doc:`cubed_sphere`).

The binaries are the ones the newest segment of each run used. The hydro spin-ups of the first four planets and
TOI-2109b ran on commit 4f6a6ba60 (an earlier commit of the same branch); the KELT-20b runs on c3ee3a77c.

.. list-table:: Dumps used
   :header-rows: 1

   * - run
     - dump
     - rotation
     - md5
     - binary (commit)
   * - WASP-76b (``wasp76b_r1``)
     - ``dhj.hydro_w.00611``
     - 305.5
     - ``9af793029a36``
     - 4f6a6ba60 (A100)
   * - TOI-1518b (``toi1518b_r1``)
     - ``dhj.hydro_w.00382``
     - 191.0
     - ``38c7c3c33cf3``
     - 4f6a6ba60 (MI300A)
   * - WASP-178b (``wasp178b_r1``)
     - ``dhj.hydro_w.00185``
     - 92.5
     - ``9d1cfd50bd88``
     - 4f6a6ba60 (MI300A)
   * - WASP-189b (``wasp189b_r1``)
     - ``dhj.hydro_w.00218``
     - 109.0
     - ``048cdbcf7daa``
     - 4f6a6ba60 (MI300A)
   * - TOI-2109b (``toi2109b_r1``)
     - ``dhj.hydro_w.00043``
     - 21.2
     - ``97c17e62e923``
     - 4f6a6ba60 (MI300A)
   * - KELT-20b, 1.0 M\ :sub:`J` (``kelt20b_m10_r1``)
     - ``dhj.hydro_w.00260``
     - 130.0
     - ``96f10c285aaf``
     - c3ee3a77c (A100)
   * - KELT-20b, 3.4 M\ :sub:`J` (``kelt20b_m34_r1``)
     - ``dhj.hydro_w.00168``
     - 84.0
     - ``c7c34ce5cece``
     - c3ee3a77c (A100)

All runs
--------

.. figure:: figures/hydro_runs/zonal_u_all.png
   :alt: zonal-mean zonal wind versus latitude and pressure for seven hydro runs
   :width: 100%

   Zonal-mean u\ :sub:`phi` (colour, common scale) against latitude and log p for the newest hydro dump of each run;
   the black line is u\ :sub:`phi` = 0. Read: every planet has a prograde (superrotating) equatorial jet. In
   WASP-76b and TOI-1518b it reaches the model top. In WASP-178b, WASP-189b and KELT-20b it is confined to
   about 10\ :sup:`-3` to 1 bar, under a weakly retrograde zonal mean set by the day-to-night flow. The rotation
   counts differ: only KELT-20b 1.0 M\ :sub:`J` and the long WASP-76b and TOI-1518b runs are close to relaxed
   (:doc:`runs`).

WASP-76b
------------------------------------------------------------

The equatorial jet reaches up to the model top and is the strongest of the sample at 10\ :sup:`-4` bar.

.. figure:: figures/hydro_runs/maps_w76.png
   :alt: temperature and zonal wind maps of WASP-76b at three pressure levels
   :width: 100%

   WASP-76b, T\ :sub:`eq` 2216 K, dump ``dhj.hydro_w.00611`` at 305.5 rotations (run ``wasp76b_r1``, viper, then Raven, commit 4f6a6ba60). Top: T at 10\ :sup:`-4`,
   10\ :sup:`-2` and 1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s) at the same
   levels.

.. figure:: figures/hydro_runs/sections_w76.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for WASP-76b
   :width: 100%

   WASP-76b at 305.5 rotations. Top: zonal means of u\ :sub:`phi` and T against latitude and log p (top of the atmosphere
   up). Bottom: the equatorial slice (abs(latitude) < 6 degrees) of u\ :sub:`phi` and T against longitude and log p.

TOI-1518b
------------------------------------------------------------

The jet peaks near 10\ :sup:`-3` bar and stays prograde up to the top.

.. figure:: figures/hydro_runs/maps_toi1518.png
   :alt: temperature and zonal wind maps of TOI-1518b at three pressure levels
   :width: 100%

   TOI-1518b, T\ :sub:`eq` 2546 K, dump ``dhj.hydro_w.00382`` at 191.0 rotations (run ``toi1518b_r1``, viper, commit 4f6a6ba60). Top: T at 10\ :sup:`-4`,
   10\ :sup:`-2` and 1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s) at the same
   levels.

.. figure:: figures/hydro_runs/sections_toi1518.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for TOI-1518b
   :width: 100%

   TOI-1518b at 191.0 rotations. Top: zonal means of u\ :sub:`phi` and T against latitude and log p (top of the atmosphere
   up). Bottom: the equatorial slice (abs(latitude) < 6 degrees) of u\ :sub:`phi` and T against longitude and log p.

WASP-178b
------------------------------------------------------------

The jet is confined to about 10\ :sup:`-3` to 1 bar. Above it the day-to-night flow dominates and the zonal mean is weakly retrograde off the equator. The hydro run was still spinning up when it was stopped (:doc:`runs`).

.. figure:: figures/hydro_runs/maps_w178.png
   :alt: temperature and zonal wind maps of WASP-178b at three pressure levels
   :width: 100%

   WASP-178b, T\ :sub:`eq` 2452 K, dump ``dhj.hydro_w.00185`` at 92.5 rotations (run ``wasp178b_r1``, viper, commit 4f6a6ba60). Top: T at 10\ :sup:`-4`,
   10\ :sup:`-2` and 1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s) at the same
   levels.

.. figure:: figures/hydro_runs/sections_w178.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for WASP-178b
   :width: 100%

   WASP-178b at 92.5 rotations. Top: zonal means of u\ :sub:`phi` and T against latitude and log p (top of the atmosphere
   up). Bottom: the equatorial slice (abs(latitude) < 6 degrees) of u\ :sub:`phi` and T against longitude and log p.

WASP-189b
------------------------------------------------------------

As WASP-178b: a jet between about 10\ :sup:`-3` and 1 bar under a day-to-night flow. Still spinning up when stopped (:doc:`runs`).

.. figure:: figures/hydro_runs/maps_w189.png
   :alt: temperature and zonal wind maps of WASP-189b at three pressure levels
   :width: 100%

   WASP-189b, T\ :sub:`eq` 2638 K, dump ``dhj.hydro_w.00218`` at 109.0 rotations (run ``wasp189b_r1``, viper, commit 4f6a6ba60). Top: T at 10\ :sup:`-4`,
   10\ :sup:`-2` and 1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s) at the same
   levels.

.. figure:: figures/hydro_runs/sections_w189.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for WASP-189b
   :width: 100%

   WASP-189b at 109.0 rotations. Top: zonal means of u\ :sub:`phi` and T against latitude and log p (top of the atmosphere
   up). Bottom: the equatorial slice (abs(latitude) < 6 degrees) of u\ :sub:`phi` and T against longitude and log p.

TOI-2109b
------------------------------------------------------------

Only 21 rotations: the run is young and stopped early. The mid-latitude retrograde flow aloft and the weak jet are a spin-up state, not a relaxed one.

.. figure:: figures/hydro_runs/maps_toi2109.png
   :alt: temperature and zonal wind maps of TOI-2109b at three pressure levels
   :width: 100%

   TOI-2109b, T\ :sub:`eq` 3071 K, dump ``dhj.hydro_w.00043`` at 21.2 rotations (run ``toi2109b_r1``, viper, commit 4f6a6ba60). Top: T at 10\ :sup:`-4`,
   10\ :sup:`-2` and 1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s) at the same
   levels.

.. figure:: figures/hydro_runs/sections_toi2109.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for TOI-2109b
   :width: 100%

   TOI-2109b at 21.2 rotations. Top: zonal means of u\ :sub:`phi` and T against latitude and log p (top of the atmosphere
   up). Bottom: the equatorial slice (abs(latitude) < 6 degrees) of u\ :sub:`phi` and T against longitude and log p.

KELT-20b, 1.0 M\ :sub:`J`
------------------------------------------------------------

Relaxed (E\ :sub:`K` plateau). This is the dump the KELT-20b MHD and drag runs and the transit comparison start from (:doc:`kelt20b`).

.. figure:: figures/hydro_runs/maps_k20m10.png
   :alt: temperature and zonal wind maps of KELT-20b, 1.0 M J at three pressure levels
   :width: 100%

   KELT-20b, 1.0 M\ :sub:`J`, T\ :sub:`eq` 2329 K, dump ``dhj.hydro_w.00260`` at 130.0 rotations (run ``kelt20b_m10_r1``, Raven, commit c3ee3a77c). Top: T at 10\ :sup:`-4`,
   10\ :sup:`-2` and 1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s) at the same
   levels.

.. figure:: figures/hydro_runs/sections_k20m10.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for KELT-20b, 1.0 M J
   :width: 100%

   KELT-20b, 1.0 M\ :sub:`J` at 130.0 rotations. Top: zonal means of u\ :sub:`phi` and T against latitude and log p (top of the atmosphere
   up). Bottom: the equatorial slice (abs(latitude) < 6 degrees) of u\ :sub:`phi` and T against longitude and log p.

KELT-20b, 3.4 M\ :sub:`J`
------------------------------------------------------------

Still running: not relaxed. Higher gravity gives a thinner atmosphere and a jet that sits deeper and is narrower in latitude.

.. figure:: figures/hydro_runs/maps_k20m34.png
   :alt: temperature and zonal wind maps of KELT-20b, 3.4 M J at three pressure levels
   :width: 100%

   KELT-20b, 3.4 M\ :sub:`J`, T\ :sub:`eq` 2329 K, dump ``dhj.hydro_w.00168`` at 84.0 rotations (run ``kelt20b_m34_r1``, Raven, commit c3ee3a77c). Top: T at 10\ :sup:`-4`,
   10\ :sup:`-2` and 1 bar. Bottom: u\ :sub:`phi` (colour) with the horizontal wind (arrows; key 5 km/s) at the same
   levels.

.. figure:: figures/hydro_runs/sections_k20m34.png
   :alt: zonal means and equatorial slices of zonal wind and temperature for KELT-20b, 3.4 M J
   :width: 100%

   KELT-20b, 3.4 M\ :sub:`J` at 84.0 rotations. Top: zonal means of u\ :sub:`phi` and T against latitude and log p (top of the atmosphere
   up). Bottom: the equatorial slice (abs(latitude) < 6 degrees) of u\ :sub:`phi` and T against longitude and log p.

