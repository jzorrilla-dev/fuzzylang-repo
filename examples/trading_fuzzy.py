#!/usr/bin/env python3
"""
Trading Fuzzy: Sistema de Decisiones de Mercado

Aplica FuzzyLang a finanzas:
- PRO: Volatilidad del mercado, probabilidad de tendencia
- LOOP: Ciclos económicos, sesiones de trading
- Decisiones de compra/venta basadas en estados fuzzy
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from fuzzylang import TRUE, FALSE, PRO, LOOP
import random


class EstrategiaTrading:
    """Estrategia de trading basada en logica fuzzy."""
    
    def __init__(self):
        # Indicadores fuzzy
        self.rsi = PRO(50)  # Probabilidad de sobrecompra/sobreventa
        self.volumen = PRO(50)  # Probabilidad de volumen alto
        self.tendencia = LOOP(5000)  # Ciclo de tendencia cada 5 seg
        
    def senal_compra(self) -> bool:
        """
        Regla: Comprar si volumen alto AND tendencia alcista AND no sobrecompra
        """
        # Tendencia alcista = LOOP en fase positiva (simulado con evaluate)
        tendencia_alcista = PRO(70) if self.tendencia.evaluate() else PRO(30)
        
        # No sobrecompra = RSI bajo
        no_sobrecompra = ~self.rsi  # Invertimos: !PRO(60) = PRO(40)
        
        # Señal completa
        senal = self.volumen & tendencia_alcista & no_sobrecompra
        
        return senal.evaluate()
    
    def senal_venta(self) -> bool:
        """
        Regla: Vender si sobrecompra OR tendencia bajista
        """
        sobrecompra = self.rsi
        tendencia_bajista = PRO(70) if not self.tendencia.evaluate() else PRO(30)
        
        senal = sobrecompra | tendencia_bajista
        return senal.evaluate()


def simular_mercado(iteraciones: int = 20):
    """Simula un dia de trading."""
    
    print("=" * 70)
    print("TRADING FUZZY: Simulacion de Decisiones de Mercado")
    print("=" * 70)
    print()
    
    estrategia = EstrategiaTrading()
    
    # Portfolio
    capital = 10000.0
    posicion = 0  # 0 = sin posicion, 1 = comprado
    precio_entrada = 0
    trades = []
    
    print(f"Capital inicial: ${capital:.2f}")
    print(f"Estrategia: Volumen & Tendencia & ~RSI")
    print()
    print("-" * 70)
    
    precio_base = 100.0
    
    for i in range(iteraciones):
        # Simular movimiento de precio
        cambio = random.uniform(-2.0, 2.0)
        precio = precio_base + cambio
        
        # Actualizar indicadores fuzzy aleatoriamente
        estrategia.rsi = PRO(random.randint(30, 70))
        estrategia.volumen = PRO(random.randint(40, 90))
        
        # Evaluar senales
        comprar = estrategia.senal_compra()
        vender = estrategia.senal_venta()
        
        accion = "ESPERAR"
        
        if posicion == 0 and comprar:
            # Comprar
            posicion = 1
            precio_entrada = precio
            accion = "COMPRAR"
            trades.append(('COMPRA', precio))
        elif posicion == 1 and vender:
            # Vender
            ganancia = precio - precio_entrada
            capital += ganancia * 10  # Multiplicador de posicion
            posicion = 0
            accion = f"VENDER (ganancia: ${ganancia:.2f})"
            trades.append(('VENTA', precio, ganancia))
        
        estado = "COMPRADO" if posicion == 1 else "SIN POSICION"
        
        print(f"T+{i:2d}: Precio=${precio:6.2f} | RSI={estrategia.rsi} | Vol={estrategia.volumen} | "
              f"Tend={estrategia.tendencia.evaluate()} | {accion:20s} | {estado}")
    
    # Cerrar posicion si queda abierta
    if posicion == 1:
        ganancia = precio - precio_entrada
        capital += ganancia * 10
        trades.append(('VENTA_FINAL', precio, ganancia))
    
    print("-" * 70)
    print()
    print(f"Capital final: ${capital:.2f}")
    print(f"Retorno: {((capital/10000)-1)*100:.1f}%")
    print(f"Operaciones realizadas: {len(trades)}")
    
    if len(trades) > 0:
        ganancias = [t[2] for t in trades if len(t) > 2]
        if ganancias:
            promedio = sum(ganancias) / len(ganancias)
            print(f"Ganancia promedio por trade: ${promedio:.2f}")
    
    print()
    print("Ventajas de FuzzyLang en Trading:")
    print("  * PRO modela la incertidumbre natural del mercado")
    print("  * LOOP captura ciclos temporales (tendencias)")
    print("  * No se necesitan umbrales rigidos (if precio > X)")
    print("  * Las decisiones son probabilisticas, no deterministicas")


if __name__ == "__main__":
    simular_mercado()
