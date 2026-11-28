import argparse
import sys
import json

def main():
    bytecode = read_bytecode()

    if bytecode is None:
        return 1

    return execute_bytecode(bytecode)

def execute_bytecode(bytecode):
    if not validate_bytecode(bytecode):
        return 1
    pc = 0
    pilha = []

    instructions = bytecode["instrucoes"]
    memory = [None] * len(bytecode["tipos_memoria"])
    memory_types = bytecode["tipos_memoria"]
    origin_map = bytecode["mapa_origem"]

    while pc < len(instructions):
        current_pc = pc
        instruction = instructions[pc]
        pc += 1
        op = instruction["op"]
        arg = instruction["arg"]
        origin = origin_map.get(str(current_pc))

        if op == "PUSH_INT":
            if type(arg) is not int:
                report_error(f"Valor inteiro inválido '{arg}'", origin)
                return 1
            pilha.append(arg)
        elif op == "PUSH_BOOL":
            if type(arg) is not bool:
                report_error(f"Valor booleano inválido '{arg}'", origin)
                return 1
            pilha.append(arg)
        elif op == "ADD":
            if not validate_pilha(pilha, 2, "ADD", origin):
                return 1
            b = pilha.pop()
            a = pilha.pop()
            if not validate_int(a, b, "ADD", origin):
                return 1
            pilha.append(a + b)
        elif op == "SUB":
            if not validate_pilha(pilha, 2, "SUB", origin):
                return 1
            b = pilha.pop()
            a = pilha.pop()
            if not validate_int(a, b, "SUB", origin):
                return 1
            pilha.append(a - b)
        elif op == "MUL":
            if not validate_pilha(pilha, 2, "MUL", origin):
                return 1
            b = pilha.pop()
            a = pilha.pop()
            if not validate_int(a, b, "MUL", origin):
                return 1
            pilha.append(a * b)
        elif op == "DIV":
            if not validate_pilha(pilha, 2, "DIV", origin):
                return 1
            b = pilha.pop()
            a = pilha.pop()
            if not validate_int(a, b, "DIV", origin):
                return 1
            if b != 0:
                resultado = a // b
                if resultado < 0 and a % b != 0:
                    resultado += 1
                pilha.append(resultado)
            else:
                report_error("Divisão por zero", origin)
                return 1
        elif op == "GT":
            if not validate_pilha(pilha, 2, "GT", origin):
                return 1
            b = pilha.pop()
            a = pilha.pop()
            if not validate_int(a, b, "GT", origin):
                return 1
            pilha.append(a > b)
        elif op == "GE":
            if not validate_pilha(pilha, 2, "GE", origin):
                return 1
            b = pilha.pop()
            a = pilha.pop()
            if not validate_int(a, b, "GE", origin):
                return 1
            pilha.append(a >= b)
        elif op == "LT":
            if not validate_pilha(pilha, 2, "LT", origin):
                return 1
            b = pilha.pop()
            a = pilha.pop()
            if not validate_int(a, b, "LT", origin):
                return 1
            pilha.append(a < b)
        elif op == "LE":
            if not validate_pilha(pilha, 2, "LE", origin):
                return 1
            b = pilha.pop()
            a = pilha.pop()
            if not validate_int(a, b, "LE", origin):
                return 1
            pilha.append(a <= b)
        elif op == "EQ":
            if not validate_pilha(pilha, 2, "EQ", origin):
                return 1
            b = pilha.pop()
            a = pilha.pop()
            if not validate_same_type(a, b, "EQ", origin):
                return 1
            pilha.append(a == b)
        elif op == "NE":
            if not validate_pilha(pilha, 2, "NE", origin):
                return 1
            b = pilha.pop()
            a = pilha.pop()
            if not validate_same_type(a, b, "NE", origin):
                return 1
            pilha.append(a != b)
        elif op == "AND":
            if not validate_pilha(pilha, 2, "AND", origin):
                return 1
            b = pilha.pop()
            a = pilha.pop()
            if not validate_bool(a, b, "AND", origin):
                return 1
            pilha.append(a and b)
        elif op == "OR":
            if not validate_pilha(pilha, 2, "OR", origin):
                return 1
            b = pilha.pop()
            a = pilha.pop()
            if not validate_bool(a, b, "OR", origin):
                return 1
            pilha.append(a or b)
        elif op == "STORE":
            address = arg
            if type(address) is not int or address < 0 or address >= len(memory):
                report_error("Endereço de memória inválido", origin)
                return 1
            if not validate_pilha(pilha, 1, "STORE", origin):
                return 1
            value = pilha.pop()
            type_value = type(value).__name__
            expected_type = memory_types[address]
            if type_value != expected_type:
                report_error(f"Esperado '{expected_type}', mas recebeu '{type_value}'", origin)
                return 1
            memory[address] = value
        elif op == "LOAD":
            address = arg
            if type(address) is not int or address < 0 or address >= len(memory):
                report_error("Endereço de memória inválido", origin)
                return 1
            value = memory[address]
            if value is None:
                report_error(f"Tentativa de carregar valor de endereço não inicializado {address}", origin)
                return 1
            pilha.append(value)
        elif op == "JMP":
            if type(arg) is not int or arg < 0 or arg >= len(instructions):
                report_error("Endereço de salto inválido", origin)
                return 1
            pc = arg
        elif op == "JMP_FALSE":
            if type(arg) is not int or arg < 0 or arg >= len(instructions):
                report_error("Endereço de salto inválido", origin)
                return 1
            if not validate_pilha(pilha, 1, "JMP_FALSE", origin):
                return 1
            condicao = pilha.pop()
            if type(condicao) is not bool:
                report_error(f"Condição inválida para JMP_FALSE, esperado 'bool', mas recebeu '{type(condicao).__name__}'", origin)
                return 1
            if not condicao:
                pc = arg
        elif op == "PRINT":
            if not validate_pilha(pilha, 1, "PRINT", origin):
                return 1
            value = pilha.pop()
            if type(value) is bool:
                print(str(value).lower())
            else:
                print(value)
        elif op == "HALT":
            return 0
        else:
            report_error(f"Instrução desconhecida '{op}'", origin)
            return 1
    report_error("Bytecode terminou sem executar HALT")
    return 1

def read_bytecode():
    argumentos = argparse.ArgumentParser(description="VM do MiniLang")
    argumentos.add_argument("ByteCode", help="Caminho do arquivo .bc")
    args = argumentos.parse_args()

    try:
        with open(args.ByteCode, "r", encoding="utf-8") as bytecode_file:
            bytecode = json.load(bytecode_file)

            return bytecode
    except (OSError, UnicodeError, json.JSONDecodeError) as erro:
        report_error(f"Erro ao ler arquivo: {erro}")
        return None

def validate_pilha(pilha, quantity, op, origin=None):
    if len(pilha) < quantity:
        report_error(f"Pilha não possui elementos suficientes para a operação {op}", origin)
        return False
    return True

def validate_int(a, b, op, origin=None):
    if type(a) is not int or type(b) is not int:
        report_error(f"Operação {op} requer operandos inteiros, mas recebeu '{type(a).__name__}' e '{type(b).__name__}'", origin)
        return False
    return True

def validate_bool(a, b, op, origin=None):
    if type(a) is not bool or type(b) is not bool:
        report_error(f"Operação {op} requer operandos booleanos, mas recebeu '{type(a).__name__}' e '{type(b).__name__}'", origin)
        return False
    return True

def validate_same_type(a, b, op, origin=None):
    if type(a) is not type(b):
        report_error(f"Operação {op} requer operandos do mesmo tipo, mas recebeu '{type(a).__name__}' e '{type(b).__name__}'", origin)
        return False
    return True

def report_error(message, origin=None):
    if origin is not None:
        linha = origin["linha"]
        coluna = origin["coluna"]
        print(
            f"Erro de execução ({linha}:{coluna}): {message}",
            file=sys.stderr
        )
    else:
        print(f"Erro de execução: {message}", file=sys.stderr)

def validate_bytecode(bytecode):
    if type(bytecode) is not dict:
        report_error("Formato de bytecode inválido")
        return False
    if type(bytecode.get("versao")) is not int or bytecode["versao"] != 1:
        report_error("Versão do bytecode inválida")
        return False
    if type(bytecode.get("instrucoes")) is not list:
        report_error("Lista de instruções inválida")
        return False
    if type(bytecode.get("tipos_memoria")) is not list:
        report_error("Tipos de memória inválidos")
        return False
    if type(bytecode.get("mapa_origem")) is not dict:
        report_error("Mapa de origem inválido")
        return False
    for memory_type in bytecode["tipos_memoria"]:
        if memory_type not in ("int", "bool"):
            report_error(f"Tipo de memória inválido: {memory_type}")
            return False
    for instruction in bytecode["instrucoes"]:
        if type(instruction) is not dict:
            report_error("Formato de instrução inválido")
            return False
        if type(instruction.get("op")) is not str:
            report_error("Opcode inválido")
            return False
        if "arg" not in instruction:
            report_error("Campo 'arg' ausente")
            return False
    for address, origin in bytecode["mapa_origem"].items():
        if type(origin) is not dict:
            report_error(f"Origem inválida na instrução {address}")
            return False
        linha = origin.get("linha")
        coluna = origin.get("coluna")
        if type(linha) is not int or linha < 1:
            report_error(f"Linha inválida na instrução {address}")
            return False
        if type(coluna) is not int or coluna < 1:
            report_error(f"Coluna inválida na instrução {address}")
            return False

    return True

if __name__ == "__main__":
    sys.exit(main())