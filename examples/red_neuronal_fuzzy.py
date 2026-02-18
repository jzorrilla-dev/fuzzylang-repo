#!/usr/bin/env python3
"""
Red Neuronal Fuzzy: Neuronas con Disparo Probabilistico y Ritmico

Este ejemplo aplica FuzzyLang a redes neuronales:
- PRO: Probabilidad de que una neurona dispare (dropout biologico)
- LOOP: Ritmos neuronales (como en el cerebro biologico)
- Combinacion: Neuronas que disparan con cierta probabilidad y ritmo
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from fuzzylang import TRUE, FALSE, PRO, LOOP, FuzzyState
import random
import math


class NeuronaFuzzy:
    """
    Una neurona artificial con comportamiento fuzzy.
    
    A diferencia de una neurona tradicional (siempre activa),
    esta tiene:
    - umbral_de_activacion: PRO(n) - probabilidad de responder
    - ritmo: LOOP(t) - oscila entre activa/inactiva (como ritmos cerebrales)
    """
    
    def __init__(self, nombre: str, umbral: int, ritmo_ms: int):
        """
        Args:
            nombre: Identificador
            umbral: PRO(umbral) - probabilidad de activacion (0-100)
            ritmo_ms: LOOP(ritmo_ms) - periodo de oscilacion
        """
        self.nombre = nombre
        self.umbral = PRO(umbral)
        self.ritmo = LOOP(ritmo_ms)
        self.pesos = []
        self.historial_activaciones = []
    
    def activar(self, entradas: list[float]) -> float:
        """
        Calcula la salida considerando:
        1. Suma ponderada de entradas
        2. Si la neurona esta en fase activa (LOOP)
        3. Si supera su umbral probabilistico (PRO)
        
        Returns:
            float: Valor de salida (0.0 a 1.0)
        """
        # Sumar entradas (simplificado)
        suma_entradas = sum(entradas) / max(len(entradas), 1)
        
        # Verificar si esta en fase activa del ritmo
        fase_activa = self.ritmo.evaluate()
        
        # Verificar si supera el umbral probabilistico
        supera_umbral = self.umbral.evaluate()
        
        # Combinar con logica fuzzy
        # Debe estar en fase activa AND superar umbral
        condicion = self.ritmo & self.umbral
        
        if condicion.evaluate():
            # Funcion de activacion sigmoide
            salida = 1 / (1 + math.exp(-suma_entradas))
            self.historial_activaciones.append(1)
        else:
            salida = 0.0
            self.historial_activaciones.append(0)
        
        return salida
    
    def __repr__(self):
        activaciones = sum(self.historial_activaciones[-10:])  # Ultimas 10
        return f"NeuronaFuzzy({self.nombre}, umbral={self.umbral}, activaciones_recientes={activaciones}/10)"


class CapaFuzzy:
    """Capa de neuronas fuzzy."""
    
    def __init__(self, nombre: str, num_neuronas: int):
        self.nombre = nombre
        self.neuronas = []
        
        # Crear neuronas con diferentes perfiles
        for i in range(num_neuronas):
            # Algunas son mas estables (alto PRO), otras mas oscilantes
            if i % 3 == 0:
                # Neurona estable: alto umbral, ritmo lento
                neurona = NeuronaFuzzy(
                    f"{nombre}_N{i}", 
                    umbral=random.randint(70, 95),
                    ritmo_ms=random.randint(2000, 5000)
                )
            elif i % 3 == 1:
                # Neurona intermedia
                neurona = NeuronaFuzzy(
                    f"{nombre}_N{i}",
                    umbral=random.randint(40, 70),
                    ritmo_ms=random.randint(1000, 3000)
                )
            else:
                # Neurona volatil: bajo umbral, ritmo rapido
                neurona = NeuronaFuzzy(
                    f"{nombre}_N{i}",
                    umbral=random.randint(20, 50),
                    ritmo_ms=random.randint(500, 1500)
                )
            self.neuronas.append(neurona)
    
    def forward(self, entradas: list[float]) -> list[float]:
        """Propaga senales a traves de la capa."""
        salidas = []
        for neurona in self.neuronas:
            salida = neurona.activar(entradas)
            salidas.append(salida)
        return salidas


class RedNeuronalFuzzy:
    """Red neuronal multicapa con neuronas fuzzy."""
    
    def __init__(self):
        self.capas = []
    
    def agregar_capa(self, capa: CapaFuzzy):
        self.capas.append(capa)
    
    def predecir(self, entrada: list[float]) -> list[float]:
        """Pasa la entrada por todas las capas."""
        actual = entrada
        for capa in self.capas:
            actual = capa.forward(actual)
        return actual
    
    def obtener_estado_red(self) -> FuzzyState:
        """
        Devuelve el estado general de la red como un estado fuzzy.
        Combina la activacion de todas las neuronas.
        """
        total_activaciones = 0
        total_neuronas = 0
        
        for capa in self.capas:
            for neurona in capa.neuronas:
                if neurona.historial_activaciones:
                    # Porcentaje de activacion reciente
                    tasa = sum(neurona.historial_activaciones[-5:]) / 5
                    total_activaciones += tasa
                    total_neuronas += 1
        
        if total_neuronas == 0:
            return FALSE
        
        # Convertir a PRO
        porcentaje_activacion = int((total_activaciones / total_neuronas) * 100)
        return PRO(porcentaje_activacion)


def simular_red_neuronal():
    """Simula una red neuronal fuzzy procesando patrones."""
    
    print("=" * 70)
    print("RED NEURONAL FUZZY: Neuronas Probabilisticas y Ritmicas")
    print("=" * 70)
    print()
    
    # Crear red: 3 capas
    # Capa 1: 4 neuronas (entrada)
    # Capa 2: 3 neuronas (oculta)
    # Capa 3: 2 neuronas (salida)
    
    capa_entrada = CapaFuzzy("Entrada", 4)
    capa_oculta = CapaFuzzy("Oculta", 3)
    capa_salida = CapaFuzzy("Salida", 2)
    
    red = RedNeuronalFuzzy()
    red.agregar_capa(capa_entrada)
    red.agregar_capa(capa_oculta)
    red.agregar_capa(capa_salida)
    
    print("Arquitectura de la red:")
    print(f"  Capa Entrada: {len(capa_entrada.neuronas)} neuronas")
    print(f"  Capa Oculta: {len(capa_oculta.neuronas)} neuronas")
    print(f"  Capa Salida: {len(capa_salida.neuronas)} neuronas")
    print()
    
    print("Perfiles de neuronas:")
    for capa in red.capas:
        print(f"\n  {capa.nombre}:")
        for neurona in capa.neuronas[:2]:  # Mostrar primeras 2 de cada capa
            print(f"    - {neurona.nombre}: {neurona.umbral}, ritmo={neurona.ritmo}")
        if len(capa.neuronas) > 2:
            print(f"    ... y {len(capa.neuronas)-2} mas")
    
    print()
    print("-" * 70)
    print("Simulacion: Procesando 10 patrones de entrada")
    print("-" * 70)
    
    # Simular 10 patrones
    for i in range(10):
        # Generar entrada aleatoria
        entrada = [random.uniform(-1, 1) for _ in range(4)]
        
        # Propagar por la red
        salida = red.predecir(entrada)
        
        # Obtener estado general
        estado_red = red.obtener_estado_red()
        
        # Contar neuronas activas en este tick
        activas_entrada = sum(1 for n in capa_entrada.neuronas if n.historial_activaciones[-1])
        activas_oculta = sum(1 for n in capa_oculta.neuronas if n.historial_activaciones[-1])
        activas_salida = sum(1 for n in capa_salida.neuronas if n.historial_activaciones[-1])
        
        print(f"Patron {i+1:2d}: Entrada={[f'{x:.2f}' for x in entrada]} | "
              f"Activas: E={activas_entrada}/4 O={activas_oculta}/3 S={activas_salida}/2 | "
              f"Salida={[f'{s:.2f}' for s in salida]} | Estado={estado_red}")
    
    print()
    print("=" * 70)
    print("ANALISIS DE LA RED FUZZY")
    print("=" * 70)
    
    # Estadisticas por capa
    for capa in red.capas:
        activaciones_totales = sum(sum(n.historial_activaciones) for n in capa.neuronas)
        total_posibles = len(capa.neuronas) * 10
        porcentaje = (activaciones_totales / total_posibles) * 100
        
        print(f"\n{capa.nombre}:")
        print(f"  Activaciones totales: {activaciones_totales}/{total_posibles}")
        print(f"  Tasa de activacion: {porcentaje:.1f}%")
        
        # Mostrar neuronas mas/menos activas
        tasas = [(n.nombre, sum(n.historial_activaciones)/10) for n in capa.neuronas]
        tasas.sort(key=lambda x: x[1], reverse=True)
        print(f"  Mas activa: {tasas[0][0]} ({tasas[0][1]*100:.0f}%)")
        print(f"  Menos activa: {tasas[-1][0]} ({tasas[-1][1]*100:.0f}%)")
    
    print()
    print("-" * 70)
    print("CONCEPTOS CLAVE:")
    print("  * PRO actua como dropout biologico: neuronas activan probabilisticamente")
    print("  * LOOP modela ritmos neuronales: oscilaciones theta/gamma en cerebro")
    print("  * Neuronas estables (alto PRO) = neuronas de decision")
    print("  * Neuronas volatiles (bajo PRO) = procesamiento sensorial")
    print("  * La red completa tiene estado fuzzy: PRO(nivel_de_activacion)")
    print()
    print("Ventajas sobre redes tradicionales:")
    print("  + Mecanismo de atencion natural (no todas activas simultaneamente)")
    print("  + Robustez ante ruido (activaciones probabilisticas)")
    print("  + Biologicamente plausible (ritmos oscilatorios)")
    print("  + Uncertainty quantification integrado")


if __name__ == "__main__":
    simular_red_neuronal()
