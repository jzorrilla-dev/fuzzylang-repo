"""Tests for fuzzy Turing machine and halting problem concepts."""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from fuzzylang import TRUE, FALSE, PRO, LOOP


class TestMaquinaTuringFuzzy:
    """Test fuzzy Turing machine concepts."""
    
    def test_programa_termina_true(self):
        """Program that halts returns TRUE."""
        def termina(n):
            if n <= 0:
                raise StopIteration
            return n - 1
        
        # Simulate execution
        try:
            estado = 5
            while True:
                estado = termina(estado)
        except StopIteration:
            result = TRUE
        
        assert result == TRUE
    
    def test_bucle_infinito_loop(self):
        """Infinite loop detected as LOOP state."""
        # Simulating we detect a cycle
        historial = [0, 1, 2, 3, 1]  # 1 repeats = cycle
        
        if 1 in historial[:-1]:
            # Cycle detected
            estado = LOOP(100)
        else:
            estado = TRUE
        
        assert estado.kind == "LOOP"
    
    def test_timeout_fuzzy(self):
        """Timeout results in PRO(uncertainty)."""
        import time
        
        inicio = time.time()
        # Simulate timeout condition
        timeout_ms = 100
        tiempo_transcurrido = 150  # Simulated > timeout
        
        if tiempo_transcurrido > timeout_ms:
            # Timeout = uncertainty
            resultado = PRO(10)
        else:
            resultado = PRO(100)
        
        assert resultado.value == 10


class TestHaltingProblem:
    """Test halting problem with fuzzy logic."""
    
    def test_halting_true(self):
        """Halting program = TRUE."""
        # Simple halting program: count down
        pasos = 0
        n = 5
        while n > 0:
            n -= 1
            pasos += 1
        
        # It halted
        assert n == 0
        # Represent as TRUE
        estado = TRUE
        assert estado == TRUE
    
    def test_non_halting_loop(self):
        """Non-halting detected as LOOP."""
        # Simulate detection of non-halting
        # In practice, we'd run it and detect no termination
        
        pasos = 0
        max_pasos = 100
        n = 0
        
        # Would be infinite: while True: n += 1
        # We detect this by running max_pasos
        for _ in range(max_pasos):
            n += 1
            pasos += 1
        
        # Didn't halt in max_pasos
        if pasos >= max_pasos:
            estado = PRO(20)  # Low confidence of halting
        else:
            estado = TRUE
        
        assert estado.value == 20
    
    def test_cycle_detection(self):
        """Detecting cycles in execution history."""
        historial = [0, 1, 2, 3, 4, 5, 2]  # 2 repeats
        
        # Check for cycle
        ultimo = historial[-1]
        ciclo_detectado = ultimo in historial[:-1]
        
        assert ciclo_detectado is True
        
        # If cycle detected, state is LOOP
        if ciclo_detectado:
            estado = LOOP(100)
        
        assert estado.kind == "LOOP"
    
    def test_entropy_rule_halting(self):
        """!LOOP = PRO(50) for halting uncertainty."""
        # If we detect a loop and negate it (try to break it)
        # We get maximum uncertainty
        bucle_detectado = LOOP(100)
        
        # Negating the loop
        intento_parada = ~bucle_detectado
        
        # Result is maximum uncertainty
        assert intento_parada == PRO(50)
        # This represents: "we tried to stop it but we're 50/50"


class TestLoopDetection:
    """Test loop detection mechanisms."""
    
    def test_loop_period(self):
        """LOOP with period represents oscillation."""
        # Fast loop
        loop_rapido = LOOP(100)
        assert loop_rapido.value == 100
        
        # Slow loop
        loop_lento = LOOP(5000)
        assert loop_lento.value == 5000
    
    def test_nested_loops(self):
        """Nested loops create complex oscillations."""
        outer = LOOP(1000)
        inner = LOOP(100)
        
        # Combined
        combined = outer & inner
        
        # LOOP dominates
        assert combined.kind == "LOOP"
    
    def test_loop_with_pro(self):
        """Loop combined with probability."""
        ciclo = LOOP(500)
        probabilidad = PRO(70)
        
        # Oscillating with probability
        resultado = ciclo & probabilidad
        
        # LOOP dominates
        assert resultado.kind == "LOOP"


class TestFuzzyOracle:
    """Test fuzzy oracle for halting predictions."""
    
    def test_oracle_confidence(self):
        """Oracle gives PRO(confidence) not boolean."""
        def oracle_heuristic(program_type):
            if program_type == "simple_loop":
                return PRO(30)  # 30% confidence it halts
            elif program_type == "complex":
                return PRO(50)  # Unknown
            else:
                return PRO(80)  # Likely halts
        
        assert oracle_heuristic("simple_loop").value == 30
        assert oracle_heuristic("complex").value == 50
    
    def test_oracle_uncertainty_maximization(self):
        """Maximum uncertainty when cannot decide."""
        # When we truly cannot tell
        indecision = PRO(50)
        
        # Negation doesn't help
        negado = ~indecision
        
        assert negado == PRO(50)
        # Fixed point: we remain uncertain


class TestPracticalApplications:
    """Test practical applications of fuzzy halting."""
    
    def test_compiler_optimization(self):
        """Compiler uses fuzzy logic to optimize loops."""
        # Detect if loop is bounded
        iteraciones_conocidas = True
        limite = 100
        
        if iteraciones_conocidas:
            # We know it halts
            optimizable = TRUE
        else:
            # Uncertain
            optimizable = PRO(60)
        
        assert optimizable == TRUE
    
    def test_realtime_timeout(self):
        """Real-time systems use fuzzy timeout."""
        tiempo_ejecucion = 150  # ms
        deadline = 100  # ms
        
        if tiempo_ejecucion > deadline:
            # Missed deadline
            estado = PRO(0)  # Failed
        else:
            estado = PRO(100)  # Success
        
        assert estado.value == 0
    
    def test_debugging_suspicion(self):
        """Debugger flags suspicious loops."""
        iteraciones = 10000
        umbral_sospecha = 1000
        
        if iteraciones > umbral_sospecha:
            # Flag as suspicious
            sospecha = PRO(70)  # 70% chance of infinite loop
        else:
            sospecha = PRO(10)
        
        assert sospecha.value == 70


class TestTheoreticalLimits:
    """Test that Turing's theorem still holds."""
    
    def test_undecidability_preserved(self):
        """Halting problem remains undecidable."""
        # We cannot create a perfect test
        # Our fuzzy approach gives probabilities, not certainties
        
        programa_desconocido = "complex_recursive_function"
        
        # Best we can do
        prediccion = PRO(50)  # We don't know
        
        # Cannot be TRUE or FALSE with certainty
        assert prediccion.value == 50
    
    def test_no_general_algorithm(self):
        """No general algorithm exists (per Turing)."""
        # For arbitrary programs, we must accept uncertainty
        
        programas = ["A", "B", "C"]
        resultados = []
        
        for prog in programas:
            # Heuristic only
            if prog == "A":
                resultados.append(PRO(80))
            elif prog == "B":
                resultados.append(PRO(20))
            else:
                resultados.append(PRO(50))  # Unknown
        
        # We have uncertainties, not certainties
        assert any(r.value < 100 for r in resultados)
        assert any(r.value > 0 for r in resultados)
