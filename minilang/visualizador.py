from minilang.ast import (
    Programa, Declaracao, Atribuicao, Print, Binaria, Inteiro, Variavel, Bloco,
    Booleano, Condicional, Enquanto,
)
from minilang.gerador_ri import OPERADORES


def descrever(no):
    """Retorna o rotulo e os filhos de um no da AST, sem executa-lo."""
    if isinstance(no, Programa):
        return "Programa", no.itens
    if isinstance(no, Declaracao):
        return f"Declaracao({no.ident})", []
    if isinstance(no, Atribuicao):
        return f"Atribuicao({no.variable.value})", [no.expr]
    if isinstance(no, Print):
        return "Saida", [no.expr]
    if isinstance(no, Binaria):
        return f"Binaria({no.operator})", [no.left, no.right]
    if isinstance(no, Inteiro):
        return f"Inteiro({no.value})", []
    if isinstance(no, Variavel):
        return f"Variavel({no.value})", []
    if isinstance(no, Bloco):
        return "Bloco", no.itens
    if isinstance(no, Booleano):
        valor = "true" if no.value else "false"
        return f"Booleano({valor})", []
    if isinstance(no, Condicional):
        filhos = [no.condition, no._if]
        if no.else_block is not None:
            filhos.append(no.else_block)
        return "Condicional", filhos
    if isinstance(no, Enquanto):
        return "Enquanto", [no.condition, no.block]
    raise TypeError(f"No de AST desconhecido: {type(no).__name__}")



def formatar_ast(raiz, simbolos=None):
    """Formata a arvore com os operandos esquerdo e direito nessa ordem."""
    linhas = []

    def visitar(no, prefixo="", ultimo=True, raiz=False):
        rotulo, filhos = descrever(no)
        if simbolos is not None:
            referencia = no.variable if isinstance(no, Atribuicao) else no
            tipo = getattr(referencia, "tipo", None)
            simbolo = simbolos.get(getattr(referencia, "simbolo", None))
            if tipo is not None:
                rotulo += f" [{tipo}]"
            if simbolo is not None:
                rotulo += f" [{simbolo}]"
        conector = "" if raiz else ("└── " if ultimo else "├── ")
        linhas.append(prefixo + conector + rotulo)
        proximo = prefixo + ("" if raiz else ("    " if ultimo else "│   "))
        for indice, filho in enumerate(filhos):
            visitar(filho, proximo, indice == len(filhos) - 1)

    visitar(raiz, raiz=True)
    return "\n".join(linhas)


def formatar_ri(instrucoes):
    operadores = {token: simbolo for simbolo, token in OPERADORES.items()}
    linhas = []

    def valor(no):
        if isinstance(no, Booleano):
            return "true" if no.value else "false"
        return str(no.value)

    for op, destino, condicao, _, _ in instrucoes:
        if isinstance(op, Declaracao):
            padrao = "0" if op.type == "int" else "false"
            linhas.append(f"{op.ident} = {padrao}")
        elif isinstance(op, Atribuicao):
            linhas.append(f"{op.variable.value} = {valor(op.expr)}")
        elif isinstance(op, Binaria):
            operador = operadores[op.operator]
            linhas.append(f"{destino.value} = {valor(op.left)} {operador} {valor(op.right)}")
        elif isinstance(op, Print):
            linhas.append(f"PRINT {valor(op.expr)}")
        elif op == "ROTULO":
            linhas.append(f"{destino}:")
        elif op == "GOTO":
            linhas.append(f"GOTO {destino}")
        elif op == "IF_FALSE":
            linhas.append(f"IF_FALSE {valor(condicao)} GOTO {destino}")

    return "\n".join(linhas)
