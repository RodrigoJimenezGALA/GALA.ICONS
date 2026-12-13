"""Pruebas de comprobar.py."""

import unittest

from comprobar import FLUJO, lanzar, leer_pasos


def flujo(*pasos: dict) -> dict:
    return {"jobs": {"comprobaciones": {"steps": [{"uses": "actions/checkout@v4"}, *pasos]}}}


class PruebasLeerPasos(unittest.TestCase):
    def test_lee_los_pasos_run_en_orden_y_salta_los_uses(self):
        pasos, no_lanzables = leer_pasos(
            flujo({"name": "Uno", "run": "echo 1"}, {"run": "echo 2\necho 3\n"})
        )
        self.assertEqual(pasos, [("Uno", "echo 1"), ("echo 2", "echo 2\necho 3\n")])
        self.assertEqual(no_lanzables, [])

    def test_nombra_los_pasos_que_no_sabe_lanzar_igual(self):
        pasos, no_lanzables = leer_pasos(
            flujo({"name": "Solo en main", "if": "github.ref == 'main'", "run": "echo x"})
        )
        self.assertEqual(pasos, [])
        self.assertEqual(no_lanzables, ["Solo en main (usa if)"])

    def test_lee_el_flujo_real_sin_pasos_sin_lanzar(self):
        import yaml

        pasos, no_lanzables = leer_pasos(yaml.safe_load(FLUJO.read_text(encoding="utf-8")))
        self.assertEqual(no_lanzables, [])
        self.assertGreater(len(pasos), 0)


class PruebasLanzar(unittest.TestCase):
    def test_todo_en_verde(self):
        lineas: list[str] = []
        ok = lanzar([("A", "a"), ("B", "b")], lambda orden: (0, ""), lineas.append)
        self.assertTrue(ok)
        self.assertEqual([linea.split(" (")[0] for linea in lineas[:2]], ["PASS A", "PASS B"])
        self.assertEqual(lineas[-1], "PASS comprobar: 2 de 2 en verde")

    def test_se_para_en_el_primer_fallo_y_ensena_su_salida(self):
        lineas: list[str] = []
        ok = lanzar(
            [("A", "a"), ("B", "b"), ("C", "c")],
            lambda orden: (1, "error en b") if orden == "b" else (0, ""),
            lineas.append,
        )
        self.assertFalse(ok)
        self.assertTrue(lineas[1].startswith("FAIL B"))
        self.assertIn("error en b", lineas[2])
        self.assertEqual(lineas[3], "SKIP C (no se lanza: falló «B»)")
        self.assertEqual(lineas[-1], "FAIL comprobar: 1 de 3 en verde")


if __name__ == "__main__":
    unittest.main()
