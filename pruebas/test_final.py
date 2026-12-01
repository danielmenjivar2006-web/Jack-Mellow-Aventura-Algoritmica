import unittest
from motor_final import Partida, buscar, ordenar

class Final(unittest.TestCase):
    def test_busqueda_ranking(self):
        self.assertEqual(buscar(["Manzana","Pocion"],"man"),["Manzana"])
        self.assertEqual(buscar([],"x"),[])
        self.assertEqual([x["puntos"] for x in ordenar([{"puntos":2},{"puntos":8}])],[8,2])

    def test_partida_completa(self):
        p=Partida(42)
        def combatir():
            while p.enemigo and not p.resultado:
                if p.jugador["vida"] <= 70:
                    p.curar()
                p.atacar()
        for objeto in ("Capa Invisible","Llave dorada","Dracor"):
            destino=next(n for n,s in p.salas.items() if s["objeto"]==objeto or s["jefe"]==objeto)
            for n in p.grafo.bfs(p.jugador["sala"]["nombre"],destino)[1:]:
                p.mover(n)
                combatir()
                self.assertNotEqual(p.resultado,"derrota")
            if objeto!="Dracor":
                p.recoger()
        self.assertEqual(p.resultado,"victoria")

    def test_deshacer(self):
        p=Partida(42)
        origen=p.jugador["sala"]
        p.mover(origen["hijos"][0]["nombre"])
        p.deshacer()
        self.assertIs(p.jugador["sala"],origen)
        self.assertEqual(len(p.eventos),8)
        self.assertIsNone(p.enemigo)
