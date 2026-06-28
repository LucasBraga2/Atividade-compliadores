"""
main.py — Programa principal do Static Checker BobEnzo2026-1.

Uso:
  python main.py <NomeDoArquivo>
  python main.py MeuTeste          # procura MeuTeste.261
  python main.py caminho/MeuTeste  # procura caminho/MeuTeste.261

Gera na mesma pasta do arquivo fonte:
  <NomeDoArquivo>.LEX  — Relatório da análise léxica
  <NomeDoArquivo>.TAB  — Relatório da tabela de símbolos
"""

import sys
import os

from lexer import Lexer
from symbol_table import SymbolTable
from reporter import write_lex, write_tab


SOURCE_EXT = ".261"


def resolve_path(arg: str) -> str:
    """
    Recebe o argumento de linha de comando e retorna o caminho completo
    do arquivo .261 a ser analisado.

    Se o argumento já terminar com .261, usa como está.
    Caso contrário, concatena a extensão.
    """
    if arg.lower().endswith(SOURCE_EXT):
        return arg
    return arg + SOURCE_EXT


def main() -> int:
    # ------------------------------------------------------------------
    # 1. Leitura dos argumentos CLI
    # ------------------------------------------------------------------
    if len(sys.argv) < 2:
        print("Uso: StaticChecker <NomeDoArquivo>")
        print("Exemplo: StaticChecker MeuTeste")
        return 1

    source_path = resolve_path(sys.argv[1])

    if not os.path.isfile(source_path):
        print(f"Erro: arquivo '{source_path}' não encontrado.")
        return 1

    # ------------------------------------------------------------------
    # 2. Leitura do arquivo fonte
    # ------------------------------------------------------------------
    try:
        with open(source_path, "r", encoding="utf-8", errors="replace") as f:
            source_text = f.read()
    except OSError as exc:
        print(f"Erro ao abrir o arquivo: {exc}")
        return 1

    # ------------------------------------------------------------------
    # 3. Inicialização das estruturas de dados
    # ------------------------------------------------------------------
    symbol_table = SymbolTable()
    lexer = Lexer(source=source_text, symbol_table=symbol_table)

    # ------------------------------------------------------------------
    # 4. Análise léxica — produz todos os tokens
    # ------------------------------------------------------------------
    tokens = lexer.tokenize()

    # ------------------------------------------------------------------
    # 5. Geração dos relatórios .LEX e .TAB na pasta do arquivo fonte
    # ------------------------------------------------------------------
    base_dir = os.path.dirname(os.path.abspath(source_path))
    # Nome base sem extensão, preservando o caminho original
    base_name = os.path.splitext(os.path.basename(source_path))[0]
    source_display = os.path.basename(source_path)

    lex_path = os.path.join(base_dir, base_name + ".LEX")
    tab_path = os.path.join(base_dir, base_name + ".TAB")

    write_lex(tokens, source_display, lex_path)
    write_tab(symbol_table, source_display, tab_path)

    # ------------------------------------------------------------------
    # 6. Resumo no console
    # ------------------------------------------------------------------
    print(f"Análise concluída: {source_display}")
    print(f"  Tokens encontrados : {len(tokens)}")
    print(f"  Símbolos na tabela : {len(symbol_table)}")
    print(f"  Relatório léxico   : {lex_path}")
    print(f"  Tabela de símbolos : {tab_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
