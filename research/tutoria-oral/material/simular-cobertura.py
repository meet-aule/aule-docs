"""Variación entre pilotos ficticios. Python 3.10+, sin dependencias."""
from math import ceil, sqrt
from random import Random
from statistics import stdev

MEDIA = 0.70
REPLICAS = 10_000
PLANES = {"Una visita": [1] * 30, "Retorno parcial": [1] * 10 + [2] * 10 + [3] * 10,
          "Tres visitas": [3] * 30}

def simular(visitas, rho):
    rng = Random(451)
    total = sum(visitas)
    valores = []
    for _ in range(REPLICAS):
        pares = 0
        for n in visitas:
            p = MEDIA if rho == 0 else rng.betavariate(MEDIA * (1/rho-1), (1-MEDIA) * (1/rho-1))
            pares += sum(rng.random() < p for _ in range(n))
        valores.append(pares / total)
    valores.sort()
    sd = sqrt(MEDIA*(1-MEDIA)*sum(n*(1+(n-1)*rho) for n in visitas))/total
    assert abs(stdev(valores)-sd) < 0.004
    return valores[ceil(.025*REPLICAS)-1], valores[ceil(.975*REPLICAS)-1]

if __name__ == "__main__":
    for nombre, visitas in PLANES.items():
        for rho in [0,0.4]:
            lo,hi = simular(visitas,rho)
            print(f"{nombre}; {sum(visitas)} reservas; rho={rho:.1f}; {100*lo:.1f}–{100*hi:.1f} %")
