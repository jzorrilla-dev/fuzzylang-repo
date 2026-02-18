#!/usr/bin/env python3
"""
Mision Fuzzy-1: Simulador de Aterrizaje en Marte

Este ejemplo demuestra como FuzzyLang maneja sistemas con:
- Sensores ruidosos (PRO)
- Seniales oscilantes (LOOP)
- Decisiones criticas (TRUE/FALSE)
"""

import sys
import time
from pathlib import Path

# Add parent directory to path to import fuzzylang
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from fuzzylang import TRUE, FALSE, PRO, LOOP


def clear_line():
    """Clear current terminal line."""
    print("\r" + " " * 70 + "\r", end="")


def main():
    print("INICIANDO MISION FUZZY-1: Aterrizaje en Marte")
    print("=" * 60)
    print()
    
    # Configuracion de sensores
    print("Configurando sensores...")
    
    # Radar de altura: 70% de confiabilidad (30% de error por polvo cosmico)
    radar = PRO(70)
    print(f"   Radar de altura: {radar}")
    
    # Senial de Tierra: Antena oscila cada 1 segundo por rotacion
    antena = LOOP(1000)
    print(f"   Senial de tierra: {antena}")
    
    # Combustible: Estado solido (tenemos combustible)
    combustible = TRUE
    print(f"   Nivel combustible: {combustible}")
    
    print()
    print("REGLA DE ORO DE FUZZYLANG:")
    print('   "Para aterrizar necesito Radar Y Antena Y Combustible"')
    print()
    
    # Crear regla de decision
    decision_aterrizaje = radar & antena & combustible
    print(f"   Regla: {decision_aterrizaje}")
    print()
    
    print("Simulacion en tiempo real:")
    print("   Leyenda: [OK] SEGURO ATERRIZAR | [!!] ESPERAR/PELIGRO")
    print("   " + "-" * 50)
    
    stats = {"safe": 0, "danger": 0, "ticks": 0}
    
    try:
        for tick in range(10):  # 10 segundos de simulacion (reducido para demo)
            # El motor evalua todo el arbol logico en este instante
            es_seguro = decision_aterrizaje.evaluate()
            
            # Actualizar estadisticas
            stats["ticks"] += 1
            if es_seguro:
                stats["safe"] += 1
            else:
                stats["danger"] += 1
            
            # Visualizacion
            estado = "[OK] SEGURO" if es_seguro else "[!!] PELIGRO"
            barra = "#" * (tick + 1)
            espacios = "-" * (10 - tick - 1)
            
            clear_line()
            print(f"   T+{tick:2d}s: {estado} [{barra}{espacios}] {stats['safe']}/{stats['ticks']}", end="")
            
            time.sleep(1)  # Simular tiempo real
            
        print()  # Nueva linea al final
        
    except KeyboardInterrupt:
        print("\n   [!] Simulacion interrumpida por el usuario")
    
    print("   " + "-" * 50)
    print()
    
    # Analisis
    print("ANALISIS DE LA MISION:")
    porcentaje_seguro = (stats["safe"] / stats["ticks"] * 100) if stats["ticks"] > 0 else 0
    print(f"   Ventanas seguras: {stats['safe']}/{stats['ticks']} ({porcentaje_seguro:.1f}%)")
    print()
    
    print("OBSERVACIONES:")
    print("   * El efecto LOOP: Hay momentos con [!!] seguidos = antena en fase 'apagada'")
    print("   * El ruido PRO: Aparecen [!!] solitarias = error aleatorio del radar")
    print("   * Ventana de oportunidad: Aterrizaje solo cuando LOOP positivo Y PRO favorable")
    print()
    
    print("MISION COMPLETADA")
    print()
    print("Por que FuzzyLang funciona aqui?")
    print("   Con logica binaria, el cohete se estrellaria o esperaria para siempre.")
    print("   Con FuzzyLang, el cohete 'siente' cuando la realidad es estable.")


if __name__ == "__main__":
    main()
