from lark import Lark
from importlib.resources import files

grammar = files("fuzzylang").joinpath("fuzzylang.lark").read_text()
parser = Lark(grammar, parser="earley")

tests = [
    "caliente(sensor1) => TRUE",
    "falla(motor3) => PRO(80)",
    "latido(corazon) => LOOP(500)",
    "rule alerta(X) if caliente(X) & activo(X)",
    "rule critico(X) if falla(X) | ~apagado(X)",
    "rule sincronizado(X, Y) if latido(X) & latido(Y)",
    "alerta(sensor1)?",
    "critico(motor3)?",
]

for test in tests:
    try:
        tree = parser.parse(test)
        print(f"OK  {test}")
    except Exception as e:
        print(f"ERR {test}")
        print(f"    {e}")