"""Tests for FuzzyLang's 4-valued logic system."""

import pytest
from src.fuzzylang import TRUE, FALSE, PRO, LOOP, FuzzyState


class TestTrueFalse:
    """Test TRUE and FALSE states."""
    
    def test_true_evaluates_to_true(self):
        assert TRUE.evaluate() is True
    
    def test_false_evaluates_to_false(self):
        assert FALSE.evaluate() is False
    
    def test_true_representation(self):
        assert repr(TRUE) == "TRUE"
    
    def test_false_representation(self):
        assert repr(FALSE) == "FALSE"


class TestPRO:
    """Test PRO (probability) state."""
    
    def test_pro_100_always_true(self):
        """PRO(100) should always evaluate to True."""
        pro = PRO(100)
        for _ in range(100):
            assert pro.evaluate() is True
    
    def test_pro_0_always_false(self):
        """PRO(0) should always evaluate to False."""
        pro = PRO(0)
        for _ in range(100):
            assert pro.evaluate() is False
    
    def test_pro_50_roughly_balanced(self):
        """PRO(50) should be roughly 50/50 over many evaluations."""
        pro = PRO(50)
        true_count = sum(1 for _ in range(1000) if pro.evaluate())
        # Should be between 400 and 600 with high probability
        assert 400 <= true_count <= 600
    
    def test_pro_representation(self):
        assert repr(PRO(60)) == "PRO(60)"
    
    def test_pro_invalid_range(self):
        """PRO should reject values outside 0-100."""
        with pytest.raises(ValueError):
            PRO(-1)
        with pytest.raises(ValueError):
            PRO(101)


class TestLOOP:
    """Test LOOP (temporal oscillation) state."""
    
    def test_loop_representation(self):
        assert repr(LOOP(100)) == "LOOP(100)"
    
    def test_loop_invalid_period(self):
        """LOOP should reject non-positive periods."""
        with pytest.raises(ValueError):
            LOOP(0)
        with pytest.raises(ValueError):
            LOOP(-100)
    
    def test_loop_evaluates_to_bool(self):
        """LOOP should evaluate to a boolean."""
        loop = LOOP(100)
        result = loop.evaluate()
        assert isinstance(result, bool)


class TestAND:
    """Test AND operator (&) with hierarchy: FALSE > LOOP > PRO > TRUE."""
    
    def test_any_and_false_is_false(self):
        """Any & FALSE = FALSE"""
        assert (TRUE & FALSE) == FALSE
        assert (FALSE & TRUE) == FALSE
        assert (PRO(50) & FALSE) == FALSE
        assert (FALSE & PRO(50)) == FALSE
        assert (LOOP(100) & FALSE) == FALSE
        assert (FALSE & LOOP(100)) == FALSE
    
    def test_loop_dominates_in_and(self):
        """Any & LOOP = LOOP"""
        result1 = TRUE & LOOP(100)
        assert result1.kind == "LOOP"
        assert result1.value == 100
        
        result2 = PRO(50) & LOOP(200)
        assert result2.kind == "LOOP"
        assert result2.value == 200
    
    def test_pro_pro_and(self):
        """PRO(n) & PRO(m) = PRO(n*m/100)"""
        result = PRO(50) & PRO(50)
        assert result == PRO(25)  # 50*50/100 = 25
        
        result2 = PRO(80) & PRO(50)
        assert result2 == PRO(40)  # 80*50/100 = 40
    
    def test_pro_and_true(self):
        """PRO & TRUE = PRO"""
        assert (PRO(60) & TRUE) == PRO(60)
        assert (TRUE & PRO(60)) == PRO(60)
    
    def test_true_and_true(self):
        """TRUE & TRUE = TRUE"""
        assert (TRUE & TRUE) == TRUE


class TestOR:
    """Test OR operator (|) with hierarchy: TRUE > LOOP > PRO > FALSE."""
    
    def test_any_or_true_is_true(self):
        """Any | TRUE = TRUE"""
        assert (FALSE | TRUE) == TRUE
        assert (TRUE | FALSE) == TRUE
        assert (PRO(50) | TRUE) == TRUE
        assert (TRUE | PRO(50)) == TRUE
        assert (LOOP(100) | TRUE) == TRUE
        assert (TRUE | LOOP(100)) == TRUE
    
    def test_loop_dominates_in_or(self):
        """Any | LOOP = LOOP (unless TRUE)"""
        result1 = FALSE | LOOP(100)
        assert result1.kind == "LOOP"
        assert result1.value == 100
        
        result2 = PRO(50) | LOOP(200)
        assert result2.kind == "LOOP"
        assert result2.value == 200
    
    def test_pro_pro_or(self):
        """PRO(n) | PRO(m) = PRO(n+m-nm/100)"""
        result = PRO(50) | PRO(50)
        # 50 + 50 - 50*50/100 = 100 - 25 = 75
        assert result == PRO(75)
        
        result2 = PRO(30) | PRO(40)
        # 30 + 40 - 30*40/100 = 70 - 12 = 58
        assert result2 == PRO(58)
    
    def test_pro_or_false(self):
        """PRO | FALSE = PRO"""
        assert (PRO(60) | FALSE) == PRO(60)
        assert (FALSE | PRO(60)) == PRO(60)
    
    def test_false_or_false(self):
        """FALSE | FALSE = FALSE"""
        assert (FALSE | FALSE) == FALSE


class TestNOT:
    """Test NOT operator (~)."""
    
    def test_not_true(self):
        """!TRUE = FALSE"""
        assert (~TRUE) == FALSE
    
    def test_not_false(self):
        """!FALSE = TRUE"""
        assert (~FALSE) == TRUE
    
    def test_not_pro(self):
        """!PRO(n) = PRO(100-n)"""
        assert (~PRO(60)) == PRO(40)
        assert (~PRO(25)) == PRO(75)
        assert (~PRO(0)) == PRO(100)
        assert (~PRO(100)) == PRO(0)
    
    def test_not_pro_50_fixed_point(self):
        """!PRO(50) = PRO(50) - the chaos singularity"""
        assert (~PRO(50)) == PRO(50)
    
    def test_not_loop_entropy_rule(self):
        """!LOOP = PRO(50) - the entropy rule"""
        result = ~LOOP(100)
        assert result.kind == "PRO"
        assert result.value == 50


class TestComplexOperations:
    """Test complex combinations of operations."""
    
    def test_chain_and(self):
        """Test chained AND operations."""
        # TRUE & PRO(70) & FALSE = FALSE
        result = TRUE & PRO(70) & FALSE
        assert result == FALSE
    
    def test_chain_or(self):
        """Test chained OR operations."""
        # FALSE | PRO(60) | TRUE = TRUE
        result = FALSE | PRO(60) | TRUE
        assert result == TRUE
    
    def test_not_loop_and_pro(self):
        """Test ~LOOP & PRO"""
        # ~LOOP = PRO(50), then PRO(50) & PRO(60) = PRO(30)
        result = (~LOOP(100)) & PRO(60)
        assert result == PRO(30)
    
    def test_loop_and_pro_with_true(self):
        """LOOP & PRO & TRUE = LOOP"""
        result = LOOP(100) & PRO(60) & TRUE
        assert result.kind == "LOOP"
        assert result.value == 100


class TestEdgeCases:
    """Test edge cases and error conditions."""
    
    def test_pro_0_is_false_equivalent(self):
        """PRO(0) acts like FALSE in most operations."""
        # PRO(0) & PRO(50) should give PRO(0) effectively
        result = PRO(0) & PRO(50)
        assert result == PRO(0)
    
    def test_pro_100_is_true_equivalent(self):
        """PRO(100) acts like TRUE in most operations."""
        # PRO(100) | PRO(50) should give PRO(100)
        result = PRO(100) | PRO(50)
        assert result == PRO(100)
    
    def test_invalid_state_creation(self):
        """Test that invalid states are rejected."""
        with pytest.raises(ValueError):
            FuzzyState("INVALID")
        
        with pytest.raises(ValueError):
            FuzzyState("TRUE", 50)  # TRUE shouldn't take value
        
        with pytest.raises(ValueError):
            FuzzyState("PRO")  # PRO needs value


class TestXNOR:
    """Test XNOR (equivalence/biconditional) operator."""
    
    def test_true_xnor_true(self):
        """TRUE ↔ TRUE = TRUE"""
        assert TRUE.xnor(TRUE) == TRUE
    
    def test_false_xnor_false(self):
        """FALSE ↔ FALSE = TRUE"""
        assert FALSE.xnor(FALSE) == TRUE
    
    def test_true_xnor_false(self):
        """TRUE ↔ FALSE = FALSE"""
        assert TRUE.xnor(FALSE) == FALSE
    
    def test_false_xnor_true(self):
        """FALSE ↔ TRUE = FALSE"""
        assert FALSE.xnor(TRUE) == FALSE
    
    def test_pro_pro_xnor(self):
        """PRO(n) ↔ PRO(m) = PRO((n*m + (100-n)*(100-m))/100)"""
        # PRO(50) ↔ PRO(50) = PRO(50) - chaos singularity
        result = PRO(50).xnor(PRO(50))
        assert result == PRO(50)
        
        # PRO(60) ↔ PRO(80) = PRO((60*80 + 40*20)/100) = PRO(56)
        result = PRO(60).xnor(PRO(80))
        assert result == PRO(56)
        
        # PRO(100) ↔ PRO(100) = PRO(100) = TRUE equivalent
        result = PRO(100).xnor(PRO(100))
        assert result == PRO(100)
    
    def test_pro_xnor_true(self):
        """PRO(n) ↔ TRUE = PRO(n)"""
        assert PRO(70).xnor(TRUE) == PRO(70)
        assert TRUE.xnor(PRO(70)) == PRO(70)
    
    def test_pro_xnor_false(self):
        """PRO(n) ↔ FALSE = PRO(100-n)"""
        assert PRO(70).xnor(FALSE) == PRO(30)
        assert FALSE.xnor(PRO(70)) == PRO(30)
    
    def test_loop_loop_synchronized(self):
        """LOOP(t) ↔ LOOP(t) created together = TRUE (synchronized)"""
        # Create two LOOPs at the same time (should be synchronized)
        loop_a = LOOP(100)
        loop_b = LOOP(100)
        result = loop_a.xnor(loop_b)
        assert result == TRUE
    
    def test_loop_loop_different_periods(self):
        """LOOP(t) ↔ LOOP(s) with t≠s = PRO(50) (uncertain)"""
        loop_a = LOOP(100)
        loop_b = LOOP(200)
        result = loop_a.xnor(loop_b)
        assert result == PRO(50)
    
    def test_loop_xnor_true(self):
        """LOOP ↔ TRUE = PRO(50) (Entropy Rule extended)"""
        result = LOOP(100).xnor(TRUE)
        assert result == PRO(50)
    
    def test_loop_xnor_false(self):
        """LOOP ↔ FALSE = PRO(50) (Entropy Rule extended)"""
        result = LOOP(100).xnor(FALSE)
        assert result == PRO(50)
    
    def test_loop_xnor_pro(self):
        """LOOP ↔ PRO = PRO(50) (Entropy Rule extended)"""
        result = LOOP(100).xnor(PRO(60))
        assert result == PRO(50)
    
    def test_xnor_function(self):
        """Test xnor() function convenience wrapper."""
        from src.fuzzylang import xnor
        result = xnor(TRUE, TRUE)
        assert result == TRUE
        
        result = xnor(PRO(60), PRO(80))
        assert result == PRO(56)
