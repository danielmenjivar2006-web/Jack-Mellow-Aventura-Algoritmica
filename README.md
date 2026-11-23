# Jack Mellow — Checkpoint 3

Aventura medieval en consola: Jack debe encontrar la **Capa Invisible** y la **Llave dorada**, infiltrarse en el calabozo de Dracor y rescatar a la princesa. Se amplió el código del Checkpoint 2 sin eliminar el inventario, las pilas, las colas ni la mazmorra recursiva.

## Ejecutar

Se necesita **Python 3.8+**, sin paquetes externos. Desde la carpeta del proyecto:

```bash
python main.py
```

Para las pruebas:

```bash
python -m unittest discover -s pruebas -v
```

El menú conserva las opciones 1–9 del Checkpoint 2 y agrega **10. Buscar ruta BFS**, **11. Explorar DFS** y **12. Misiones y estado**. Se puede escribir `9` para salir. En opciones numéricas, texto, cero, negativos y valores fuera de rango muestran error sin cerrar el juego.

## Funcionalidades acumuladas

- **Checkpoint 1:** inventario con listas; agregar, usar, soltar, contar, reemplazar y consultar objetos; combate por turnos.
- **Checkpoint 2:** pila de historial y deshacer una o varias acciones; cola de eventos y turnos; mazmorra generada recursivamente con tesoros y jefe.
- **Checkpoint 3:** grafo genérico y rutas BFS/DFS; árbol de misiones con desbloqueos y recorridos; diccionario de estado; acceso condicionado por Capa Invisible y Llave dorada; pruebas de casos límite.

## Grafo — `grafo.py`

La clase `Grafo` usa un **diccionario de conjuntos de adyacencia** y sirve para cualquier red de nodos, no solo para la mazmorra. `grafo_desde_mazmorra` conecta el grafo a las salas recursivas existentes. El movimiento de Jack valida las conexiones con el grafo. **BFS** devuelve la ruta con menos conexiones hacia una sala, y **DFS** enumera las salas alcanzables. Si no existe la sala o la ruta, se devuelve una lista vacía y se muestra un mensaje. BFS calcula conexiones físicas; una ruta puede seguir bloqueada por requisitos de misión, que se advierten en pantalla.

Complejidad: agregar nodo **O(1)** promedio; conectar **O(1)** promedio; BFS y DFS **O(V + E)** para recorridos de adyacencia (la implementación ordena vecinos al mostrarlos, lo que añade coste de ordenación por vértice); memoria **O(V + E)**.

![Mapa del grafo](diagramas/mapa_grafo.png)

## Árbol — `misiones.py`

`ArbolMisiones` representa las dependencias de la aventura: **Iniciar → Explorar → Capa Invisible → Llave dorada → Dracor**. El árbol es apropiado porque cada misión requiere completar la anterior. Los recorridos **preorden** y **por niveles** se usan en la opción 12 para mostrar la jerarquía con sangría y las misiones disponibles. Recoger objetos cambia el estado de las misiones; perderlos o deshacer una acción vuelve a bloquear lo que corresponda. Consultar/completar un nodo es **O(1)** promedio por clave; preorden y por niveles **O(n)** en tiempo y **O(n)** en espacio para los resultados.

![Árbol de misiones](diagramas/arbol_misiones.png)

## Diccionario — `estado_mundo.py`

El diccionario `estado` guarda `ubicacion`, `visitadas`, `tiene_capa`, `tiene_llave`, `dracor_derrotado`, `intentos_bloqueados` y opcionalmente `ultimo_bloqueo`. Es apropiado para consultar y actualizar condiciones por claves únicas, con `.get()` para claves inexistentes. `registrar_bloqueo` **inserta/actualiza** una clave; `borrar_ultimo_bloqueo` la **elimina** con `pop`; `resumen_estado` resume el progreso y `filtrar_estados` filtra banderas booleanas. Consulta, inserción, actualización y eliminación son **O(1)** promedio; filtrar es **O(n)**. Una búsqueda en lista sin índice sería **O(n)**.

## Integración y deshacer

Al moverse, el **grafo** verifica que las salas estén conectadas; el **diccionario** registra la ubicación y las salas visitadas; el **árbol** desbloquea la misión de exploración. Recoger la capa o la llave modifica inventario, diccionario y misiones. La entrada al jefe requiere **ambos objetos**, además de una conexión válida. La **pila** registra un snapshot del estado anterior de cada acción: al deshacer, se restauran ubicación, inventario, eventos de la cola y diccionario, y se recalculan los desbloqueos del árbol. Los intentos bloqueados no se apilan porque no modifican la partida ni consumen un turno. El combate final concluye la partida y no permite deshacer después del cierre.

## Casos límite y pruebas

Se prueban: BFS/DFS con nodos inexistentes o aislados, misión inexistente/repetida/bloqueada, consulta de clave inexistente, restauración de diccionario, tesoros obligatorios en mazmorras aleatorias, y deshacer la recogida de la capa. El menú principal valida texto, `0`, negativos y números fuera de rango. Se conserva la cola vacía y el historial vacío sin excepciones. Ver `pruebas/test_estructuras.py` y `evidencia_ejecucion.txt`.

## Archivos

```text
main.py                 # Menú, partida e integración
inventario.py           # Listas (CP1)
historial.py            # Pila y deshacer (CP2)
eventos.py              # Cola y combate (CP2)
mazmorra.py             # Generación recursiva (CP2)
grafo.py                # Grafo genérico, BFS y DFS (CP3)
misiones.py             # Árbol de misiones (CP3)
estado_mundo.py         # Diccionario de estado (CP3)
pruebas/test_estructuras.py
diagramas/mapa_grafo.png
diagramas/arbol_misiones.png
evidencia_ejecucion.txt
```

## Participación del equipo (completar con aportes reales)

| Integrante / GitHub | Aporte real | Commits / PR |
|---|---|---|
| Integrante 1 | Grafo y navegación | Pendiente |
| Integrante 2 | Árbol de misiones | Pendiente |
| Integrante 3 | Estado del mundo | Pendiente |
| Integrante 4 | Integración, pruebas y documentación | Pendiente |

La tabla debe completarse con las contribuciones **efectivamente realizadas**. No atribuir trabajo no realizado. El tag final del repositorio será `checkpoint-3`.
