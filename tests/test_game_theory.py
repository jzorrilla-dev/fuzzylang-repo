"""Tests for game theory applications of FuzzyLang."""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from fuzzylang import TRUE, FALSE, PRO, LOOP


class TestDilemaPrisionero:
    """
    Test the Prisoner's Dilemma with fuzzy logic.
    
    In the classic dilemma, two prisoners choose to cooperate or defect.
    With FuzzyLang, cooperation is PRO(n) - probabilistic cooperation.
    """
    
    def test_cooperacion_probabilistica(self):
        """Test that PRO can model probabilistic cooperation."""
        jugador_a = PRO(70)  # 70% likely to cooperate
        jugador_b = PRO(60)  # 60% likely to cooperate
        
        # Both cooperate if both evaluate to True
        ambos_cooperan = jugador_a & jugador_b
        
        # Result should be PRO
        assert ambos_cooperan.kind == "PRO"
        # Joint probability: 0.7 * 0.6 = 0.42 = 42%
        assert ambos_cooperan.value == 42
    
    def test_uno_defecta(self):
        """Test scenario where one player defects (FALSE)."""
        jugador_a = PRO(70)
        jugador_b = FALSE  # Defects
        
        resultado = jugador_a & jugador_b
        
        # If one defects, mutual cooperation is FALSE
        assert resultado == FALSE
    
    def test_negacion_cooperacion(self):
        """Test !PRO(n) = PRO(100-n) for defection probability."""
        cooperacion = PRO(70)
        defection = ~cooperacion
        
        assert defection == PRO(30)
        # If 70% cooperate, 30% defect


class TestNashFuzzy:
    """Test Nash equilibrium concepts with fuzzy states."""
    
    def test_equilibrio_estable(self):
        """
        An equilibrium where no player wants to deviate.
        With PRO, equilibrium is probabilistic.
        """
        # Player A's strategy: PRO(80) is stable
        estrategia_a = PRO(80)
        # Player B's best response
        respuesta_b = PRO(75)
        
        # Combined equilibrium probability
        equilibrio = estrategia_a & respuesta_b
        
        # 0.8 * 0.75 = 0.60 = 60%
        assert equilibrio.value == 60
    
    def test_mercado_ciclico(self):
        """Test market cycle affecting all players (LOOP)."""
        # Bull market cycle
        mercado = LOOP(1000)
        
        # Player strategies
        jugador_a = PRO(70)
        jugador_b = PRO(60)
        
        # Market affects both
        # In bull market (evaluate=True), strategies remain
        # In bear market, may reduce
        
        estrategia_a = jugador_a & mercado
        estrategia_b = jugador_b & mercado
        
        # LOOP dominates in AND
        assert estrategia_a.kind == "LOOP"
        assert estrategia_b.kind == "LOOP"


class TestSubastaMultilateral:
    """Test auction scenarios with multiple bidders."""
    
    def test_valoracion_privada(self):
        """Each bidder has private valuation with uncertainty."""
        postor_a = PRO(80)  # Values item at 80% confidence
        postor_b = PRO(65)  # Values item at 65% confidence
        postor_c = PRO(90)  # Values item at 90% confidence
        
        # Higher confidence usually wins
        assert postor_c.value > postor_b.value
        assert postor_c.value > postor_a.value
    
    def test_ganador_subasta(self):
        """Highest bidder wins with probability."""
        pujas = {
            'A': PRO(70),
            'B': PRO(85),
            'C': PRO(60)
        }
        
        # B has highest probability of high bid
        ganador_esperado = max(pujas, key=lambda k: pujas[k].value)
        assert ganador_esperado == 'B'
    
    def test_informacion_asimetrica(self):
        """
        Test information asymmetry: one player has TRUE info,
        another has PRO (uncertain).
        """
        jugador_informado = TRUE  # Knows true value
        jugador_desinformado = PRO(50)  # 50% uncertain
        
        # Informed player always makes optimal decision
        decision_informada = jugador_informado & PRO(90)
        assert decision_informada == PRO(90)
        
        # Uninformed player has uncertainty
        decision_desinformada = jugador_desinformado & PRO(90)
        assert decision_desinformada.value == 45  # 0.5 * 0.9 = 0.45


class TestCoordinacion:
    """Test coordination games with fuzzy logic."""
    
    def test_punto_encuentro(self):
        """
        Two players try to meet. With LOOP, they coordinate on time.
        """
        # Both check the clock (LOOP)
        hora_a = LOOP(60000)  # Check every minute
        hora_b = LOOP(60000)
        
        # They meet when both are in same phase
        # LOOP & LOOP = LOOP (maintains coordination)
        coordinacion = hora_a & hora_b
        assert coordinacion.kind == "LOOP"
    
    def test_falla_coordinacion(self):
        """Test when coordination fails due to different cycles."""
        ciclo_rapido = LOOP(1000)   # 1 second
        ciclo_lento = LOOP(5000)    # 5 seconds
        
        # Different frequencies - coordination hard
        # But LOOP still dominates
        mix = ciclo_rapido & ciclo_lento
        assert mix.kind == "LOOP"


class TestRiesgoIncertidumbre:
    """Test risk and uncertainty in game theory."""
    
    def test_aversion_riesgo(self):
        """
        Risk-averse player: prefers certain outcome over gamble.
        Represented by high PRO (high certainty).
        """
        aversion_riesgo = PRO(90)  # Wants 90% certainty
        opcion_arriesgada = PRO(40)  # Only 40% success
        
        # Risk-averse player won't take risky option
        decision = aversion_riesgo & opcion_arriesgada
        assert decision.value == 36  # 0.9 * 0.4 = low probability
    
    def test_busqueda_riesgo(self):
        """Risk-seeking player prefers high variance."""
        # High variance: PRO(50) - maximum uncertainty
        buscador_riesgo = PRO(50)
        
        # Negation doesn't change uncertainty (fixed point)
        invertido = ~buscador_riesgo
        assert invertido == PRO(50)
        
        # This is the chaos point - maximum entropy


class TestDinamicaTemporal:
    """Test temporal dynamics in repeated games."""
    
    def test_juego_repetido(self):
        """
        Repeated game with LOOP representing time periods.
        """
        # Game repeats every 5 seconds
        tiempo = LOOP(5000)
        
        # Strategy adapts to time
        estrategia_base = PRO(70)
        
        # Combined temporal strategy
        estrategia_temporal = estrategia_base & tiempo
        assert estrategia_temporal.kind == "LOOP"
    
    def test_colapso_temporal(self):
        """
        Test !LOOP = PRO(50) - negating time creates uncertainty.
        In game theory: without time structure, predictions fail.
        """
        estructura_temporal = LOOP(1000)
        sin_tiempo = ~estructura_temporal
        
        # No temporal structure = maximum uncertainty
        assert sin_tiempo == PRO(50)
        
        # Game becomes unpredictable


class TestAplicacionesEconomicas:
    """Test economic applications."""
    
    def test_oferta_demanda(self):
        """Supply and demand with fuzzy quantities."""
        oferta = PRO(60)   # 60% of capacity
        demanda = PRO(75)  # 75% of market
        
        # Market clearing when both align
        equilibrio = oferta & demanda
        assert equilibrio.value == 45  # 0.6 * 0.75
    
    def test_ciclo_economico(self):
        """Economic cycles (boom/bust) modeled with LOOP."""
        ciclo_economico = LOOP(3600000)  # 1 hour cycle
        
        # Investment decisions based on cycle phase
        inversion = PRO(80) & ciclo_economico
        
        # LOOP dominates
        assert inversion.kind == "LOOP"
    
    def test_volatilidad_mercado(self):
        """Market volatility as high uncertainty (PRO near 50)."""
        mercado_estable = PRO(90)   # Predictable
        mercado_volatil = PRO(50)   # Maximum uncertainty
        
        # Stable + volatile = volatile dominates uncertainty
        mix = mercado_estable & mercado_volatil
        assert mix.value == 45  # High uncertainty remains
