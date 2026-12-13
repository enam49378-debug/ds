"""Pruebas del comparador de capturas. Ejecutar: python -B pruebas_comparador.py"""
import unittest

import numpy as np

import comparar_capturas as cc


class PruebasComparador(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(1)
        self.base = rng.integers(0, 256, (240, 400, 3), dtype=np.uint8)

    def test_identica(self):
        score, maximo, _ = cc.comparar_imagenes(self.base, self.base.copy())
        self.assertAlmostEqual(score, 1.0, places=6)
        self.assertEqual(maximo, 0)

    def test_detecta_un_icono_movido(self):
        movida = self.base.copy()
        movida[20:60, 20:60] = 255 - movida[20:60, 20:60]
        score, maximo, _ = cc.comparar_imagenes(self.base, movida)
        self.assertLess(score, cc.UMBRAL)
        self.assertGreater(maximo, 100)

    def test_pantalla_en_blanco_no_pasa(self):
        score, _, _ = cc.comparar_imagenes(self.base, np.full_like(self.base, 255))
        self.assertLess(score, cc.UMBRAL)

    def test_tamano_distinto(self):
        self.assertIsNone(cc.comparar_imagenes(self.base, self.base[:100]))


if __name__ == '__main__':
    unittest.main(verbosity=2)
