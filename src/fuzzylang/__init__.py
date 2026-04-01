"""FuzzyLang - A fuzzy programming language with 3-valued logic (TRUE, FALSE, PRO)."""

import random
from typing import Optional

__version__ = "0.2.0"


class FuzzyState:
    """
    A logical state in FuzzyLang's 3-valued logic system.
    
    States:
    - TRUE: Certainty true
    - FALSE: Certainty false
    - PRO(n): Stochastic state with probability n% (0-100)
    """
    
    def __init__(self, kind: str, value: Optional[int] = None):
        """
        Initialize a fuzzy state.
        
        Args:
            kind: One of "TRUE", "FALSE", "PRO"
            value: For PRO: probability 0-100
        """
        if kind not in ("TRUE", "FALSE", "PRO"):
            raise ValueError(f"Invalid kind: {kind}. Must be TRUE, FALSE, or PRO")
        
        if kind == "PRO":
            if value is None or not (0 <= value <= 100):
                raise ValueError("PRO requires value between 0 and 100")
        elif kind in ("TRUE", "FALSE"):
            if value is not None:
                raise ValueError("TRUE/FALSE do not take a value")
        
        self.kind = kind
        self.value = value
    
    def evaluate(self) -> bool:
        """
        Collapse the fuzzy state to a boolean value.
        
        For PRO: Returns True with probability n%
        For TRUE/FALSE: Returns the constant value
        
        Returns:
            bool: The evaluated boolean value
        """
        if self.kind == "TRUE":
            return True
        elif self.kind == "FALSE":
            return False
        elif self.kind == "PRO":
            assert self.value is not None, "PRO value should not be None"
            return random.randint(1, 100) <= self.value
        else:
            raise RuntimeError(f"Unknown kind: {self.kind}")
    
    def __and__(self, other: 'FuzzyState') -> 'FuzzyState':
        """
        AND operator with hierarchy: FALSE > PRO > TRUE
        
        Rules:
        - Any & FALSE = FALSE
        - PRO & PRO = PRO(n*m/100)
        - PRO & TRUE = PRO
        - TRUE & TRUE = TRUE
        """
        if not isinstance(other, FuzzyState):
            return NotImplemented
        
        if self.kind == "FALSE" or other.kind == "FALSE":
            return FuzzyState("FALSE")
        
        if self.kind == "PRO" and other.kind == "PRO":
            assert self.value is not None and other.value is not None
            new_prob = (self.value * other.value) // 100
            return FuzzyState("PRO", new_prob)
        
        if self.kind == "PRO":
            return FuzzyState("PRO", self.value)
        if other.kind == "PRO":
            return FuzzyState("PRO", other.value)
        
        return FuzzyState("TRUE")
    
    def __or__(self, other: 'FuzzyState') -> 'FuzzyState':
        """
        OR operator with hierarchy: TRUE > PRO > FALSE
        
        Rules:
        - Any | TRUE = TRUE
        - PRO | PRO = PRO(n+m-nm/100)
        - PRO | FALSE = PRO
        - FALSE | FALSE = FALSE
        """
        if not isinstance(other, FuzzyState):
            return NotImplemented
        
        if self.kind == "TRUE" or other.kind == "TRUE":
            return FuzzyState("TRUE")
        
        if self.kind == "PRO" and other.kind == "PRO":
            assert self.value is not None and other.value is not None
            new_prob = self.value + other.value - (self.value * other.value) // 100
            new_prob = max(0, min(100, new_prob))
            return FuzzyState("PRO", new_prob)
        
        if self.kind == "PRO":
            return FuzzyState("PRO", self.value)
        if other.kind == "PRO":
            return FuzzyState("PRO", other.value)
        
        return FuzzyState("FALSE")
    
    def __invert__(self) -> 'FuzzyState':
        """
        NOT operator.
        
        Rules:
        - !TRUE = FALSE
        - !FALSE = TRUE
        - !PRO(n) = PRO(100-n)
        """
        if self.kind == "TRUE":
            return FuzzyState("FALSE")
        elif self.kind == "FALSE":
            return FuzzyState("TRUE")
        elif self.kind == "PRO":
            assert self.value is not None
            return FuzzyState("PRO", 100 - self.value)
        else:
            raise RuntimeError(f"Unknown kind: {self.kind}")
    
    def xnor(self, other: 'FuzzyState') -> 'FuzzyState':
        """
        XNOR (equivalence/biconditional) operator.
        
        Returns TRUE when both states have the same truth value.
        
        Rules:
        - TRUE ↔ TRUE = TRUE
        - FALSE ↔ FALSE = TRUE
        - TRUE ↔ FALSE = FALSE
        - FALSE ↔ TRUE = FALSE
        - PRO(n) ↔ PRO(m) = PRO((n*m + (100-n)*(100-m)) // 100)
        - PRO(n) ↔ TRUE = PRO(n)
        - PRO(n) ↔ FALSE = PRO(100-n)
        """
        if not isinstance(other, FuzzyState):
            return NotImplemented
        
        if self.kind in ("TRUE", "FALSE") and other.kind in ("TRUE", "FALSE"):
            return FuzzyState("TRUE") if self.kind == other.kind else FuzzyState("FALSE")
        
        if self.kind == "PRO" and other.kind == "PRO":
            assert self.value is not None and other.value is not None
            both_true = (self.value * other.value) // 100
            both_false = ((100 - self.value) * (100 - other.value)) // 100
            new_prob = both_true + both_false
            return FuzzyState("PRO", max(0, min(100, new_prob)))
        
        if self.kind == "PRO" and other.kind == "TRUE":
            return FuzzyState("PRO", self.value)
        
        if self.kind == "PRO" and other.kind == "FALSE":
            return FuzzyState("PRO", 100 - self.value)
        
        if self.kind == "TRUE" and other.kind == "PRO":
            return FuzzyState("PRO", other.value)
        
        if self.kind == "FALSE" and other.kind == "PRO":
            return FuzzyState("PRO", 100 - other.value)
        
        raise RuntimeError(f"Unhandled XNOR case: {self.kind} ↔ {other.kind}")
    
    def __repr__(self) -> str:
        """String representation of the state."""
        if self.value is not None:
            return f"{self.kind}({self.value})"
        return self.kind
    
    def __eq__(self, other: object) -> bool:
        """Check equality of two fuzzy states."""
        if not isinstance(other, FuzzyState):
            return NotImplemented
        return self.kind == other.kind and self.value == other.value


TRUE = FuzzyState("TRUE")
FALSE = FuzzyState("FALSE")


def PRO(n: int) -> FuzzyState:
    """Create a PRO (probability) state."""
    return FuzzyState("PRO", n)


def xnor(a: FuzzyState, b: FuzzyState) -> FuzzyState:
    """XNOR as a function."""
    return a.xnor(b)
