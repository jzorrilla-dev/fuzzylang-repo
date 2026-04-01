# FuzzyLang

A fuzzy programming language with 3-valued logic for modeling uncertain systems.

## Overview

FuzzyLang extends classical binary logic by introducing probabilistic uncertainty as a first-class citizen:

- **TRUE/FALSE**: Classic atomic certainty states
- **PRO(n)**: Stochastic uncertainty state (probability 0-100%)

> **Nota sobre el diseño**: Temporalmente el lenguaje usa 3 estados. En el futuro se implementarán estados adicionales como LOOP (oscilación temporal) y FORK (bifurcación), pero por ahora el enfoque está en el motor de inferencia con PRO.

## The 3 States

### TRUE / FALSE
Binary certainty states. The foundation of all logic.

### PRO(n) - Stochastic State
```python
from fuzzylang import PRO

# 60% probability of evaluating to True
sensor = PRO(60)
```

Represents probabilistic uncertainty. When evaluated, `PRO(60)` returns `True` approximately 60% of the time and `False` 40% of the time.

## Operator Rules

### AND Operator (&)
Hierarchy (strongest to weakest): **FALSE > PRO > TRUE**

| A | B | Result |
|---|---|--------|
| Any | FALSE | FALSE |
| PRO | PRO | PRO(n*m/100) |
| PRO | TRUE | PRO |
| TRUE | TRUE | TRUE |

### OR Operator (|)
Hierarchy (strongest to weakest): **TRUE > PRO > FALSE**

| A | B | Result |
|---|---|--------|
| Any | TRUE | TRUE |
| PRO | PRO | PRO(n+m-nm/100) |
| PRO | FALSE | PRO |
| FALSE | FALSE | FALSE |

### NOT Operator (~)
| State | Result | Logic |
|-------|--------|-------|
| TRUE | FALSE | Classical inversion |
| FALSE | TRUE | Classical inversion |
| PRO(n) | PRO(100-n) | Probability inversion |

### XNOR Operator
Equivalence/biconditional - returns TRUE when both states have the same truth value.

| A | B | Result | Logic |
|---|---|--------|-------|
| TRUE | TRUE | TRUE | Both true |
| FALSE | FALSE | TRUE | Both false |
| TRUE | FALSE | FALSE | Different values |
| PRO(n) | PRO(m) | PRO(p) | Probability of agreement: (n*m + (100-n)*(100-m))/100 |
| PRO(n) | TRUE | PRO(n) | Matches TRUE with probability n% |
| PRO(n) | FALSE | PRO(100-n) | Matches FALSE with probability (100-n)% |

## Quick Start

```python
from fuzzylang import TRUE, FALSE, PRO

# Define fuzzy states
radar = PRO(70)    # 70% reliable radar
fuel = TRUE        # We have fuel

# Create a fuzzy rule
# "Safe to land if we have radar AND fuel"
landing_decision = radar & fuel

# Evaluate (returns True 70% of the time)
result = landing_decision.evaluate()
print(f"Landing: {'SUCCESS' if result else 'WAIT'}")
```

## Why FuzzyLang?

### Real-World Applications

1. **Robotics**: Handle noisy sensors natively without complex if/else trees
2. **AI Explainability**: Systems that quantify their own uncertainty
3. **Critical Simulations**: Model systems that fail randomly
4. **Game AI**: Create more human-like, unpredictable NPC behavior
5. **Economics & Game Theory**: Model market uncertainty, auctions, and multi-agent decisions

## Installation

```bash
# Using poetry (recommended)
cd fuzzylang
poetry install

# Activate virtual environment
poetry shell
```

## Development

```bash
# Run tests
poetry run pytest

# Run linter
poetry run ruff check

# Format code
poetry run ruff format
```

## Architecture

FuzzyLang is built as a reactive-declarative system:

1. **Declarative**: Define states and rules, not step-by-step algorithms
2. **Reactive**: States are re-evaluated dynamically as conditions change
3. **Probabilistic**: Native handling of uncertainty

## Future States (Planned)

The following states are planned for future versions:

### LOOP(t) - Temporal State
Will represent rhythmic oscillation between True and False over time (cycles every t milliseconds). Useful for modeling clocks, heartbeats, periodic checks, or any cyclical behavior.

### FORK - Bifurcation State
Will represent states that can branch into multiple paths, useful for exploring multiple possibilities simultaneously.

## The Genesis

FuzzyLang emerged from a simple question: *Can we create a logic system closer to biological and quantum reality than rigid binary computing?*

The answer is a logic where **PRO(n)** handles statistical uncertainty like a neuron firing probabilistically. The current 3-state design focuses on making the inference engine simple and robust before adding temporal features.

## License

MIT License - See LICENSE file for details.

## Contributing

This is an experimental project exploring non-binary computing. Contributions, ideas, and discussions are welcome!
