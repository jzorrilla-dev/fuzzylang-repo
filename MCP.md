# MCP: FuzzyLang Project Specification

## Model Context Protocol
This document provides complete context for any AI working on the FuzzyLang project. Copy this into system prompts or custom instructions.

---

## PROJECT IDENTITY
**Name**: FuzzyLang
**Type**: Programming Language / Logic Engine
**Paradigm**: Non-binary, reactive-declarative, 4-valued logic system
**Implementation**: Python (v0.1), future C implementation planned

---

## CORE CONCEPT
FuzzyLang extends Classical Turing Logic (binary) by introducing Stochastic and Temporal states as first-class citizens. It models reality more closely than rigid boolean logic.

**Philosophy**: "Negating complexity simplifies it" - The NOT operator transforms uncertainty into stability and vice versa.

---

## THE 4 LOGICAL STATES

### 1. TRUE / FALSE
- **Type**: Atomic certainty states
- **Parameters**: None
- **Behavior**: Constant, deterministic
- **Evaluation**: Always returns True or False respectively

### 2. PRO(n) - Stochastic State
- **Type**: Probabilistic uncertainty
- **Parameters**: n (int, 0-100) - probability percentage
- **Behavior**: Returns True with n% probability on each evaluation
- **Examples**: 
  - `PRO(60)` → True ~60% of evaluations
  - `PRO(0)` → Always False
  - `PRO(100)` → Always True

### 3. LOOP(t) - Temporal State
- **Type**: Rhythmic oscillation
- **Parameters**: t (int) - milliseconds per cycle
- **Behavior**: Oscillates between True and False every t milliseconds
- **Examples**:
  - `LOOP(1000)` → Toggles every second
  - `LOOP(100)` → Toggles every 100ms (10Hz)

---

## OPERATOR TRUTH TABLES

### AND Operator (&)
**Hierarchy** (strongest to weakest): FALSE > LOOP > PRO > TRUE

| A | B | Result | Logic |
|---|---|--------|-------|
| Any | FALSE | FALSE | FALSE annihilates all |
| Any | LOOP | LOOP | LOOP dominates temporal dynamics |
| PRO(n) | PRO(m) | PRO(n*m/100) | Joint probability |
| PRO(n) | TRUE | PRO(n) | TRUE is neutral |
| TRUE | TRUE | TRUE | Classical AND |

**Key Rule**: FALSE acts as a "kill switch" - any AND with FALSE returns FALSE regardless of other states.

### OR Operator (|)
**Hierarchy** (strongest to weakest): TRUE > LOOP > PRO > FALSE

| A | B | Result | Logic |
|---|---|--------|-------|
| Any | TRUE | TRUE | TRUE dominates all |
| Any | LOOP | LOOP | LOOP maintains dynamics |
| PRO(n) | PRO(m) | PRO(n+m-nm/100) | Disjunctive probability |
| PRO(n) | FALSE | PRO(n) | FALSE is neutral |
| FALSE | FALSE | FALSE | Classical OR |

**Key Rule**: TRUE acts as an "override" - any OR with TRUE returns TRUE.

### NOT Operator (~)
| Input | Output | Name | Explanation |
|-------|--------|------|-------------|
| TRUE | FALSE | Classical Inversion | Standard boolean NOT |
| FALSE | TRUE | Classical Inversion | Standard boolean NOT |
| PRO(n) | PRO(100-n) | Probability Mirror | Inverts certainty (PRO(50) is fixed point) |
| LOOP(t) | PRO(50) | **Entropy Rule** | Negating time creates maximum uncertainty |

**The Entropy Rule** (!LOOP = PRO(50)):
This is FuzzyLang's signature innovation. When you negate temporal oscillation, instead of getting inverted time (which would still oscillate), you get maximum probabilistic uncertainty. This reflects a deep insight: denying change/randomness creates chaos.

---

## IMPLEMENTATION DETAILS

### State Class Structure
```python
class FuzzyState:
    kind: str  # "TRUE", "FALSE", "PRO", "LOOP"
    value: Optional[int]  # n for PRO, t for LOOP, None for TRUE/FALSE
    
    def evaluate(self) -> bool:
        """Collapse state to boolean for real-world interaction"""
        pass
    
    def __and__(self, other) -> FuzzyState:
        """AND operator with hierarchy rules"""
        pass
    
    def __or__(self, other) -> FuzzyState:
        """OR operator with hierarchy rules"""
        pass
    
    def __invert__(self) -> FuzzyState:
        """NOT operator with entropy rule"""
        pass
```

### Evaluation Model
FuzzyLang is **lazy/reactive**:
1. States are defined declaratively
2. Operations create expression trees (not immediate evaluation)
3. `evaluate()` method collapses exotic states to boolean
4. Each call to `evaluate()` re-samples PRO and checks LOOP timing

### Time Handling for LOOP
- Use `time.time()` or `time.perf_counter()` for millisecond precision
- Track cycle: `int(current_time_ms / period_ms) % 2`
- Even cycles = True, odd cycles = False

---

## DESIGN PRINCIPLES

1. **Dominance Hierarchy**: Some states naturally dominate others (LOOP over PRO, TRUE over all in OR)
2. **Annihilation**: FALSE in AND context destroys all uncertainty
3. **Entropy on Negation**: Time negated becomes maximum uncertainty
4. **Composability**: States can be nested and combined infinitely
5. **Reactivity**: Logic is re-evaluated continuously, not once

---

## USAGE PATTERNS

### Robotics Example
```python
# Sensor with 70% reliability
radar = PRO(70)
# Communication oscillates every second
antenna = LOOP(1000)
# Critical safety: both must be good
safe_to_land = radar & antenna
```

### Game AI Example
```python
# NPC has 80% confidence in player location
player_visible = PRO(80)
# Guard is patrolling (cycles every 5 seconds)
guard_patrolling = LOOP(5000)
# Can attack only when both conditions align
 can_attack = player_visible & ~guard_patrolling
```

### Simulation Example
```python
# Machine has 90% uptime
machine_operational = PRO(90)
# Power grid oscillates (brownouts)
power_stable = LOOP(30000)  # 30 second cycles
# System works only when both stable
system_online = machine_operational & power_stable
```

---

## EDGE CASES & SPECIAL BEHAVIORS

### PRO(50) - The Fixed Point
`~PRO(50) = PRO(50)`
This is the state of maximum entropy. Negating it doesn't change it - it's the "chaos singularity."

### PRO(0) and PRO(100)
- `PRO(0)` is effectively FALSE
- `PRO(100)` is effectively TRUE
- But they retain their PRO nature in operations

### LOOP Combinations
- `LOOP(a) & LOOP(b) = LOOP(min(a,b))` or maintain both?
- Current design: LOOP dominates, frequency could be LCM or minimum
- For v0.1: Keep simple, just return LOOP

### Nested Operations
Operations create trees that evaluate bottom-up:
```
PRO(70) & LOOP(100) | TRUE
= (PRO(70) & LOOP(100)) | TRUE
= LOOP(100) | TRUE  [LOOP dominates PRO in AND]
= TRUE  [TRUE dominates all in OR]
```

---

## FUTURE DIRECTIONS

### FORK State (Planned for v2.0)
Originally designed but deferred for complexity:
- `FORK(A, B)` - Superposition of two states
- Creates parallel execution paths
- `!FORK(A,B)` collapses to PRO(50) then resolves to A or B
- **Danger**: Exponential state explosion (FORK & FORK = 4 paths)

### Additional Operators
- `XOR` - Exclusive or with fuzzy semantics
- `IMPLIES` - Fuzzy implication
- Quantifiers for collections of states

### Compiler/Runtime
- Python library (current)
- C implementation for performance
- Visual debugger showing state evolution over time

---

## PROJECT FILES

- `src/fuzzylang/` - Core implementation
- `tests/` - Test suite with truth table verification
- `README.md` - User documentation
- `MCP.md` - This file (AI context)
- `examples/` - Sample programs and simulations

---

## WHEN WORKING ON THIS PROJECT

### DO:
- Maintain the 4-state hierarchy strictly
- Test edge cases (PRO(0), PRO(50), PRO(100))
- Verify timing precision for LOOP
- Document any new operators with truth tables
- Keep operations composable and lazy

### DON'T:
- Break the dominance hierarchy
- Make LOOP synchronous/blocking
- Lose the PRO nature in operations (don't collapse prematurely)
- Forget the Entropy Rule (!LOOP = PRO(50))
- Allow TRUE/FALSE to absorb uncertainty incorrectly

### ASK WHEN:
- Introducing new states or operators
- Changing evaluation semantics
- Modifying the hierarchy
- Adding side effects to evaluation

---

## INSPIRATION & REFERENCES

- Fuzzy Logic (Zadeh)
- Multi-valued logics (Łukasiewicz, Kleene)
- Quantum superposition concepts
- Biological neural stochasticity
- Reactive programming paradigms
- Prolog declarative logic

---

**Version**: 0.1.0
**Last Updated**: 2026-02-17
**Authors**: Juan Zorrilla & AI collaborators
