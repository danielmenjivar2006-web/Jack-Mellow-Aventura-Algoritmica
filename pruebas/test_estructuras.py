"""Pruebas de regresión de las estructuras del Checkpoint 3."""
import unittest
from unittest.mock import patch

from grafo import Grafo, grafo_desde_mazmorra
from misiones import ArbolMisiones
from estado_mundo import (crear_estado, consultar, registrar_bloqueo,
                          borrar_ultimo_bloqueo, copia_estado, restaurar_estado,
                          resumen_estado, filtrar_estados)
from mazmorra import generar_mazmorra
from main import leer_entero, sincronizar_misiones, accion_recoger, revertir_accion
from historial import crear_historial, deshacer_ultima


class PruebasCheckpoint3(unittest.TestCase):
    def test_grafo_generico_y_casos_limite(self):
        g = Grafo()
        g.conectar("A", "B")
        g.conectar("B", "C")
        g.conectar("A", "C")
        g.agregar_nodo("Aislado")
        self.assertEqual(g.bfs("A", "C"), ["A", "C"])
        self.assertEqual(g.bfs("A", "Aislado"), [])
        self.assertEqual(g.bfs("No existe", "C"), [])
        self.assertEqual(set(g.dfs("A")), {"A", "B", "C"})
        self.assertEqual(g.dfs("No existe"), [])

    def test_arbol_y_recorridos(self):
        m = ArbolMisiones()
        self.assertFalse(m.completar("capa"))
        self.assertFalse(m.completar("desconocida"))
        self.assertTrue(m.completar("explorar"))
        self.assertTrue(m.completar("capa"))
        self.assertFalse(m.completar("capa"))
        self.assertEqual(len(m.preorden()), 5)
        self.assertEqual(len(m.por_niveles()), 5)
        self.assertTrue(m.deshacer("explorar"))
        self.assertFalse(m.nodos["capa"]["completa"])

    def test_diccionario(self):
        e = crear_estado("Entrada")
        self.assertEqual(consultar(e, "no_existe", "ausente"), "ausente")
        registrar_bloqueo(e, "Dracor")
        self.assertEqual(e["intentos_bloqueados"], 1)
        anterior = copia_estado(e)
        e["visitadas"].add("Otra")
        e["ultimo_bloqueo"] = "Otra"
        restaurar_estado(e, anterior)
        self.assertNotIn("Otra", e["visitadas"])
        self.assertEqual(e["ultimo_bloqueo"], "Dracor")
        self.assertEqual(borrar_ultimo_bloqueo(e), "Dracor")
        self.assertNotIn("ultimo_bloqueo", e)
        self.assertIn("Entrada", resumen_estado(e))
        self.assertIn("tiene_capa", filtrar_estados(e))

    def test_mazmorra_tiene_ambos_objetos_y_grafo(self):
        for _ in range(15):
            raiz = generar_mazmorra(2)
            g, salas = grafo_desde_mazmorra(raiz)
            objetos = {s["objeto"] for s in salas.values()}
            self.assertIn("Capa Invisible", objetos)
            self.assertIn("Llave dorada", objetos)
            self.assertEqual(set(g.dfs(raiz["nombre"])), set(salas))

    def test_recoger_y_deshacer_restauran_estado_y_misiones(self):
        sala = {"nombre": "Templo", "objeto": "Capa Invisible"}
        jugador = {"sala": sala, "inventario": [], "vida": 100, "vida_max": 100}
        estado = crear_estado("Templo")
        estado["visitadas"].add("Entrada")
        misiones = ArbolMisiones()
        sincronizar_misiones(misiones, estado)
        historial = crear_historial()
        accion_recoger(jugador, historial, estado, misiones)
        self.assertTrue(estado["tiene_capa"])
        self.assertTrue(misiones.nodos["capa"]["completa"])
        revertir_accion(deshacer_ultima(historial), jugador, [], estado, misiones)
        self.assertFalse(estado["tiene_capa"])
        self.assertFalse(misiones.nodos["capa"]["completa"])
        self.assertEqual(sala["objeto"], "Capa Invisible")

    def test_entrada_invalida(self):
        for dato in ("texto", "0", "-2", "99"):
            with self.subTest(dato=dato), patch("builtins.input", return_value=dato):
                self.assertIsNone(leer_entero("Opción: ", 1, 12, "Error"))
        with patch("builtins.input", return_value="9"):
            self.assertEqual(leer_entero("Opción: ", 1, 12, "Error"), 9)


if __name__ == "__main__":
    unittest.main()
