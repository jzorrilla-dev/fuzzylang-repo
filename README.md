# FuzzyLang

A fuzzy programming language with 4-valued logic for modeling complex, uncertain, and temporal systems.

## Overview

FuzzyLang extends classical binary logic by introducing two additional logical states that model real-world uncertainty and temporal dynamics:

- **TRUE/FALSE**: Classic atomic certainty states
- **PRO(n)**: Stochastic uncertainty state (probability 0-100%)
- **LOOP(t)**: Temporal oscillation state (cycles every t milliseconds)

## The 4 States

### TRUE / FALSE
Binary certainty states. The foundation of all logic.

### PRO(n) - Stochastic State
```python
from fuzzylang import PRO

# 60% probability of evaluating to True
sensor = PRO(60)
```

Represents probabilistic uncertainty. When evaluated, `PRO(60)` returns `True` approximately 60% of the time and `False` 40% of the time.

### LOOP(t) - Temporal State
```python
from fuzzylang import LOOP

# Oscillates every 70 milliseconds
heartbeat = LOOP(70)
```

Represents rhythmic oscillation between True and False over time. Useful for modeling clocks, heartbeats, periodic checks, or any cyclical behavior.

## Operator Rules

### AND Operator (&)
Hierarchy (strongest to weakest): **FALSE > LOOP > PRO > TRUE**

| A | B | Result |
|---|---|--------|
| Any | FALSE | FALSE |
| Any | LOOP | LOOP |
| PRO | PRO | PRO(n*m/100) |
| PRO | TRUE | PRO |
| TRUE | TRUE | TRUE |

### OR Operator (|)
Hierarchy (strongest to weakest): **TRUE > LOOP > PRO > FALSE**

| A | B | Result |
|---|---|--------|
| Any | TRUE | TRUE |
| Any | LOOP | LOOP |
| PRO | PRO | PRO(n+m-nm/100) |
| PRO | FALSE | PRO |
| FALSE | FALSE | FALSE |

### NOT Operator (~)
| State | Result | Logic |
|-------|--------|-------|
| TRUE | FALSE | Classical inversion |
| FALSE | TRUE | Classical inversion |
| PRO(n) | PRO(100-n) | Probability inversion |
| LOOP(t) | PRO(50) | **Entropy Rule**: Negating time creates maximum uncertainty |

The entropy rule (`!LOOP = PRO(50)`) is one of FuzzyLang's key innovations: negating temporal oscillation collapses into maximum probabilistic uncertainty.

### XNOR Operator (<->)
Equivalence/biconditional - returns TRUE when both states have the same truth value.

| A | B | Result | Logic |
|---|---|--------|-------|
| TRUE | TRUE | TRUE | Both true |
| FALSE | FALSE | TRUE | Both false |
| TRUE | FALSE | FALSE | Different values |
| PRO(n) | PRO(m) | PRO(p) | Probability of agreement: (n*m + (100-n)*(100-m))/100 |
| PRO(n) | TRUE | PRO(n) | Matches TRUE with probability n% |
| PRO(n) | FALSE | PRO(100-n) | Matches FALSE with probability (100-n)% |
| LOOP(t) | LOOP(t) | TRUE | Synchronized (same start time) |
| LOOP(t) | LOOP(s) | PRO(50) | Different periods = maximum uncertainty |
| LOOP | TRUE/FALSE/PRO | PRO(50) | Entropy Rule extended |

Use XNOR to validate sensor agreement, check system coherence, or detect synchronization:
```python
from fuzzylang import xnor

# Two sensors - how often do they agree?
sensor_a = PRO(90)
sensor_b = PRO(75)
agreement = sensor_a.xnor(sensor_b)  # PRO(69) - 69% agreement probability

# Or use the function form
from fuzzylang import xnor
result = xnor(sensor_a, sensor_b)
```

## Quick Start

```python
from fuzzylang import TRUE, FALSE, PRO, LOOP
import time

# Define fuzzy states
radar = PRO(70)        # 70% reliable radar
antenna = LOOP(1000)   # Oscillates every second
fuel = TRUE            # We have fuel

# Create a fuzzy rule
# "Safe to land if we have radar AND antenna AND fuel"
landing_decision = radar & antenna & fuel

# Evaluate in real-time
for i in range(10):
    result = landing_decision.evaluate()
    print(f"Tick {i}: {'✅ LAND' if result else '❌ WAIT'}")
    time.sleep(0.5)
```

## Why FuzzyLang?

### Real-World Applications

1. **Robotics**: Handle noisy sensors natively without complex if/else trees
2. **AI Explainability**: Systems that quantify their own uncertainty
3. **Critical Simulations**: Model systems that fail rhythmically or randomly
4. **Game AI**: Create more human-like, unpredictable NPC behavior
5. **Cybersecurity**: Detect rhythmic attack patterns
6. **Economics & Game Theory**: Model market uncertainty, auctions, and multi-agent decisions

## Examples

### Mars Landing Simulation
```bash
python examples/marte_landing.py
```
Demonstrates sensor fusion with noisy radar (PRO) and oscillating signal (LOOP).

### Auction with Information Asymmetry
```bash
python examples/teoria_juegos_subasta.py
```
3 bidders with different confidence levels compete. Shows how PRO and LOOP affect bidding strategies.

### Algorithmic Trading
```bash
python examples/trading_fuzzy.py
```
Trading strategy using RSI (PRO), volume (PRO), and market cycles (LOOP). Returns 0.5% in demo.

### Neural Networks
```bash
python examples/red_neuronal_fuzzy.py
python examples/uncertainty_quantification.py
```
Probabilistic neurons with dropout (PRO) and oscillating rhythms (LOOP). Implements uncertainty quantification and attention mechanisms.

### Turing Machine Fuzzy
```bash
python examples/turing_fuzzy_halting.py
```
Explores the Halting Problem using LOOP to detect cycles and PRO to express uncertainty about program termination.

### Key Advantages

- **Expressiveness**: Model uncertainty and time as first-class citizens
- **Simplicity**: Complex probabilistic/temporal logic in a few lines
- **Intuitiveness**: Logic that matches how reality actually works

## Examples

### Sensor Validation with XNOR
```bash
python examples/xnor_demonstration.py
```
Demonstrates the equivalence operator for validating redundant sensors, checking system coherence, and detecting clock synchronization.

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
4. **Temporal**: Time is part of the logic itself

## The Genesis

FuzzyLang emerged from a simple question: *Can we create a logic system closer to biological and quantum reality than rigid binary computing?*

The answer is a logic where:
- **PRO(n)** handles statistical uncertainty like a neuron firing probabilistically
- **LOOP(t)** captures rhythmic biological processes like heartbeats
- **NOT** doesn't just invert, but can collapse complex states into uncertainty

## License

MIT License - See LICENSE file for details.

## Contributing

This is an experimental project exploring non-binary computing. Contributions, ideas, and discussions are welcome!
