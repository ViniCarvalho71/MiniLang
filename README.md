# MiniLang — Compilador e máquina virtual

O compilador lê um arquivo MiniLang, faz as análises léxica, sintática e semântica e traduz o programa para bytecode. A máquina virtual (VM) executa esse bytecode em memória ou a partir de um arquivo `.bc`.

```text
Código-fonte → Lexer → Parser → AST → Análise semântica → RI → Bytecode → VM
```

## Integrantes e contribuições

As contribuições listadas abaixo foram identificadas no histórico do Git.

| Integrante | RA | Contribuição |
| --- | --- | --- |
| Mauricio Shiguemitsu Kamado Ikeda | 1999029 | Implementação da máquina virtual e participação nas primeiras versões do lexer e da AST. |
| Paulo Henrique Almeida Veloso Leite | 2008124 | Análise semântica e extensão do lexer e do parser para booleanos, blocos e controle de fluxo. |
| Vinícius de Andrade Costa | 2002512 | Geração da representação intermediária (RI) e primeira visualização textual da AST. |
| Vinícius Estevão Consolino Brandi | 2002558 | Varredura símbolo a símbolo, testes e integração do compilador com a VM. |
| Vinícius Carvalho da Silva | 2002503 | Geração de bytecode a partir da RI e participação nas primeiras versões do lexer e da AST. |

## Requisitos

- Python 3.10 ou superior. Verificado com Python 3.13.13 no Windows.
- O projeto e os testes usam a biblioteca padrão do Python.
- Arquivos-fonte em UTF-8, de preferência com extensão `.min`.

## Execução

Abra o terminal na raiz do projeto. No Windows, `py -3` pode ser usado no lugar de `python`.

**Compilar e executar.** O exemplo imprime `14`. A VM recebe em memória o bytecode gerado nessa execução.

```bash
python compilador.py examples/ast.min
```

**Compilar para um arquivo e executar separadamente.** O primeiro comando grava o `.bc`. O segundo precisa apenas desse arquivo.

```bash
python compilador.py examples/ast.min -o programa.bc
python vm.py programa.bc
```

**Inspecionar as etapas.** A opção `--mostrar-etapas` exibe tokens, AST anotada, símbolos, RI, tipos da memória e bytecode em `stderr`. O resultado do programa sai em `stdout`. Use `-X utf8` se o terminal apresentar problemas ao exibir os caracteres da árvore.

```bash
python -X utf8 compilador.py examples/ast.min --mostrar-etapas
```

**Executar apenas o lexer.** O exemplo original inclui declarações com inicialização, que a gramática final rejeita.

```bash
python compilador.py examples/programa.min --somente-lexer
```

Para ver um diagnóstico sintático com linha e coluna, rode `python compilador.py examples/erro_sintatico.min`. Erros léxicos, sintáticos ou semânticos impedem a gravação e a execução. O código de saída é `0` em caso de sucesso, `1` em caso de erro e `2` para argumentos inválidos no terminal.

## Estrutura e reaproveitamento

| Arquivo | Função |
| --- | --- |
| `compilador.py` | Liga as etapas e oferece os comandos de compilação, inspeção e execução integrada. |
| `minilang/lexer.py` | Percorre o fonte símbolo a símbolo e produz tokens com linha e coluna. |
| `minilang/ast.py` | Implementa o parser descendente recursivo e os nós da AST. |
| `minilang/analise_semantica.py` | Mantém a tabela de símbolos, resolve os nomes por escopo e verifica tipos. |
| `minilang/gerador_ri.py` | Traduz a AST anotada para uma lista de registros com símbolos, temporários e rótulos. |
| `minilang/gerador_bytecode.py` | Traduz a RI para instruções de pilha, resolve saltos e grava o `.bc`. |
| `minilang/visualizador.py` | Formata a AST anotada e a RI para inspeção. |
| `vm.py` | Lê e executa o bytecode com uma pilha de operandos e memória tipada. |

O trabalho final reaproveitou a varredura manual do primeiro trabalho, o parser e a AST do segundo, além do visualizador textual e dos testes dessas etapas. O lexer e o parser foram ampliados para reconhecer a linguagem estendida.

## Linguagem e limitações

A MiniLang aceita variáveis `int` e `bool`, atribuições, `print`, blocos com chaves, `if/else` e `while`. As expressões incluem aritmética, comparações, igualdade e os operadores lógicos `AND` e `OR`. As declarações inicializam `int` com `0` e `bool` com `false`. A divisão inteira trunca em direção a zero. `AND` e `OR` avaliam os dois operandos.

Ficam fora do escopo declarações com inicializador explícito, operadores unários, funções, vetores, strings e entrada de dados. `examples/ast.min` é um exemplo válido para o fluxo completo.

## Formato do bytecode

O arquivo `.bc` é um JSON em UTF-8 com quatro campos.

| Campo | Conteúdo |
| --- | --- |
| `versao` | Versão do formato, atualmente `1`. |
| `instrucoes` | Lista de registros com `op` e `arg`. Instruções sem argumento são gravadas com `arg: null`. Saltos usam o índice da instrução de destino, começando em zero. |
| `tipos_memoria` | Lista de `int` ou `bool` por posição de memória. Inclui variáveis e temporários. |
| `mapa_origem` | Relaciona índices de instrução a objetos com `linha` e `coluna` do fonte, quando aplicável. |

## Exemplo de compilação e execução

Registro de uma execução de `examples/ast.min` com `--mostrar-etapas`. O arquivo começa com um comentário, por isso o primeiro token está na linha 2.

```text
Tokens:
('KW_INT', 'int', 2, 1)
('IDENT', 'x', 2, 5)
('SEMICOLON', ';', 2, 6)
('IDENT', 'x', 3, 1)
('ASSIGN', '=', 3, 3)
('INT_LITERAL', '2', 3, 5)
('PLUS', '+', 3, 7)
('INT_LITERAL', '3', 3, 9)
('STAR', '*', 3, 11)
('INT_LITERAL', '4', 3, 13)
('SEMICOLON', ';', 3, 14)
('KW_PRINT', 'print', 4, 1)
('LPAREN', '(', 4, 6)
('IDENT', 'x', 4, 7)
('RPAREN', ')', 4, 8)
('SEMICOLON', ';', 4, 9)
('EOF', '', 5, 1)

AST:
Programa
├── Declaracao(x) [int] [s0]
├── Atribuicao(x) [int] [s0]
│   └── Binaria(+) [int]
│       ├── Inteiro(2) [int]
│       └── Binaria(*) [int]
│           ├── Inteiro(3) [int]
│           └── Inteiro(4) [int]
└── Saida
    └── Variavel(x) [int] [s0]

Símbolos:
s0 = x (int, 2:5)

RI:
s0 = 0
t1 = 3 * 4
t2 = 2 + t1
s0 = t2
PRINT s0

Tipos da memória: int int int

Bytecode:
PUSH_INT 0
STORE 0
PUSH_INT 3
PUSH_INT 4
MUL
STORE 1
PUSH_INT 2
LOAD 1
ADD
STORE 2
LOAD 2
STORE 0
LOAD 0
PRINT
HALT

Saída do programa
14
```

## Testes

```bash
python -m unittest discover -s tests -v
```

Os testes cobrem a varredura léxica, o parser e os comandos de compilação e execução. A integração verifica o exemplo válido, a inspeção das etapas, a leitura do `.bc` pela VM e o bloqueio da execução em caso de erro mesmo com bytecode de uma compilação anterior.

Em 1º de dezembro de 2026, os seis testes de integração passaram. A suíte completa rodou 28 testes e registrou duas falhas de subcaso em `test_parser.py`. O teste antigo `test_rejeita_construcoes_fora_do_escopo` ainda espera rejeitar um bloco e uma comparação que passaram a fazer parte da gramática.

## Retrospectiva

A divisão entre compilador e VM permitiu testar a tradução e a execução separadamente. No modo integrado, a VM recebe o bytecode em memória após uma compilação bem-sucedida. Isso evita usar um arquivo antigo. A ampliação da gramática exigiu rever o escopo dos testes anteriores. Uma melhoria é atualizar as expectativas que ainda são do segundo trabalho e acrescentar à suíte casos próprios de análise semântica e da VM.
