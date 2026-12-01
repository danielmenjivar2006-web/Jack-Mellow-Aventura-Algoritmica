# main.py
# Proyecto: Aventura Algorítmica - Jack Mellow
# Checkpoint 2: historial con pilas, eventos con colas y mazmorra recursiva
#
# Archivo central: importa las funciones de cada módulo y las integra en la partida.

from grafo import grafo_desde_mazmorra
from misiones import ArbolMisiones
from estado_mundo import (crear_estado, consultar, actualizar_desde_jugador,
                          registrar_bloqueo, borrar_ultimo_bloqueo,
                          resumen_estado, filtrar_estados, copia_estado, restaurar_estado)

from inventario import (
    agregar_objeto,
    usar_objeto,
    soltar_objeto,
    contar_objeto,
    objeto_mas_repetido,
    reemplazar_objeto,
    objetos_unicos,
)
from historial import (
    crear_historial,
    historial_vacio,
    registrar_accion,
    deshacer_ultima,
    ver_ultima,
    describir_accion,
    mostrar_historial,
    contar_acciones_de_tipo,
    deshacer_multiples,
    invertir_historial,
)
from eventos import (
    TIPOS_EVENTO,
    crear_cola_eventos,
    procesar_evento,
    devolver_evento,
    contar_eventos_de_tipo,
    combatir,
    crear_turnos,
    mostrar_turnos,
    simular_turnos,
)
from mazmorra import (
    generar_mazmorra,
    contar_salas,
    contar_salas_por_nivel,
    calcular_profundidad,
    salas_conectadas,
    mostrar_mazmorra,
)

PROFUNDIDAD_MAZMORRA = 2
VIDA_DRACOR = 90
DANO_DRACOR = 12
OBJETOS_CURATIVOS = {"Pocion de vida": 30, "Manzana": 10}
TIPOS_ACCION = ["mover", "recoger", "usar", "soltar"]


# ---------- Utilidades de entrada ----------

def leer_entero(mensaje, minimo, maximo, mensaje_error):
    """Lee un número entero entre minimo y maximo. Si el usuario escribe texto,
    0, un negativo o un número fuera de rango, muestra mensaje_error y devuelve None."""
    texto = input(mensaje).strip()
    try:
        numero = int(texto)
    except ValueError:
        print(mensaje_error)
        return None

    if numero < minimo or numero > maximo:
        print(mensaje_error)
        return None
    return numero


def mostrar_menu():
    """Muestra el menú principal de la partida."""
    print("1. Moverse              2. Recoger objeto       3. Ver inventario")
    print("4. Deshacer acción      5. Deshacer varias      6. Ver historial")
    print("7. Ver turnos y eventos 8. Ver mapa             9. Salir")
    print("10. Buscar ruta BFS    11. Explorar DFS       12. Misiones y estado")


# ---------- Acciones del jugador ----------

def accion_moverse(jugador, historial, cola_eventos, grafo, estado, misiones):
    """Mueve a Jack a una sala conectada, registra el movimiento en la pila y
    procesa el siguiente evento de la cola. Devuelve "victoria", "derrota" o None."""
    conectadas = [s for s in salas_conectadas(jugador["sala"])
                  if s["nombre"] in grafo.vecinos(jugador["sala"]["nombre"])]
    opciones = []
    for i in range(len(conectadas)):
        sala = conectadas[i]
        etiqueta = str(i + 1) + ") " + sala["nombre"]
        if sala is jugador["sala"]["padre"]:
            etiqueta += " (regresar)"
        opciones.append(etiqueta)
    print("Salas conectadas: " + "   ".join(opciones))

    eleccion = leer_entero("Elige una sala: ", 1, len(conectadas),
                           "Esa sala no existe o no está conectada. Elige del 1 al "
                           + str(len(conectadas)) + ".")
    if eleccion is None:
        return None

    destino = conectadas[eleccion - 1]
    if destino["jefe"] is not None and not (consultar(estado, "tiene_capa", False)
                                                 and consultar(estado, "tiene_llave", False)):
        print("El calabozo de Dracor exige la Capa Invisible y la Llave dorada.")
        registrar_bloqueo(estado, destino["nombre"])
        return None

    estado_antes = copia_estado(estado)
    origen = jugador["sala"]
    vida_antes = jugador["vida"]
    jugador["sala"] = destino
    print("Te mueves a: " + destino["nombre"])

    evento = procesar_evento(cola_eventos, jugador)
    actualizar_desde_jugador(estado, jugador)
    sincronizar_misiones(misiones, estado)
    registrar_accion(historial, {"tipo": "mover", "desde": origen, "hacia": destino,
                                 "evento": evento, "vida_antes": vida_antes,
                                 "estado_antes": estado_antes})

    if jugador["vida"] <= 0:
        return "derrota"

    if destino["objeto"] is not None:
        print("Aquí brilla algo: " + destino["objeto"] + ". (Opción 2 para recogerlo)")

    if destino["jefe"] is not None:
        print("¡" + destino["jefe"] + " te espera aquí con la princesa encadenada!")
        if combatir(jugador, destino["jefe"], VIDA_DRACOR, DANO_DRACOR):
            estado["dracor_derrotado"] = True
            misiones.completar("dracor")
            return "victoria"
        return "derrota"

    return None


def accion_recoger(jugador, historial, estado, misiones):
    """Recoge el tesoro de la sala actual y lo agrega al inventario del Checkpoint 1."""
    sala = jugador["sala"]
    if sala["objeto"] is None:
        print("No hay nada que recoger en " + sala["nombre"] + ".")
        return

    estado_antes = copia_estado(estado)
    objeto = sala["objeto"]
    inventario = jugador["inventario"]
    reemplazo = objeto == "Espada de caballero" and "Espada oxidada" in inventario

    if reemplazo:
        print("Jack cambia su Espada oxidada por la Espada de caballero.")
        reemplazar_objeto(inventario, "Espada oxidada", objeto)
    else:
        agregar_objeto(inventario, objeto)

    sala["objeto"] = None
    actualizar_desde_jugador(estado, jugador)
    if objeto == "Capa Invisible":
        misiones.completar("capa")
    if objeto == "Llave dorada":
        misiones.completar("llave")
    sincronizar_misiones(misiones, estado)
    registrar_accion(historial, {"tipo": "recoger", "objeto": objeto,
                                 "sala": sala, "reemplazo": reemplazo,
                                 "estado_antes": estado_antes})


def menu_inventario(jugador, historial, estado, misiones):
    """Muestra el inventario y permite usar o soltar un objeto."""
    inventario = jugador["inventario"]
    if len(inventario) == 0:
        print("El inventario está vacío.")
        return

    tipos = objetos_unicos(inventario)
    print("\nInventario de Jack:")
    for i in range(len(tipos)):
        print("  " + str(i + 1) + ") " + tipos[i] + " x" + str(contar_objeto(inventario, tipos[i])))
    print("Objeto más repetido: " + objeto_mas_repetido(inventario))

    print("1. Usar un objeto   2. Soltar un objeto   3. Volver")
    sub = leer_entero("Opción: ", 1, 3, "Opción no válida. Elige un número del 1 al 3.")
    if sub is None or sub == 3:
        return

    numero = leer_entero("Número del objeto: ", 1, len(tipos),
                         "Ese objeto no existe. Elige un número del 1 al " + str(len(tipos)) + ".")
    if numero is None:
        return
    objeto = tipos[numero - 1]
    estado_antes = copia_estado(estado)

    if sub == 1:
        if objeto not in OBJETOS_CURATIVOS:
            print(objeto + " no se consume: Jack lo lleva equipado.")
            return
        if jugador["vida"] == jugador["vida_max"]:
            print("Jack ya tiene la vida completa. Mejor guardar " + objeto + ".")
            return
        vida_antes = jugador["vida"]
        usar_objeto(inventario, objeto)
        jugador["vida"] = min(jugador["vida_max"], jugador["vida"] + OBJETOS_CURATIVOS[objeto])
        print("Vida de Jack: " + str(jugador["vida"]))
        registrar_accion(historial, {"tipo": "usar", "objeto": objeto, "vida_antes": vida_antes, "estado_antes": estado_antes})
    else:
        soltar_objeto(inventario, objeto)
        actualizar_desde_jugador(estado, jugador)
        sincronizar_misiones(misiones, estado)
        registrar_accion(historial, {"tipo": "soltar", "objeto": objeto, "estado_antes": estado_antes})


# ---------- Deshacer (backtracking) ----------

def revertir_accion(accion, jugador, cola_eventos, estado, misiones):
    """Deshace los efectos de una acción que ya salió de la pila."""
    tipo = accion["tipo"]
    inventario = jugador["inventario"]

    if tipo == "mover":
        jugador["sala"] = accion["desde"]
        jugador["vida"] = accion["vida_antes"]
        print("Deshaces el movimiento: vuelves a " + accion["desde"]["nombre"]
              + " (vida de Jack: " + str(jugador["vida"]) + ")")
        evento = accion["evento"]
        if evento is not None:
            if evento["tipo"] in ("cofre", "hada") and evento["objeto"] in inventario:
                soltar_objeto(inventario, evento["objeto"])
            devolver_evento(cola_eventos, evento)
            print("El evento \"" + evento["descripcion"] + "\" regresa al frente de la cola ("
                  + str(len(cola_eventos)) + " eventos pendientes).")

    elif tipo == "recoger":
        if accion["reemplazo"]:
            reemplazar_objeto(inventario, accion["objeto"], "Espada oxidada")
        else:
            soltar_objeto(inventario, accion["objeto"])
        accion["sala"]["objeto"] = accion["objeto"]
        print("Deshaces la recogida: " + accion["objeto"] + " vuelve a " + accion["sala"]["nombre"] + ".")

    elif tipo == "usar":
        agregar_objeto(inventario, accion["objeto"])
        jugador["vida"] = accion["vida_antes"]
        print("Deshaces el uso: la vida de Jack vuelve a " + str(jugador["vida"]) + ".")

    elif tipo == "soltar":
        agregar_objeto(inventario, accion["objeto"])
        print("Deshaces: Jack recupera " + accion["objeto"] + ".")

    if "estado_antes" in accion:
        restaurar_estado(estado, accion["estado_antes"])
        # Las misiones se recalculan con el estado actual: un objeto perdido
        # deja de completar su misión; las posteriores se bloquean también.
        sincronizar_misiones(misiones, estado)


def sincronizar_misiones(misiones, estado):
    misiones.nodos["explorar"]["completa"] = len(estado["visitadas"]) >= 2
    misiones.nodos["capa"]["completa"] = (misiones.nodos["explorar"]["completa"]
                                              and estado.get("tiene_capa", False))
    misiones.nodos["llave"]["completa"] = (misiones.nodos["capa"]["completa"]
                                               and estado.get("tiene_llave", False))
    misiones.nodos["dracor"]["completa"] = (misiones.nodos["llave"]["completa"]
                                                 and estado.get("dracor_derrotado", False))


def opcion_deshacer(jugador, historial, cola_eventos, estado, misiones):
    """Deshace la última acción con pop."""
    accion = deshacer_ultima(historial)
    if accion is None:
        print("No hay acciones que deshacer: el historial está vacío.")
        return
    revertir_accion(accion, jugador, cola_eventos, estado, misiones)


def opcion_deshacer_varias(jugador, historial, cola_eventos, estado, misiones):
    """Deshace varias acciones seguidas usando deshacer_multiples."""
    if historial_vacio(historial):
        print("No hay acciones que deshacer: el historial está vacío.")
        return
    total = len(historial)
    cantidad = leer_entero("¿Cuántas acciones quieres deshacer? (1 a " + str(total) + "): ", 1, total,
                           "Cantidad no válida. Escribe un número del 1 al " + str(total) + ".")
    if cantidad is None:
        return
    for accion in deshacer_multiples(historial, cantidad):
        revertir_accion(accion, jugador, cola_eventos, estado, misiones)


def opcion_ver_historial(historial):
    """Muestra la última acción, el historial completo, el conteo por tipo y el recorrido."""
    if historial_vacio(historial):
        print("El historial está vacío: Jack todavía no ha hecho ninguna acción.")
        return

    print("Última acción: " + describir_accion(ver_ultima(historial)))
    mostrar_historial(historial)

    conteos = []
    for tipo in TIPOS_ACCION:
        conteos.append(tipo + ": " + str(contar_acciones_de_tipo(historial, tipo)))
    print("Acciones por tipo -> " + ", ".join(conteos))

    # Recorrido desde el inicio: la pila invertida tiene en su tope la acción más antigua.
    invertida = invertir_historial(historial)
    recorrido = []
    while len(invertida) > 0:
        accion = invertida.pop()
        if accion["tipo"] == "mover":
            if len(recorrido) == 0:
                recorrido.append(accion["desde"]["nombre"])
            recorrido.append(accion["hacia"]["nombre"])
    if len(recorrido) > 0:
        print("Recorrido desde el inicio: " + " -> ".join(recorrido))


def opcion_turnos_y_eventos(cola_turnos, cola_eventos):
    """Simula una ronda completa de turnos y muestra los eventos pendientes."""
    mostrar_turnos(cola_turnos)
    simular_turnos(cola_turnos, 1)

    print("Eventos pendientes en la cola: " + str(len(cola_eventos)))
    if len(cola_eventos) > 0:
        print("  Próximo evento: " + cola_eventos[0]["descripcion"])
        for tipo in TIPOS_EVENTO:
            cantidad = contar_eventos_de_tipo(cola_eventos, tipo)
            if cantidad > 0:
                print("  " + tipo + ": " + str(cantidad))


# ---------- Partida ----------

def jugar():
    """Ciclo principal de la partida."""
    print("======================================")
    print("     AVENTURA DE JACK MELLOW")
    print("      La Mazmorra de Dracor")
    print("======================================")
    print("\nDracor, con ayuda de Goomba, ha secuestrado a la princesa.")
    print("Jack Mellow fue expulsado del castillo y comienza su misión de rescate.")
    print("\nEn el pub medieval, el hada le entrega objetos para el viaje:")

    jugador = {"nombre": "Jack Mellow", "vida": 100, "vida_max": 100,
               "sala": None, "inventario": []}
    agregar_objeto(jugador["inventario"], "Pocion de vida")
    agregar_objeto(jugador["inventario"], "Pocion de vida")
    agregar_objeto(jugador["inventario"], "Manzana")
    agregar_objeto(jugador["inventario"], "Espada oxidada")

    print("\nTras cruzar el bosque, Jack encuentra la entrada a la mazmorra...")
    raiz = generar_mazmorra(PROFUNDIDAD_MAZMORRA)
    jugador["sala"] = raiz
    grafo, salas_por_nombre = grafo_desde_mazmorra(raiz)
    estado = crear_estado(raiz["nombre"])
    misiones = ArbolMisiones()

    por_nivel = contar_salas_por_nivel(raiz)
    textos_nivel = []
    for nivel in sorted(por_nivel):
        textos_nivel.append("nivel " + str(nivel) + ": " + str(por_nivel[nivel]))
    print("Mazmorra generada: " + str(contar_salas(raiz)) + " salas, profundidad "
          + str(calcular_profundidad(raiz)))
    print("Salas por nivel -> " + ", ".join(textos_nivel))
    mostrar_mazmorra(raiz, jugador["sala"])

    historial = crear_historial()
    cola_eventos = crear_cola_eventos()
    cola_turnos = crear_turnos()
    print("Eventos esperando en la cola: " + str(len(cola_eventos)))
    print("Objetivo: encuentra la Capa Invisible y la Llave dorada para llegar a Dracor.")
    print("Usa BFS, DFS y el árbol de misiones desde el menú.")

    resultado = None
    jugando = True
    while jugando:
        print("\nEstás en: " + jugador["sala"]["nombre"] + "  |  Vida de Jack: "
              + str(jugador["vida"]) + "/" + str(jugador["vida_max"]))
        mostrar_menu()
        opcion = leer_entero("Opción: ", 1, 12, "Opción no válida. Elige un número del 1 al 12.")
        if opcion is None:
            continue

        if opcion == 1:
            resultado = accion_moverse(jugador, historial, cola_eventos, grafo, estado, misiones)
            if resultado is not None:
                jugando = False
        elif opcion == 2:
            accion_recoger(jugador, historial, estado, misiones)
        elif opcion == 3:
            menu_inventario(jugador, historial, estado, misiones)
        elif opcion == 4:
            opcion_deshacer(jugador, historial, cola_eventos, estado, misiones)
        elif opcion == 5:
            opcion_deshacer_varias(jugador, historial, cola_eventos, estado, misiones)
        elif opcion == 6:
            opcion_ver_historial(historial)
        elif opcion == 7:
            opcion_turnos_y_eventos(cola_turnos, cola_eventos)
        elif opcion == 8:
            mostrar_mazmorra(raiz, jugador["sala"])
        elif opcion == 10:
            print("Destinos de la mazmorra:")
            for nombre in sorted(salas_por_nombre):
                print("  - " + nombre)
            destino = input("Destino para BFS: ").strip()
            ruta = grafo.bfs(jugador["sala"]["nombre"], destino)
            if ruta:
                print("Ruta más corta (" + str(len(ruta) - 1) + " conexiones): " + " -> ".join(ruta))
                if salas_por_nombre[destino]["jefe"] and not (estado.get("tiene_capa") and estado.get("tiene_llave")):
                    print("Aviso: la ruta existe, pero el acceso final está bloqueado por objetos.")
            else:
                print("No existe una ruta hasta ese destino, o la sala no existe.")
        elif opcion == 11:
            print("Zonas alcanzables por DFS: " + " -> ".join(grafo.dfs(jugador["sala"]["nombre"])))
        elif opcion == 12:
            sincronizar_misiones(misiones, estado)
            misiones.mostrar()
            print(resumen_estado(estado))
            print("Banderas del mundo:", filtrar_estados(estado))
            if estado.get("ultimo_bloqueo"):
                print("Último acceso bloqueado:", estado.get("ultimo_bloqueo"))
        elif opcion == 9:
            print("Jack abandona la mazmorra por ahora. ¡La princesa sigue esperando!")
            jugando = False

    print("\n======================================")
    if resultado == "victoria":
        print("¡Jack derrotó a Dracor y rescató a la princesa! VICTORIA")
    elif resultado == "derrota":
        print("Jack ha caído en la mazmorra. FIN DE LA PARTIDA")
    print("Movimientos realizados: " + str(contar_acciones_de_tipo(historial, "mover")))
    print("Objetos recogidos: " + str(contar_acciones_de_tipo(historial, "recoger")))
    print("======================================")


if __name__ == "__main__":
    try:
        import sys
        if "--consola" in sys.argv or not sys.stdin.isatty():
            jugar()
        else:
            try:
                from interfaz import jugar_grafico
            except ImportError:
                print("Instala Pygame: python -m pip install -r requirements.txt")
                jugar()
            else:
                jugar_grafico()
    except (KeyboardInterrupt, EOFError):
        print("\nPartida interrumpida. ¡Hasta la próxima!")
