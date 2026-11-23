# Árbol de misiones

Las misiones forman una cadena de prerrequisitos. El recorrido en **preorden** presenta la jerarquía; el recorrido **por niveles** identifica las misiones disponibles.

```mermaid
flowchart TD
  A["Iniciar el rescate"] --> B["Explorar la mazmorra"]
  B --> C["Conseguir la Capa Invisible"]
  C --> D["Conseguir la Llave dorada"]
  D --> E["Derrotar a Dracor y rescatar a la princesa"]
```

La misión siguiente se desbloquea cuando se completa la anterior. Si una acción se deshace y Jack pierde un objeto necesario, el estado de las misiones se recalcula.
