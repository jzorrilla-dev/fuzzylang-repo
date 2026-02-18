#!/usr/bin/env python3
"""
Uncertainty Quantification en Redes Neuronales Fuzzy

Demuestra como FuzzyLang puede medir la confianza de una red neuronal
en sus predicciones, diferenciando entre:
- Aleatoriedad de datos (aleatoric uncertainty)
- Desconocimiento del modelo (epistemic uncertainty)
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from fuzzylang import TRUE, FALSE, PRO, LOOP
import random
import math


class ClasificadorFuzzy:
    """
    Clasificador que reporta no solo la clase predicha,
    sino tambien su nivel de confianza (PRO).
    """
    
    def __init__(self, num_clases: int):
        self.num_clases = num_clases
        # Cada clase tiene un "score" de confianza
        self.scores = [PRO(random.randint(30, 80)) for _ in range(num_clases)]
        self.ultima_prediccion = None
        self.confianza = None
    
    def predecir(self, caracteristicas: list[float]) -> tuple[int, FuzzyState]:
        """
        Predice la clase y devuelve confianza.
        
        Returns:
            (clase_predicha, confianza_como_PRO)
        """
        # Simular procesamiento (en una red real seria forward pass)
        # Usamos las caracteristicas para ajustar probabilidades
        peso_caracteristicas = sum(caracteristicas) / len(caracteristicas)
        
        # Ajustar scores basados en entrada
        scores_ajustados = []
        for i, score in enumerate(self.scores):
            # Mezclar score base con informacion de entrada
            # Si entrada es alta, aumenta confianza
            ajuste = int(peso_caracteristicas * 20)  # -20 a +20
            nuevo_valor = max(10, min(90, score.value + ajuste))
            scores_ajustados.append(PRO(nuevo_valor))
        
        # Encontrar clase con mayor score
        mejor_score = max(scores_ajustados, key=lambda p: p.value)
        clase_predicha = scores_ajustados.index(mejor_score)
        
        self.ultima_prediccion = clase_predicha
        self.confianza = mejor_score
        
        return clase_predicha, mejor_score
    
    def incertidumbre_total(self) -> FuzzyState:
        """
        Calcula la incertidumbre total de todas las clases.
        Si todas tienen PRO similar = alta incertidumbre.
        Si una domina = baja incertidumbre.
        """
        # Varianza de los scores
        valores = [p.value for p in self.scores]
        media = sum(valores) / len(valores)
        varianza = sum((v - media) ** 2 for v in valores) / len(valores)
        
        # Alta varianza = baja incertidumbre (una clase domina)
        # Baja varianza = alta incertidumbre (empate)
        # Convertir varianza a PRO de incertidumbre (invertido)
        incertidumbre = int(100 - min(100, varianza))
        return PRO(incertidumbre)


def simular_clasificacion():
    """Simula un clasificador de imagenes con uncertainty quantification."""
    
    print("=" * 70)
    print("UNCERTAINTY QUANTIFICATION EN CLASIFICACION")
    print("=" * 70)
    print()
    
    # Clasificador de 4 clases: gato, perro, pajaro, coche
    clases = ["Gato", "Perro", "Pajaro", "Coche"]
    clasificador = ClasificadorFuzzy(len(clases))
    
    print("Clasificador entrenado con 4 clases:")
    for i, clase in enumerate(clases):
        print(f"  Clase {i}: {clase} (score base: {clasificador.scores[i]})")
    print()
    
    # Simular 15 imagenes
    print("Procesando imagenes de entrada...")
    print("-" * 70)
    
    resultados = []
    
    for i in range(15):
        # Simular caracteristicas de imagen
        # Algunas imagenes son claras (alta caracteristica), otras borrosas (baja)
        claridad = random.uniform(0.3, 1.0)  # 0.3 = borrosa, 1.0 = clara
        caracteristicas = [claridad * random.uniform(0.8, 1.2) for _ in range(5)]
        
        # Predecir
        clase_idx, confianza = clasificador.predecir(caracteristicas)
        clase_nombre = clases[clase_idx]
        
        # Calcular incertidumbre total
        incertidumbre = clasificador.incertidumbre_total()
        
        resultados.append({
            'imagen': i + 1,
            'clase': clase_nombre,
            'confianza': confianza,
            'incertidumbre': incertidumbre,
            'claridad': claridad
        })
        
        # Visualizar confianza con barras
        barra_pro = "█" * (confianza.value // 5) + "░" * (20 - confianza.value // 5)
        
        print(f"Img {i+1:2d}: Prediccion={clase_nombre:8s} | "
              f"Confianza={confianza} [{barra_pro}] | "
              f"Incertidumbre={incertidumbre}")
    
    print()
    print("=" * 70)
    print("ANALISIS DE INCERTIDUMBRE")
    print("=" * 70)
    
    # Categorizar predicciones
    muy_seguras = [r for r in resultados if r['confianza'].value >= 80]
    seguras = [r for r in resultados if 60 <= r['confianza'].value < 80]
    inseguras = [r for r in resultados if r['confianza'].value < 60]
    
    print(f"\nPredicciones muy seguras (PRO >= 80): {len(muy_seguras)}/{len(resultados)}")
    for r in muy_seguras[:3]:
        print(f"  - Imagen {r['imagen']}: {r['clase']} ({r['confianza']})")
    
    print(f"\nPredicciones seguras (PRO 60-80): {len(seguras)}/{len(resultados)}")
    for r in seguras[:3]:
        print(f"  - Imagen {r['imagen']}: {r['clase']} ({r['confianza']})")
    
    print(f"\nPredicciones inseguras (PRO < 60): {len(inseguras)}/{len(resultados)}")
    for r in inseguras:
        print(f"  - Imagen {r['imagen']}: {r['clase']} ({r['confianza']}) - "
              f"RECOMENDACION: Pedir revision humana")
    
    # Correlacion claridad vs confianza
    print()
    print("Relacion Calidad de Imagen vs Confianza:")
    claras = [r for r in resultados if r['claridad'] > 0.7]
    borrosas = [r for r in resultados if r['claridad'] <= 0.7]
    
    if claras:
        conf_promedio_claras = sum(r['confianza'].value for r in claras) / len(claras)
        print(f"  Imagenes claras: Confianza promedio = {conf_promedio_claras:.1f}%")
    
    if borrosas:
        conf_promedio_borrosas = sum(r['confianza'].value for r in borrosas) / len(borrosas)
        print(f"  Imagenes borrosas: Confianza promedio = {conf_promedio_borrosas:.1f}%")
    
    print()
    print("=" * 70)
    print("APLICACIONES DE UNCERTAINTY QUANTIFICATION")
    print("=" * 70)
    print()
    print("1. SISTEMAS DE SALUD:")
    print("   - PRO(90) = Diagnosticar automaticamente")
    print("   - PRO(50) = Pedir segunda opinion medica")
    print("   - PRO(20) = Mas pruebas necesarias")
    print()
    print("2. CONDUCCION AUTONOMA:")
    print("   - Alta confianza = Mantener velocidad")
    print("   - Baja confianza = Reducir velocidad / pedir intervencion")
    print()
    print("3. DETECCION DE FRAUDE:")
    print("   - PRO(n) = Probabilidad de transaccion fraudulenta")
    print("   - !PRO(n) = Probabilidad de transaccion legitima")
    print()
    print("Ventajas de FuzzyLang:")
    print("  + Confianza nativa en cada prediccion")
    print("  + Sin necesidad de Monte Carlo dropout")
    print("  + Decisiones graduales, no binarias")
    print("  + Explicabilidad: 'Estoy 70% seguro de que es un gato'")


if __name__ == "__main__":
    simular_clasificacion()
