import argparse
import sys

from minilang.analise_semantica import AnalisadorSemantico
from minilang.ast import Parser
from minilang.gerador_ri import GeradorRI
from minilang.lexer import Lexer
from minilang.visualizador import formatar_ast, formatar_ri
from vm import execute_bytecode


def tokenizar(fonte):
    return Lexer(fonte, 0, 0, 1, 1, 1, 1, []).scan_tokens()



def compilar(fonte, mostrar_etapas=False):  # Deixa mostrar etapa se quiser ter log de dubug
    tokens, diagnosticos = tokenizar(fonte)
    if mostrar_etapas:
        print("Tokens:", *tokens, sep="\n", file=sys.stderr)
    if diagnosticos:
        for _, linha, coluna, mensagem in diagnosticos:
            print(f"Erro léxico ({linha}:{coluna}): {mensagem}", file=sys.stderr)
        return None

    try:
        arvore = Parser(tokens, 0, 0).Programa()
    except SyntaxError as erro:
        print(f"Erro sintático: {erro}", file=sys.stderr)
        return None

    semantico = AnalisadorSemantico()
    semantico.analisar(arvore)
    if semantico.diagnosticos:
        for linha, coluna, mensagem in semantico.diagnosticos:
            print(f"Erro semântico ({linha}:{coluna}): {mensagem}", file=sys.stderr)
        return None

    ri = GeradorRI(arvore).gerar()
    if mostrar_etapas:
        print("\nAST:", formatar_ast(arvore, ri.simbolos), sep="\n", file=sys.stderr)
        print("\nSímbolos:", file=sys.stderr)
        for simbolo, nome in ri.simbolos.items():
            linha, coluna = simbolo.origem
            print(f"{nome} = {simbolo.nome} ({simbolo.tipo}, {linha}:{coluna})", file=sys.stderr)
        print("\nRI:", formatar_ri(ri.instrucoes), sep="\n", file=sys.stderr)
        print("\nTipos da memória:", *ri.bytecode.tipos_memoria, file=sys.stderr)
        print("\nBytecode:", *ri.bytecode.bytecode, sep="\n", file=sys.stderr)
    return ri.bytecode


def main():
    argumentos = argparse.ArgumentParser(description="Compilador da MiniLang")
    argumentos.add_argument("arquivo", help="Caminho do arquivo .min")
    modos = argumentos.add_mutually_exclusive_group()
    modos.add_argument("-o", "--saida", metavar="ARQUIVO", help="Grava o bytecode no arquivo")
    modos.add_argument(
        "--somente-lexer", action="store_true", help="Executa apenas a análise léxica"
    )
    argumentos.add_argument(
        "--mostrar-etapas", action="store_true", help="Exibe as etapas da compilação"
    )
    args = argumentos.parse_args()

    try:
        with open(args.arquivo, "r", encoding="utf-8") as codigo_fonte:
            fonte = codigo_fonte.read()
    except (OSError, UnicodeError) as erro:
        print(f"Erro ao ler arquivo: {erro}", file=sys.stderr)
        return 1

    if args.somente_lexer:
        tokens, diagnosticos = tokenizar(fonte)
        print("Tokens:", *tokens, sep="\n")
        print("\nDiagnósticos:", *diagnosticos, sep="\n")
        return 1 if diagnosticos else 0

    bytecode = compilar(fonte, args.mostrar_etapas)
    if bytecode is None:
        return 1

    if args.saida is None:
        artefato = bytecode.monta_artefato()
        if artefato is not None:
            return execute_bytecode(artefato)
    else:
        try:
            if bytecode.salva_bytecode(args.saida):
                return 0
        except OSError as erro:
            print(f"Erro ao gravar bytecode: {erro}", file=sys.stderr)
            return 1

    print("Erro ao gerar bytecode.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
