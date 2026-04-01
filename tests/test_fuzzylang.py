"""Tests for FuzzyLang's 3-valued logic system."""

import pytest
from src.fuzzylang import TRUE, FALSE, PRO, FuzzyState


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
        pro = PRO(100)
        for _ in range(100):
            assert pro.evaluate() is True
    
    def test_pro_0_always_false(self):
        pro = PRO(0)
        for _ in range(100):
            assert pro.evaluate() is False
    
    def test_pro_50_roughly_balanced(self):
        pro = PRO(50)
        true_count = sum(1 for _ in range(1000) if pro.evaluate())
        assert 400 <= true_count <= 600
    
    def test_pro_representation(self):
        assert repr(PRO(60)) == "PRO(60)"
    
    def test_pro_invalid_range(self):
        with pytest.raises(ValueError):
            PRO(-1)
        with pytest.raises(ValueError):
            PRO(101)


class TestAND:
    """Test AND operator (&) with hierarchy: FALSE > PRO > TRUE."""
    
    def test_any_and_false_is_false(self):
        assert (TRUE & FALSE) == FALSE
        assert (FALSE & TRUE) == FALSE
        assert (PRO(50) & FALSE) == FALSE
        assert (FALSE & PRO(50)) == FALSE
    
    def test_pro_pro_and(self):
        result = PRO(50) & PRO(50)
        assert result == PRO(25)
        
        result2 = PRO(80) & PRO(50)
        assert result2 == PRO(40)
    
    def test_pro_and_true(self):
        assert (PRO(60) & TRUE) == PRO(60)
        assert (TRUE & PRO(60)) == PRO(60)
    
    def test_true_and_true(self):
        assert (TRUE & TRUE) == TRUE


class TestOR:
    """Test OR operator (|) with hierarchy: TRUE > PRO > FALSE."""
    
    def test_any_or_true_is_true(self):
        assert (FALSE | TRUE) == TRUE
        assert (TRUE | FALSE) == TRUE
        assert (PRO(50) | TRUE) == TRUE
        assert (TRUE | PRO(50)) == TRUE
    
    def test_pro_pro_or(self):
        result = PRO(50) | PRO(50)
        assert result == PRO(75)
        
        result2 = PRO(30) | PRO(40)
        assert result2 == PRO(58)
    
    def test_pro_or_false(self):
        assert (PRO(60) | FALSE) == PRO(60)
        assert (FALSE | PRO(60)) == PRO(60)
    
    def test_false_or_false(self):
        assert (FALSE | FALSE) == FALSE


class TestNOT:
    """Test NOT operator (~)."""
    
    def test_not_true(self):
        assert (~TRUE) == FALSE
    
    def test_not_false(self):
        assert (~FALSE) == TRUE
    
    def test_not_pro(self):
        assert (~PRO(60)) == PRO(40)
        assert (~PRO(25)) == PRO(75)
        assert (~PRO(0)) == PRO(100)
        assert (~PRO(100)) == PRO(0)
    
    def test_not_pro_50_fixed_point(self):
        assert (~PRO(50)) == PRO(50)


class TestComplexOperations:
    """Test complex combinations of operations."""
    
    def test_chain_and(self):
        result = TRUE & PRO(70) & FALSE
        assert result == FALSE
    
    def test_chain_or(self):
        result = FALSE | PRO(60) | TRUE
        assert result == TRUE
    
    def test_not_pro_and_pro(self):
        result = (~PRO(60)) & PRO(40)
        assert result == PRO(16)


class TestEdgeCases:
    """Test edge cases and error conditions."""
    
    def test_pro_0_is_false_equivalent(self):
        result = PRO(0) & PRO(50)
        assert result == PRO(0)
    
    def test_pro_100_is_true_equivalent(self):
        result = PRO(100) | PRO(50)
        assert result == PRO(100)
    
    def test_invalid_state_creation(self):
        with pytest.raises(ValueError):
            FuzzyState("INVALID")
        
        with pytest.raises(ValueError):
            FuzzyState("TRUE", 50)
        
        with pytest.raises(ValueError):
            FuzzyState("PRO")


class TestXNOR:
    """Test XNOR (equivalence/biconditional) operator."""
    
    def test_true_xnor_true(self):
        assert TRUE.xnor(TRUE) == TRUE
    
    def test_false_xnor_false(self):
        assert FALSE.xnor(FALSE) == TRUE
    
    def test_true_xnor_false(self):
        assert TRUE.xnor(FALSE) == FALSE
    
    def test_false_xnor_true(self):
        assert FALSE.xnor(TRUE) == FALSE
    
    def test_pro_pro_xnor(self):
        result = PRO(50).xnor(PRO(50))
        assert result == PRO(50)
        
        result = PRO(60).xnor(PRO(80))
        assert result == PRO(56)
        
        result = PRO(100).xnor(PRO(100))
        assert result == PRO(100)
    
    def test_pro_xnor_true(self):
        assert PRO(70).xnor(TRUE) == PRO(70)
        assert TRUE.xnor(PRO(70)) == PRO(70)
    
    def test_pro_xnor_false(self):
        assert PRO(70).xnor(FALSE) == PRO(30)
        assert FALSE.xnor(PRO(70)) == PRO(30)
    
    def test_xnor_function(self):
        from src.fuzzylang import xnor
        result = xnor(TRUE, TRUE)
        assert result == TRUE
        
        result = xnor(PRO(60), PRO(80))
        assert result == PRO(56)
