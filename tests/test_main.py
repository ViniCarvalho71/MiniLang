"""Verifica os exemplos de entrega pelo ponto de entrada real."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


NOME_DA_LEVA = "Integracao do programa"
RAIZ = Path(__file__).resolve().parents[1]


class TesteMain(unittest.TestCase):
    def executar(self, *argumentos, script="compilador.py"):
        return subprocess.run(
            [sys.executable, "-B", "-X", "utf8", script, *argumentos],
            cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", timeout=10,
        )

    def test_exemplo_valido_executa_bytecode(self):
        resultado = self.executar("examples/ast.min")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stderr, "")
        self.assertEqual(resultado.stdout, "14\n")

    def test_mostra_etapas_separadas_da_saida(self):
        resultado = self.executar("examples/ast.min", "--mostrar-etapas")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stdout, "14\n")

        etapas = resultado.stderr
        self.assertIn("Tokens:", etapas)
        self.assertIn("AST:\nPrograma\n", etapas)
        self.assertIn("Declaracao(x) [int] [s0]", etapas)
        self.assertIn("Binaria(*) [int]", etapas)
        self.assertIn("Símbolos:", etapas)
        self.assertIn("s0 = x (int, 2:5)", etapas)
        self.assertIn("RI:", etapas)
        self.assertIn("t1 = 3 * 4", etapas)
        self.assertIn("Tipos da memória: int int int", etapas)
        self.assertIn("Bytecode:", etapas)
        self.assertIn("HALT", etapas)

    def test_compila_arquivo_para_vm_independente(self):
        with TemporaryDirectory() as pasta:
            bytecode = str(Path(pasta) / "programa.bc")
            compilacao = self.executar("examples/ast.min", "-o", bytecode)
            self.assertEqual(compilacao.returncode, 0, compilacao.stderr)
            self.assertEqual(compilacao.stdout, "")

            execucao = self.executar(bytecode, script="vm.py")
            self.assertEqual(execucao.returncode, 0, execucao.stderr)
            self.assertEqual(execucao.stdout, "14\n")

    def test_exemplo_invalido_mostra_diagnostico(self):
        resultado = self.executar("examples/erro_sintatico.min")
        self.assertEqual(resultado.returncode, 1)
        self.assertIn("Erro sintático:", resultado.stderr)
        self.assertIn("RPAREN na linha 2, coluna 11", resultado.stderr)
        self.assertEqual(resultado.stdout, "")

    def test_fluxo_integrado_com_bytecode_anterior(self):
        with TemporaryDirectory() as pasta:
            fonte = Path(pasta) / "programa.min"
            bytecode = fonte.with_suffix(".bc")
            fonte.write_text("print(99);\n", encoding="utf-8")
            compilacao = self.executar(str(fonte), "-o", str(bytecode))
            self.assertEqual(compilacao.returncode, 0, compilacao.stderr)
            anterior = bytecode.read_bytes()

            fonte.write_text("print(14);\n", encoding="utf-8")
            resultado = self.executar(str(fonte))
            self.assertEqual(resultado.returncode, 0, resultado.stderr)
            self.assertEqual(resultado.stdout, "14\n")

            fonte.write_text("print(y);\n", encoding="utf-8")
            execucao = self.executar(str(fonte))
            self.assertEqual(execucao.returncode, 1)
            self.assertEqual(execucao.stdout, "")
            self.assertIn("Erro semântico (1:7)", execucao.stderr)

            compilacao = self.executar(str(fonte), "-o", str(bytecode))
            self.assertEqual(compilacao.returncode, 1)
            self.assertEqual(compilacao.stdout, "")
            self.assertIn("Erro semântico (1:7)", compilacao.stderr)
            self.assertEqual(bytecode.read_bytes(), anterior)

    def test_exemplo_original_no_modo_lexer(self):
        resultado = self.executar("examples/programa.min", "--somente-lexer")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("Tokens:", resultado.stdout)
        self.assertNotIn("AST:", resultado.stdout)


if __name__ == "__main__":
    unittest.main()
