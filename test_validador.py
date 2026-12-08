import unittest
import tempfile
from pathlib import Path
from validador import analisar, exportar


class TestValidador(unittest.TestCase):
    def setUp(self):
        self.dados = analisar(Path(__file__).with_name('produtos_exemplo.csv'))

    def test_total(self): self.assertEqual(len(self.dados), 6)
    def test_valido(self): self.assertEqual(self.dados[0][-1], '')
    def test_zero(self): self.assertIn('positivo', self.dados[1][-1])
    def test_limite(self): self.assertIn('acima', self.dados[2][-1])
    def test_variacao(self): self.assertEqual(self.dados[4][0], 'Hub Zigbee')
    def test_invalido(self): self.assertIn('nao numerico', self.dados[5][-1])
    def test_ausente(self): self.assertIn('ausente', self.dados[5][-1])
    def test_limites_invalidos(self):
        with self.assertRaises(ValueError): analisar('x', (0, 1, 1, 1))
    def test_exportacao(self):
        with tempfile.TemporaryDirectory() as pasta:
            p = Path(pasta)/'saida.csv'; exportar(p, self.dados)
            self.assertEqual(len(p.read_text(encoding='utf-8-sig').splitlines()), 4)
    def test_cabecalho(self):
        with tempfile.TemporaryDirectory() as pasta:
            p = Path(pasta)/'erro.csv'; p.write_text('x;y\n1;2')
            with self.assertRaises(ValueError): analisar(p)


if __name__ == '__main__': unittest.main()
