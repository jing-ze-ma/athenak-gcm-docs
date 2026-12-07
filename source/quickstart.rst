Build and run
=============

Get the code
------------

The GCM runs use the fork ``github.com/jing-ze-ma/athenak`` at commit ``c3ee3a77c``:

.. code:: bash

   git clone --recursive https://github.com/jing-ze-ma/athenak.git
   cd athenak
   git checkout c3ee3a77c62dd669b293b1a63555517342ad6312
   git submodule update --init kokkos

Build
-----

Two binaries are needed (the cmake option ``PROBLEM`` selects the problem generator,
``CMakeLists.txt:38``; a non-default value compiles only that problem generator):

- ``build_tests/src/athena``, with the built-in problem generators (``problem/pgen_name``
  in the deck): the unit tests on :doc:`tests_nonideal`, :doc:`tests_eos`, :doc:`tests_cs`;
- ``build_dhj/src/athena``, with ``-D PROBLEM=deep_hot_jupiter_rt``: the GCM.

.. code:: bash

   OPTS="-D CMAKE_BUILD_TYPE=Release -D CMAKE_CXX_COMPILER=mpicxx
     -D Athena_ENABLE_MPI=ON -D Athena_ENABLE_OPENMP=ON
     -D CMAKE_CXX_FLAGS=-ffp-contract=off"
   cmake -S . -B build_tests $OPTS
   cmake -S . -B build_dhj   $OPTS -D PROBLEM=deep_hot_jupiter_rt
   make -C build_tests -j 16 athena
   make -C build_dhj   -j 16 athena

For NVIDIA GPUs add ``-D Kokkos_ENABLE_CUDA=ON -D Kokkos_ARCH_AMPERE80=ON`` (A100) or
``Kokkos_ARCH_HOPPER90`` (H100, H200) and use Kokkos' ``nvcc_wrapper`` with ``mpicxx`` as its
host compiler; for AMD MI300A ``-D Kokkos_ENABLE_HIP=ON -D Kokkos_ARCH_AMD_GFX942_APU=ON``
with ``hipcc``. The production runs used one to three A100 per planet (:doc:`runs`). The
binaries used for the tests on this site were built on CPUs (GCC 13, Open MPI 4.1).

Run a planet
------------

The GCM decks of the production runs are in the code repository under
``tst/layout_invariance/decks/``: ``dhj_hyd.athinput`` (WASP-121b at solar metallicity, ``<hydro>``
block) and ``dhj_r1m.athinput`` / ``dhj_r1m_v8.athinput`` (an ultra-hot Jupiter run through the
``<mhd>`` block). All three are cubed-sphere decks with 6 x 32 x 32 columns and 112 radial
cells (MeshBlocks of 16 x 16 or, in ``_v8``, one MeshBlock per panel). A deck needs, next to it:

- the correlated-k tables, read from ``problem/ck_data_dir`` (default ``data/exo_fms_ck``):
  the k-table ``problem/ck_table`` (default ``ck/Premixed_1x_g8_11.txt``), the stellar band
  fluxes ``problem/ck_swflux`` and the composition table ``problem/ck_ce_table``
  (:src:`deep_hot_jupiter_rt.cpp:1491-1518 <src/pgen/deep_hot_jupiter_rt.cpp#L1491-L1518>`).
  The Exo-FMS tables are third-party data and are not in the git repository
  (``data/exo_fms_ck/.gitignore``); ``data/exo_fms_ck/PROVENANCE.md`` records where they come
  from, and ``data/exo_fms_ck/tools`` holds the scripts that make the derived tables
  (:doc:`ck_two_stream`);
- optionally an initial T(p) profile ``problem/ic_profile``; without it the initial state is
  the analytic picket-fence profile
  (:src:`deep_hot_jupiter_rt.cpp:2018-2025 <src/pgen/deep_hot_jupiter_rt.cpp#L2018-L2025>`).

The equation-of-state table is built by the code at start-up from the ``<mhd>`` or ``<hydro>``
``eos_*`` keys (:doc:`general_eos`).

.. code:: bash

   mpirun -np 4 build_dhj/src/athena -i dhj_hyd.athinput

The planet is set by the ``<problem>`` keys: radius and gravity at the inner boundary,
rotation rate, the host star and the orbit (:doc:`potentials_wb`, :doc:`irradiation`).
