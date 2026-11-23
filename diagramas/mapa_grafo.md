# Mapa del grafo de la mazmorra

La mazmorra se genera aleatoriamente en cada partida. Este diagrama muestra la **estructura de ejemplo**, no un mapa fijo. Las conexiones son bidireccionales. BFS busca el camino más corto y DFS recorre las salas alcanzables.

```mermaid
graph TD
  E["Entrada de la Mazmorra"] --- A["Sala nivel 1 — A"]
  E --- B["Sala nivel 1 — B"]
  A --- A1["Sala nivel 2 — Tesoro"]
  A --- A2["Sala nivel 2 — Llave dorada"]
  B --- B1["Sala nivel 2 — Capa Invisible"]
  B --- B2["Sala nivel 2 — Dracor"]
```

**Nota:** los nombres, cantidades y ubicaciones de los objetos pueden cambiar según la generación aleatoria. La sala del jefe requiere Capa Invisible y Llave dorada para permitir el acceso.
