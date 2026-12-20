
# ReturnGuard: deterministic return risk

## Background

ReturnGuard calculates return risk from customer ratings, purchase value, and account age. The current implementation has issues with input validation, scoring ranges, decision boundaries, and batch processing.

## Task

Repair the risk scoring pipeline to correctly implement **input validation, component scoring, threshold rules, decision mapping, and batch error isolation**. The implementation must distinguish booleans from integers, handle value and account-age boundaries precisely, preserve input order during batch evaluation, and prevent calls or returned data from affecting one another.

## What This Problem Tests

- **Input validation** and type checking
- **Tiered rules** and boundary conditions
- **Deterministic scoring** and rule mapping
- **Batch processing** and error isolation
- **Iterables** and single-pass input processing
- **Stateless design** and data isolation
- **Nested data structures** and detached copies
- **Core language features and standard library APIs** for data handling and exception management

---

## Next step

This page is a short overview. The full problem statement — detailed requirements, which files to edit, and how to run the tests — is in [README.md](./README.md). Read it before you start.
