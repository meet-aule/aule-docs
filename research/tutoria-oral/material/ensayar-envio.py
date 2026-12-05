"""Ensayo de envío por HTTP local de los tres casos ficticios. Python 3.10+."""
from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import runpy
from threading import Thread

AQUI = Path(__file__).resolve().parent
REFERENCIA = runpy.run_path(str(AQUI / "comprobar-corte.py"))
INSTRUCCION = ("Estima la probabilidad de que la primera selección sea correcta entre quienes "
               "elijan antes de pedir una pista o recibir ayuda matemática. Responde solo con una probabilidad entre 0 y 1.")
FIJOS = {"instruccion": INSTRUCCION, "modelo": "doble-local", "temperatura": 0}
RAMAS = ("sin_dialogo", "con_dialogo")


def serializar(valor):
    return json.dumps(valor, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def recibir_en_local(cargas):
    recibidas = []
    class Receptor(BaseHTTPRequestHandler):
        def do_POST(self):
            if self.path != "/pronostico":
                self.send_error(404)
                return
            datos = self.rfile.read(int(self.headers["Content-Length"]))
            recibidas.append(datos)
            self.send_response(204)
            self.end_headers()

        def log_message(self, *args):
            pass

    with HTTPServer(("127.0.0.1", 0), Receptor) as servidor:
        hilo = Thread(target=servidor.serve_forever, daemon=True)
        hilo.start()
        try:
            for carga in cargas:
                con = HTTPConnection(*servidor.server_address, timeout=5)
                try:
                    con.request("POST", "/pronostico", serializar(carga),
                                headers={"Content-Type": "application/json"})
                    if con.getresponse().status != 204:
                        raise RuntimeError("el receptor local rechazó la petición")
                finally:
                    con.close()
        finally:
            servidor.shutdown()
            hilo.join()
    return recibidas


def preparar(eventos, ficha):
    turnos = []
    for evento in sorted(eventos, key=lambda e: e["llegada"]):
        if evento["tipo"] == "cierre_practica":
            break
        if evento["tipo"] == "turno_final":
            turnos.append({campo: evento[campo] for campo in ("rol", "texto")})
    else:
        raise ValueError("falta el cierre de práctica")
    return [dict(FIJOS, entrada=dict(ficha)),
            dict(FIJOS, entrada=dict(ficha, turnos=turnos))]


def verificar(capturas):
    if len(capturas) != 6:
        raise ValueError("se requieren seis peticiones")
    entradas = {}
    for i, caso in enumerate(("A","B","C")):
        entradas[caso] = {}
        for j,rama in enumerate(RAMAS):
            carga = json.loads(capturas[2*i+j])
            entrada = carga.pop("entrada")
            if carga != FIJOS:
                raise ValueError("la configuración común cambió")
            entradas[caso][rama] = entrada
    REFERENCIA["cotejar"](entradas)


def ensayar():
    cargas = []
    casos = REFERENCIA["casos"]()
    for caso in ("A","B","C"):
        cargas.extend(preparar(casos[caso], REFERENCIA["ficha"]))
    capturas = recibir_en_local(cargas)
    verificar(capturas)
    controles = {}
    for error in ("clave", "turno_tardio"):
        alteradas = deepcopy(cargas)
        if error == "clave":
            alteradas[1]["entrada"]["clave"] = 17
        else:
            tardio = next(e for e in casos["A"] if e["tipo"]=="turno_final" and e["llegada"]==6)
            alteradas[1]["entrada"]["turnos"].append({k:tardio[k] for k in ("rol","texto")})
        try:
            verificar(recibir_en_local(alteradas))
        except ValueError as exc:
            controles[error] = str(exc)
        else:
            raise AssertionError(f"no se detectó {error}")
    return {"entorno":"HTTP local, datos ficticios, receptor sin inferencia",
            "sha256_emisor":sha256(Path(__file__).read_bytes()).hexdigest(),
            "sha256_especificacion":sha256((AQUI/"comprobar-corte.py").read_bytes()).hexdigest(),
            "peticiones":[{"caso":"ABC"[i//2],"rama":RAMAS[i%2],"sha256":sha256(datos).hexdigest(),
                           "cuerpo_utf8":datos.decode()} for i,datos in enumerate(capturas)],
            "controles_negativos_rechazados":controles}

if __name__ == "__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--archivo", type=Path, help="guardar las seis peticiones sintéticas y sus huellas")
    args=parser.parse_args()
    reporte=ensayar()
    if args.archivo:
        args.archivo.write_text(json.dumps(reporte,ensure_ascii=False,indent=2)+"\n", encoding="utf-8")
    print("Seis cargas conformes. El cotejo detectó las dos alteraciones en los cuerpos recibidos.")
