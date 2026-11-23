"""Grafo genérico no dirigido con lista de adyacencia, BFS y DFS."""
from collections import deque

class Grafo:
    def __init__(self):
        self.adyacencia = {}

    def agregar_nodo(self, nodo):
        self.adyacencia.setdefault(nodo, set())

    def conectar(self, a, b):
        self.agregar_nodo(a)
        self.agregar_nodo(b)
        self.adyacencia[a].add(b)
        self.adyacencia[b].add(a)

    def vecinos(self, nodo):
        return sorted(self.adyacencia.get(nodo, ()))

    def bfs(self, inicio, destino):
        """Ruta con menor número de aristas, o [] si no existe."""
        if inicio not in self.adyacencia or destino not in self.adyacencia:
            return []
        pendientes = deque([inicio]); anteriores = {inicio: None}
        while pendientes:
            actual = pendientes.popleft()
            if actual == destino:
                ruta = []
                while actual is not None:
                    ruta.append(actual)
                    actual = anteriores[actual]
                return ruta[::-1]
            for vecino in self.vecinos(actual):
                if vecino not in anteriores:
                    anteriores[vecino] = actual
                    pendientes.append(vecino)
        return []

    def dfs(self, inicio):
        """Recorrido de las zonas alcanzables, sin repetir nodos."""
        if inicio not in self.adyacencia:
            return []
        visitados = set(); orden = []; pila = [inicio]
        while pila:
            nodo = pila.pop()
            if nodo in visitados:
                continue
            visitados.add(nodo); orden.append(nodo)
            pila.extend(reversed(self.vecinos(nodo)))
        return orden


def grafo_desde_mazmorra(raiz):
    """Adaptador: convierte salas recursivas en grafo sin modificar el árbol original."""
    grafo = Grafo(); salas = {}
    def recorrer(sala):
        nombre = sala["nombre"]
        grafo.agregar_nodo(nombre); salas[nombre] = sala
        for hija in sala["hijos"]:
            grafo.conectar(nombre, hija["nombre"])
            recorrer(hija)
    recorrer(raiz)
    return grafo, salas
