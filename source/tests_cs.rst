Cubed-sphere tests
==================

Tests of the cubed sphere described on :doc:`cubed_sphere`. All runs on this page use the
``cs_test`` problem generator (``-D PROBLEM=cs_test``) built at commit c3ee3a77c on CPU, and the
decks in ``inputs/tests/`` of the code repository at that commit. Every default is the
fresh-start default of that commit (the start-up log lists them; for example
``<hydro>/am_transport = true``, ``<mesh>/cs_vertex_3cell = true``, seam flux ``shared``,
resample ``linear``, ``rho_guard = 4``, and for MHD ``emf_scheme = uct_hlld``). The
conservation sums are those of ``CSTestConsSums``: mass and total energy weighted by the
true cell volume, momentum rotated to Cartesian before summing
(:src:`cs_test.cpp:5280-5305 <src/pgen/cs_test.cpp#L5280-L5305>`).

Summary
-------

.. list-table::
   :header-rows: 1
   :widths: 22 30 48

   * - test
     - deck
     - result
   * - seam halo (static)
     - ``cubed_sphere_raddiff``, ``cubed_sphere_resist``
     - ghost-cell error second order at a seam face, third order at edges and cube
       vertices; face-field halo third order
   * - shock through seam and vertex
     - ``cubed_sphere_blast``, ``cubed_sphere_mhd_blast``
     - mass and energy round-off (< 1e-14), div B < 6e-14, the same profile for a blast at
       a panel centre, a seam or a cube vertex
   * - :math:`L_z` on a rotating shell
     - ``cubed_sphere_rigidrot`` (closed)
     - :math:`|\Delta L_z/L_z| < 5\times10^{-15}` over 2 rotations with ``am_transport``,
       :math:`7\times10^{-3}` without; with ``am_vector`` (production form) the momentum
       :math:`L_z` moves by :math:`9\times10^{-4}`, all of it into the spin reservoir
   * - per-region convergence
     - ``cs_regions_rot``, ``cs_regions_strat``
     - seam and cube-vertex bands converge at the same order as the panel interior
   * - resistive current
     - ``cubed_sphere_resist``
     - edge EMF error second order, Ohmic heating within 1.3e-4 of exact at N = 64
   * - restart
     - ``cubed_sphere_mhd_blast``
     - 20 + 20 cycles with a restart = 40 cycles straight, bitwise
   * - production :math:`L_z` (historical)
     - dhj MHD runs, Sept 2026
     - cubed sphere and spherical polar drift alike (2-3 %, open boundaries and sponges)

Seam halo
---------

The ghost cells of a panel are filled from the neighbouring panel by the along-seam
resample and the basis transform (:doc:`cubed_sphere`, Seams). This test measures that
fill alone: a smooth field with a known value everywhere, one boundary exchange
(``time/nlim = 0``), and the ghost value compared with the exact one at the ghost's own
position (``problem/seam_halo_scan``; :src:`CSTestSeamHaloScan <src/pgen/cs_test.cpp#L7775>`).
Left: a spherical harmonic of the direction (``iprob = 15``), cell centred. Right: the
tangential face field of :math:`\mathbf B = b_0(-y, x, 0) + \mathbf B_u` (``iprob = 11``,
``faces_from_potential = false``, :src:`CSTestSeamHaloScanFC <src/pgen/cs_test.cpp#L8004>`).
2 x 2 MeshBlocks per panel and two radial blocks, so the edge and corner buffers between
MeshBlocks are tested too.

.. figure:: figures/tests_cs/halo_scan.png
   :alt: seam halo scan
   :width: 100%

   Maximum ghost error against the cells per panel side N, per kind of ghost. Left, cell
   centred (default linear resample): seam face ghosts converge at order 1.9-2.0, edge
   ghosts at 2.7-2.9, cube-vertex ghosts at 3.2-3.5. Right, face field: with the
   point-value halo (``cs_seam_fc_order = 2``, solid) the error converges at order 3-3.9.
   The dotted curves are the production halo ``cs_seam_fc_order = 3``, which fills the
   ghosts with face averages; against the point value of the scan it differs by the
   :math:`O(h^2)` average-to-point difference, so order 2 here is expected and not an
   error. Ghosts filled from the same panel are exact (0, not shown). Runs ``scancc_n*``,
   ``scanfc_n*``, ``scanfc2_n*``, c3ee3a77c.

A shock through a seam and a cube vertex
----------------------------------------

On a sphere the blast is rotationally symmetric about its centre, so the pressure must
depend on the angle from the centre only, wherever the centre sits on the grid. The same
blast (``blast_p = 100``, cap of 0.25 rad, ``tlim = 0.3``, N = 32, 8 radial cells,
reflecting radial walls) is started at a panel centre :math:`(1,0,0)`, on a seam
:math:`(1,1,0)` and at a cube vertex :math:`(1,1,1)`. The MHD runs carry the azimuthal field
:math:`0.1(-y, x, 0)`, which does not cross the walls, so the box is closed.
:src:`CSTestBlastCheck <src/pgen/cs_test.cpp#L4570>` prints the conservation sums, div B and
the per-cell pressure.

.. figure:: figures/tests_cs/blast_symmetry.png
   :alt: blast at centre, seam and vertex
   :width: 100%

   Pressure of every cell at the middle radial index against its angle from the blast
   centre, at t = 0.3, for the three centres. Left hydro (HLLC), right MHD (HLLD, UCT-HLLD
   EMF, shared seam). The three runs give one curve; the seam-centred run is a few percent
   higher behind the shock and its front is about one cell ahead, because its initial cap
   holds 4 % more energy (the cap is sampled on the cells: total energy 114.2 against
   109.8 and 108.5). No negative pressure or density, no non-finite cell. Decks
   ``cubed_sphere_blast``, ``cubed_sphere_mhd_blast``, c3ee3a77c.

.. list-table:: Conservation from t = 0 to t = 0.3 (relative change), and div B
   :header-rows: 1

   * - run
     - mass
     - total energy
     - :math:`\max|\oint \mathbf B\cdot d\mathbf A| / (|B| A)`
   * - hydro, centre / seam / vertex
     - 1.6e-15 / 8.9e-16 / 1.3e-15
     - -9.1e-15 / -4.4e-16 / 1.1e-15
     - --
   * - MHD, centre / seam / vertex
     - 3.3e-15 / 3.8e-15 / 4.7e-15
     - -7.2e-15 / -1.3e-15 / 2.0e-15
     - 2.1e-14 / 2.7e-14 / 5.8e-14

Angular momentum on a rotating shell
------------------------------------

A shell in rigid rotation about z (``iprob = 3``, :math:`\Omega = 0.2`, N = 16, 8 radial
cells), with reflecting radial walls (``ix1_bc = ox1_bc = reflect``,
``problem/user_bcs = false``) so that no mass, energy or angular momentum crosses the
boundary. Run for 2 rotations with the zonal angular-momentum correction on (the default), off
(``<hydro>/am_transport = false``), and in the vector form used by the dhj production decks
(``<hydro>/am_vector = true``; ``problem/am_transport`` is a key of the dhj problem generator
only; :doc:`cubed_sphere`, Angular momentum).

.. figure:: figures/tests_cs/lz_rigidrot.png
   :alt: L_z conservation
   :width: 100%

   Left: relative change of the axial angular momentum :math:`L_z = \sum V\, r\,\hat r
   \times \mathbf p`. With ``am_transport`` it stays at round-off (:math:`< 5\times10^{-15}`);
   without it the scheme loses :math:`L_z` steadily (:math:`7\times10^{-3}` after 2
   rotations at this resolution). With ``am_vector`` (blue) the plotted quantity is the
   :math:`L_z` of the momenta alone; it changes by :math:`9.1\times10^{-4}` after 2 rotations
   because the radial part of each cell's torque error goes into the per-cell spin
   reservoir, which this sum does not include (see below). Right: mass and total energy are
   at round-off in all three runs (the correction does not touch them). Deck
   ``cubed_sphere_rigidrot`` with reflecting walls, runs ``rrc_am*``, c3ee3a77c.

**The spin reservoir.** The test problem cannot print the spin reservoir itself. With
``<hydro>/am_cons_diag`` the code prints, for every RK stage, the torque error
:math:`\sum \Delta\mathbf T\,\Delta t` and the part deposited in the momenta; their difference is
what went into the reservoir. Summed over the run with the RK2 stage weights (1/2, 1), the
:math:`z` part of that difference is :math:`-2.4806\times10^{-3}` after half a rotation and
:math:`-9.4495\times10^{-3}` after 2 rotations, equal to the change of the momentum
:math:`L_z` (:math:`-2.4806\times10^{-3}`, :math:`-9.4495\times10^{-3}`; :math:`L_{z,0} = 10.383`) to
the 4 digits the diagnostic prints. So momentum plus reservoir keeps :math:`L_z` to that
precision (runs ``rrc_amvecdiag_*``; the stage weights are our reading of the RK2 update).

With the deck's own open radial boundaries (exact state held in the ghosts) the shell
exchanges mass and angular momentum with the boundary, and neither is conserved:
:math:`\Delta M/M = -3\times10^{-4}` and :math:`\Delta L_z/L_z = +9\times10^{-4}` after 2
rotations with the correction (runs ``rr_am*``). That is the boundary flux, not a
conservation error.

Error near seams and cube vertices
----------------------------------

A norm over the whole sphere hides the seams (a codimension-1 set) and the cube vertices
(codimension 2). ``CSTestConvErrors`` measures the error separately in the panel interior,
in a band along the seams and in a band around the cube vertices; the band width is scaled
with N (``conv_nband`` = 2, 4, 8 at N = 16, 32, 64), so each band has a fixed physical
width. Radial cells are refined together with the angles.

.. figure:: figures/tests_cs/regions.png
   :alt: per-region convergence
   :width: 100%

   :math:`L_1` error of the velocity against the exact steady solution, per region. Left:
   rigid rotation carrying a uniform field (``cs_regions_rot``, ``iprob = 9``, MHD, t = 0.25);
   the order is 1.3-1.8 in all three regions alike, so the seam and the vertex add no error of
   their own (the same numbers were measured in Sept 2026, e.g. interior 9.5e-5 at N = 64).
   Right: an isothermal atmosphere at rest under constant gravity with a uniform field
   (``cs_regions_strat``, ``iprob = 13``, t = 0.04): order 1.9-2.1 in every region, the
   cube-vertex band 1.8 times the interior. Runs ``reg_*``, c3ee3a77c.

Resistive current on the cubed sphere
-------------------------------------

Deck ``cubed_sphere_resist``: :math:`\mathbf B = 0.1(-y, x, 0)` plus a tilted uniform field,
at rest, Ohmic resistivity :math:`\eta = 0.5`. :math:`\nabla\times\mathbf B = 0.2\,\hat z`
everywhere, so the resistive EMF on every edge is known, and the gas heats uniformly at
:math:`\eta J^2`. ``CSTestResistCheck`` compares both with the exact values
(:src:`cs_test.cpp:3314 <src/pgen/cs_test.cpp#L3314>`). One MeshBlock per panel, t = 0.2.

.. figure:: figures/tests_cs/resist.png
   :alt: resistive EMF
   :width: 100%

   Left: error of the resistive EMF on radial (x1e) and tangential (x2e, x3e) edges, L1
   (open, solid) and maximum (filled, dotted), relative to :math:`\eta|J|`. L1 converges at
   order 2.0-2.3. Right: measured Ohmic heating over the exact one, minus 1:
   1.4e-3, 3.9e-4, 1.3e-4 at N = 16, 32, 64. Runs ``res_n*``, c3ee3a77c.

Restart
-------

The closed MHD blast at the cube vertex, run 40 cycles straight, and 20 cycles, restart,
20 more (same 6 MeshBlocks, 6 ranks): the final primitive and cell-field dumps
(``mhd_w_bcc``) are identical, :math:`\max|\Delta| = 0`. Runs ``rst_straight``,
``rst_first``, ``rst_second``.

Production runs (historical)
----------------------------

Before the angular-momentum correction existed, three dhj MHD production runs (Sept 2026)
were compared: one on the cubed sphere (6 x 32 x 32) and two on spherical polar
(64 x 128). These runs have open radial boundaries and sponge layers, so :math:`L_z` and mass
are not closed; the comparison asks only whether the cubed sphere is worse than the
latitude-longitude grid.

.. figure:: figures/tests_cs/angmom_production.png
   :alt: production L_z
   :width: 100%

   Inertial :math:`L_z` (left) and mass (right) of the three runs against the number of
   rotations. The cubed sphere loses 2.4 % of :math:`L_z` over 283 rotations, the two
   spherical-polar runs 2.2 % (230 rotations) and 3.4 % (174 rotations). Data from the
   repository analysis ``tests_cs_angmom`` (Sept 2026, older binaries, before
   ``am_transport``/``am_vector``); re-plotted. Not a test of c3ee3a77c.

What is not tested here
-----------------------

- Static mesh refinement on the cubed sphere (decks ``cubed_sphere_smr``,
  ``cubed_sphere_mhd_smr`` exist; not run for this page).
- The spin reservoir's total directly (it is not in the test output; checked above
  through the per-stage diagnostic only).
- Ambipolar diffusion on the cubed sphere (see the non-ideal MHD page).
