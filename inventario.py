# inventario.py
# Sistema de inventario de Jack Mellow
# Guía 3 - Uso de listas y funciones (Checkpoint 1, se mantiene igual)


def agregar_objeto(inventario, objeto):
    """Agrega un objeto al inventario."""
    inventario.append(objeto)
    print(objeto + " agregado al inventario.")
    return True


def usar_objeto(inventario, objeto):
    """Usa un objeto del inventario y elimina una unidad."""
    if objeto not in inventario:
        print("No tienes " + objeto + " para usar.")
        return False

    inventario.remove(objeto)
    print("Jack usó " + objeto + ".")
    return True


def soltar_objeto(inventario, objeto):
    """Suelta un objeto del inventario."""
    if objeto not in inventario:
        print("No tienes " + objeto + " para soltar.")
        return False

    inventario.remove(objeto)
    print(objeto + " fue retirado del inventario.")
    return True


def contar_objeto(inventario, objeto):
    """Cuenta cuántas veces aparece un objeto."""
    contador = 0

    for item in inventario:
        if item == objeto:
            contador += 1

    return contador


def vaciar_inventario(inventario):
    """Vacía el inventario usando soltar_objeto()."""
    while len(inventario) > 0:
        soltar_objeto(inventario, inventario[0])

    print("Inventario vaciado por completo.")


def objeto_mas_repetido(inventario):
    """Devuelve el objeto que más se repite."""
    if len(inventario) == 0:
        return None

    mas_repetido = inventario[0]
    mayor_cantidad = contar_objeto(inventario, mas_repetido)

    for objeto in inventario:
        cantidad = contar_objeto(inventario, objeto)

        if cantidad > mayor_cantidad:
            mas_repetido = objeto
            mayor_cantidad = cantidad

    return mas_repetido


def reemplazar_objeto(inventario, nombre_viejo, nombre_nuevo):
    """Reemplaza un objeto existente por otro."""
    if nombre_viejo not in inventario:
        print("No tienes " + nombre_viejo + " para reemplazar.")
        return False

    soltar_objeto(inventario, nombre_viejo)
    agregar_objeto(inventario, nombre_nuevo)
    return True


def objetos_unicos(inventario):
    """Devuelve una lista nueva sin objetos repetidos."""
    unicos = []

    for objeto in inventario:
        if objeto not in unicos:
            unicos.append(objeto)

    return unicos
