Cubed-sphere implementation
===========================

The dhj GCM runs use the gnomonic equiangular cubed sphere: six panels, each a logically
Cartesian grid, with the radius as the first mesh coordinate. The grid has no pole: the
rotation axis passes through the centres of two panels. This page describes the grid,
how vectors are stored on it, how the panels talk to each other at the seams, and what
is and is not supported. Every statement links to the code at the production commit.
Tests and figures are on :doc:`tests_cs`.

The grid
--------

Panels and coordinates
~~~~~~~~~~~~~~~~~~~~~~

- **x1 is the radius**, x2 and x3 are the two panel angles :math:`\xi` and :math:`\eta`
  (:src:`mesh.hpp:129-137 <src/mesh/mesh.hpp#L129-L137>`). A seam can swap or reverse x2
  and x3, never x1.
- The input range of x2 and x3 is :math:`[-1, 1]`; the code uses
  :math:`\xi = \tfrac{\pi}{4} x_2`, :math:`\eta = \tfrac{\pi}{4} x_3`, so each panel spans
  :math:`[-\pi/4, \pi/4]^2` (:src:`coordinates.cpp:658-666
  <src/coordinates/coordinates.cpp#L658-L666>`). Cells are uniform in angle (equiangular).
- A point on panel :math:`p` is the unit vector
  :math:`\hat r = (\mathbf a\,X + \mathbf b\,Y + \mathbf n)/\delta`, with
  :math:`X = \tan\xi`, :math:`Y = \tan\eta`, :math:`\delta = \sqrt{1+X^2+Y^2}` and
  :math:`(\mathbf a, \mathbf b, \mathbf n)` the panel's right-handed frame
  (:src:`cubed_sphere.hpp:20-24 <src/coordinates/cubed_sphere.hpp#L20-L24>`,
  :src:`PanelToCart <src/coordinates/cubed_sphere.hpp#L84-L95>`). This is the gnomonic
  map: lines of constant :math:`\xi` or :math:`\eta` are great circles.
- The panel frames live in one place (:src:`PanelFrame <src/coordinates/cubed_sphere.hpp#L43-L78>`)
  and agree with the panel connectivity table
  (:src:`GetPanelBoundary <src/mesh/mesh.hpp#L166-L231>`):

  +-------+---------------------------+-------------------+-------------------+
  | panel | outward normal            | :math:`+\xi`      | :math:`+\eta`     |
  +=======+===========================+===================+===================+
  | 0     | :math:`+x` (antistellar)  | :math:`+y`        | :math:`+z`        |
  +-------+---------------------------+-------------------+-------------------+
  | 1     | :math:`+y`                | :math:`-x`        | :math:`+z`        |
  +-------+---------------------------+-------------------+-------------------+
  | 2     | :math:`-x` (substellar)   | :math:`-y`        | :math:`+z`        |
  +-------+---------------------------+-------------------+-------------------+
  | 3     | :math:`+z` (north pole)   | :math:`+y`        | :math:`-x`        |
  +-------+---------------------------+-------------------+-------------------+
  | 4     | :math:`-y`                | :math:`+x`        | :math:`+z`        |
  +-------+---------------------------+-------------------+-------------------+
  | 5     | :math:`-z` (south pole)   | :math:`+y`        | :math:`+x`        |
  +-------+---------------------------+-------------------+-------------------+

- Latitude and longitude of a cell come from this map, with the substellar point along
  :math:`-x` (:src:`CSCellAngles <src/utils/atm_column.hpp#L41-L66>`). The rotation axis is
  the grid :math:`z` axis. So the substellar point is the centre of panel 2, the
  antistellar point the centre of panel 0, and the two poles the centres of panels 3 and 5.

.. figure:: figures/cubed_sphere/geometry.png
   :alt: cubed-sphere geometry
   :width: 100%

   (a) The six panels on the unit sphere, 8 x 8 cells each. (b) The panels in
   longitude-latitude (:math:`\lambda = \mathrm{atan2}(y, x)`, so the substellar point is at
   :math:`\pm 180^\circ`), with the :math:`+\xi` (solid) and :math:`+\eta` (dashed)
   directions of the four equatorial panels; the pole panels are in the table above.
   (c) :math:`\cos\theta = \mathbf e_\xi\cdot\mathbf e_\eta` on one panel at 32 x 32 cells:
   the basis is orthogonal on the panel mid-lines and skewed by up to 0.48 at the panel
   corners. (d) Exact cell solid angle relative to the panel mean: the cells differ in
   area by at most a factor 1.38 (largest at the panel centre, smallest at the seam mid-points; 32 x 32). Drawn from the formulas of
   ``cubed_sphere.hpp`` and the ``cscoord`` kernel at c3ee3a77c (script
   ``plot_geometry.py``).

MeshBlocks and panels
~~~~~~~~~~~~~~~~~~~~~

- ``<mesh>/use_cubed_sphere = true`` sets six panels (``npanels = 6``) and needs a 2-D or
  3-D mesh with ``nx2 == nx3`` (:src:`mesh.cpp:445-458 <src/mesh/mesh.cpp#L445-L458>`).
  The tangential boundaries are ``ix2_bc = ox2_bc = ix3_bc = ox3_bc = panel``.
- Each panel has its own MeshBlock tree; every MeshBlock carries its panel number
  (:src:`build_tree.cpp:116-123 <src/mesh/build_tree.cpp#L116-L123>`). The root grid must
  have the same number of MeshBlocks along x2 and x3 (:src:`build_tree.cpp:93-104
  <src/mesh/build_tree.cpp#L93-L104>`); the radial direction is free.
- The ``<mesh>`` and ``<meshblock>`` sizes are per panel. The dhj production decks use
  one MeshBlock per panel side (``nx2 = nx3 = 32`` in both blocks, 6 MeshBlocks in total,
  112 to 124 radial cells).
- The radial stretch (``use_grid_stretch_r`` or ``use_grid_stretch_r_poly``) is supported;
  ``use_grid_stretch_theta`` is refused, since :math:`\theta` is not a coordinate of this
  grid (:src:`mesh.cpp:621-634 <src/mesh/mesh.cpp#L621-L634>`).

Metric, areas and volumes
~~~~~~~~~~~~~~~~~~~~~~~~~

All geometry is computed once by the ``cscoord`` kernel
(:src:`coordinates.cpp:630-815 <src/coordinates/coordinates.cpp#L630-L815>`), in closed form:

- **Angle between the two tangent directions**, stored per (block, k, j) as
  ``sin_cell``/``cos_cell`` and on the two face sets:
  :math:`\cos\theta = -XY/(CD)`, :math:`\sin\theta = \delta/(CD)`, with
  :math:`C = \sqrt{1+X^2}`, :math:`D = \sqrt{1+Y^2}`
  (:src:`coordinates.cpp:682-697 <src/coordinates/coordinates.cpp#L682-L697>`). The tangent
  metric on the unit basis is :math:`g = \begin{pmatrix}1 & c\\ c & 1\end{pmatrix}`,
  :math:`c = \cos\theta`.
- **Cell solid angle**: the exact solid angle of the spherical quadrilateral,
  :math:`\Delta\Omega = F(X_r,Y_r) - F(X_l,Y_r) - F(X_r,Y_l) + F(X_l,Y_l)` with
  :math:`F = \arctan\!\big(XY/\sqrt{1+X^2+Y^2}\big)`
  (:src:`GnomonicSolidAngle <src/coordinates/coordinates.cpp#L347-L378>`). It is additive,
  so four fine cells sum exactly to their parent, which matters for static refinement.
- **Radial faces** :math:`r^2\Delta\Omega`, **volume** :math:`\tfrac13(r_r^3 - r_l^3)\Delta\Omega`,
  **angular faces** :math:`\tfrac12(r_r^2 - r_l^2)\,\Delta\vartheta`, with
  :math:`\Delta\vartheta` the exact arc of the face edge (a constant-:math:`\xi` face lies in
  a plane through the origin) (:src:`coordinates.cpp:706-727
  <src/coordinates/coordinates.cpp#L706-L727>`).
- **Edge lengths** for constrained transport use the same arcs as the adjacent faces
  (:src:`coordinates.cpp:731-757 <src/coordinates/coordinates.cpp#L731-L757>`); the
  **dual-mesh** lengths and areas used by the resistive current follow
  (:src:`coordinates.cpp:758-806 <src/coordinates/coordinates.cpp#L758-L806>`).
- The radial cell centre is the volume centroid of the shell, as on spherical polar
  (:src:`coordinates.cpp:652-656 <src/coordinates/coordinates.cpp#L652-L656>`); the angular
  centre is the mid-angle.

How vectors are stored
~~~~~~~~~~~~~~~~~~~~~~

The basis is :math:`(\hat r, \mathbf e_\xi, \mathbf e_\eta)` with unit, non-orthogonal
tangent vectors (:math:`\mathbf e_\xi\cdot\mathbf e_\eta = c`;
:src:`PanelTangents <src/coordinates/cubed_sphere.hpp#L133-L155>`). The variables use
different components on purpose:

.. list-table::
   :header-rows: 1
   :widths: 24 46 30

   * - variable
     - components
     - code
   * - momentum ``u0(IM1..IM3)``
     - covariant, :math:`m_i = \rho\,\mathbf v\cdot\mathbf e_i`
     - :src:`coordinates.cpp:819-849 <src/coordinates/coordinates.cpp#L819-L849>`
   * - velocity ``w0(IVX..IVZ)``
     - contravariant, :math:`v^\xi = (m_\xi - c\,m_\eta)/(\rho(1-c^2))`
     - :src:`coordinates.cpp:900-912 <src/coordinates/coordinates.cpp#L900-L912>`
   * - face field ``b0.x1f/x2f/x3f``
     - flux density through the face, :math:`\mathbf B\cdot\hat n_f`
     - :src:`coordinates.cpp:1053-1076 <src/coordinates/coordinates.cpp#L1053-L1076>`
   * - cell field ``bcc``
     - orthonormal triple :math:`(\mathbf B\cdot\hat r,\ \mathbf B\cdot\mathbf e_\xi,\ \mathbf B\cdot\mathbf f_2)`
       with :math:`\mathbf f_2 = (\mathbf e_\eta - c\,\mathbf e_\xi)/\sin\theta`
     - :src:`GnomonicCellCenteredB <src/coordinates/coordinates.cpp#L1218-L1253>`

With these choices the kinetic energy is :math:`\tfrac12 m_i v^i` and the magnetic energy
is the plain sum of the squares of ``bcc``, both exact in the skewed basis.

**Primitive recovery.** The EOS inversion assumes an orthonormal basis, so on the cubed
sphere it is followed by ``GnomonicEquiangleRaiseVel`` (hydro) or
``GnomonicEquiangleRaiseVelMHD``, which raise the velocity with :math:`g^{-1}`, subtract the
metric kinetic energy (and the magnetic energy from ``bcc``), and redo the energy floors
and, for a general EOS, the temperature / pressure / :math:`\Gamma_1` cache from the
corrected internal energy (:src:`coordinates.cpp:850-1050
<src/coordinates/coordinates.cpp#L850-L1050>`, :src:`coordinates.cpp:1077-1216
<src/coordinates/coordinates.cpp#L1077-L1216>`). The velocity ceiling (``vceil``) and the
deferred density-floor corrections are applied here too, because only this routine knows
the metric :math:`|\mathbf v|`. After a restart, a frozen variant redoes only the algebra and
keeps the cached thermodynamics from the restart file, so a restart is a bitwise
continuation (:src:`gnomonic_raisevel_frozen.cpp:1-40
<src/coordinates/gnomonic_raisevel_frozen.cpp#L1-L40>`).

The update on one panel
-----------------------

- **Riemann problems.** Before each solve the face states are rotated into a local
  orthonormal frame (normal plus two face-parallel directions), and the returned
  momentum flux is rotated back and lowered to covariant components
  (:src:`gnomonic_kernels.hpp:47-99 <src/coordinates/gnomonic_kernels.hpp#L47-L99>`,
  flux back-rotation from :src:`line 156 <src/coordinates/gnomonic_kernels.hpp#L156>`).
  Any of the code's Riemann solvers can then be used unchanged.
- **Geometric source terms.** ``SrcTermsGnomonicEquiangleImpl`` adds the radial source
  :math:`(A_{out} - A_{in})/V\,(p + \tfrac12\rho\,v_t^2)` and the two angular metric
  sources, with the Maxwell stress in place of the Reynolds stress in MHD
  (:src:`coordinates.cpp:1625-1738 <src/coordinates/coordinates.cpp#L1625-L1738>`). The
  coefficients are differences of face areas over the volume, so a uniform pressure is
  balanced exactly in the radial momentum
  (:src:`coordinates.cpp:807-814 <src/coordinates/coordinates.cpp#L807-L814>`).
- **MHD.** The face field is advanced by constrained transport with the curvilinear edge
  lengths above, which keeps :math:`\oint \mathbf B\cdot d\mathbf A = 0` per cell to
  round-off. The x1 sweep's EMF is rotated to the :math:`\eta` edge direction
  (:src:`GnomonicEquiangleEmfX1 <src/coordinates/gnomonic_kernels.hpp#L132-L155>`). With an
  HLLD-type solver the corner EMF defaults to the UCT-HLLD scheme
  (``<mhd>/emf_scheme = uct_hlld``; :src:`mhd.cpp:773-805 <src/mhd/mhd.cpp#L773-L805>`),
  as in the production decks.

Seams, edges and cube vertices
------------------------------

A seam is the shared edge of two panels. The two charts share the seam-normal coordinate
but not the seam-parallel one, and they carry different tangent bases at the same point.
The code treats the seam in four steps.

1. **Ghost cells by resampling, not copying.** A ghost cell of panel P is filled from the
   neighbour Q at the physical point of the ghost: the along-seam angle is mapped through
   :math:`\arctan(\tan a\,\tan|n|)` and the value interpolated from Q's cells
   (:src:`bvals_cc.cpp:537-560 <src/bvals/bvals_cc.cpp#L537-L560>`). The default is linear
   interpolation between the two bracketing cells (non-negative weights, so an admissible
   state stays admissible; ``<mesh>/cs_seam_resample = linear``, :src:`mesh.cpp:383-405
   <src/mesh/mesh.cpp#L383-L405>`). A density guard falls back to the plain copy where the
   resampled density differs from the face-sharing cell by more than a factor
   ``cs_seam_rho_guard`` (default 4; :src:`mesh.cpp:359-382 <src/mesh/mesh.cpp#L359-L382>`).
2. **Vectors are re-expressed in the receiving basis.** The radial component is common to
   both charts and is copied. The two tangential momentum components are raised with Q's
   metric, rebuilt in Cartesian and projected on P's basis at the same physical point
   (:src:`TransformMomentum <src/coordinates/cubed_sphere.hpp#L157-L234>`; applied in
   :src:`bvals_cc.cpp:643-680 <src/bvals/bvals_cc.cpp#L643-L680>`). The face field goes
   from Q's face normals to P's face normals the same way
   (:src:`TransformFieldToDstNormals <src/coordinates/cubed_sphere.hpp#L236-L313>`). A
   signed index permutation alone would be exact only on the seam mid-line and wrong by
   :math:`O(1)` near the panel corners.
3. **One Riemann problem per seam face.** With ``<mesh>/cs_seam_flux = shared`` (default),
   each panel sends its own PLM face state at the seam to the other panel, so both panels
   solve the same Riemann problem as at an interior face
   (:src:`Hydro::CsSeamFaceStates <src/hydro/hydro_fluxes.cpp#L1291-L1304>`). It needs PLM,
   no x2/x3 well-balanced reconstruction and a uniform mesh; otherwise the seam flux is
   the mean of the two panels' solves (``average``), logged at start-up
   (:src:`hydro_fluxes.cpp:1314-1331 <src/hydro/hydro_fluxes.cpp#L1314-L1331>`). For MHD,
   ``<mhd>/cs_seam_mhd = shared_o`` (the fresh-start default with UCT EMFs) does the same for
   the face states and builds every seam-edge and cube-vertex EMF as a sum of per-panel
   parts that both panels add identically (:src:`mhd_cs_seam.cpp:1-62
   <src/mhd/mhd_cs_seam.cpp#L1-L62>`, :src:`UctSeamOwnSide
   <src/mhd/mhd_cs_seam.cpp#L1476-L1490>`, default in :src:`mhd.cpp:1181-1212
   <src/mhd/mhd.cpp#L1181-L1212>`). The resistive EMF on seam edges is built the same way
   (:src:`CsSeamResist <src/mhd/mhd_cs_seam.cpp#L1953-L1967>`).
4. **Exact conservation at the seam.** After the solve, each panel replaces its seam flux
   by the mean of the two outward fluxes, :math:`F \leftarrow \tfrac12 (F_P - F_Q)`, with
   the tangential momentum flux transformed to the receiving basis. The seam faces of the
   two charts coincide one to one, so no interpolation is needed. What leaves one panel
   then enters the other to round-off, and mass and energy are conserved to round-off
   across the whole sphere (:src:`flux_seam_cc.cpp:6-52 <src/bvals/flux_seam_cc.cpp#L6-L52>`).

**Cube vertices.** Eight points where three panels meet. The ghost block diagonal to a
block corner there has no counterpart.

- ``<mesh>/cs_vertex_3cell = true`` (fresh-start default): every operator that would read
  that block (the radial EMF at the vertex, the resistive current and :math:`\eta`, the FOFC
  trial state) uses a three-cell or one-sided rule instead
  (:src:`mesh.cpp:277-302 <src/mesh/mesh.cpp#L277-L302>`). At a vertex the three seam faces
  meet at 120°, and the UCT EMF uses the three-face rule (:src:`mhd_cs_seam.cpp:26-30
  <src/mhd/mhd_cs_seam.cpp#L26-L30>`).
- The face-centred corner ghosts are sampled from the two flanking panels
  (``cs_vertex_fill = true``, default); the cell-centred ones are extrapolated unless
  ``cs_vertex_fill_cc = true`` (default false)
  (:src:`mesh.cpp:140-152 <src/mesh/mesh.cpp#L140-L152>`, :src:`mesh.cpp:262-276
  <src/mesh/mesh.cpp#L262-L276>`).

**Face-field halo order.** ``<mesh>/cs_seam_fc_order = 3`` (fresh default for resistive or
ambipolar cubed-sphere MHD on one level) fills the seam ghost faces with third-order face
averages, so the resistive and ambipolar curls next to a seam stay second order
(:src:`mesh.cpp:227-260 <src/mesh/mesh.cpp#L227-L260>`). ``cs_seam_fc_nolimit = true`` (fresh
MHD default) drops the monotonicity clamp of the face-field resample, which otherwise put
an :math:`O(h)` spike into the edge current at the cube vertices
(:src:`mesh.cpp:153-178 <src/mesh/mesh.cpp#L153-L178>`).

Angular momentum
----------------

Mass and total energy are conserved to round-off by the flux form. The axial angular
momentum :math:`L_z` is not: the tangential momenta are covariant components on a basis that
differs from face to face, and the metric source that compensates for it is evaluated with
cell-centre values. The code corrects this in a separate module:

- ``<hydro>/am_transport`` or ``<mhd>/am_transport`` (zonal form) re-evaluates the torque
  :math:`T_{code}` the update applied (flux divergences and metric sources) and the torque
  :math:`T_{cons}` of the same face fluxes taken as angular-momentum fluxes with exact face
  first moments (:math:`r_f\,\hat r \times F` on radial faces,
  :math:`(\int_f \mathbf x\,dA)\times F` on the planar :math:`\xi`/:math:`\eta` faces). It adds
  :math:`T_{cons} - T_{code}` as a force along :math:`(-y, x, 0)`. :math:`\sum_c T_{cons}` is the
  boundary flux alone, so :math:`L_z` changes only by boundary fluxes and real torques, to
  round-off. The total energy is not touched
  (:src:`hydro_am.hpp:9-27 <src/hydro/hydro_am.hpp#L9-L27>`). It is on by default for a
  fresh dynamic run on the cubed sphere (:src:`AmModule::DefaultOn
  <src/hydro/hydro_am.cpp#L55-L80>`).
- ``am_vector`` is the vector form: the full torque error :math:`\Delta\mathbf T` per cell;
  its tangential part is applied as tangential momentum, and its radial part, which no
  tangential momentum can carry, is kept in a per-cell spin reservoir
  (:src:`hydro_am.hpp:571-582 <src/hydro/hydro_am.hpp#L571-L582>`,
  :src:`hydro_am.cpp:565-600 <src/hydro/hydro_am.cpp#L565-L600>`). It does not support the
  ``rk4`` integrator. The dhj problem generator turns on ``am_vector = true`` together with
  ``problem/am_transport = false`` by default on the cubed sphere and spherical polar
  (:src:`deep_hot_jupiter_rt_defaults.cpp:62-92
  <src/pgen/deep_hot_jupiter_rt_defaults.cpp#L62-L92>`); the production decks name both keys.
- The test of the zonal form on a rotating shell is on :doc:`tests_cs`.

Rotating frame
--------------

The dhj runs are in the frame that corotates with the tidally locked planet
(``problem/omega``). On the cubed sphere the Coriolis and centrifugal accelerations are
formed in Cartesian components, :math:`\mathbf a = -2\boldsymbol\Omega\times\mathbf v +
\Omega^2(x, y, 0)`, and projected on :math:`(\hat r, \mathbf e_\xi, \mathbf e_\eta)`, which
gives the covariant momentum source directly; with ``rot_potential`` the centrifugal part
is in the potential instead (:src:`deep_hot_jupiter_rt_src.cpp:401-466
<src/pgen/deep_hot_jupiter_rt_src.cpp#L401-L466>`). The angular-momentum bookkeeping of the
rotating frame (the Coriolis torque against the change of the moment of inertia) is
described in :src:`deep_hot_jupiter_rt.hpp:199-237
<src/pgen/deep_hot_jupiter_rt.hpp#L199-L237>`.

**Why a cubed sphere for a GCM.** A latitude-longitude (spherical-polar) grid has a
coordinate pole on the rotation axis: the cells shrink there, the time step with them, and
the polar boundary needs special treatment. On the cubed sphere every cell is of similar
size (a factor 1.4 in area, panel (d) of the figure above), the poles are the centres of
panels 3 and 5, and no cell is much smaller than the mean, so the time step is not set by
a pole.

Mesh refinement
---------------

- **Static refinement** works where the coarse/fine boundaries are radial (shells). A
  refined region is added on all six panels (:src:`build_tree.cpp:271-318
  <src/mesh/build_tree.cpp#L271-L318>`). A level boundary on a seam is refused at start-up,
  because prolongation and restriction have no seam transform
  (:src:`CheckCubedSphereRefinement <src/mesh/build_tree.cpp#L30-L81>`). Test decks:
  ``cubed_sphere_smr`` and ``cubed_sphere_mhd_smr``.
- **Adaptive refinement** is not implemented on the cubed sphere and is refused
  (:src:`build_tree.cpp:125-136 <src/mesh/build_tree.cpp#L125-L136>`).
- The shared seam schemes (hydro ``cs_seam_flux = shared``, MHD ``cs_seam_mhd``) and
  ``cs_seam_fc_order = 3`` need a single-level mesh; on a refined mesh the code falls back
  to the averaged seam flux and the second-order face halo (logged).
- The code at this commit has no layered (per-shell different angular resolution) mesh.
  The dhj production runs use a uniform mesh, one MeshBlock per panel side.

Keys
----

The cubed-sphere keys of the dhj production decks (fresh-start defaults are applied when a
key is not named and are written into the restart file; start-up prints every default it
applied).

+-------------------------------------+-------------------+---------------------------------------------+
| key                                 | production value  | what                                        |
+=====================================+===================+=============================================+
| ``<mesh>/use_cubed_sphere``         | ``true``          | six panels, x1 radial                       |
+-------------------------------------+-------------------+---------------------------------------------+
| ``<mesh>/ix2_bc`` ... ``ox3_bc``    | ``panel``         | panel-seam boundaries                       |
+-------------------------------------+-------------------+---------------------------------------------+
| ``<mesh>/cs_seam_flux``             | ``shared``        | one Riemann problem per seam face (default) |
+-------------------------------------+-------------------+---------------------------------------------+
| ``<mesh>/cs_seam_resample``         | ``linear``        | ghost resample along the seam (default)     |
+-------------------------------------+-------------------+---------------------------------------------+
| ``<mesh>/cs_seam_rho_guard``        | ``4``             | plain-copy fallback at density jumps        |
+-------------------------------------+-------------------+---------------------------------------------+
| ``<mesh>/cs_vertex_3cell``          | ``true``          | no operator reads the vertex corner block   |
+-------------------------------------+-------------------+---------------------------------------------+
| ``<mesh>/cs_seam_fc_order``         | ``3``             | third-order seam face-field halo (MHD)      |
+-------------------------------------+-------------------+---------------------------------------------+
| ``<mesh>/cs_seam_fc_nolimit``       | ``true``          | no clamp on the face-field resample (MHD)   |
+-------------------------------------+-------------------+---------------------------------------------+
| ``<mesh>/cs_seam_pos_global``       | ``true``          | seam stencil positions from the global      |
|                                     |                   | panel index (layout independent)            |
+-------------------------------------+-------------------+---------------------------------------------+
| ``<mesh>/cs_seam_blockend``         | ``extend``        | seam stencil continues across block ends    |
|                                     |                   | inside a panel (no-op with one block)       |
+-------------------------------------+-------------------+---------------------------------------------+
| ``<mhd>/emf_scheme``                | ``uct_hlld``      | corner EMF                                  |
+-------------------------------------+-------------------+---------------------------------------------+
| ``<mhd>/cs_seam_mhd``               | ``shared_o``      | shared seam face states and seam / vertex   |
|                                     |                   | EMFs                                        |
+-------------------------------------+-------------------+---------------------------------------------+
| ``<mhd>/am_vector``,                | ``true``,         | angular-momentum correction (vector form)   |
| ``<problem>/am_transport``          | ``false``         |                                             |
+-------------------------------------+-------------------+---------------------------------------------+
| ``<mhd>/cs_wellbalanced_src``       | ``false``         | face-sum geometric source (off)             |
+-------------------------------------+-------------------+---------------------------------------------+

What the code does not have
---------------------------

- No adaptive mesh refinement on the cubed sphere, no refinement boundary on a seam, and
  no layered mesh at this commit (see Mesh refinement).
- No angular grid stretching (only radial).
- The shared seam schemes need PLM reconstruction (no PPM/WENO at the seam), and
  ``cs_seam_mhd`` refuses FOFC (:src:`mhd_cs_seam.cpp:613-623 <src/mhd/mhd_cs_seam.cpp#L613-L623>`).
- The cell-centred cube-vertex corner ghosts are extrapolated by default; with
  ``cs_vertex_3cell`` no operator reads them.
- Relativistic MHD is not supported by the metric velocity raise (Newtonian only;
  :src:`coordinates.cpp:847-848 <src/coordinates/coordinates.cpp#L847-L848>`).
