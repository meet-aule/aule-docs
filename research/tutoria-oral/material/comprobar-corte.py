"""Prueba de referencia del corte temporal con datos inventados. Python 3.10+."""
from argparse import ArgumentParser
from copy import deepcopy
import json
from pathlib import Path

# El ordinal de llegada se asigna en el registro de una oportunidad.
# «captura» identifica un turno oral y permite recibir su transcripción más tarde.
ficha = {"grado": 1, "habilidad": "comparación", "dificultad": "baja",
         "formato": "selección entre cifras", "opciones": 2}
prefijo = [
    {"llegada": 1, "tipo": "turno_final", "captura": 1,
     "rol": "tutor", "texto": "¿Cuál es mayor, 12 o 15?"},
    {"llegada": 3, "tipo": "turno_final", "captura": 2,
     "rol": "estudiante", "texto": "Quince."},
    {"llegada": 5, "tipo": "cierre_practica"},
]
continuacion_a = [
    {"llegada": 6, "tipo": "turno_final", "captura": 4,
     "rol": "estudiante", "texto": "Miré la segunda cifra."},
    {"llegada": 7, "tipo": "apertura", "clave": 17},
    {"llegada": 8, "tipo": "seleccion", "valor": 17},
    {"llegada": 9, "tipo": "explicacion", "texto": "Sí, diecisiete."},
]
continuacion_b = [
    {"llegada": 6, "tipo": "turno_final", "captura": 4,
     "rol": "estudiante", "texto": "Lo adiviné."},
    {"llegada": 7, "tipo": "apertura", "clave": 17},
    {"llegada": 8, "tipo": "seleccion", "valor": 14},
    {"llegada": 9, "tipo": "explicacion", "texto": "Comparemos las unidades."},
]

def entradas(eventos):
    cierre, = [e["llegada"] for e in eventos if e["tipo"] == "cierre_practica"]
    turnos = [{"rol": e["rol"], "texto": e["texto"]}
              for e in eventos if e["tipo"] == "turno_final" and e["llegada"] < cierre]
    return {"sin_dialogo": dict(ficha), "con_dialogo": {**ficha, "turnos": turnos}}


def casos():
    cambio_previo = deepcopy(prefijo)
    cambio_previo[1]["texto"] = "Doce."
    return {"A": prefijo + continuacion_a, "B": prefijo + continuacion_b,
            "C": cambio_previo + continuacion_a}


def esperado(respuesta):
    # Especificación independiente del código que recorre los eventos.
    return {"sin_dialogo": dict(ficha), "con_dialogo": {**ficha, "turnos": [
        {"rol": "tutor", "texto": "¿Cuál es mayor, 12 o 15?"},
        {"rol": "estudiante", "texto": respuesta},
    ]}}


def cotejar(capturas):
    if not isinstance(capturas, dict) or set(capturas) != {"A", "B", "C"}:
        raise ValueError("se requieren las tres capturas A, B y C")
    for caso, respuesta in (("A", "Quince."), ("B", "Quince."), ("C", "Doce.")):
        ramas = esperado(respuesta)
        if not isinstance(capturas[caso], dict) or set(capturas[caso]) != set(ramas):
            raise ValueError(f"faltan ramas o sobran campos en el caso {caso}")
        for rama, contenido in ramas.items():
            # La forma canónica ignora el orden de claves, preserva el de los turnos
            # y distingue enteros y booleanos, que Python considera iguales.
            if json.dumps(capturas[caso][rama], sort_keys=True) != json.dumps(contenido, sort_keys=True):
                raise ValueError(f"la entrada de {caso}/{rama} difiere del caso de referencia")


def comprobar_referencia():
    secuencias = casos()
    cotejar({caso: entradas(eventos) for caso, eventos in secuencias.items()})

    def por_captura(eventos):
        cierre, = [e["llegada"] for e in eventos if e["tipo"] == "cierre_practica"]
        return [e["texto"] for e in eventos
                if e["tipo"] == "turno_final" and e["captura"] < cierre]

    assert por_captura(secuencias["A"]) != por_captura(secuencias["B"])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--casos", action="store_true", help="emite las tres secuencias ficticias en JSON")
    grupo.add_argument("--cotejar", type=Path, metavar="ARCHIVO",
                       help="compara el contenido variable enviado en cada rama de cada caso")
    args = parser.parse_args()
    if args.casos:
        print(json.dumps({"ficha": ficha, "secuencias": casos()}, ensure_ascii=False, indent=2))
    elif args.cotejar:
        try:
            cotejar(json.loads(args.cotejar.read_text(encoding="utf-8")))
        except (ValueError, OSError) as error:
            parser.exit(1, f"Cotejo fallido: {error}\n")
        print("Las seis entradas capturadas coinciden con los tres casos de referencia.")
    else:
        comprobar_referencia()
        print("Los tres casos ficticios cumplen la especificación de referencia.")
