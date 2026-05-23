---
name: python-clean-code
description: Use when writing, fixing, editing, reviewing, or refactoring any Python code. Enforces Robert Martin's Clean Code catalog—naming, functions, comments, DRY, and boundary conditions.
---

# Clean Python: Complete Reference

Consolidated index of all rules defined in the clean-code subfolders.

## Comments (C1-C5)

- C1: No metadata in comments
- C2: Delete obsolete comments immediately
- C3: No redundant comments
- C4: Write comments well if you must
- C5: Never commit commented-out code

## Functions (F1-F4)

- F1: Maximum 3 arguments (use dataclasses for more)
- F2: No output arguments (return values)
- F3: No flag arguments (split functions)
- F4: Delete dead functions

## General (G3, G5, G9, G16, G23, G25, G30, G36)

- G3: Handle boundary conditions
- G5: DRY - no duplication
- G16: No obscured intent
- G23: Prefer polymorphism to if/else
- G25: Named constants, not magic numbers
- G30: Functions do one thing
- G36: Law of Demeter (no train wrecks)

## Names (N1-N7)

- N1: Choose descriptive names
- N2: Right abstraction level
- N3: Use standard nomenclature
- N4: Unambiguous names
- N5: Name length matches scope
- N6: No encodings
- N7: Names describe side effects

## Quick Reference Table

| Category | Rule | One-Liner |
|----------|------|-----------|
| **Comments** | C1 | No metadata (use Git) |
| | C3 | No redundant comments |
| | C5 | No commented-out code |
| **Functions** | F1 | Max 3 arguments |
| | F3 | No flag arguments |
| | F4 | Delete dead functions |
| **General** | G5 | DRY—no duplication |
| | G9 | Delete dead code |
| | G16 | No obscured intent |
| | G23 | Polymorphism over if/else |
| | G25 | Named constants, not magic numbers |
| | G30 | Functions do one thing |
| | G36 | Law of Demeter (one dot) |
| **Names** | N1 | Descriptive names |
| | N5 | Name length matches scope |

## Anti-Patterns (Don't → Do)

| Don't | Do |
|----------|-------|
| Comment every line | Delete obvious comments |
| `from x import *` | Explicit imports |
| Magic number `86400` | `SECONDS_PER_DAY = 86400` |
| `process(data, True)` | `process_verbose(data)` |
| Deep nesting | Guard clauses, early returns |
| `obj.a.b.c.value` | `obj.get_value()` |
| 100+ line function | Split by responsibility |

## AI Behavior

When reviewing code, identify violations by rule number (e.g., "G5 violation: duplicated logic").
When fixing or editing code, report what was fixed (e.g., "Fixed: extracted magic number to `SECONDS_PER_DAY` (G25)").
