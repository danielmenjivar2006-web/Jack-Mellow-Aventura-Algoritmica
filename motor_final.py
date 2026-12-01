"""Motor gráfico: reutiliza las estructuras de los checkpoints."""
from collections import deque
from pathlib import Path
import json
import random
import main as base
from eventos import calcular_dano_jack, calcular_defensa, crear_cola_eventos
from mazmorra import generar_mazmorra, salas_conectadas
from historial import registrar_accion, deshacer_ultima
from estado_mundo import copia_estado, restaurar_estado, actualizar_desde_jugador, registrar_bloqueo

def buscar(inventario, texto):
    return [x for x in inventario if texto.casefold() in x.casefold()]

def ordenar(registros):
    resultado = []
    for registro in registros:
        i = len(resultado)
        while i and resultado[i-1]["puntos"] < registro["puntos"]:
            i -= 1
        resultado.insert(i, registro)
    return resultado

class Partida:
    def __init__(self, semilla=None):
        anterior = random.getstate()
        if semilla is not None:
            random.seed(semilla)
        self.raiz = generar_mazmorra(2)
        random.setstate(anterior)
        self.grafo, self.salas = base.grafo_desde_mazmorra(self.raiz)
        self.jugador = dict(nombre="Jack Mellow", sala=self.raiz, vida=100, vida_max=100,
                            inventario=["Espada oxidada", "Pocion de vida", "Pocion de vida", "Manzana"])
        self.estado = base.crear_estado(self.raiz["nombre"])
        self.misiones = base.ArbolMisiones()
        self.historial = []
        self.eventos = crear_cola_eventos()
        self.turnos = deque()
        self.enemigo = None
        self.resultado = None
        self.mensaje = "Encuentra la capa y la llave. Rescata a la princesa."
        self.puntos = 0

    def guardar(self, tipo):
        registrar_accion(self.historial, dict(tipo=tipo, sala=self.jugador["sala"],
            vida=self.jugador["vida"], inventario=list(self.jugador["inventario"]),
            estado=copia_estado(self.estado), eventos=list(self.eventos),
            objetos={n:s["objeto"] for n,s in self.salas.items()},
            puntos=self.puntos, enemigo=dict(self.enemigo) if self.enemigo else None,
            turnos=list(self.turnos), resultado=self.resultado))

    def sincronizar(self):
        actualizar_desde_jugador(self.estado, self.jugador)
        base.sincronizar_misiones(self.misiones, self.estado)

    def deshacer(self):
        a = deshacer_ultima(self.historial)
        if not a:
            self.mensaje = "Historial vacío."
            return
        for k in ("sala","vida","inventario"):
            self.jugador[k] = a[k]
        restaurar_estado(self.estado,a["estado"])
        self.eventos = deque(a["eventos"])
        self.turnos = deque(a["turnos"])
        self.enemigo = a["enemigo"]
        self.resultado = a["resultado"]
        self.puntos = a["puntos"]
        for n,obj in a["objetos"].items():
            self.salas[n]["objeto"] = obj
        self.sincronizar()
        self.mensaje = "Deshecho: " + a["tipo"]

    def iniciar_combate(self,nombre,vida,dano,jefe=False):
        self.enemigo = dict(nombre=nombre,vida=vida,maximo=vida,dano=dano,jefe=jefe)
        self.turnos = deque(["Jack",nombre])
        self.mensaje = "Combate: " + nombre + ". Pulsa ESPACIO para atacar."

    def mover(self,nombre):
        if self.enemigo or self.resultado:
            self.mensaje = "Termina el combate primero."
            return
        if nombre not in self.grafo.vecinos(self.jugador["sala"]["nombre"]):
            self.mensaje = "Ruta no conectada."
            return
        destino = self.salas[nombre]
        if destino["jefe"] and not (self.estado.get("tiene_capa") and self.estado.get("tiene_llave")):
            registrar_bloqueo(self.estado,nombre)
            self.mensaje = "Bloqueado: necesitas capa y llave."
            return
        self.guardar("mover")
        self.jugador["sala"] = destino
        self.sincronizar()
        self.mensaje = "Llegaste a " + nombre
        if destino["jefe"]:
            self.iniciar_combate("Dracor",90,12,True)
        elif self.eventos:
            e = self.eventos.popleft()
            self.mensaje = e["descripcion"]
            if e["tipo"] == "enemigo":
                self.iniciar_combate(e["enemigo"],e["vida"],e["dano"])
            elif e["tipo"] == "trampa":
                self.jugador["vida"] = max(0,self.jugador["vida"]-max(0,e["dano"]-calcular_defensa(self.jugador["inventario"])))
            elif e["tipo"] in ("cofre","hada"):
                self.jugador["inventario"].append(e["objeto"])
        self.sincronizar()
        if self.jugador["vida"] <= 0:
            self.resultado = "derrota"

    def recoger(self):
        if self.enemigo or self.resultado:
            return
        sala = self.jugador["sala"]
        if not sala["objeto"]:
            self.mensaje = "No hay objeto aquí."
            return
        self.guardar("recoger")
        base.accion_recoger(self.jugador, [], self.estado, self.misiones)
        self.puntos += 100
        self.mensaje = "Objeto recogido. Misiones actualizadas."

    def curar(self):
        if self.resultado:
            return
        inv = self.jugador["inventario"]
        objeto = next((x for x in inv if x in base.OBJETOS_CURATIVOS),None)
        if not objeto or self.jugador["vida"] == 100:
            self.mensaje = "No necesitas curarte o no tienes pociones."
            return
        self.guardar("usar")
        inv.remove(objeto)
        self.jugador["vida"] = min(100,self.jugador["vida"]+base.OBJETOS_CURATIVOS[objeto])
        self.mensaje = "Usaste " + objeto

    def atacar(self):
        if not self.enemigo or self.resultado:
            self.mensaje = "No hay combate activo."
            return
        self.guardar("turno")
        turno = self.turnos.popleft()
        self.turnos.append(turno)
        if turno == "Jack":
            self.enemigo["vida"] -= calcular_dano_jack(self.jugador["inventario"])
            self.mensaje = "Jack ataca. Sigue el enemigo."
            if self.enemigo["vida"] <= 0:
                jefe = self.enemigo["jefe"]
                self.enemigo = None
                self.turnos.clear()
                self.puntos += 200
                self.mensaje = "Enemigo derrotado."
                if jefe:
                    self.estado["dracor_derrotado"] = True
                    self.sincronizar()
                    self.resultado = "victoria"
        else:
            self.jugador["vida"] = max(0,self.jugador["vida"]-max(1,self.enemigo["dano"]-calcular_defensa(self.jugador["inventario"])))
            self.mensaje = turno + " ataca. Sigue Jack."
            if not self.jugador["vida"]:
                self.resultado = "derrota"
