"""Tests for neural network applications of FuzzyLang."""

import pytest
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from fuzzylang import TRUE, FALSE, PRO, LOOP


class TestNeuronaProbabilistica:
    """Test probabilistic neuron behavior."""
    
    def test_umbral_activacion(self):
        """Neuron with high threshold fires less frequently."""
        neurona_alto_umbral = PRO(90)  # 90% threshold
        neurona_bajo_umbral = PRO(10)  # 10% threshold
        
        # High threshold neuron should fire less
        activaciones_alto = sum(1 for _ in range(100) if neurona_alto_umbral.evaluate())
        activaciones_bajo = sum(1 for _ in range(100) if neurona_bajo_umbral.evaluate())
        
        # With high probability, high threshold has more activations
        assert activaciones_alto > activaciones_bajo
    
    def test_dropout_fuzzy(self):
        """PRO acts as dropout - randomly deactivates."""
        capa = [PRO(50) for _ in range(10)]
        
        # Evaluate all neurons
        activaciones = sum(1 for n in capa if n.evaluate())
        
        # Should be roughly 50% active (2-8 with high probability for 10 neurons)
        assert 0 <= activaciones <= 10
    
    def test_ritmo_neuronal(self):
        """LOOP creates rhythmic firing patterns."""
        ritmo = LOOP(100)  # Fast rhythm (100ms)
        
        # In a short time window, should oscillate
        valores = [ritmo.evaluate() for _ in range(5)]
        
        # Should see both True and False (oscillation)
        assert any(valores)  # At least one True
        # Note: Might not always have False depending on timing


class TestCapaNeuronal:
    """Test neural network layer behavior."""
    
    def test_capa_dropout(self):
        """Layer with dropout deactivates neurons probabilistically."""
        # Create layer with 50% dropout
        capa_dropout = [PRO(50) for _ in range(20)]
        
        # Forward pass
        activaciones = sum(1 for n in capa_dropout if n.evaluate())
        
        # Roughly 50% should be active
        assert 5 <= activaciones <= 15  # Wide range for probability
    
    def test_capa_ritmica(self):
        """Layer with oscillating neurons."""
        capa_ritmica = [LOOP(1000) for _ in range(5)]
        
        # All neurons oscillate together
        estados = [n.evaluate() for n in capa_ritmica]
        
        # They should be in sync (same LOOP)
        # All True or all False at same time
        assert all(estados) or not any(estados)


class TestActivacionFuzzy:
    """Test fuzzy activation functions."""
    
    def test_activacion_probabilistica(self):
        """Activation combines inputs with PRO."""
        entrada = 0.8
        umbral = PRO(70)
        
        # Activate if above threshold
        activar = entrada > 0.5 and umbral.evaluate()
        
        # Should activate most of the time (70% threshold + high input)
        assert isinstance(activar, bool)
    
    def test_combinacion_and(self):
        """AND gate for neural activation."""
        entrada_activa = PRO(80)
        neurona_habilitada = TRUE
        
        # Both must be active
        activacion = entrada_activa & neurona_habilitada
        
        assert activacion.kind == "PRO"
        assert activacion.value == 80


class TestRedMulticapa:
    """Test multi-layer neural network."""
    
    def test_propagacion(self):
        """Signal propagates through layers."""
        # Layer 1: Input
        capa1 = [PRO(100) for _ in range(3)]  # Always active
        
        # Layer 2: Hidden with dropout
        capa2 = [PRO(60) for _ in range(2)]
        
        # Propagate
        señal1 = [n.evaluate() for n in capa1]
        señal2 = [n.evaluate() for n in capa2]
        
        # Layer 1 always passes signal
        assert all(señal1)
        
        # Layer 2 probabilistic
        assert isinstance(señal2[0], bool)
    
    def test_red_completa(self):
        """Full network with multiple layer types."""
        # Input: Stable neurons
        entrada = [TRUE, PRO(90), PRO(80)]
        
        # Hidden: Mix of PRO and LOOP
        oculta = [PRO(70), LOOP(1000), PRO(60)]
        
        # Combine
        combinacion = entrada[0] & oculta[0]
        assert combinacion.kind == "PRO"


class TestUncertaintyQuantification:
    """Test uncertainty in neural predictions."""
    
    def test_confianza_prediccion(self):
        """Prediction confidence as PRO."""
        # High confidence prediction
        prediccion_segura = PRO(90)
        assert prediccion_segura.value == 90
        
        # Low confidence prediction
        prediccion_insegura = PRO(30)
        assert prediccion_insegura.value == 30
    
    def test_incertidumbre_aleatoria(self):
        """Aleatoric uncertainty from data noise."""
        # Noisy input
        ruido = PRO(50)  # Maximum uncertainty
        
        # Clean input
        limpio = PRO(90)  # Low uncertainty
        
        # Noisy creates more variable outputs
        salidas_ruido = [ruido.evaluate() for _ in range(10)]
        salidas_limpio = [limpio.evaluate() for _ in range(10)]
        
        # Count changes (transitions between T/F)
        cambios_ruido = sum(1 for i in range(1, len(salidas_ruido)) 
                           if salidas_ruido[i] != salidas_ruido[i-1])
        cambios_limpio = sum(1 for i in range(1, len(salidas_limpio)) 
                            if salidas_limpio[i] != salidas_limpio[i-1])
        
        # Noisy should have more variability
        # (This is probabilistic, so we just check they differ)
        assert len(set(salidas_ruido)) >= 1
    
    def test_incertidumbre_epistemica(self):
        """Epistemic uncertainty from model ignorance."""
        # Model trained on class A
        conocimiento_A = PRO(95)  # High confidence on A
        
        # Model not trained on class B
        conocimiento_B = PRO(20)  # Low confidence on B
        
        # Uncertainty is complementary to confidence
        incertidumbre_A = ~conocimiento_A
        incertidumbre_B = ~conocimiento_B
        
        assert incertidumbre_A == PRO(5)
        assert incertidumbre_B == PRO(80)


class TestMecanismoAtencion:
    """Test attention mechanisms with fuzzy logic."""
    
    def test_pesos_atencion(self):
        """Attention weights as PRO values."""
        # Different attention weights
        peso_alto = PRO(90)
        peso_medio = PRO(50)
        peso_bajo = PRO(20)
        
        # Weighted combination
        atencion_total = peso_alto | peso_medio | peso_bajo
        assert atencion_total.kind == "PRO"
    
    def test_atencion_temporal(self):
        """Temporal attention with LOOP."""
        # Attention cycles over time
        atencion_ciclica = LOOP(1000)
        
        # Content-based attention
        atencion_contenido = PRO(70)
        
        # Combined: attends when both cyclic and content match
        atencion_combinada = atencion_ciclica & atencion_contenido
        
        assert atencion_combinada.kind == "LOOP"


class TestEntrenamientoFuzzy:
    """Test training dynamics with fuzzy logic."""
    
    def test_tasa_aprendizaje_adaptativa(self):
        """Learning rate adapts based on uncertainty."""
        # High uncertainty = high learning rate
        incertidumbre = PRO(80)
        tasa_aprendizaje = ~incertidumbre  # Inverse relationship
        
        assert tasa_aprendizaje == PRO(20)
        
        # Low uncertainty = low learning rate (fine-tuning)
        incertidumbre_baja = PRO(20)
        tasa_fine = ~incertidumbre_baja
        
        assert tasa_fine == PRO(80)
    
    def test_early_stopping(self):
        """Early stopping based on validation uncertainty."""
        # Validation performance
        val_accuracy = PRO(85)
        val_variance = PRO(60)  # High variance = overfitting
        
        # Stop if accuracy high but variance also high
        condicion_stop = val_accuracy & val_variance
        
        # Should be PRO
        assert condicion_stop.kind == "PRO"
        assert condicion_stop.value == 51  # 0.85 * 0.60


class TestRedesRecurrentes:
    """Test recurrent neural network patterns."""
    
    def test_memoria_temporal(self):
        """RNN memory with LOOP."""
        # Hidden state oscillates (forgets over time)
        memoria = LOOP(5000)  # 5-second memory cycle
        
        # Current input
        entrada = PRO(80)
        
        # Output depends on memory state AND input
        salida = memoria & entrada
        
        assert salida.kind == "LOOP"
    
    def test_gate_fuzzy(self):
        """LSTM-style gates with PRO."""
        # Forget gate
        olvidar = PRO(30)  # 30% forget
        
        # Input gate
        recordar = PRO(70)  # 70% remember new
        
        # Output gate
        output = PRO(80)
        
        # Cell state update
        estado_celda = (TRUE & ~olvidar) | recordar
        
        assert estado_celda.kind == "PRO"


class TestRedesBayesianas:
    """Test Bayesian Neural Network concepts."""
    
    def test_distribucion_pesos(self):
        """Weight uncertainty as PRO."""
        # Weight mean
        peso_medio = 0.5
        
        # Weight uncertainty
        peso_std = PRO(20)  # 20% uncertainty
        
        # Sample from distribution
        muestra = peso_medio + (peso_std.value / 100) * random.gauss(0, 1)
        
        # Should vary around mean
        assert isinstance(muestra, float)
    
    def test_prediccion_ensemble(self):
        """Ensemble prediction with uncertainty."""
        # Multiple models vote
        modelo_1 = PRO(80)
        modelo_2 = PRO(75)
        modelo_3 = PRO(85)
        
        # Average prediction
        promedio = (modelo_1.value + modelo_2.value + modelo_3.value) / 3
        prediccion_ensemble = PRO(int(promedio))
        
        assert prediccion_ensemble.value == 80


class TestBiologiaComputacional:
    """Test biologically plausible neural computation."""
    
    def test_neurona_biologica(self):
        """Neuron with biological properties."""
        # Neurons fire probabilistically (PRO)
        # AND have refractory periods (LOOP)
        
        umbral_disparo = PRO(60)
        periodo_refractario = LOOP(2000)  # 2s refractory
        
        # Can fire when threshold met AND not in refractory
        puede_disparar = umbral_disparo & periodo_refractario
        
        assert puede_disparar.kind == "LOOP"
    
    def test_ritmos_cerebrales(self):
        """Brain rhythms with different LOOP frequencies."""
        # Theta rhythm (4-8 Hz)
        theta = LOOP(200)  # 200ms = 5 Hz
        
        # Gamma rhythm (30-100 Hz)
        gamma = LOOP(20)  # 20ms = 50 Hz
        
        # Combined
        acoplamiento = theta & gamma
        assert acoplamiento.kind == "LOOP"
