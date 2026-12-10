import unittest

from poker_anillo.tipo_mano import TipoMano

from .ayudas import mano
from .test_juego import BaseJuego, esperar, paso


class PruebasNivelEnLaRonda(BaseJuego):
    def test_la_puntuacion_animada_parte_del_nivel(self):
        self.empezar()
        self.p.niveles[TipoMano.PAREJA] = 2
        self.p.mano[:2] = mano("5E 5N")
        self.ronda.al_entrar()
        self.esperar_mano()
        self.ronda.alternar(0)
        self.ronda.alternar(1)
        paso(self.juego, 10)
        self.assertTrue(self.ronda.jugar())
        ultima = self.ronda._ultima
        self.assertEqual(ultima["r"].nivel, 3)
        self.assertEqual(ultima["base"].meta, ultima["r"].base_inicial)
        esperar(self.juego, lambda: ultima["total"])
        self.assertEqual(ultima["base"].meta, ultima["r"].puntos_base)


if __name__ == "__main__":
    unittest.main()
