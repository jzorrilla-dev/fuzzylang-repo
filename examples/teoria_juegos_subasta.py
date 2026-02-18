#!/usr/bin/env python3
"""
Subasta Fuzzy: Teoria de Juegos con Informacion Imperfecta

Escenario: 3 jugadores compiten por un activo (ej: una empresa).
- Cada jugador tiene una valoracion privada del activo con incertidumbre PRO
- El mercado tiene ciclos economicos LOOP (bull/bear)
- Las decisiones de puja dependen de la alineacion de valoraciones y ciclo
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from fuzzylang import TRUE, FALSE, PRO, LOOP, FuzzyState
import random


class Jugador:
    """Un jugador en la subasta fuzzy."""
    
    def __init__(self, nombre: str, valoracion_base: int, confianza: int):
        """
        Args:
            nombre: Identificador del jugador
            valoracion_base: Valor que cree que tiene el activo (0-100)
            confianza: Cuanto confia en su valoracion (0-100)
        """
        self.nombre = nombre
        self.valoracion_base = valoracion_base
        self.confianza = confianza
        self.historial = []
    
    def estrategia(self, ciclo_mercado: FuzzyState) -> FuzzyState:
        """
        Decide su estrategia de puja basada en:
        - Su valoracion (PRO con cierta confianza)
        - El ciclo del mercado (LOOP)
        
        Returns: PRO(n) donde n es la probabilidad de hacer una puja alta
        """
        # Su valoracion es incierta: PRO(confianza) sobre valoracion_base
        valoracion = PRO(self.confianza)
        
        # Si el mercado esta en "bear" (fase negativa del LOOP), reduce su puja
        # Si esta en "bull", aumenta
        # Usamos AND para combinar: valoracion & ciclo
        estrategia_cruda = valoracion & ciclo_mercado
        
        # Normalizamos a PRO para la decision final
        if estrategia_cruda.kind == "PRO":
            return estrategia_cruda
        elif estrategia_cruda.kind == "TRUE":
            return PRO(100)
        elif estrategia_cruda.kind == "FALSE":
            return PRO(0)
        else:  # LOOP
            # En LOOP, usamos la fase actual como probabilidad
            return PRO(50) if estrategia_cruda.evaluate() else PRO(30)
    
    def puja(self, estrategia: FuzzyState) -> float:
        """Genera una puja monetaria basada en la estrategia."""
        # Evaluamos la estrategia (colapsamos PRO a bool)
        quiere_pujar_alto = estrategia.evaluate()
        
        if quiere_pujar_alto:
            # Puja alta: entre 80-100% de su valoracion
            factor = random.uniform(0.8, 1.0)
        else:
            # Puja baja: entre 40-70% de su valoracion
            factor = random.uniform(0.4, 0.7)
        
        monto = self.valoracion_base * factor
        self.historial.append(monto)
        return monto


def simular_subasta(rondas: int = 10):
    """Simula una subasta fuzzy durante varias rondas."""
    
    print("=" * 70)
    print("SUBASTA FUZZY: Teoria de Juegos con Informacion Imperfecta")
    print("=" * 70)
    print()
    
    # Crear jugadores con diferentes perfiles
    jugadores = [
        Jugador("Conservador_A", valoracion_base=80, confianza=90),   # Seguro, valora alto
        Jugador("Arriesgado_B", valoracion_base=60, confianza=50),   # Incierto, valora medio
        Jugador("Especulador_C", valoracion_base=70, confianza=30),  # Muy incierto
    ]
    
    print("JUGADORES:")
    for j in jugadores:
        print(f"  {j.nombre}: Valora activo en {j.valoracion_base}M con {j.confianza}% confianza")
    print()
    
    # Ciclo del mercado: oscila cada 3 rondas (bull/bear)
    ciclo_mercado = LOOP(3000)  # 3 segundos = 3 rondas aprox
    
    print(f"Condicion de mercado: {ciclo_mercado}")
    print("  Fase positiva (BULL) = mercado favorable para pujar alto")
    print("  Fase negativa (BEAR) = mercado desfavorable, pujar bajo")
    print()
    print("-" * 70)
    
    resultados_ronda = []
    
    for ronda in range(1, rondas + 1):
        print(f"\nRONDA {ronda}:")
        
        # Estado actual del mercado
        mercado_bull = ciclo_mercado.evaluate()
        fase = "BULL" if mercado_bull else "BEAR"
        print(f"  Ciclo del mercado: {fase}")
        
        pujas = {}
        
        for jugador in jugadores:
            # Cada jugador forma su estrategia
            estrategia = jugador.estrategia(ciclo_mercado)
            
            # Genera puja
            monto = jugador.puja(estrategia)
            pujas[jugador.nombre] = monto
            
            estado_estrategia = "ALTA" if estrategia.evaluate() else "BAJA"
            print(f"    {jugador.nombre}: Estrategia {estado_estrategia} -> Puja ${monto:.1f}M")
        
        # Determinar ganador (puja mas alta)
        ganador = max(pujas, key=pujas.get)
        monto_ganador = pujas[ganador]
        
        resultados_ronda.append({
            'ronda': ronda,
            'fase': fase,
            'pujas': pujas,
            'ganador': ganador,
            'monto': monto_ganador
        })
        
        print(f"  >> GANADOR RONDA: {ganador} con ${monto_ganador:.1f}M")
    
    # Analisis final
    print("\n" + "=" * 70)
    print("ANALISIS FINAL")
    print("=" * 70)
    
    # Estadisticas por jugador
    print("\nEstadisticas por jugador:")
    for jugador in jugadores:
        pujas_jugador = [r['pujas'][jugador.nombre] for r in resultados_ronda]
        promedio = sum(pujas_jugador) / len(pujas_jugador)
        victorias = sum(1 for r in resultados_ronda if r['ganador'] == jugador.nombre)
        print(f"  {jugador.nombre}:")
        print(f"    Promedio de pujas: ${promedio:.1f}M")
        print(f"    Victorias: {victorias}/{rondas}")
        print(f"    Rango: ${min(pujas_jugador):.1f}M - ${max(pujas_jugador):.1f}M")
    
    # Analisis del mercado
    print("\nEfecto del ciclo de mercado:")
    victorias_bull = sum(1 for r in resultados_ronda if r['fase'] == "BULL")
    victorias_bear = rondas - victorias_bull
    promedio_bull = sum(r['monto'] for r in resultados_ronda if r['fase'] == "BULL") / max(victorias_bull, 1)
    promedio_bear = sum(r['monto'] for r in resultados_ronda if r['fase'] == "BEAR") / max(victorias_bear, 1)
    
    print(f"  Rondas BULL: {victorias_bull} (Precio promedio: ${promedio_bull:.1f}M)")
    print(f"  Rondas BEAR: {victorias_bear} (Precio promedio: ${promedio_bear:.1f}M)")
    
    print("\n" + "-" * 70)
    print("CONCLUSIONES:")
    print("  * Jugadores con alta confianza (PRO alto) mantienen estrategias estables")
    print("  * Jugadores con baja confianza son mas volatiles en sus pujas")
    print("  * El LOOP del mercado modula las estrategias de todos los jugadores")
    print("  * En fase BULL, las pujas tienden a ser mas agresivas")
    print("  * La informacion imperfecta (PRO) crea oportunidades de arbitraje")
    print()


if __name__ == "__main__":
    simular_subasta(rondas=12)
