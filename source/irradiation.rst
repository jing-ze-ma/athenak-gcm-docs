Stellar irradiation
===================

The stellar (shortwave) heating of the ``deep_hot_jupiter_rt`` problem generator is a direct
beam per correlated-k chain, attenuated along straight rays through the radial column and
deposited as a local absorption rate. There is no diffuse shortwave field (no scattering):
the Bond albedo removes a fixed fraction of the absorbed beam. The bands, opacities and the
implicit coupling are on :doc:`ck_two_stream`.

Code at commit ``c3ee3a77c``; keys in ``<problem>``.

Keys
----

+--------------------+-----------------+------------------------------------------------------+
| key                | KELT-20b deck   | meaning                                              |
+====================+=================+======================================================+
| ``Teq``            | 2328.6          | equilibrium temperature [K] for zero albedo and full |
|                    |                 | redistribution; sets the incident flux               |
+--------------------+-----------------+------------------------------------------------------+
| ``albedo``         | 0.32            | Bond albedo; absent = Parmentier et al. (2015) fit   |
+--------------------+-----------------+------------------------------------------------------+
| ``ck_star_teff``   | 0.0             | > 0: blackbody host spectrum at this T_eff           |
|                    |                 | (default 6000 K); <= 0: read ``ck_swflux``           |
+--------------------+-----------------+------------------------------------------------------+
| ``ck_swflux``      | sw_band_flux\   | band fluxes of the host, file in                     |
|                    | _K20_11.txt     | ``<ck_data_dir>/sw_flux/``                           |
+--------------------+-----------------+------------------------------------------------------+
| ``ck_beam_sph``    | true            | pseudo-spherical beam (default on curvilinear        |
|                    |                 | meshes)                                              |
+--------------------+-----------------+------------------------------------------------------+

The code reads every dimensional ``<problem>`` key as cgs and refuses other code units
(:src:`deep_hot_jupiter_rt.cpp:1665 <src/pgen/deep_hot_jupiter_rt.cpp#L1665-L1677>`).

Incident flux
-------------

The flux at the substellar point is

.. math::

   F_\star = \sigma T_{\rm irr}^4, \qquad T_{\rm irr} = \sqrt{2}\, T_{\rm eq},

i.e. :math:`F_\star = 4 \sigma T_{\rm eq}^4`
(:src:`two_stream_rt_pass.cpp:525 <src/utils/two_stream_rt_pass.cpp#L525-L527>`). ``Teq`` is
therefore the zero-albedo, full-redistribution value, :math:`T_{\rm eq} = T_\star
\sqrt{R_\star/2a}`; for KELT-20b the deck uses :math:`8980\,{\rm K}/\sqrt{2 \times 7.4359}
= 2328.6` K (planet package notes). The absorbed part is :math:`(1 - A) F_\star \mu_0` per
unit area of a fully absorbing column. The code takes no stellar radius, semi-major axis or
stellar luminosity; only ``Teq`` sets the flux, and only the shape of the stellar spectrum is
used (below).

**Bond albedo.** With ``albedo`` set (it must lie in [0, 1)) the value is used everywhere the
stellar heating uses an albedo
(:src:`deep_hot_jupiter_rt.cpp:1324 <src/pgen/deep_hot_jupiter_rt.cpp#L1321-L1338>`). Without
it the albedo is the Parmentier et al. (2015) fit, evaluated at
:math:`T_{\rm eff,0} = (T_{\rm int}^4 + T_{\rm irr}^4/\sqrt{3})^{1/4}` and the surface gravity
``grav`` (:src:`two_stream_rt_pass.cpp:555 <src/utils/two_stream_rt_pass.cpp#L555-L558>`,
:src:`two_stream_rt.hpp:2122 <src/utils/two_stream_rt.hpp#L2122-L2143>`). The fit gives
about 0.01 for KELT-20b, which is why the deck sets the observed value. The albedo is a
scalar: the absorbed beam is multiplied by :math:`1 - A`; the reflected power
:math:`A/(1-A)\, L_{\rm sw,abs}` is only reported (history column ``Lsw_refl``).

**Internal temperature.** :math:`T_{\rm int}` is the Thorngren et al. (2019) fit,

.. math::

   T_{\rm int} = 0.39\, T_{\rm eq} \exp\!\left[-\frac{(\log_{10} F - 9.14)^2}{1.095}\right],
   \qquad F = 4 \sigma T_{\rm eq}^4\ [{\rm cgs}],

floored at 100 K (:src:`two_stream_rt.hpp:2259 <src/utils/two_stream_rt.hpp#L2259-L2266>`),
592.3 K for KELT-20b. It enters at the inner wall as :math:`\sigma T_{\rm int}^4`
(:doc:`ck_two_stream`). The dhj problem generator has no key to set :math:`T_{\rm int}`
directly: the override ``rt_tint_override`` exists in the shared RT header but only the
``red_giant`` and ``box_convection`` generators set it
(:src:`two_stream_rt.hpp:1766 <src/utils/two_stream_rt.hpp#L1766-L1770>`).

Stellar spectrum per band
-------------------------

The stellar flux is split over the 11 bands by fractions :math:`s_b` with
:math:`\sum_b s_b = 1`
(:src:`correlated_k.hpp:547 <src/utils/correlated_k.hpp#L547-L605>`):

* ``ck_star_teff > 0``: the band fractions of a blackbody at that temperature; the flux bluer
  than 0.26 um is added to band 10 and the flux redder than 324.68 um to band 0.
* ``ck_star_teff <= 0``: the 11 numbers of ``ck_swflux`` (ascending wavelength in the file,
  reversed into the table's order), divided by their sum. Their absolute normalisation is not
  used.

KELT-20b uses ``sw_band_flux_K20_11.txt``, built from an ATLAS9 model at 8980 K and
log g = 4.31 with the flux below 0.26 um added to the bluest band (planet package notes,
not part of the code).

.. figure:: figures/irradiation/sw_bands.png
   :width: 80%

   Stellar band fractions :math:`s_b` of the KELT-20b file as the code reads it (black),
   against blackbodies at 8980 K (red) and at the 6000 K default of ``ck_star_teff`` (blue).
   Data: ``sw_flux/sw_band_flux_K20_11.txt`` of the KELT-20b package; script
   ``rt/figs/figs_ck.py``. Read: 70 % of the KELT-20b flux falls in the two bluest bands
   (0.26-0.61 um), against 42 % for a 6000 K host, so the default would deposit the
   stellar flux deeper and at different opacities.

Geometry
--------

**Substellar point.** Each radial column has one stellar zenith cosine :math:`\mu_0`, from
the direction of its cell centres
(:src:`two_stream_rt_pass.cpp:871 <src/utils/two_stream_rt_pass.cpp#L871-L903>`):

.. math::

   \mu_0 = \sin\theta \cos\phi,

with :math:`\theta` the colatitude and :math:`\phi` the longitude from the substellar point.
On the spherical-polar mesh :math:`\theta = x_2` and :math:`\phi = x_3 - \pi`; on the cubed
sphere the direction comes from the panel chart (``CSCellAngles``,
:src:`atm_column.hpp:56 <src/utils/atm_column.hpp#L40-L66>`) with the same convention. The
substellar point is fixed on the equator, along the -x axis of the mesh: the planet is
synchronously rotating with zero obliquity and eccentricity (the frame rotates with the
orbit). There is no option for a non-synchronous orbit, an eccentric orbit, seasons or a
moving substellar point.

**Pseudo-spherical beam** (``ck_beam_sph``, default on spherical-polar and cubed-sphere meshes;
:src:`two_stream_rt.hpp:1204 <src/utils/two_stream_rt.hpp#L1204-L1265>`). The ray to a
target at radius :math:`r` has impact parameter :math:`b = r\sqrt{1 - \mu_0^2}`; each shell
between faces :math:`r_j` and :math:`r_{j+1}` contributes the chord

.. math::

   \Delta s_j = \sqrt{r_{j+1}^2 - b^2} - \sqrt{\max(r_j^2 - b^2, 0)},

and the slant optical depth of chain (b, g) is :math:`\tau = \sum_j w_j \Delta s_j
(\kappa\rho)_j`, with the column's own profile used on every shell (horizontally
homogeneous). For :math:`\mu_0 \ge 0`, :math:`w_j = 1` above the target. For
:math:`\mu_0 < 0` (beyond the terminator) the ray reaches the target through its tangent
point at radius :math:`b`: :math:`w_j = 2` for the shells between :math:`b` and :math:`r`
and 1 above. The ray is dark if :math:`b` is at or below the bottom of the RT column (the
inner wall in production), i.e. if it would pass through the planet. Above the domain top
the optical depth is zero. The chord walk is
:src:`two_stream_rt_pass.cpp:3827 <src/utils/two_stream_rt_pass.cpp#L3827-L3914>`.

**Deposit.** The heating of cell :math:`i` (faces :math:`i`, :math:`i+1`) is the local
absorption rate written as a difference across the cell,

.. math::

   Q_i = (1 - A)\, F_\star \sum_{b,g} s_b\, w_g\, (\kappa\rho)_{i,b,g}\,
   \frac{e^{-\tau_{i+1}} - e^{-\tau_i}}{\tau_i - \tau_{i+1}},

(:src:`two_stream_rt_pass.cpp:3916 <src/utils/two_stream_rt_pass.cpp#L3916-L3953>`), which
is exact for a cell of any optical depth and reduces to the plane-parallel
:math:`\mu_0`-weighted form when :math:`\tau = \tau_{\rm vert}/\mu_0`. The column integral is
then :math:`(1-A) F_\star \mu_0 (1 - e^{-\tau_{\rm tot}})` for a lit column; the beam is a
parallel pencil, so a column's absorption is a local rate and not the power through its top
face. One beam is carried per (band, g) pair (the angular quadrature of the thermal
two-stream does not apply to the beam). Cells below a vertical optical depth of 60 in a
chain are skipped for that chain (the deposit there is below :math:`e^{-60}`). The deposit
does not depend on the gas temperature at frozen opacity, so it is held fixed over the
Newton passes of a call and enters the backward-Euler balance as a known source.

**Plane-parallel beam** (``ck_beam_sph = false``, the only form on a Cartesian mesh): the slant
depth is :math:`\tau_{\rm vert}/\max(\mu_0, 0.1)` and columns with :math:`\mu_0 \le 0` are
dark (:src:`two_stream_rt_chain.hpp:202 <src/utils/two_stream_rt_chain.hpp#L202-L204>`). The
clamp at 0.1 over-heats the columns within 6 degrees of the terminator and the twilight side
gets nothing.

.. figure:: figures/irradiation/beam_geometry.png
   :width: 80%

   Absorbed stellar power per unit column area, in units of :math:`F_\star`, against the
   stellar zenith angle, for a toy grey column (exponential :math:`\kappa\rho`, vertical
   optical depth 1000, :math:`r/H = 600`, 20 scale heights, inner wall at the bottom).
   Black: the pseudo-spherical chord walk and deposit of the code (transcribed to Python);
   red dashed: the plane-parallel form with the :math:`\mu_0 \ge 0.1` clamp; grey dotted:
   :math:`\max(\mu_0, 0)`. Script ``rt/figs/figs_ck.py``, data ``beam_geometry.txt``.
   Read: both forms follow :math:`\mu_0` on the day side; near the terminator the
   pseudo-spherical beam stays finite and lights the twilight side to about 95 degrees,
   where the plane-parallel beam jumps from :math:`0.1 F_\star` to zero at 90 degrees.

What reaches the history file
-----------------------------

With ``flux_hst`` (default on curvilinear meshes) the history file carries, summed over the
sphere (:src:`deep_hot_jupiter_rt_diag.cpp:944 <src/pgen/deep_hot_jupiter_rt_diag.cpp#L944-L991>`):
``Lsw_in`` = :math:`F_\star \sum \max(\mu_0, 0) A_{\rm top} = F_\star \pi r_{\rm top}^2`,
``Lsw_abs`` (the deposited stellar power), ``Lsw_refl`` (:math:`A/(1-A)` of the absorbed
power), ``Lir_top`` (net thermal luminosity through the top) and ``Lrad_bot`` (net radiative
luminosity through the inner wall). ``Lsw_abs + Lsw_refl`` is smaller than ``Lsw_in``: light
crossing the thin shell between the absorbing radius and the domain top leaves the domain.
The budget of a production run is on :doc:`tests_rt`.

Gaps
----

* The substellar point is fixed (synchronous, circular, zero obliquity).
* No stellar radius: the star is a point source (parallel rays, no penumbra or limb
  darkening).
* No scattered shortwave field; the albedo is a scalar, not wavelength-dependent.
* :math:`T_{\rm int}` is not an input of the dhj problem generator.
* The beam uses each column's own profile on every shell (no horizontal ray tracing through
  neighbouring columns).
