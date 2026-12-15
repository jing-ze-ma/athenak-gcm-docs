AthenaK GCM documentation
=========================

This site describes how `AthenaK <https://github.com/IAS-Astrophysics/athenak>`_ is used as a
three-dimensional general circulation model (GCM) for the atmospheres of hot and ultra-hot
Jupiters: the problem generator ``deep_hot_jupiter_rt`` ("dhj"), the physics it solves, the
numerical schemes behind it, and the tests that check them. Every statement about the code
links to the line of the source that implements it, at commit
`c3ee3a77c <https://github.com/jing-ze-ma/athenak/tree/c3ee3a77c62dd669b293b1a63555517342ad6312>`_,
the commit of the production binary of the WASP-76b, WASP-178b, WASP-189b, TOI-1518b and
KELT-20b runs (:doc:`runs`). A statement marked **(unverified)** could not be checked in
the code.

The sibling site `AthenaK VET radiation <https://jing-ze-ma.github.io/athenak-vet-docs/>`_
documents the grey VET radiation scheme for stars; it shares the mesh and the cubed sphere
with this one.

.. toctree::
   :caption: Getting started
   :maxdepth: 1

   overview
   quickstart

.. toctree::
   :caption: Physics and schemes
   :maxdepth: 1

   potentials_wb
   ck_two_stream
   irradiation
   cubed_sphere
   nonideal_mhd
   general_eos

.. toctree::
   :caption: Tests
   :maxdepth: 1

   tests

.. toctree::
   :caption: Runs and applications
   :maxdepth: 1

   runs
   hydro_runs
   mhd_runs
   mhd_drag
   planets
   prt_postprocessing
   line_rv_pipeline
   fe3d_vs_prt
   fe3d_vs_gcmcrt
   kelt20b

.. toctree::
   :caption: About
   :maxdepth: 1

   gaps
   cite
