# historial.py
# Historial de acciones de Jack Mellow usando una PILA (lista de Python)
# Checkpoint 2 - Semana 5 / Guía 5
#
# Cada acción es un diccionario con la clave "tipo":
#   "mover", "recoger", "usar" o "soltar"
# y los datos necesarios para poder deshacerla después.
# El tope de la pila es el final de la lista (historial[-1]).


def crear_historial():
    """Crea un historial vacío. La pila es una lista y su tope es el final."""
    return []


def historial_vacio(historial):
    """Devuelve True si no hay ninguna acción registrada."""
    return len(historial) == 0


def registrar_accion(historial, accion):
    """Apila una acción en el tope del historial usando append. Es O(1)."""
    historial.append(accion)


def deshacer_ultima(historial):
    """Saca y devuelve la acción del tope usando pop. Si está vacío devuelve None."""
    if historial_vacio(historial):
        return None
    return historial.pop()


def ver_ultima(historial):
    """Devuelve la última acción sin sacarla de la pila (peek). None si está vacío."""
    if historial_vacio(historial):
        return None
    # Se valida antes porque historial[-1] en una lista vacía da IndexError.
    return historial[-1]


def describir_accion(accion):
    """Devuelve un texto legible que describe una acción del historial."""
    tipo = accion["tipo"]

    if tipo == "mover":
        return "Moverse de " + accion["desde"]["nombre"] + " a " + accion["hacia"]["nombre"]
    if tipo == "recoger":
        return "Recoger " + accion["objeto"] + " en " + accion["sala"]["nombre"]
    if tipo == "usar":
        return "Usar " + accion["objeto"]
    if tipo == "soltar":
        return "Soltar " + accion["objeto"]

    return "Acción desconocida"


def mostrar_historial(historial):
    """Muestra el historial completo, de la acción más reciente a la más antigua."""
    if historial_vacio(historial):
        print("El historial está vacío: Jack todavía no ha hecho ninguna acción.")
        return

    print("Historial (de la más reciente a la más antigua):")
    numero = 1
    for i in range(len(historial) - 1, -1, -1):
        print("  " + str(numero) + ". " + describir_accion(historial[i]))
        numero += 1


# ---------- Funciones de la Guía 5 adaptadas al juego ----------

def contar_acciones_de_tipo(historial, tipo):
    """Cuenta cuántas acciones de un tipo ("mover", "recoger", ...) hay en el historial."""
    contador = 0
    for accion in historial:
        if accion["tipo"] == tipo:
            contador += 1
    return contador


def deshacer_multiples(historial, cantidad):
    """Saca hasta 'cantidad' acciones del tope y las devuelve en el orden en que salieron
    (la más reciente primero). Si la pila se vacía antes, se detiene sin error."""
    deshechas = []
    while len(deshechas) < cantidad and not historial_vacio(historial):
        deshechas.append(historial.pop())
    return deshechas


def invertir_historial(historial):
    """Devuelve una pila NUEVA con el orden invertido: en su tope queda la acción más
    antigua. Usa solo append y pop, y no modifica el historial original."""
    copia = list(historial)
    invertida = []
    while len(copia) > 0:
        invertida.append(copia.pop())
    return invertida
