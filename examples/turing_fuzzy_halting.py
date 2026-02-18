#!/usr/bin/env python3
"""
Maquina de Turing Fuzzy: El Halting Problem con Logica de 4 Estados

Este ejemplo teorico explora como FuzzyLang podria abordar el Problema de la Parada:
- Tradicionalmente: IMPOSIBLE de resolver (prueba de Turing)
- Con FuzzyLang: Podemos modelar la DETECCION de ciclos con LOOP

Concepto clave: Un programa que entra en LOOP(t) esta oscilando.
Si detectamos que el estado del programa es LOOP (ciclico),
podemos inferir que esta en un bucle potencialmente infinito.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from fuzzylang import TRUE, FALSE, PRO, LOOP, FuzzyState
from enum import Enum
import time


class EstadoPrograma(Enum):
    """Estados de ejecucion de un programa."""
    TERMINADO = "terminado"
    EJECUTANDO = "ejecutando"
    EN_BUCLE = "en_bucle"  # Detectado como LOOP
    DESCONOCIDO = "desconocido"


class MaquinaTuringFuzzy:
    """
    Maquina de Turing que utiliza logica fuzzy para analizar programas.
    
    En lugar de un si/no definitivo (que es imposible por el Halting Theorem),
    proporciona un estado fuzzy que representa la confianza en si el programa
    se detendra o entrara en bucle infinito.
    """
    
    def __init__(self, max_pasos: int = 1000):
        self.max_pasos = max_pasos
        self.historial_estados = []
        self.pasos_ejecutados = 0
    
    def analizar_programa(self, programa_func, entrada) -> tuple[EstadoPrograma, FuzzyState]:
        """
        Analiza si un programa se detiene usando heuristica fuzzy.
        
        Estrategia:
        1. Ejecutar paso a paso
        2. Detectar patrones ciclicos en el historial de estados
        3. Si encontramos un ciclo = estado LOOP
        4. Retornar PRO(confianza) de que el programa se detiene
        
        Returns:
            (estado_ejecucion, confianza_de_parada)
        """
        estado_actual = entrada
        historial = []
        
        try:
            for paso in range(self.max_pasos):
                self.pasos_ejecutados = paso
                
                # Ejecutar un paso
                try:
                    estado_actual = programa_func(estado_actual)
                except StopIteration:
                    # Programa termino naturalmente
                    return EstadoPrograma.TERMINADO, PRO(100)
                
                # Verificar si estamos en un ciclo
                if estado_actual in historial:
                    # Detectamos un ciclo! Esto es LOOP
                    ciclo_detectado = True
                    
                    # Calcular longitud del ciclo
                    idx_inicio = historial.index(estado_actual)
                    longitud_ciclo = len(historial) - idx_inicio
                    
                    # Un ciclo detectado sugiere bucle infinito
                    # Pero no es definitivo (podria ser un ciclo con salida)
                    # Usamos PRO basado en la longitud del ciclo
                    # Ciclos cortos = mas probablemente infinitos
                    confianza_parada = max(10, 100 - (longitud_ciclo * 5))
                    
                    return EstadoPrograma.EN_BUCLE, PRO(confianza_parada)
                
                historial.append(estado_actual)
                
                # Si llevamos muchos pasos sin repetir, podria ser LOOP muy largo
                if paso > self.max_pasos * 0.8:
                    # Probablemente en bucle largo
                    return EstadoPrograma.EJECUTANDO, PRO(30)
            
            # Se alcanzo el limite sin detenerse
            # Esto es sospechoso de bucle infinito
            return EstadoPrograma.DESCONOCIDO, PRO(20)
            
        except Exception as e:
            # Error = terminacion anormal
            return EstadoPrograma.TERMINADO, PRO(50)
    
    def estado_como_fuzzy(self, estado_programa: EstadoPrograma) -> FuzzyState:
        """
        Convierte el estado del programa a un estado FuzzyLang.
        
        TERMINADO = TRUE (se detuvo definitivamente)
        EN_BUCLE = LOOP (esta oscilando)
        EJECUTANDO = PRO(n) (incertidumbre)
        DESCONOCIDO = PRO(50) (maxima incertidumbre)
        """
        if estado_programa == EstadoPrograma.TERMINADO:
            return TRUE
        elif estado_programa == EstadoPrograma.EN_BUCLE:
            # Detectamos un ciclo = LOOP
            # Esto representa la oscilacion infinita
            return LOOP(100)  # Ciclo rapido de 100ms simbolico
        elif estado_programa == EstadoPrograma.EJECUTANDO:
            return PRO(50)  # Incertidumbre media
        else:
            return PRO(50)  # Desconocido = maxima entropia


def ejemplo_programa_termina(n):
    """Programa que definitivamente termina (cuenta regresiva)."""
    if n <= 0:
        raise StopIteration("Terminado")
    return n - 1


def ejemplo_programa_bucle_infinito(n):
    """Programa con bucle infinito (incrementa sin parar)."""
    return n + 1  # Nunca termina


def ejemplo_programa_bucle_con_salida(n):
    """Programa con ciclo que eventualmente sale."""
    # Ciclo de 0-9, luego termina
    if n >= 10:
        raise StopIteration("Terminado")
    return (n + 1) % 10


def simular_halting_problem():
    """Simula el problema de la parada con logica fuzzy."""
    
    print("=" * 80)
    print("MAQUINA DE TURING FUZZY: El Halting Problem con 4 Estados Logicos")
    print("=" * 80)
    print()
    
    print("TEORIA:")
    print("  - Turing probo que NO existe algoritmo general para determinar")
    print("    si un programa arbitrario se detiene (Halting Problem).")
    print()
    print("  - Con FuzzyLang, en lugar de SI/NO, obtenemos:")
    print("    * TRUE: El programa termino (lo vimos terminar)")
    print("    * LOOP: Detectamos un ciclo (probable bucle infinito)")
    print("    * PRO(n): Incertidumbre sobre la terminacion")
    print()
    
    mt = MaquinaTuringFuzzy(max_pasos=100)
    
    # Caso 1: Programa que termina
    print("-" * 80)
    print("CASO 1: Programa que definitivamente TERMINA")
    print("  Programa: def f(n): return n-1 (cuenta regresiva)")
    print("  Entrada: 10")
    print()
    
    estado, confianza = mt.analizar_programa(ejemplo_programa_termina, 10)
    estado_fuzzy = mt.estado_como_fuzzy(estado)
    
    print(f"  Resultado: {estado.value}")
    print(f"  Estado FuzzyLang: {estado_fuzzy}")
    print(f"  Confianza de parada: {confianza}")
    print(f"  Interpretacion: El programa termino en {mt.pasos_ejecutados} pasos")
    print()
    
    # Caso 2: Bucle infinito obvio
    print("-" * 80)
    print("CASO 2: Programa con BUCLE INFINITO obvio")
    print("  Programa: def f(n): return n+1 (incrementa sin parar)")
    print("  Entrada: 0")
    print()
    
    estado, confianza = mt.analizar_programa(ejemplo_programa_bucle_infinito, 0)
    estado_fuzzy = mt.estado_como_fuzzy(estado)
    
    print(f"  Resultado: {estado.value}")
    print(f"  Estado FuzzyLang: {estado_fuzzy}")
    print(f"  Confianza de parada: {confianza}")
    print(f"  Interpretacion: Llevamos {mt.pasos_ejecutados} pasos sin detenernos")
    print(f"  Diagnostico: Probable bucle infinito (PRO={confianza.value}% de que se detenga)")
    print()
    
    # Caso 3: Bucle con salida
    print("-" * 80)
    print("CASO 3: Programa con CICLO que eventualmente TERMINA")
    print("  Programa: Ciclo 0-9 repetido, termina en 10")
    print("  Entrada: 0")
    print()
    
    estado, confianza = mt.analizar_programa(ejemplo_programa_bucle_con_salida, 0)
    estado_fuzzy = mt.estado_como_fuzzy(estado)
    
    print(f"  Resultado: {estado.value}")
    print(f"  Estado FuzzyLang: {estado_fuzzy}")
    print(f"  Confianza de parada: {confianza}")
    print(f"  Interpretacion: Detectamos ciclo pero eventualmente terminara")
    print()
    
    # Analisis teorico
    print("=" * 80)
    print("ANALISIS TEORICO")
    print("=" * 80)
    print()
    print("El LOOP como detector de ciclos:")
    print("  * Si el estado del programa es LOOP(t) = esta oscilando")
    print("  * Oscilacion en estado = bucle en ejecucion")
    print("  * !LOOP = PRO(50) = negar el ciclo = maxima incertidumbre")
    print()
    print("Limitaciones (teorema de Turing sigue vigente):")
    print("  * No podemos garantizar SI/NO para TODOS los programas")
    print("  * Pero podemos dar una PRO(confianza) razonable")
    print("  * Programas muy complejos = PRO(50) = 'no sabemos'")
    print()
    print("Ventaja de FuzzyLang:")
    print("  * En lugar de 'no se puede calcular', decimos:")
    print("    'Hay un 30% de probabilidad de que esto termine'")
    print("  * Esto es util para:")
    print("    - Compiladores (optimizacion de loops)")
    print("    - Sistemas de tiempo real (deteccion de timeouts)")
    print("    - Debugging (identificar sospechas de bucles infinitos)")
    print()
    
    # Ejemplo practico
    print("=" * 80)
    print("EJEMPLO PRACTICO: Timeout Fuzzy")
    print("=" * 80)
    print()
    
    def timeout_fuzzy(func, args, timeout_ms: int = 5000):
        """
        Ejecuta una funcion con timeout fuzzy.
        Si detecta LOOP (ciclo), retorna con PRO(confianza) de incompletion.
        """
        inicio = time.time() * 1000
        estado_previo = None
        ciclos_detectados = 0
        
        try:
            resultado = func(*args)
            tiempo_total = (time.time() * 1000) - inicio
            
            if tiempo_total > timeout_ms:
                # Tardo mas del timeout = tratamos como LOOP
                return None, PRO(10), f"Timeout despues de {tiempo_total:.0f}ms"
            
            return resultado, PRO(100), "Completado exitosamente"
            
        except RecursionError:
            # Recursion infinita = LOOP
            return None, PRO(0), "Recursion infinita detectada"
        except Exception as e:
            return None, PRO(50), f"Error: {e}"
    
    print("Simulando timeout fuzzy...")
    resultado, conf, msg = timeout_fuzzy(ejemplo_programa_termina, [5], 1000)
    print(f"  Funcion terminadora: {msg}, Confianza={conf}")
    
    print()
    print("CONCLUSION:")
    print("  El Halting Problem sigue siendo indecidible en teoria,")
    print("  pero FuzzyLang permite una aproximacion practica:")
    print("  TRUE = Termina, LOOP = Bucle detectado, PRO(n) = No estamos seguros")


if __name__ == "__main__":
    simular_halting_problem()
