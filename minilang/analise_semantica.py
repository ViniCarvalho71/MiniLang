from __future__ import annotations

from minilang import ast


ERRO = "ERRO"

# A igualdade é tratada à parte porque aceita dois tipos possíveis.
_OPERACOES = {
    "+": ("int", "int"),
    "-": ("int", "int"),
    "*": ("int", "int"),
    "/": ("int", "int"),
    "<": ("int", "bool"),
    "<=": ("int", "bool"),
    ">": ("int", "bool"),
    ">=": ("int", "bool"),
    "AND": ("bool", "bool"),
    "OR": ("bool", "bool"),
}


class Simbolo:
    def __init__(self, nome, tipo, origem):
        self.nome = nome
        self.tipo = tipo
        self.origem = origem


class Escopo:
    def __init__(self, nome, escopo_pai=None):
        self.nome = nome
        self.escopo_pai = escopo_pai
        self.simbolos = {}

    def adicionar_simbolo(self, simbolo):
        if simbolo.nome in self.simbolos:
            raise ValueError(f"Símbolo '{simbolo.nome}' já declarado neste escopo.")
        self.simbolos[simbolo.nome] = simbolo

    def buscar_simbolo(self, nome):
        escopo = self
        while escopo is not None:
            if nome in escopo.simbolos:
                return escopo.simbolos[nome]
            escopo = escopo.escopo_pai
        return None


class AnalisadorSemantico:
    def __init__(self):
        self.diagnosticos = []
        self.simbolos: list[Simbolo] = []
        self.escopo_global: Escopo | None = None

    def analisar(self, programa: ast.Programa) -> ast.Programa:
        """Anota a AST em lugar e coleta os diagnósticos da análise."""
        self.diagnosticos = []
        self.simbolos = []
        self.escopo_global = Escopo("global")
        programa.escopo = self.escopo_global
        self._analisar_itens(programa.itens, programa.escopo)
        return programa

    def _diagnosticar(self, no, mensagem):
        linha, coluna = no.location
        self.diagnosticos.append((linha, coluna, mensagem))

    def _analisar_itens(self, itens, escopo_atual):
        # Cada chamada mantém o escopo atual enquanto visita os itens em ordem.
        for item in itens:
            if isinstance(item, ast.Bloco):
                self._analisar_bloco(item, escopo_atual)
            elif isinstance(item, ast.Declaracao):
                self._declarar(item, escopo_atual)
            elif isinstance(item, ast.Atribuicao):
                tipo_destino = self._resolver(item.variable, escopo_atual)
                tipo_expr = self._analisar_expressao(item.expr, escopo_atual)
                if ERRO not in (tipo_destino, tipo_expr) and tipo_destino != tipo_expr:
                    self._diagnosticar(
                        item.variable,
                        f"Atribuição a '{item.variable.value}' exige {tipo_destino}, "
                        f"mas a expressão tem tipo {tipo_expr}.",
                    )
            elif isinstance(item, ast.Print):
                # Toda expressão sem erros tem tipo int ou bool, ambos aceitos.
                self._analisar_expressao(item.expr, escopo_atual)
            elif isinstance(item, ast.Condicional):
                self._analisar_condicao(item, "if", escopo_atual)
                self._analisar_bloco(item._if, escopo_atual)
                if item.else_block is not None:
                    self._analisar_bloco(item.else_block, escopo_atual)
            elif isinstance(item, ast.Enquanto):
                self._analisar_condicao(item, "while", escopo_atual)
                self._analisar_bloco(item.block, escopo_atual)
            else:
                raise TypeError(f"Nó de comando desconhecido: {type(item).__name__}")

    def _analisar_bloco(self, bloco, escopo_atual):
        bloco.escopo = Escopo("bloco", escopo_pai=escopo_atual)
        self._analisar_itens(bloco.itens, bloco.escopo)

    def _declarar(self, no, escopo_atual):
        anterior = escopo_atual.simbolos.get(no.ident)
        if anterior is not None:
            linha, coluna = anterior.origem
            self._diagnosticar(
                no,
                f"Símbolo '{no.ident}' já declarado neste escopo "
                f"na linha {linha}, coluna {coluna}.",
            )
            no.simbolo = None
            no.tipo = ERRO
            return

        simbolo = Simbolo(no.ident, no.type, no.location)
        escopo_atual.adicionar_simbolo(simbolo)
        self.simbolos.append(simbolo)
        no.simbolo = simbolo
        no.tipo = simbolo.tipo

    def _resolver(self, no, escopo_atual):
        no.simbolo = escopo_atual.buscar_simbolo(no.value)
        if no.simbolo is None:
            self._diagnosticar(no, f"Símbolo '{no.value}' não declarado.")
            no.tipo = ERRO
        else:
            no.tipo = no.simbolo.tipo
        return no.tipo

    def _analisar_condicao(self, no, comando, escopo_atual):
        tipo = self._analisar_expressao(no.condition, escopo_atual)
        if tipo not in ("bool", ERRO):
            self._diagnosticar(no, f"Condição de '{comando}' exige bool, encontrado {tipo}.")

    def _analisar_expressao(self, no, escopo_atual):
        if isinstance(no, ast.Inteiro):
            no.tipo = "int"
        elif isinstance(no, ast.Booleano):
            no.tipo = "bool"
        elif isinstance(no, ast.Variavel):
            return self._resolver(no, escopo_atual)
        elif isinstance(no, ast.Binaria):
            no.tipo = self._tipo_binaria(no, escopo_atual)
        else:
            raise TypeError(f"Nó de expressão desconhecido: {type(no).__name__}")
        return no.tipo

    def _tipo_binaria(self, no, escopo_atual):
        esquerda = self._analisar_expressao(no.left, escopo_atual)
        direita = self._analisar_expressao(no.right, escopo_atual)
        if ERRO in (esquerda, direita):
            return ERRO

        if no.operator in ("==", "!="):
            if esquerda == direita:
                return "bool"
            esperado = "dois int ou dois bool"
        else:
            tipo_operando, tipo_resultado = _OPERACOES[no.operator]
            if esquerda == direita == tipo_operando:
                return tipo_resultado
            esperado = f"dois {tipo_operando}"

        self._diagnosticar(
            no,
            f"Operador '{no.operator}' exige {esperado}, "
            f"mas recebeu {esquerda} e {direita}.",
        )
        return ERRO

