from __future__ import annotations


class Inteiro:
    def __init__(self, value, location:tuple):
        self.value = value
        self.location = location

class Variavel:
    def __init__(self, value, location:tuple, token=None):
        self.value = value
        self.location = location
        self.token = token

class Booleano:
    def __init__(self, value:bool, location:tuple):
        self.value = value
        self.location = location

class Binaria:
    def __init__(self, operator, left, right, location:tuple):
        self.operator = operator
        self.right = right
        self.left = left
        self.location = location 
class Atribuicao:
    def __init__(self, variable : Variavel, expr, location:tuple):
        self.variable = variable
        self.expr = expr
        self.location = location

class Declaracao:
    def __init__(self, type, ident, location):
        self.type = type
        self.ident = ident
        self.location = location

class Print:
    def __init__(self, command, expr, location:tuple):
        self.command = command
        self.expr = expr
        self.location = location

class Bloco:
    def __init__(self, itens, location:tuple):
        self.itens = itens
        self.location = location
class Condicional:
    def __init__(self, condition, if_block, else_block, location:tuple):
        self.condition = condition
        self._if = if_block
        self.else_block = else_block
        self.location = location

class Enquanto:
    def __init__(self, condition, block, location:tuple):
        self.condition = condition
        self.block = block
        self.location = location
class Programa:
    def __init__(self, itens):
        self.itens = itens



class Parser:

    def __init__(self, tokens, start, current):
        self.tokens = tokens #cada token é (nome, valor, linha, coluna)
        # self.tokens = ["KW_PRINT", "LPAREN", "IDENT", "RPAREN", "SEMICOLON", ""]
        self.start = start
        self.current = current


    def Esperado(self, esperado):
        token = self.tokens[self.current]

        if token[0] == esperado:
            self.current += 1
            return token
        raise SyntaxError(
            f"Esperado {esperado}, encontrado {token[0]} "
            f"na linha {token[2]}, coluna {token[3]}"
        
        )

    def Relacional(self):
        esquerda = self.Soma()

        tipo = self.tokens[self.current][0]
        if tipo in ("LESS", "LESS_EQUAL", "GREATER", "GREATER_EQUAL"):
            operador = self.Esperado(tipo)
            direita = self.Soma()
            esquerda = Binaria(operador[1], esquerda, direita, (operador[2], operador[3]))
        return esquerda
    def Expressao(self):
        return self.Ou()

    def Igual(self):
        esquerda = self.Relacional()
        tipo = self.tokens[self.current][0]
        if tipo in ("EQUAL_EQUAL", "BANG_EQUAL"):
            operador = self.Esperado(tipo)

            direita = self.Relacional()
            esquerda = Binaria(operador[1], esquerda, direita, (operador[2], operador[3]))
        return esquerda
    def E(self):
        esquerda = self.Igual()

        while self.tokens[self.current][0] == "AND":
            operador = self.Esperado("AND")
            direita = self.Igual()

            esquerda = Binaria(operador[1], esquerda, direita, (operador[2], operador[3]))

        return esquerda
    def Ou(self):
        esquerda = self.E()

        while self.tokens[self.current][0] == "OR":
            operador = self.Esperado("OR")
            direita = self.E()

            esquerda = Binaria(operador[1], esquerda, direita, (operador[2], operador[3]))

        return esquerda

    def Soma(self):
        esquerda = self.Termo()  
            
        while self.current < len(self.tokens) and self.tokens[self.current][0] in ("PLUS", "MINUS"):
            op_token = self.tokens[self.current]
            operador = op_token[1]
            self.current += 1 
            
            direita = self.Termo()  
                
            esquerda = Binaria(operador, esquerda, direita, (op_token[2], op_token[3]))
            
        return esquerda

    def Termo(self):
        esquerda = self.Fator()
            
        while self.current < len(self.tokens) and self.tokens[self.current][0] in ("STAR", "SLASH"):
            op_token = self.tokens[self.current]
            operador = op_token[1] # ou o tipo do operador
            self.current += 1 # consome o STAR ou SLASH
            
            direita = self.Fator()
   
            esquerda = Binaria(operador, esquerda, direita, (op_token[2], op_token[3]))
            
        return esquerda
    
    def Fator(self):
        token = self.tokens[self.current]
        tipo, lexema, linha, coluna = token

        if tipo == "IDENT":
            self.Esperado(tipo)
            return Variavel(lexema, (linha, coluna), token)
        if tipo == "INT_LITERAL":
            self.Esperado(tipo)
            return Inteiro(int(lexema), (linha, coluna))
        if tipo == "BOOL_LITERAL":
            self.Esperado(tipo)
            return Booleano(lexema == "true", (linha, coluna))
        if tipo == "LPAREN":
            self.Esperado("LPAREN")
            expr = self.Expressao()
            self.Esperado("RPAREN")
            return expr

        raise SyntaxError(
            f"Esperada uma expressão, encontrado {tipo} "
            f"na linha {linha}, coluna {coluna}"
        )

    def Atribuicao(self) -> Atribuicao:
        ident = self.Esperado("IDENT")
        variavel = Variavel(ident[1], (ident[2], ident[3]), ident)

        self.Esperado("ASSIGN")

        expressao = self.Expressao()

        self.Esperado("SEMICOLON")

        return Atribuicao(variavel, expressao, variavel.location)

    def Declaracao(self) -> Declaracao:
        if self.tokens[self.current][0] == "KW_INT":
            tipo = self.Esperado("KW_INT")
            ident = self.Esperado("IDENT")
        elif self.tokens[self.current][0] == "KW_BOOL":
            tipo = self.Esperado("KW_BOOL")
            ident = self.Esperado("IDENT")
        self.Esperado("SEMICOLON")
        return Declaracao(tipo[1], ident[1], (ident[2], ident[3]))

    def Saida(self) -> Print:
        token = self.Esperado("KW_PRINT")
        self.Esperado("LPAREN")
        expr = self.Expressao()

        self.Esperado("RPAREN")
        self.Esperado("SEMICOLON")
        return Print(token[1], expr, (token[2], token[3]))



    def Item(self) -> Declaracao | Atribuicao | Print | Bloco | Enquanto | Condicional:
        token = self.tokens[self.current]
        tipo = token[0]
        if tipo == "KW_INT":
            return self.Declaracao()
        elif tipo == "KW_BOOL":
            return self.Declaracao()
        elif tipo == "IDENT":
            return self.Atribuicao()
        elif tipo == "KW_PRINT":
            return self.Saida()
        elif tipo == "LBRACE":
            return self.Escopo()
        elif tipo == "KW_IF":
            return self.Se()
        elif tipo == "KW_WHILE":
            return self.Enquanto()
        raise SyntaxError(
            f"Comando inesperado: {token[0]} "
            f"na linha {token[2]}, coluna {token[3]}"
        )

    def ListaItens(self, fim:str="EOF") -> list[Declaracao | Atribuicao | Print | Bloco | Enquanto | Condicional]:
        itens = []
        while self.tokens[self.current][0] not in (fim, "EOF"):
            itens.append(self.Item())

        return itens
    
    def Escopo(self) -> Bloco:
        token = self.Esperado("LBRACE")
        itens = self.ListaItens("RBRACE")
        self.Esperado("RBRACE")
        return Bloco(itens, (token[2], token[3]))

    def Se(self) -> Condicional:
        token_if = self.Esperado("KW_IF")
        self.Esperado("LPAREN")
        condicao = self.Expressao()
        self.Esperado("RPAREN")
        
        entao = self.Escopo()

        senao = None

        if self.tokens[self.current][0] == "KW_ELSE":
            self.Esperado("KW_ELSE")
            senao = self.Escopo()

        return Condicional(condicao, entao, senao, (token_if[2], token_if[3]))

    def Enquanto(self) -> Enquanto:
        token_while = self.Esperado("KW_WHILE")
        self.Esperado("LPAREN")
        condicao = self.Expressao()
        self.Esperado("RPAREN")
        bloco = self.Escopo()

        return Enquanto(condicao, bloco, (token_while[2], token_while[3]))

    
    def Programa(self) -> Programa:
        itens = self.ListaItens()
        self.Esperado("EOF")

        return Programa(itens)
