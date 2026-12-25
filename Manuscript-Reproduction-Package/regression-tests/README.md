# Regression-Test Snapshot

This directory contains the prototype source, regression tests, and
the fixture required by the included test suite.

## Provenance

Source snapshot:

`2dc126306ff4e7f3bfb419790eaacf79d83fd4a1`

Snapshot date: 2 December 2026

The fixture at `data/crcf/crcf_contract_spec.json` is part of the
same source snapshot. It is required by the Solidity generator.

## Environment

See `test_environment.txt`.

Verified environment:

- Python 3.12.3
- pytest 9.2.0
- Linux x86_64

## Run the tests

Run from this directory:

    python -m pytest prototype/tests/ -v

Observed verification:

    30 tests collected
    30 passed
    0 failed

## Scope

The test result applies to the source, fixture, and tests included
here. It establishes the behaviours exercised by these tests; it
does not establish unrestricted correctness for arbitrary
specifications or comprehensive legal compliance.
