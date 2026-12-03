import tempfile
import unittest
from pathlib import Path

from poker_anillo import config
from poker_anillo.gestor_record import GestorRecord


class PruebasRecord(unittest.TestCase):
    def setUp(self):
        self._carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(self._carpeta.cleanup)
        self.ruta = Path(self._carpeta.name) / "record.txt"

    def test_sin_fichero_el_record_es_cero(self):
        self.assertEqual(GestorRecord(self.ruta).mejor_ronda, 0)

    def test_fichero_mal_escrito_se_ignora(self):
        self.ruta.write_text("hola")
        self.assertEqual(GestorRecord(self.ruta).mejor_ronda, 0)

    def test_un_record_nuevo_se_guarda_y_se_vuelve_a_leer(self):
        r = GestorRecord(self.ruta)
        self.assertTrue(r.registrar(3))
        self.assertEqual(GestorRecord(self.ruta).mejor_ronda, 3)

    def test_un_resultado_peor_o_igual_no_cuenta(self):
        r = GestorRecord(self.ruta)
        r.registrar(4)
        self.assertFalse(r.registrar(4))
        self.assertFalse(r.registrar(2))
        self.assertEqual(r.mejor_ronda, 4)

    def test_nunca_pasa_del_maximo_de_rondas(self):
        self.ruta.write_text("99")
        self.assertEqual(GestorRecord(self.ruta).mejor_ronda, config.RONDAS_PARA_GANAR)

    def test_si_no_se_puede_escribir_no_falla(self):
        r = GestorRecord(Path(self._carpeta.name) / "no_existe" / "record.txt")
        self.assertTrue(r.registrar(2))
        self.assertEqual(r.mejor_ronda, 2)


if __name__ == "__main__":
    unittest.main()
