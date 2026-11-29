from __future__ import annotations


class Inteiro:
    def __init__(self, value, location:tuple):
        self.value = value
        self.location = location

class Variavel:
    def __init__(self, value, location:tuple):
        self.value = value
        self.location = location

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

    def Relacional(self) -> Binaria:
        esquerda = self.Soma()
        if esquerda is None:
            return None

        tipo = self.tokens[self.current][0]
        if tipo in ("LESS", "LESS_EQUAL", "GREATER", "GREATER_EQUAL"):
            operador = self.Esperado(tipo)
            direita = self.Soma()
            if direita is None:
                return None
            esquerda = Binaria(operador[1], esquerda, direita, (operador[2], operador[3]))
        return esquerda
    def Expressao(self):
        return self.Ou()

    def Igual(self) -> Binaria:
        esquerda = self.Relacional()
        if esquerda is None:
            return None
        tipo = self.tokens[self.current][0]
        if tipo in ("EQUAL_EQUAL", "BANG_EQUAL"):
            operador = self.Esperado(tipo)

            direita = self.Relacional()
            if direita is None:
                return None
            esquerda = Binaria(operador[1], esquerda, direita, (operador[2], operador[3]))
        return esquerda
    def E(self):
        esquerda = self.Igual()
        if esquerda is None:
            return None

        while self.tokens[self.current][0] == "AND":
            operador = self.Esperado("AND")
            direita = self.Igual()
            if direita is None:
                return None

            esquerda = Binaria(operador[1], esquerda, direita, (operador[2], operador[3]))

        return esquerda
    def Ou(self):
        esquerda = self.E()
        if esquerda is None:
            return None

        while self.tokens[self.current][0] == "OR":
            operador = self.Esperado("OR")
            direita = self.E()
            if direita is None:
                return None

            esquerda = Binaria(operador[1], esquerda, direita, (operador[2], operador[3]))

        return esquerda
    # Expr → Termo PLUS Expr
    # | Termo MINUS Expr
    # | Termo
    # Termo → IDENT | INT_LITERAL
    def Soma(self):
        esquerda = self.Termo()  
        if esquerda is None:
            return None
            
        while self.current < len(self.tokens) and self.tokens[self.current][0] in ("PLUS", "MINUS"):
            op_token = self.tokens[self.current]
            operador = op_token[1]
            self.current += 1 
            
            direita = self.Termo()  
            if direita is None:
                return None  
                
            esquerda = Binaria(operador, esquerda, direita, (op_token[2], op_token[3]))
            
        return esquerda

    def Termo(self):
        esquerda = self.Fator()
        if esquerda is None:
            return None
            
        while self.current < len(self.tokens) and self.tokens[self.current][0] in ("STAR", "SLASH"):
            op_token = self.tokens[self.current]
            operador = op_token[1] # ou o tipo do operador
            self.current += 1 # consome o STAR ou SLASH
            
            direita = self.Fator()
            if direita is None:         
                return None
   
            esquerda = Binaria(operador, esquerda, direita, (op_token[2], op_token[3]))
            
        return esquerda
    
    def Fator(self):
        
        if(self.current < len(self.tokens) and self.tokens[self.current][0] == "IDENT"):
            token = self.Esperado("IDENT")
            return Variavel(token[1], (token[2], token[3]))
        elif(self.current < len(self.tokens) and self.tokens[self.current][0] == "INT_LITERAL"):
            token = self.Esperado("INT_LITERAL")
            return Inteiro(token[1], (token[2], token[3]))
        elif (self.current < len(self.tokens) and self.tokens[self.current][0] == "BOOL_LITERAL"):
            token = self.Esperado("BOOL_LITERAL")
            return Booleano(token[1] == "true", (token[2], token[3]))
        if self.current < len(self.tokens) and self.tokens[self.current][0] == "LPAREN":
            self.current += 1 
            expr = self.Expressao()
            
      
            if self.current < len(self.tokens) and self.tokens[self.current][0] == "RPAREN":
                self.current += 1  
                return expr  
            
            return None
        return None

    def Atribuicao(self) -> Atribuicao:
        ident = self.Esperado("IDENT")
        variavel = Variavel(ident[1], (ident[2], ident[3]))

        self.Esperado("ASSIGN")

        expressao = self.Expressao()
        if expressao is None:
            token = self.tokens[self.current]
            raise SyntaxError(
                f"Esperada uma expressão, encontrado {token[0]} "
                f"na linha {token[2]}, coluna {token[3]}"
            )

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
        if expr is None:
            atual = self.tokens[self.current]
            raise SyntaxError(
                f"Esperada uma expressão, encontrado {atual[0]} "
                f"na linha {atual[2]}, coluna {atual[3]}"
            )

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
        if condicao == None:
            raise SyntaxError(
                f"Condição Inválida: {self.tokens[self.current][0]}"
                    f"Na linha {self.tokens[self.current][2]} coluna {self.tokens[self.current][3]}"
            )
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
        if condicao == None:
            raise SyntaxError(
                f"Condição Inválida: {self.tokens[self.current][0]}"
                f"Na linha {self.tokens[self.current][2]} coluna {self.tokens[self.current][3]}"
            )
        self.Esperado("RPAREN")
        bloco = self.Escopo()

        return Enquanto(condicao, bloco, (token_while[2], token_while[3]))

    
    def Programa(self) -> Programa:
        itens = self.ListaItens()
        self.Esperado("EOF")

        return Programa(itens)
