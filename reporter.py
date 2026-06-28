"""
reporter.py — Geração dos relatórios .LEX e .TAB.

Formato .LEX (por token lido):
  Lexeme: [TEXTO], Código: [CODIGO], indiceTabSimb: [INDICE ou -], Linha: [NUM].

Formato .TAB (dump final da tabela de símbolos):
  Entrada: [IDX], Código: [COD], Lexeme: [LEX],
  QtdCharsAntesTrunc: [N], QtdCharDepoisTrunc: [N],
  TipoSimb: [TIPO], Linhas: (L1, L2...).
"""

from __future__ import annotations

from lexer import Token
from symbol_table import SymbolTable

TEAM_CODE = "EQ06"
COMPONENTS = [
    "Andrei Rehem",
    "Artur Janahú",
    "Cássio Sobreira",
    "Lucas Mineiro",
]

SEPARATOR = "-" * 64


def _header(title: str, source_name: str) -> str:
    lines = [
        f"Código da Equipe: {TEAM_CODE}",
        "Componentes:",
    ]
    for name in COMPONENTS:
        lines.append(f"  {name}")
    lines.append("")
    lines.append(title)
    lines.append(f"Texto fonte analisado: {source_name}")
    lines.append("")
    return "\n".join(lines)


def write_lex(
    tokens: list[Token],
    source_name: str,
    output_path: str,
) -> None:
    """Gera o arquivo .LEX."""
    header = _header("RELATÓRIO DA ANÁLISE LÉXICA.", source_name)

    detail_lines = []
    for tok in tokens:
        detail_lines.append(
            f"Lexeme: {tok.lexeme}, Código: {tok.codigo}, "
            f"indiceTabSimb: {tok.indice_tab_simb}, Linha: {tok.line}."
        )

    content = header + "\n".join(detail_lines) + "\n"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)


def write_tab(
    symbol_table: SymbolTable,
    source_name: str,
    output_path: str,
) -> None:
    """Gera o arquivo .TAB."""
    header = _header("RELATÓRIO DA TABELA DE SÍMBOLOS.", source_name)

    entry_lines = []
    entries = symbol_table.get_all()
    for i, entry in enumerate(entries):
        linhas_str = ", ".join(str(l) for l in entry.linhas)
        entry_block = (
            f"Entrada: {entry.entrada}, Código: {entry.codigo}, Lexeme: {entry.lexeme},\n"
            f"QtdCharsAntesTrunc: {entry.qtd_antes_trunc}, "
            f"QtdCharDepoisTrunc: {entry.qtd_apos_trunc},\n"
            f"TipoSimb: {entry.tipo_simb}, Linhas: ({linhas_str})."
        )
        entry_lines.append(entry_block)
        if i < len(entries) - 1:
            entry_lines.append(SEPARATOR)

    content = header + "\n".join(entry_lines) + "\n"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
