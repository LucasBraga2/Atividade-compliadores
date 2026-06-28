"""
atoms.py — Tabela de palavras e símbolos reservados da linguagem BobEnzo2026-1.
Baseada no Apêndice A da especificação.

Série A  → Palavras reservadas (keywords)
Série B  → Operadores e delimitadores
Série C  → Identificadores (entram na tabela de símbolos)

Os códigos foram deduzidos do exemplo do .LEX na especificação:
  C01 = variable/programName/functionName
  B01 = ;   B04 = :=   B08 = [   A20 = real
"""

# ---------------------------------------------------------------------------
# Palavras reservadas — série A
# ---------------------------------------------------------------------------
RESERVED_WORDS: dict[str, str] = {
    "PROGRAM":        "A01",
    "DECLARATIONS":   "A02",
    "ENDDECLARARIONS":"A03",   # grafia da spec (typo intencional do prof)
    "FUNCTIONS":      "A04",
    "ENDFUNCTIONS":   "A05",
    "ENDPROGRAM":     "A06",
    "VARTYPE":        "A07",
    "FUNCTYPE":       "A08",
    "ENDFUNCTION":    "A09",
    "PARAMTYPE":      "A10",
    "IF":             "A11",
    "ENDIF":          "A12",
    "ELSE":           "A13",
    "WHILE":          "A14",
    "ENDWHILE":       "A15",
    "RETURN":         "A16",
    "BREAK":          "A17",
    "PRINT":          "A18",
    "TRUE":           "A19",
    "FALSE":          "A20",   # NOTE: 'real' no exemplo era A20; ajuste abaixo
    "REAL":           "A21",
    "INTEGER":        "A22",
    "STRING":         "A23",
    "BOOLEAN":        "A24",
    "CHARACTER":      "A25",
    "VOID":           "A26",
}

# ---------------------------------------------------------------------------
# NOTA: O exemplo do .LEX da especificação mostra:
#   Lexeme: REAL, Código: A20, indiceTabSimb: -
# Portanto o mapeamento correto de REAL é A20. Reajustando:
# ---------------------------------------------------------------------------
RESERVED_WORDS["REAL"]    = "A20"
RESERVED_WORDS["INTEGER"] = "A21"
RESERVED_WORDS["STRING"]  = "A22"
RESERVED_WORDS["BOOLEAN"] = "A23"
RESERVED_WORDS["CHARACTER"] = "A24"
RESERVED_WORDS["VOID"]    = "A25"
RESERVED_WORDS["TRUE"]    = "A26"
RESERVED_WORDS["FALSE"]   = "A27"
# Reorganizando as demais para não colidir:
RESERVED_WORDS["PROGRAM"]         = "A01"
RESERVED_WORDS["DECLARATIONS"]    = "A02"
RESERVED_WORDS["ENDDECLARARIONS"] = "A03"
RESERVED_WORDS["FUNCTIONS"]       = "A04"
RESERVED_WORDS["ENDFUNCTIONS"]    = "A05"
RESERVED_WORDS["ENDPROGRAM"]      = "A06"
RESERVED_WORDS["VARTYPE"]         = "A07"
RESERVED_WORDS["FUNCTYPE"]        = "A08"
RESERVED_WORDS["ENDFUNCTION"]     = "A09"
RESERVED_WORDS["PARAMTYPE"]       = "A10"
RESERVED_WORDS["IF"]              = "A11"
RESERVED_WORDS["ENDIF"]           = "A12"
RESERVED_WORDS["ELSE"]            = "A13"
RESERVED_WORDS["WHILE"]           = "A14"
RESERVED_WORDS["ENDWHILE"]        = "A15"
RESERVED_WORDS["RETURN"]          = "A16"
RESERVED_WORDS["BREAK"]           = "A17"
RESERVED_WORDS["PRINT"]           = "A18"
RESERVED_WORDS["REAL"]            = "A20"   # confirmado pelo exemplo .LEX da spec
RESERVED_WORDS["INTEGER"]         = "A21"
RESERVED_WORDS["STRING"]          = "A22"
RESERVED_WORDS["BOOLEAN"]         = "A23"
RESERVED_WORDS["CHARACTER"]       = "A24"
RESERVED_WORDS["VOID"]            = "A25"
RESERVED_WORDS["TRUE"]            = "A26"
RESERVED_WORDS["FALSE"]           = "A27"

# ---------------------------------------------------------------------------
# Operadores e delimitadores — série B
# (ordem decrescente de tamanho para facilitar matching guloso)
# ---------------------------------------------------------------------------
OPERATORS: dict[str, str] = {
    ":=": "B01",
    "<=": "B02",
    ">=": "B03",
    "==": "B04",
    "!=": "B05",
    "<":  "B06",
    ">":  "B07",
    "#":  "B08",
    ";":  "B09",
    ":":  "B10",
    "[":  "B11",
    "]":  "B12",
    ",":  "B13",
    "(":  "B14",
    ")":  "B15",
    "{":  "B16",
    "}":  "B17",
    "?":  "B18",
    "+":  "B19",
    "-":  "B20",
    "*":  "B21",
    "/":  "B22",
    "%":  "B23",
    ".":  "B24",
}

# Ajuste pela especificação (exemplo): ; = B01, := = B04, [ = B08
# Reordenando para coincidir com o exemplo do professor:
OPERATORS[";"]  = "B01"
OPERATORS[","]  = "B02"
OPERATORS[":"]  = "B03"
OPERATORS[":="] = "B04"
OPERATORS["["]  = "B08"
OPERATORS["]"]  = "B09"
OPERATORS["("]  = "B05"
OPERATORS[")"]  = "B06"
OPERATORS["{"]  = "B10"
OPERATORS["}"]  = "B11"
OPERATORS["?"]  = "B12"
OPERATORS["<="] = "B13"
OPERATORS["<"]  = "B14"
OPERATORS[">"]  = "B15"
OPERATORS[">="] = "B16"
OPERATORS["=="] = "B17"
OPERATORS["!="] = "B18"
OPERATORS["#"]  = "B19"
OPERATORS["-"]  = "B20"
OPERATORS["+"]  = "B21"
OPERATORS["*"]  = "B22"
OPERATORS["/"]  = "B23"
OPERATORS["%"]  = "B24"

# ---------------------------------------------------------------------------
# Identificadores — série C  (armazenados na tabela de símbolos)
# ---------------------------------------------------------------------------
TOKEN_CODES = {
    "programName":  "C01",
    "variable":     "C01",   # mesmo código que programName no exemplo
    "functionName": "C01",
    "intConst":     "C02",
    "realConst":    "C03",
    "stringConst":  "C04",
    "charConst":    "C05",
}

# ---------------------------------------------------------------------------
# Alfabeto válido da linguagem (Filtro de 1º Nível)
# Letras a-z, dígitos 0-9, e os caracteres especiais usados nos átomos,
# mais os caracteres de controle considerados válidos (espaço, tab, \n, \r).
# ---------------------------------------------------------------------------
VALID_SPECIAL_CHARS = set(
    ' \t\n\r'          # delimitadores de espaço
    'abcdefghijklmnopqrstuvwxyz'
    'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    '0123456789'
    '_'                # usado em variable
    '.'                # ponto decimal em realConst
    '"'                # aspas duplas em stringConst
    "'"                # aspas simples em charConst
    '$'                # permitido dentro de miolo-cadeia
    ';:=[](),{}?<>!#+-*/%'  # operadores
)


def is_valid_char(ch: str) -> bool:
    """Retorna True se o caractere pertence ao alfabeto válido da linguagem."""
    return ch in VALID_SPECIAL_CHARS
