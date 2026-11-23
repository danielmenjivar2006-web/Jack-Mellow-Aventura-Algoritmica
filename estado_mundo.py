
"""Diccionario de estado del mundo: consultas seguras y resúmenes."""

from copy import deepcopy


def crear_estado(inicio):
    return {
        "ubicacion": inicio,
        "visitadas": {inicio},
        "tiene_capa": False,
        "tiene_llave": False,
        "dracor_derrotado": False,
        "intentos_bloqueados": 0
    }


def consultar(estado, clave, predeterminado=None):
    return estado.get(clave, predeterminado)


def actualizar_desde_jugador(estado, jugador):
    estado["ubicacion"] = jugador["sala"]["nombre"]
    estado["visitadas"].add(estado["ubicacion"])
    estado["tiene_capa"] = "Capa Invisible" in jugador["inventario"]
    estado["tiene_llave"] = "Llave dorada" in jugador["inventario"]


def registrar_bloqueo(estado, destino):
    estado["intentos_bloqueados"] = estado.get("intentos_bloqueados", 0) + 1
    estado["ultimo_bloqueo"] = destino


def borrar_ultimo_bloqueo(estado):
    return estado.pop("ultimo_bloqueo", None)


def resumen_estado(estado):
    return (
        "Ubicación: " + str(estado.get("ubicacion", "desconocida")) +
        " | Salas visitadas: " + str(len(estado.get("visitadas", set()))) +
        " | Capa: " + str(estado.get("tiene_capa", False)) +
        " | Llave: " + str(estado.get("tiene_llave", False))
    )


def filtrar_estados(estado, tipo=bool):
    """Filtra entradas según el tipo de valor."""
    return {
        clave: valor
        for clave, valor in estado.items()
        if isinstance(valor, tipo)
    }


def copia_estado(estado):
    """Crea una copia independiente del estado para poder deshacer cambios."""
    return deepcopy(estado)


def restaurar_estado(estado, anterior):
    """Restaura el estado anterior sin compartir objetos mutables."""
    estado.clear()
    estado.update(copia_estado(anterior))
