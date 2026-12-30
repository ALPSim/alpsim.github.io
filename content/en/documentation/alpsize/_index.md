
---
title: Integrating Your Code with ALPS
description: "Documentation for ALPS"
toc: true
weight: 9
---
Many research groups have a working simulation code in C, C++, or Fortran and would rather integrate it with ALPS than rewrite it. These tutorials show how, one step at a time.

## [Integration-00: Introduction and Overview](alpsize00)

Migrates a plain C implementation of the Wolff cluster Monte Carlo algorithm to a fully ALPS-integrated program in ten small steps.

## [Integration-01: Packaging with CMake](alpsize01)

Explains the `CMakeLists.txt` of an ALPS project and how to point CMake at your ALPS installation.

## [Integration-02: Fortran Introduction](alpsize02)

Builds and runs the `hello` sample of ALPS Fortran, the wrapper that lets Fortran programs run under the ALPS scheduler.

## [Integration-03: Fortran Application Development](alpsize03)

Documents the ALPS Fortran subroutine interface and ports a legacy Fortran Ising model program to it.
