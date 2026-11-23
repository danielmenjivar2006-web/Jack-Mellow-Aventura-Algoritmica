"""Árbol de misiones con prerrequisitos y dos recorridos útiles."""
from collections import deque

class ArbolMisiones:
    def __init__(self):
        self.nodos = {
            "iniciar": {"titulo": "Iniciar el rescate", "padre": None, "hijos": ["explorar"], "completa": True},
            "explorar": {"titulo": "Explorar la mazmorra", "padre": "iniciar", "hijos": ["capa"], "completa": False},
            "capa": {"titulo": "Conseguir la Capa Invisible", "padre": "explorar", "hijos": ["llave"], "completa": False},
            "llave": {"titulo": "Conseguir la Llave dorada", "padre": "capa", "hijos": ["dracor"], "completa": False},
            "dracor": {"titulo": "Derrotar a Dracor y rescatar a la princesa", "padre": "llave", "hijos": [], "completa": False},
        }

    def disponible(self, clave):
        nodo = self.nodos.get(clave)
        if nodo is None:
            return False
        padre = nodo["padre"]
        return padre is None or self.nodos[padre]["completa"]

    def completar(self, clave):
        nodo = self.nodos.get(clave)
        if nodo is None or nodo["completa"] or not self.disponible(clave):
            return False
        nodo["completa"] = True
        return True

    def preorden(self, clave="iniciar", profundidad=0):
        nodo = self.nodos.get(clave)
        if nodo is None:
            return []
        resultado = [(profundidad, clave, nodo["titulo"], nodo["completa"])]
        for hijo in nodo["hijos"]:
            resultado.extend(self.preorden(hijo, profundidad + 1))
        return resultado

    def por_niveles(self):
        cola = deque(["iniciar"]); resultado = []
        while cola:
            clave = cola.popleft(); nodo = self.nodos[clave]
            resultado.append((clave, nodo["titulo"], nodo["completa"], self.disponible(clave)))
            cola.extend(nodo["hijos"])
        return resultado

    def mostrar(self):
        print("Árbol de misiones (preorden):")
        for profundidad, clave, titulo, completa in self.preorden():
            print("  " * profundidad + ("[OK] " if completa else "[ ] ") + titulo)
        print("Misiones disponibles (recorrido por niveles):")
        for clave, titulo, completa, disponible in self.por_niveles():
            if disponible and not completa:
                print("  - " + titulo)
