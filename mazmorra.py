# mazmorra.py
# Mazmorra de Dracor generada con RECURSIVIDAD
# Checkpoint 2 - Semana 7 / Guía 7
#
# Cada sala es un diccionario:
#   {"nombre", "nivel", "padre", "hijos", "objeto", "jefe"}
# La mazmorra es un árbol: la entrada es la raíz y cada sala tiene salas hijas.

import random

NOMBRE_ENTRADA = "Entrada de la Mazmorra"

NOMBRES_SALAS = [
    "Pasillo de las Antorchas", "Celda del Prisionero", "Sala de Armaduras",
    "Puente de Cadenas", "Cueva de Murciélagos", "Biblioteca Polvorienta",
    "Cripta de los Caballeros", "Pozo de Goomba", "Bodega de Hidromiel",
    "Forja Abandonada", "Capilla del Dragón", "Salón de los Tapices",
    "Galería de Retratos", "Almacén de Barriles",
]

# Tesoros para las salas más profundas, en orden de reparto.
# La Llave dorada siempre se reparte primero para que la partida se pueda ganar.
TESOROS = ["Capa Invisible", "Llave dorada", "Espada de caballero", "Pocion de vida", "Amuleto del hada",
           "Escudo de roble", "Manzana", "Pocion de vida", "Manzana"]


def crear_sala(nombre, nivel, padre):
    """Crea una sala vacía con su nombre, nivel y sala padre."""
    return {"nombre": nombre, "nivel": nivel, "padre": padre,
            "hijos": [], "objeto": None, "jefe": None}


def generar_sala(nivel, profundidad_max, nombres, padre):
    """Función RECURSIVA que genera una sala y todas las salas que cuelgan de ella.
    Caso base: si la sala está en la profundidad máxima, no tiene hijos.
    Caso recursivo: crea entre 2 y 3 salas hijas (ramificación variable)
    llamándose a sí misma con nivel + 1."""
    if nivel == 0:
        nombre = NOMBRE_ENTRADA
    elif len(nombres) > 0:
        nombre = nombres.pop()
    else:
        nombre = "Pasadizo Secreto " + str(random.randint(1, 99))

    sala = crear_sala(nombre, nivel, padre)

    # Caso base
    if nivel == profundidad_max:
        return sala

    # Caso recursivo
    cantidad_hijos = random.randint(2, 3)
    for _ in range(cantidad_hijos):
        hija = generar_sala(nivel + 1, profundidad_max, nombres, sala)
        sala["hijos"].append(hija)

    return sala


def generar_mazmorra(profundidad_max=2):
    """Genera la mazmorra completa: baraja los nombres, llama a la función recursiva
    y marca las salas más profundas con tesoros y con el jefe final."""
    nombres = list(NOMBRES_SALAS)
    random.shuffle(nombres)
    raiz = generar_sala(0, profundidad_max, nombres, None)
    marcar_salas_profundas(raiz, calcular_profundidad(raiz))
    return raiz


# ---------- Adaptaciones de la Guía 7 ----------

def contar_salas(sala):
    """Cuenta recursivamente todas las salas: esta sala más las de sus hijas."""
    total = 1
    for hija in sala["hijos"]:
        total += contar_salas(hija)
    return total


def contar_salas_por_nivel(sala, conteo=None):
    """(Guía 7) Devuelve un diccionario {nivel: cantidad de salas} recorriendo el árbol."""
    if conteo is None:
        conteo = {}
    conteo[sala["nivel"]] = conteo.get(sala["nivel"], 0) + 1
    for hija in sala["hijos"]:
        contar_salas_por_nivel(hija, conteo)
    return conteo


def calcular_profundidad(sala):
    """(Guía 7) Calcula la profundidad real alcanzada desde esta sala.
    Caso base: una sala sin hijas tiene profundidad 0."""
    if len(sala["hijos"]) == 0:
        return 0
    mayor = 0
    for hija in sala["hijos"]:
        profundidad_hija = calcular_profundidad(hija)
        if profundidad_hija > mayor:
            mayor = profundidad_hija
    return 1 + mayor


def obtener_salas_de_nivel(sala, nivel):
    """Devuelve recursivamente una lista con todas las salas de un nivel dado."""
    if sala["nivel"] == nivel:
        return [sala]
    encontradas = []
    for hija in sala["hijos"]:
        encontradas += obtener_salas_de_nivel(hija, nivel)
    return encontradas


def marcar_salas_profundas(raiz, profundidad):
    """(Guía 7) Marca las salas más profundas: una guarda al jefe Dracor
    y las demás guardan un tesoro que Jack puede recoger."""
    profundas = obtener_salas_de_nivel(raiz, profundidad)
    random.shuffle(profundas)

    profundas[0]["jefe"] = "Dracor"
    for i in range(1, len(profundas)):
        profundas[i]["objeto"] = TESOROS[(i - 1) % len(TESOROS)]


def salas_conectadas(sala):
    """Devuelve las salas a las que se puede ir: primero la sala padre (si existe)
    y luego las salas hijas."""
    conectadas = []
    if sala["padre"] is not None:
        conectadas.append(sala["padre"])
    for hija in sala["hijos"]:
        conectadas.append(hija)
    return conectadas


def mostrar_mazmorra(sala, sala_actual=None, sangria=0):
    """Muestra recursivamente el árbol de la mazmorra con sangría por nivel."""
    if sangria == 0:
        prefijo = ""
    else:
        prefijo = "    " * (sangria - 1) + "|-- "

    linea = prefijo + sala["nombre"]
    if sala["jefe"] is not None:
        linea += "  [Jefe: " + sala["jefe"] + "]"
    if sala["objeto"] is not None:
        linea += "  [Tesoro: " + sala["objeto"] + "]"
    if sala is sala_actual:
        linea += "  <-- Jack está aquí"
    print(linea)

    for hija in sala["hijos"]:
        mostrar_mazmorra(hija, sala_actual, sangria + 1)
