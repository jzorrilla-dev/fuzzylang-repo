# AGENTS.md - FuzzyLang Development Guide

This file provides guidelines for agents working on the FuzzyLang project.

## Project Overview

FuzzyLang is a fuzzy programming language with 3-valued logic for modeling uncertain systems:
- **TRUE/FALSE**: Classic certainty states
- **PRO(n)**: Stochastic uncertainty (probability 0-100%)

Note: LOOP is temporarily disabled. Can be added later for temporal logic.

## Build & Development Commands

### Setup
```bash
poetry install
poetry shell
```

### Testing
```bash
poetry run pytest
poetry run pytest tests/test_fuzzylang.py
poetry run pytest tests/test_fuzzylang.py::TestTrueFalse::test_true_evaluates_to_true
poetry run pytest -v
poetry run pytest --tb=short
```

### Linting & Formatting
```bash
poetry run ruff check
poetry run ruff format
```

### Running Examples
```bash
python examples/marte_landing.py
python examples/teoria_juegos_subasta.py
python examples/trading_fuzzy.py
```

## Code Style Guidelines

### General
- **Python version**: 3.13+
- **Package structure**: Source in `src/fuzzylang/`, tests in `tests/`
- **Formatter/Linter**: ruff

### Imports
- Standard library first, then third-party, then project
- In tests: `from src.fuzzylang import TRUE, FALSE, PRO, FuzzyState`

### Formatting
- Use ruff format for automatic formatting
- Follow ruff check rules (py313 target)

### Types
- Use type hints: `def foo(x: int, y: Optional[str] = None) -> bool:`

### Naming Conventions
- **Classes**: `PascalCase` (e.g., `FuzzyState`)
- **Functions/Methods**: `snake_case` (e.g., `evaluate()`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `TRUE`, `FALSE`)
- **Variables**: `snake_case` (e.g., `kind`, `value`)

### FuzzyState API

The core class is `FuzzyState` with:
- `kind`: "TRUE", "FALSE", "PRO"
- `value`: int (probability for PRO)
- `evaluate()`: Collapse to boolean
- `__and__` (&), `__or__` (|), `__invert__` (~)
- `xnor(other)`: XNOR operator
- `__eq__`, `__repr__`

### Helper Functions
- `TRUE`: `FuzzyState("TRUE")` constant
- `FALSE`: `FuzzyState("FALSE")` constant
- `PRO(n)`: Create probability state (0-100)
- `xnor(a, b)`: Function form of XNOR

## Key Implementation Rules (3 States)

### AND hierarchy: FALSE > PRO > TRUE
| A | B | Result |
|---|---|--------|
| Any | FALSE | FALSE |
| PRO | PRO | PRO(n*m/100) |
| PRO | TRUE | PRO |
| TRUE | TRUE | TRUE |

### OR hierarchy: TRUE > PRO > FALSE
| A | B | Result |
|---|---|--------|
| Any | TRUE | TRUE |
| PRO | PRO | PRO(n+m-nm/100) |
| PRO | FALSE | PRO |
| FALSE | FALSE | FALSE |

### NOT rules
| State | Result |
|-------|--------|
| TRUE | FALSE |
| FALSE | TRUE |
| PRO(n) | PRO(100-n) |

### XNOR rules
- TRUE ↔ TRUE = TRUE
- FALSE ↔ FALSE = TRUE
- TRUE ↔ FALSE = FALSE
- PRO(n) ↔ PRO(m) = PRO((n*m + (100-n)*(100-m))/100)

## File Organization

```
fuzzylang/
├── src/fuzzylang/
│   ├── __init__.py      # FuzzyState class
│   └── fuzzylang.lark   # Grammar (3 states)
├── tests/
│   └── test_fuzzylang.py
├── examples/
├── pyproject.toml
└── README.md
```

## Common Tasks

### Adding a new operator
1. Implement method on `FuzzyState`
2. Add tests
3. Update documentation

## Notes for Agents

- LOOP is temporarily disabled (can be added later)
- The 3-valued logic (TRUE/FALSE/PRO) is simpler - be careful when modifying operator rules
- When ready to re-add LOOP, refer to git history for previous implementation
