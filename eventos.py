# eventos.py
# Eventos del mapa y sistema de turnos de Jack Mellow usando COLAS (collections.deque)
# Checkpoint 2 - Semana 6 / Guía 6

from collections import deque

from inventario import agregar_objeto


# Eventos que se encolan al iniciar la partida, en orden de llegada.
EVENTOS_DEL_MAPA = [
    {"tipo": "enemigo", "descripcion": "Un secuaz de Goomba sale de las sombras",
     "enemigo": "Secuaz de Goomba", "vida": 60, "dano": 10},
    {"tipo": "mensaje", "descripcion": "Una nota arrugada aparece en el suelo",
     "texto": "\"Jack, Dracor me lleva a lo más profundo de la mazmorra. -- La princesa\""},
    {"tipo": "trampa", "descripcion": "Una trampa de pinchos se activa bajo tus pies",
     "dano": 15},
    {"tipo": "cofre", "descripcion": "Encuentras un cofre viejo junto a la pared",
     "objeto": "Pocion de vida"},
    {"tipo": "enemigo", "descripcion": "Un murciélago gigante se lanza sobre ti",
     "enemigo": "Murcielago gigante", "vida": 30, "dano": 8},
    {"tipo": "hada", "descripcion": "El hada del pub aparece entre destellos",
     "objeto": "Escudo de roble"},
    {"tipo": "trampa", "descripcion": "Una losa se hunde y caen piedras del techo",
     "dano": 10},
    {"tipo": "enemigo", "descripcion": "Goomba en persona te cierra el paso",
     "enemigo": "Goomba", "vida": 60, "dano": 10},
]

TIPOS_EVENTO = ["enemigo", "trampa", "cofre", "hada", "mensaje"]

# Participantes del sistema de turnos (al menos 3).
PARTICIPANTES = [
    {"nombre": "Jack Mellow", "accion": "revisa su equipo y avanza con cautela"},
    {"nombre": "Secuaz de Goomba", "accion": "patrulla los pasillos buscando a Jack"},
    {"nombre": "Goomba", "accion": "envía un nuevo secuaz y le informa a Dracor"},
    {"nombre": "Dracor", "accion": "vigila a la princesa desde lo más profundo"},
]


# ---------- Cola de eventos ----------

def crear_cola_eventos():
    """Crea la cola de eventos del mapa con deque, en orden de llegada."""
    cola = deque()
    for evento in EVENTOS_DEL_MAPA:
        cola.append(dict(evento))  # copia para no modificar la lista original
    return cola


def calcular_dano_jack(inventario):
    """Devuelve el daño de Jack según su arma: la Espada de caballero pega más fuerte."""
    if "Espada de caballero" in inventario:
        return 25
    return 15


def calcular_defensa(inventario):
    """Devuelve cuánto daño bloquea Jack gracias a su equipo."""
    defensa = 0
    if "Escudo de roble" in inventario:
        defensa += 3
    if "Amuleto del hada" in inventario:
        defensa += 2
    return defensa


def combatir(jugador, nombre_enemigo, vida_enemigo, dano_enemigo):
    """Combate por turnos del Checkpoint 1 (ver pseudocodigo_combate.psc): Jack ataca,
    si el enemigo sigue vivo contraataca, y se repite hasta que uno caiga.
    Devuelve True si Jack gana y False si Jack es derrotado."""
    dano_jack = calcular_dano_jack(jugador["inventario"])
    dano_recibido = max(1, dano_enemigo - calcular_defensa(jugador["inventario"]))
    combate_activo = True
    jack_gana = False

    print("  ¡Combate contra " + nombre_enemigo + "!")
    while combate_activo:
        vida_enemigo = vida_enemigo - dano_jack
        print("  Jack ataca. Vida de " + nombre_enemigo + ": " + str(max(0, vida_enemigo)))

        if vida_enemigo <= 0:
            print("  Jack derrotó a " + nombre_enemigo + ".")
            jack_gana = True
            combate_activo = False
        else:
            jugador["vida"] = jugador["vida"] - dano_recibido
            print("  " + nombre_enemigo + " ataca a Jack. Vida de Jack: " + str(max(0, jugador["vida"])))
            if jugador["vida"] <= 0:
                jugador["vida"] = 0
                print("  Jack ha sido derrotado.")
                combate_activo = False

    return jack_gana


def procesar_evento(cola, jugador):
    """Saca el siguiente evento de la cola con popleft (orden de llegada) y aplica su efecto.
    Si la cola está vacía muestra un mensaje y devuelve None sin dar error."""
    if len(cola) == 0:
        print("No quedan eventos en la cola: el pasillo está en silencio.")
        return None

    evento = cola.popleft()
    print("Evento: " + evento["descripcion"] + " (quedan " + str(len(cola)) + " eventos)")
    tipo = evento["tipo"]

    if tipo == "enemigo":
        combatir(jugador, evento["enemigo"], evento["vida"], evento["dano"])
    elif tipo == "trampa":
        dano = max(0, evento["dano"] - calcular_defensa(jugador["inventario"]))
        jugador["vida"] = max(0, jugador["vida"] - dano)
        print("  Jack pierde " + str(dano) + " de vida. Vida de Jack: " + str(jugador["vida"]))
    elif tipo == "cofre" or tipo == "hada":
        agregar_objeto(jugador["inventario"], evento["objeto"])
    elif tipo == "mensaje":
        print("  " + evento["texto"])

    return evento


def devolver_evento(cola, evento):
    """Regresa un evento al FRENTE de la cola con appendleft (se usa al deshacer). Es O(1)."""
    cola.appendleft(evento)


def contar_eventos_de_tipo(cola, tipo):
    """(Guía 6) Cuenta cuántos eventos de un tipo quedan pendientes en la cola."""
    contador = 0
    for evento in cola:
        if evento["tipo"] == tipo:
            contador += 1
    return contador


def invertir_cola(cola):
    """(Guía 6) Devuelve una cola NUEVA con los eventos en orden inverso, sin modificar la original."""
    copia = deque(cola)
    invertida = deque()
    while len(copia) > 0:
        invertida.appendleft(copia.popleft())
    return invertida


# ---------- Sistema de turnos ----------

def crear_turnos():
    """Crea la cola de turnos con los participantes en su orden inicial."""
    cola = deque()
    for participante in PARTICIPANTES:
        cola.append(dict(participante))
    return cola


def siguiente_turno(cola_turnos):
    """Atiende al primero de la cola (popleft) y lo manda al final (append). Devuelve quién jugó."""
    if len(cola_turnos) == 0:
        return None
    participante = cola_turnos.popleft()
    cola_turnos.append(participante)
    return participante


def mostrar_turnos(cola_turnos):
    """Muestra el orden actual de los turnos."""
    nombres = []
    for participante in cola_turnos:
        nombres.append(participante["nombre"])
    print("Orden de turnos: " + " -> ".join(nombres))


def simular_turnos(cola_turnos, rondas):
    """(Guía 6) Simula 'rondas' rondas completas: cada participante juega una vez por ronda."""
    if len(cola_turnos) == 0:
        print("No hay participantes en la cola de turnos.")
        return

    for ronda in range(1, rondas + 1):
        print("-- Ronda " + str(ronda) + " --")
        for _ in range(len(cola_turnos)):
            participante = siguiente_turno(cola_turnos)
            print("  Turno de " + participante["nombre"] + ": " + participante["accion"] + ".")
