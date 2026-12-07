What the code does not have
===========================

This list collects, from the physics pages, the features one might expect from an
exoplanet GCM that the ``deep_hot_jupiter_rt`` path at commit c3ee3a77c does **not** have.
Each item is stated, with the code that shows it, on the page linked.

Gravity and the reference state (:doc:`potentials_wb`)
------------------------------------------------------

- No self-gravity: the GCM path never calls the self-gravity module (a Cartesian multigrid
  solver).
- No oblateness (no J2) and no other non-spherical planetary potential.
- No time-dependent potential: the orbit is circular and synchronous; no eccentricity, no
  non-synchronous rotation, no obliquity.
- The Roche tide needs the point-mass planet, the centrifugal potential and the radial
  well-balanced reference, on the spherical-polar or cubed-sphere mesh; the older
  ``stellar_tide`` works on the spherical-polar mesh only.
- No well-balanced reference above the L1 equipotential.
- No mesh refinement together with the total-energy-with-potential formulation (``etotgrav``).

Radiative transfer and irradiation (:doc:`ck_two_stream`, :doc:`irradiation`)
-----------------------------------------------------------------------------

- No scattering: Rayleigh opacity is counted as absorption; no clouds or hazes; the albedo is
  one number.
- No H2- or He- free-free opacity.
- Fixed premixed equilibrium opacities: no disequilibrium chemistry and no photochemistry.
  The opacity composition comes from its own table, not from the equation of state.
- In the code of c3ee3a77c a radial column must lie in one MeshBlock (the multi-row column
  map came later).
- The substellar point is fixed (synchronous orbit); the star is a point source (no finite
  stellar disk); there is no input key for the internal temperature (it comes from a fit).

Non-ideal MHD and the equation of state (:doc:`nonideal_mhd`, :doc:`general_eos`)
---------------------------------------------------------------------------------

- No Hall effect. The separate ion-neutral two-fluid module is not used by the GCM.
- No photoionisation, no non-LTE ionisation, no chemical kinetics (apart from the
  recombination of the advected electron tracer).
- No H- or other molecules besides H2 in the equation of state; ground-state statistical
  weights only; no Coulomb or degeneracy corrections; condensation is local (no rain-out).

Cubed sphere (:doc:`cubed_sphere`)
----------------------------------

- No adaptive mesh refinement on the cubed sphere; static refinement only with level
  boundaries at fixed radii (no refinement boundary on a seam), and no layered (lateral) static
  refinement in the code of c3ee3a77c.
- No angular stretching of the panels (the radial grid can be stretched).
- The shared seam schemes need piecewise-linear reconstruction and a single-level mesh; the
  MHD seam scheme refuses first-order flux correction.
