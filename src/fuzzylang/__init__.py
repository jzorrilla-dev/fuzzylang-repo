"""FuzzyLang - A fuzzy programming language with 4-valued logic."""

import random
import time
from typing import Optional, Union

__version__ = "0.1.0"


class FuzzyState:
    """
    A logical state in FuzzyLang's 4-valued logic system.
    
    States:
    - TRUE/FALSE: Atomic certainty states
    - PRO(n): Stochastic state with probability n% (0-100)
    - LOOP(t): Temporal state oscillating every t milliseconds
    """
    
    def __init__(self, kind: str, value: Optional[int] = None):
        """
        Initialize a fuzzy state.
        
        Args:
            kind: One of "TRUE", "FALSE", "PRO", "LOOP"
            value: For PRO: probability 0-100, for LOOP: period in milliseconds
        """
        if kind not in ("TRUE", "FALSE", "PRO", "LOOP"):
            raise ValueError(f"Invalid kind: {kind}. Must be TRUE, FALSE, PRO, or LOOP")
        
        if kind == "PRO":
            if value is None or not (0 <= value <= 100):
                raise ValueError("PRO requires value between 0 and 100")
        elif kind == "LOOP":
            if value is None or value <= 0:
                raise ValueError("LOOP requires positive value in milliseconds")
        elif kind in ("TRUE", "FALSE"):
            if value is not None:
                raise ValueError("TRUE/FALSE do not take a value")
        
        self.kind = kind
        self.value = value
        
        # Track creation time for LOOP to detect synchronization
        if kind == "LOOP":
            self.start_time = int(time.time() * 1000)
    
    def evaluate(self) -> bool:
        """
        Collapse the fuzzy state to a boolean value.
        
        For PRO: Returns True with probability n%
        For LOOP: Returns True/False based on current time oscillation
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
        elif self.kind == "LOOP":
            # Convert to milliseconds and check oscillation
            assert self.value is not None, "LOOP value should not be None"
            current_ms = int(time.time() * 1000)
            cycle = (current_ms // self.value) % 2
            return cycle == 0
        else:
            raise RuntimeError(f"Unknown kind: {self.kind}")
    
    def __and__(self, other: 'FuzzyState') -> 'FuzzyState':
        """
        AND operator with hierarchy: FALSE > LOOP > PRO > TRUE
        
        Rules:
        - Any & FALSE = FALSE
        - Any & LOOP = LOOP
        - PRO & PRO = PRO(n*m/100)
        - PRO & TRUE = PRO
        - TRUE & TRUE = TRUE
        """
        if not isinstance(other, FuzzyState):
            return NotImplemented
        
        # FALSE annihilates everything
        if self.kind == "FALSE" or other.kind == "FALSE":
            return FuzzyState("FALSE")
        
        # LOOP dominates
        if self.kind == "LOOP" or other.kind == "LOOP":
            # Get LOOP period (use self's if available, otherwise other's)
            period = self.value if self.kind == "LOOP" else other.value
            return FuzzyState("LOOP", period)
        
        # Both are PRO or one is PRO
        if self.kind == "PRO" and other.kind == "PRO":
            # Joint probability: P(A and B) = P(A) * P(B)
            assert self.value is not None and other.value is not None
            new_prob = (self.value * other.value) // 100
            return FuzzyState("PRO", new_prob)
        
        if self.kind == "PRO":
            assert self.value is not None
            return FuzzyState("PRO", self.value)
        if other.kind == "PRO":
            assert other.value is not None
            return FuzzyState("PRO", other.value)
        
        # Both TRUE
        return FuzzyState("TRUE")
    
    def __or__(self, other: 'FuzzyState') -> 'FuzzyState':
        """
        OR operator with hierarchy: TRUE > LOOP > PRO > FALSE
        
        Rules:
        - Any | TRUE = TRUE
        - Any | LOOP = LOOP
        - PRO | PRO = PRO(n+m-nm/100)
        - PRO | FALSE = PRO
        - FALSE | FALSE = FALSE
        """
        if not isinstance(other, FuzzyState):
            return NotImplemented
        
        # TRUE dominates everything
        if self.kind == "TRUE" or other.kind == "TRUE":
            return FuzzyState("TRUE")
        
        # LOOP dominates (after TRUE)
        if self.kind == "LOOP" or other.kind == "LOOP":
            period = self.value if self.kind == "LOOP" else other.value
            return FuzzyState("LOOP", period)
        
        # Both are PRO or one is PRO
        if self.kind == "PRO" and other.kind == "PRO":
            # Disjunctive probability: P(A or B) = P(A) + P(B) - P(A)*P(B)
            assert self.value is not None and other.value is not None
            new_prob = self.value + other.value - (self.value * other.value) // 100
            # Clamp to 0-100
            new_prob = max(0, min(100, new_prob))
            return FuzzyState("PRO", new_prob)
        
        if self.kind == "PRO":
            assert self.value is not None
            return FuzzyState("PRO", self.value)
        if other.kind == "PRO":
            assert other.value is not None
            return FuzzyState("PRO", other.value)
        
        # Both FALSE
        return FuzzyState("FALSE")
    
    def __invert__(self) -> 'FuzzyState':
        """
        NOT operator.
        
        Rules:
        - !TRUE = FALSE
        - !FALSE = TRUE
        - !PRO(n) = PRO(100-n)
        - !LOOP = PRO(50)  [Entropy Rule: negating time creates maximum uncertainty]
        """
        if self.kind == "TRUE":
            return FuzzyState("FALSE")
        elif self.kind == "FALSE":
            return FuzzyState("TRUE")
        elif self.kind == "PRO":
            assert self.value is not None
            return FuzzyState("PRO", 100 - self.value)
        elif self.kind == "LOOP":
            # Entropy Rule: Negating oscillation creates maximum uncertainty
            return FuzzyState("PRO", 50)
        else:
            raise RuntimeError(f"Unknown kind: {self.kind}")
    
    def xnor(self, other: 'FuzzyState') -> 'FuzzyState':
        """
        XNOR (equivalence/biconditional) operator.
        
        Returns TRUE when both states have the same truth value.
        Hierarchy: LOOP > PRO > TRUE/FALSE
        
        Rules:
        - TRUE ↔ TRUE = TRUE
        - FALSE ↔ FALSE = TRUE
        - TRUE ↔ FALSE = FALSE
        - FALSE ↔ TRUE = FALSE
        - PRO(n) ↔ PRO(m) = PRO((n*m + (100-n)*(100-m)) // 100)
        - PRO(n) ↔ TRUE = PRO(n)
        - PRO(n) ↔ FALSE = PRO(100-n)
        - LOOP(t) ↔ LOOP(t) with same start_time = TRUE (synchronized)
        - LOOP(t) ↔ LOOP(s) with different periods = PRO(50) (uncertain)
        - LOOP ↔ TRUE/FALSE/PRO = PRO(50) (Entropy Rule extended)
        """
        if not isinstance(other, FuzzyState):
            return NotImplemented
        
        # Handle TRUE/FALSE combinations first
        if self.kind in ("TRUE", "FALSE") and other.kind in ("TRUE", "FALSE"):
            # XNOR is TRUE when both are equal
            return FuzzyState("TRUE") if self.kind == other.kind else FuzzyState("FALSE")
        
        # PRO combinations
        if self.kind == "PRO" and other.kind == "PRO":
            # P(both same) = P(A∧B) + P(¬A∧¬B)
            # Assuming independence: = n*m/100 + (100-n)*(100-m)/100
            assert self.value is not None and other.value is not None
            both_true = (self.value * other.value) // 100
            both_false = ((100 - self.value) * (100 - other.value)) // 100
            new_prob = both_true + both_false
            return FuzzyState("PRO", max(0, min(100, new_prob)))
        
        if self.kind == "PRO" and other.kind == "TRUE":
            assert self.value is not None
            return FuzzyState("PRO", self.value)
        
        if self.kind == "PRO" and other.kind == "FALSE":
            assert self.value is not None
            return FuzzyState("PRO", 100 - self.value)
        
        if self.kind == "TRUE" and other.kind == "PRO":
            assert other.value is not None
            return FuzzyState("PRO", other.value)
        
        if self.kind == "FALSE" and other.kind == "PRO":
            assert other.value is not None
            return FuzzyState("PRO", 100 - other.value)
        
        # LOOP combinations
        if self.kind == "LOOP" and other.kind == "LOOP":
            # Check if same period and synchronized
            if self.value == other.value:
                # Same period - check if synchronized (same start time within 2ms tolerance)
                time_diff = abs(self.start_time - other.start_time)
                if time_diff <= 2:  # 2ms tolerance for "same time" creation
                    return FuzzyState("TRUE")
                else:
                    # Different start times = unknown phase relationship = maximum uncertainty
                    return FuzzyState("PRO", 50)
            else:
                # Different periods = maximum uncertainty
                return FuzzyState("PRO", 50)
        
        # LOOP with anything else (TRUE, FALSE, PRO) = Entropy Rule
        if self.kind == "LOOP" or other.kind == "LOOP":
            return FuzzyState("PRO", 50)
        
        # Should not reach here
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


# Predefined constants for convenience
TRUE = FuzzyState("TRUE")
FALSE = FuzzyState("FALSE")


def PRO(n: int) -> FuzzyState:
    """Create a PRO (probability) state."""
    return FuzzyState("PRO", n)


def LOOP(t: int) -> FuzzyState:
    """Create a LOOP (temporal oscillation) state."""
    return FuzzyState("LOOP", t)


def xnor(a: FuzzyState, b: FuzzyState) -> FuzzyState:
    """
    XNOR (equivalence/biconditional) operator as a function.
    
    Convenience function equivalent to a.xnor(b).
    
    Args:
        a: First fuzzy state
        b: Second fuzzy state
    
    Returns:
        FuzzyState: Result of XNOR operation
    
    Example:
        >>> xnor(PRO(60), PRO(80))
        PRO(56)
    """
    return a.xnor(b)
