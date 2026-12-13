"""Pruebas rápidas del puente (sin abrir juegos). Ejecutar: python -B pruebas_puente.py"""
import ast
import os
import tempfile
import time
import unittest
from pathlib import Path

import puente

CODE = Path(__file__).resolve().parent


class PruebasPuente(unittest.TestCase):
    def test_todo_el_codigo_compila(self):
        for script in CODE.glob('*.py'):
            ast.parse(script.read_text(encoding='utf-8'), filename=str(script))

    def test_clave_de_cache_estable(self):
        self.assertEqual(puente.cache_key({'x': 1}), puente.cache_key({'x': 1}))
        self.assertNotEqual(puente.cache_key({'x': 1}), puente.cache_key({'x': 2}))

    def test_huella_con_cache_y_cambio(self):
        with tempfile.TemporaryDirectory() as tmp:
            old_cache, old_mem = puente.HASH_CACHE, dict(puente._hash_memory)
            puente.HASH_CACHE = Path(tmp) / 'huellas.json'
            puente._hash_memory.clear()
            try:
                f = Path(tmp) / 'a.bin'
                f.write_bytes(b'hola')
                first = puente.digest(f)
                self.assertEqual(first, puente.digest_file(f))
                self.assertTrue(puente.HASH_CACHE.exists())
                time.sleep(0.02)
                f.write_bytes(b'adios!')          # cambia tamaño y fecha: debe recalcular
                self.assertNotEqual(first, puente.digest(f))
                self.assertEqual(puente.digest(f), puente.digest_file(f))
            finally:
                puente.HASH_CACHE = old_cache
                puente._hash_memory.clear()
                puente._hash_memory.update(old_mem)

    def test_rotacion_de_registros(self):
        with tempfile.TemporaryDirectory() as tmp:
            for i in range(40):
                p = Path(tmp) / f'juego-{i:02d}.log'
                p.write_text('x')
                os.utime(p, (1_700_000_000 + i, 1_700_000_000 + i))
            puente.prune_logs(tmp, 'juego-*.log', keep=30)
            left = sorted(p.name for p in Path(tmp).glob('juego-*.log'))
            self.assertEqual(len(left), 30)
            self.assertIn('juego-39.log', left)      # se conservan los más nuevos
            self.assertNotIn('juego-00.log', left)

    def test_entorno_del_hijo_en_el_proyecto(self):
        env = puente.env_for_child()
        root = str(puente.ROOT.drive).upper()
        self.assertTrue(env['APPDATA'].upper().startswith(root))
        self.assertTrue(env['TEMP'].upper().startswith(root))

    def test_herramientas_presentes(self):
        for path in (puente.COMPILER, puente.RUNTIME, puente.CC):
            self.assertTrue(path.is_file(), 'Falta: %s' % path)


if __name__ == '__main__':
    unittest.main(verbosity=2)
