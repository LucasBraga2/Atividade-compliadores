# Static Checker — BobEnzo2026-1
## Etapa LEX — Entrega 7

| | |
|---|---|
| **Equipe** | EQ06 |
| **Disciplina** | Compiladores — Senai CIMATEC |
| **Professor** | Osvaldo Requião Melo |
| **Linguagem** | Python 3.10+ |

**Componentes:**
- Andrei Rehem
- Artur Janahú
- Cássio Sobreira
- Lucas Mineiro

---

## Itens desta entrega

```
ENTREGA_EQ06/
├── fontes/
│   ├── main.py           Ponto de entrada (CLI e orquestração)
│   ├── lexer.py          Analisador léxico (Filtros 1º e 2º nível)
│   ├── symbol_table.py   Tabela de símbolos dinâmica
│   ├── atoms.py          Tabela fixa de reservadas/operadores + alfabeto
│   └── reporter.py       Geração dos relatórios .LEX e .TAB
├── executavel/
│   └── StaticChecker     Executável standalone (Linux x86-64)
└── LEIA-ME.md            Este arquivo
```

> **Nota sobre o executável:** o binário `StaticChecker` foi compilado para
> **Linux x86-64** com PyInstaller. Para Windows ou macOS, recompile a partir
> dos fontes conforme instruções abaixo.

---

## Como usar — executável pronto (Linux)

```bash
# Dar permissão de execução (apenas na primeira vez)
chmod +x executavel/StaticChecker

# Analisar um arquivo fonte
./executavel/StaticChecker MeuTeste
# → procura MeuTeste.261 no diretório corrente
# → gera MeuTeste.LEX e MeuTeste.TAB na mesma pasta do .261

# Com caminho completo
./executavel/StaticChecker /home/usuario/projetos/MeuTeste
```

---

## Como usar — código-fonte Python

### Pré-requisitos

- Python 3.10 ou superior (sem dependências externas)

```bash
python3 --version   # deve ser 3.10+
```

### Executar

```bash
cd fontes/

python3 main.py MeuTeste
# procura MeuTeste.261 no diretório corrente

python3 main.py /caminho/completo/MeuTeste
# procura o arquivo no caminho indicado
```

### Saída esperada no terminal

```
Análise concluída: MeuTeste.261
  Tokens encontrados : 42
  Símbolos na tabela : 7
  Relatório léxico   : /caminho/MeuTeste.LEX
  Tabela de símbolos : /caminho/MeuTeste.TAB
```

---

## Como recompilar o executável (Windows / macOS)

### 1. Instalar PyInstaller

```bash
pip install pyinstaller
```

### 2. Gerar o executável (executar dentro da pasta `fontes/`)

```bash
# Windows → gera dist\StaticChecker.exe
pyinstaller --onefile --name StaticChecker main.py

# Linux / macOS → gera dist/StaticChecker
pyinstaller --onefile --name StaticChecker main.py
```

### 3. O executável estará em

```
fontes/dist/StaticChecker        (Linux/macOS)
fontes/dist/StaticChecker.exe    (Windows)
```

---

## Formato dos arquivos gerados

### Arquivo .LEX — Relatório da Análise Léxica

Lista todos os tokens na ordem em que aparecem no fonte:

```
Código da Equipe: EQ06
Componentes:
  Andrei Rehem
  Artur Janahú
  Cássio Sobreira
  Lucas Mineiro

RELATÓRIO DA ANÁLISE LÉXICA.
Texto fonte analisado: MeuTeste.261

Lexeme: VAR1, Código: C01, indiceTabSimb: 1, Linha: 1.
Lexeme: ;,    Código: B01, indiceTabSimb: -, Linha: 1.
Lexeme: REAL, Código: A20, indiceTabSimb: -, Linha: 2.
```

### Arquivo .TAB — Relatório da Tabela de Símbolos

Lista todos os identificadores armazenados (apenas série C):

```
RELATÓRIO DA TABELA DE SÍMBOLOS.
Texto fonte analisado: MeuTeste.261

Entrada: 1, Código: C01, Lexeme: VAR1,
QtdCharsAntesTrunc: 4, QtdCharDepoisTrunc: 4,
TipoSimb: -, Linhas: (1, 2, 2, 2, 3).
----------------------------------------------------------------
Entrada: 2, Código: C01, Lexeme: VAR2,
QtdCharsAntesTrunc: 4, QtdCharDepoisTrunc: 4,
TipoSimb: -, Linhas: (1, 3, 3).
```

---

## Regras implementadas

### Filtro de 1º Nível (`_filtro_nivel1`)

Descarta silenciosamente caracteres que não pertencem ao alfabeto válido
da linguagem. O caractere inválido **não funciona como delimitador** e
**não conta** para o limite de 30 caracteres do átomo.

```
Entrada:  x@y@z
Tokens:   X   Y   Z        (@  foi descartado pelo Filtro de 1º Nível)
```

### Filtro de 2º Nível (`_filtro_nivel2`)

Intercepta e descarta estruturas válidas mas irrelevantes para a sintaxe,
**antes** de qualquer tentativa de montar um átomo:

| Estrutura | Função responsável | Comportamento |
|---|---|---|
| Espaços / tabs / `\n` / `\r` | `_f2_skip_whitespace` | Consumidos e descartados |
| Comentário de bloco `/* … */` | `_f2_skip_block_comment` | Consumido inteiro; sem limite de tamanho |
| Comentário de linha `// …` | `_f2_skip_line_comment` | Consumido até fim da linha |

> **Caso especial:** se um `/*` for aberto sem `*/` de fechamento, o filtro
> consome o arquivo inteiro até o EOF — sem gerar erro, conforme especificação.

### Truncamento em 30 caracteres

Átomos são limitados a **30 caracteres válidos**. O excedente é lido e
descartado sem compor o próximo token. Para strings, a aspa de fechamento
é forçada na posição 30 para garantir um átomo válido.

### Case Insensitive

Todo o código fonte é convertido para **CAIXA ALTA** internamente.
`var1`, `VAR1` e `Var1` são o mesmo identificador: `VAR1`.

---

## Tabela de códigos de átomos (Apêndice A)

### Série A — Palavras reservadas

| Código | Lexeme | Código | Lexeme |
|---|---|---|---|
| A01 | PROGRAM | A14 | WHILE |
| A02 | DECLARATIONS | A15 | ENDWHILE |
| A03 | ENDDECLARARIONS | A16 | RETURN |
| A04 | FUNCTIONS | A17 | BREAK |
| A05 | ENDFUNCTIONS | A18 | PRINT |
| A06 | ENDPROGRAM | A20 | REAL |
| A07 | VARTYPE | A21 | INTEGER |
| A08 | FUNCTYPE | A22 | STRING |
| A09 | ENDFUNCTION | A23 | BOOLEAN |
| A10 | PARAMTYPE | A24 | CHARACTER |
| A11 | IF | A25 | VOID |
| A12 | ENDIF | A26 | TRUE |
| A13 | ELSE | A27 | FALSE |

### Série B — Operadores e delimitadores

| Código | Lexeme | Código | Lexeme |
|---|---|---|---|
| B01 | `;` | B13 | `<=` |
| B02 | `,` | B14 | `<` |
| B03 | `:` | B15 | `>` |
| B04 | `:=` | B16 | `>=` |
| B05 | `(` | B17 | `==` |
| B06 | `)` | B18 | `!=` |
| B08 | `[` | B19 | `#` |
| B09 | `]` | B20 | `-` |
| B10 | `{` | B21 | `+` |
| B11 | `}` | B22 | `*` |
| B12 | `?` | B23 | `/` |
| | | B24 | `%` |

### Série C — Identificadores (entram na Tabela de Símbolos)

| Código | Categoria |
|---|---|
| C01 | `variable`, `programName`, `functionName` |
| C02 | `intConst` |
| C03 | `realConst` |
| C04 | `stringConst` |
| C05 | `charConst` |
