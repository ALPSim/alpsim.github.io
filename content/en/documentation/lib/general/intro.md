
---
title: Introduction
description: "Introduction to ALPS General Library"
weight: 1
---

This is a collection of code used by more than one of the ALPS libraries. The header files and libraries provided here should be considered implementation details for the other officially supported libraries and are subject to change without notice.

We hope to move the functionality of the headers in this library to standardized libraries such as the Boost C++ library, or to split some components off into domain-specific libraries.

We welcome your ideas, suggestions and contributions. If you are interested in using some of the components in this library, please contact us and we can work together in achieving a good release version.

In the source tree these headers are no longer in one directory. Each group below names the directory of `src/alps/` it is now in.

- Configuration
    - alps/config.h contains configuration options. It is not in the source tree: CMake generates it from `cmake/config/config.h.in` when ALPS is configured.

- Traits classes (`utilities/`)
    - the headers in alps/type_traits/ (e.g. is_complex.hpp, element_type.hpp) contain type traits not found in the standard and boost libraries.

- Character functions (`utilities/`)
    - alps/cctype.h includes <cctype> and undefines harmful macros that some implementations forget to undefine.

- Bit operations
    - alps/utility/bitops.hpp, bit operations modeled after the Cray intrinsics, is deprecated. Release 3.1.0 still installs it, but it has been removed from the development version.

- Mathematical functions and function objects (`numerics/`, `random/`)
    - alps/functional.h contains mathematical function objects not found in the standard and boost libraries.
    - the headers in alps/numeric/ (e.g. abs2.hpp, binomial.hpp) contain mathematical functions not found in the standard and boost libraries.
    - alps/random.h (in `random/`) contains functions to randomize a vector and a fast buffered RNG class.

- Classes for parameters and their evaluation (`utilities/`, `legacy_parameters/`, `expression/`)
    - alps/stringvalue.h (in `utilities/`) a class that can store any numerical, boolean or string value in a string representation.
    - alps/parameter/parameters.h a class that can store parameters, identified by name
    - alps/parameter/parameterlist.h a collection of Parameters
    - alps/expression.h (in `expression/`) the Expression class for limited symbolic evaluation of expressions
    - These are the parameters of the older programs and of the lattice and model libraries. The newer programs use the typed parameters of the [Params library](../../params).

- Fixed-Capacity STL Containers (`containers/`)
    - alps/fixed_capacity_vector.h an STL-compliant vector class with fixed capacity.
    - alps/fixed_capacity_deque.h an STL-compliant deque class with fixed capacity.
    - alps/fixed_capacity_traits.h a traits class for fixed capacity containers.
    - alps/fixed_capacity_fwd.h forward declarations of fixed capacity containers.
