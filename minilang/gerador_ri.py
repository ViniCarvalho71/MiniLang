from minilang import ast
from minilang.gerador_bytecode import GeradorBytecode


OPERADORES = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
    "<": "LESS",
    "<=": "LESS_EQUAL",
    ">": "GREATER",
    ">=": "GREATER_EQUAL",
    "==": "EQUAL_EQUAL",
    "!=": "BANG_EQUAL",
    "AND": "AND",
    "OR": "OR",
}


class GeradorRI:
    def __init__(self, arvore):
        self.arvore = arvore
        self.instrucoes = []
        self.simbolos = {}
        self.temporarios = 0
        self.rotulos = 0

    def Emitir(self, operacao, location=(None, None), destino=None, condicao=None):
        linha, coluna = location
        self.instrucoes.append((operacao, destino, condicao, linha, coluna))

    def NovoRotulo(self):
        self.rotulos += 1
        return f"L{self.rotulos}"

    def Variavel(self, no):
        simbolo = getattr(no, "simbolo", None)
        if simbolo not in self.simbolos:
            raise ValueError(f"Símbolo '{no.value}' não resolvido em {no.location}")
        return ast.Variavel(self.simbolos[simbolo], no.location)

    def Expressao(self, no):
        if isinstance(no, (ast.Inteiro, ast.Booleano)):
            return no
        elif isinstance(no, ast.Variavel):
            return self.Variavel(no)
        elif isinstance(no, ast.Binaria):
            esquerda = self.Expressao(no.left)
            direita = self.Expressao(no.right)
            self.temporarios += 1
            destino = ast.Variavel(f"t{self.temporarios}", no.location)
            operacao = ast.Binaria(OPERADORES[no.operator], esquerda, direita, no.location)
            self.Emitir(operacao, no.location, destino=destino)
            return destino
        raise ValueError("Expressão desconhecida na AST")

    def Declaracao(self, no):
        simbolo = getattr(no, "simbolo", None)
        if simbolo is None:
            raise ValueError(f"Símbolo '{no.ident}' não resolvido em {no.location}")
        nome = f"s{len(self.simbolos)}"
        self.simbolos[simbolo] = nome
        self.Emitir(ast.Declaracao(no.type, nome, no.location), no.location)

    def Atribuicao(self, no):
        destino = self.Variavel(no.variable)
        valor = self.Expressao(no.expr)
        self.Emitir(ast.Atribuicao(destino, valor, no.location), no.location)

    def Saida(self, no):
        valor = self.Expressao(no.expr)
        self.Emitir(ast.Print(no.command, valor, no.location), no.location)

    def Se(self, no):
        condicao = self.Expressao(no.condition)
        falso = self.NovoRotulo()
        self.Emitir("IF_FALSE", no.location, destino=falso, condicao=condicao)
        self.ListaItens(no._if.itens)

        fim = falso
        if no.else_block is not None:
            fim = self.NovoRotulo()
            self.Emitir("GOTO", no.location, destino=fim)
            self.Emitir("ROTULO", destino=falso)
            self.ListaItens(no.else_block.itens)
        self.Emitir("ROTULO", destino=fim)

    def Enquanto(self, no):
        inicio = self.NovoRotulo()
        fim = self.NovoRotulo()
        self.Emitir("ROTULO", destino=inicio)
        condicao = self.Expressao(no.condition)
        self.Emitir("IF_FALSE", no.location, destino=fim, condicao=condicao)
        self.ListaItens(no.block.itens)
        self.Emitir("GOTO", no.location, destino=inicio)
        self.Emitir("ROTULO", destino=fim)

    def Item(self, no):
        if isinstance(no, ast.Declaracao):
            self.Declaracao(no)
        elif isinstance(no, ast.Atribuicao):
            self.Atribuicao(no)
        elif isinstance(no, ast.Print):
            self.Saida(no)
        elif isinstance(no, ast.Bloco):
            self.ListaItens(no.itens)
        elif isinstance(no, ast.Condicional):
            self.Se(no)
        elif isinstance(no, ast.Enquanto):
            self.Enquanto(no)
        else:
            raise ValueError("Comando desconhecido na AST")

    def ListaItens(self, itens):
        for item in itens:
            self.Item(item)

    def gerar(self):
        self.instrucoes = []
        self.simbolos = {}
        self.temporarios = 0
        self.rotulos = 0
        self.ListaItens(self.arvore.itens)

        self.bytecode = GeradorBytecode()
        for instrucao in self.instrucoes:
            self.bytecode.processa_ri(*instrucao)
        self.bytecode.processa_ri("HALT")
        return self
