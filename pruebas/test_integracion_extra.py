import unittest
from grafo import Grafo
from misiones import ArbolMisiones
from estado_mundo import crear_estado, registrar_bloqueo, copia_estado, restaurar_estado

class PruebasIntegracionExtra(unittest.TestCase):
    def test_bloqueo_no_modifica_ruta_y_deshacer_restaura(self):
        grafo = Grafo(); grafo.conectar('Templo','Calabozo')
        misiones = ArbolMisiones(); estado = crear_estado('Templo')
        anterior = copia_estado(estado)
        self.assertEqual(grafo.bfs('Templo','Calabozo'),['Templo','Calabozo'])
        self.assertFalse(misiones.disponible('capa'))
        registrar_bloqueo(estado,'Calabozo')
        self.assertEqual(estado['ultimo_bloqueo'],'Calabozo')
        self.assertEqual(grafo.bfs('Templo', 'Calabozo'), ['Templo', 'Calabozo'])
        restaurar_estado(estado,anterior)
        self.assertNotIn('ultimo_bloqueo',estado)

    def test_estructuras_rechazan_datos_ausentes(self):
        grafo = Grafo(); misiones = ArbolMisiones(); estado = crear_estado('Entrada')
        self.assertEqual(grafo.bfs('No existe','Otra'),[])
        self.assertFalse(misiones.completar('No existe'))
        self.assertNotIn('No existe',estado)

if __name__ == '__main__': unittest.main()
