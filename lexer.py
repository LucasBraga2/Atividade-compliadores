"""
lexer.py — Analisador Léxico da linguagem BobEnzo2026-1.

Pipeline de filtragem (ordem de aplicação):
─────────────────────────────────────────────────────────────────────────────
  FILTRO DE 1º NÍVEL  (_filtro_nivel1)
    Descarta caracteres que não pertencem ao alfabeto válido da linguagem.
    Atuação: dentro dos leitores de átomo (_read_identifier, _read_number…).
    Efeito: o char inválido é pulado silenciosamente; NÃO funciona como
            delimitador e NÃO conta para o limite de 30 caracteres.

  FILTRO DE 2º NÍVEL  (_filtro_nivel2)
    Intercepta estruturas sintaticamente válidas mas irrelevantes para o
    compilador: espaços, tabs, quebras de linha e comentários.
    Atuação: no início de _next_token(), ANTES de qualquer leitura de átomo.
    Efeito: todo o conteúdo filtrado é descartado; NADA vai para o .LEX.
    Sub-rotinas:
      _f2_skip_whitespace()     — consome espaços/tabs/\n/\r em sequência.
      _f2_skip_block_comment()  — consome /* … */ (sem limite de tamanho).
      _f2_skip_line_comment()   — consome // … até fim da linha.
─────────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations

from dataclasses import dataclass, field
from atoms import (
    RESERVED_WORDS,
    OPERATORS,
    TOKEN_CODES,
    is_valid_char,
)
from symbol_table import SymbolTable, SymbolEntry

MAX_ATOM_LEN = 30   # limite máximo de caracteres válidos por átomo


# ─────────────────────────────────────────────────────────────────────────────
# Estrutura de retorno de cada átomo reconhecido
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class Token:
    lexeme: str
    codigo: str
    line: int
    sym_entry: SymbolEntry | None = field(default=None)

    @property
    def indice_tab_simb(self) -> str:
        """Índice na tabela de símbolos, ou '-' se não for identificador."""
        return str(self.sym_entry.entrada) if self.sym_entry else "-"


# ─────────────────────────────────────────────────────────────────────────────
# Analisador Léxico
# ─────────────────────────────────────────────────────────────────────────────

class Lexer:
    """
    Lê o arquivo fonte e produz tokens via tokenize().

    Ordem de operação a cada chamada de _next_token():
      1. Filtro de 2º Nível — limpa espaços e comentários.
      2. Identifica o primeiro caractere válido.
      3. Filtro de 1º Nível — aplicado DENTRO dos leitores de átomo.
      4. Retorna o Token montado.
    """

    def __init__(self, source: str, symbol_table: SymbolTable):
        self._src = source
        self._pos = 0
        self._line = 1
        self._sym = symbol_table

    # ─────────────────────────────────────────────────────────────────────────
    # Interface pública
    # ─────────────────────────────────────────────────────────────────────────

    def tokenize(self) -> list[Token]:
        """Percorre todo o fonte e devolve a lista completa de tokens."""
        tokens: list[Token] = []
        while True:
            tok = self._next_token()
            if tok is None:
                break
            tokens.append(tok)
        return tokens

    # ─────────────────────────────────────────────────────────────────────────
    # Helpers de navegação (primitivos de leitura)
    # ─────────────────────────────────────────────────────────────────────────

    def _peek(self, offset: int = 0) -> str:
        """Caractere em pos+offset sem consumir. Retorna '' no EOF."""
        idx = self._pos + offset
        return self._src[idx] if idx < len(self._src) else ""

    def _advance(self) -> str:
        """Consome e retorna o próximo caractere; atualiza contador de linhas."""
        ch = self._src[self._pos]
        self._pos += 1
        if ch == "\n":
            self._line += 1
        return ch

    def _eof(self) -> bool:
        return self._pos >= len(self._src)

    # =========================================================================
    # FILTRO DE 1º NÍVEL
    # =========================================================================
    # Descarta caracteres que não pertencem ao alfabeto válido da linguagem.
    # É aplicado DENTRO dos leitores de átomo (_read_identifier, _read_number,
    # _read_string_const) para que caracteres inválidos intercalados no meio
    # de um token sejam pulados sem encerrar o token nem contar nos 30 chars.
    # =========================================================================

    def _filtro_nivel1(self, ch: str) -> bool:
        """
        Retorna True se o caractere PASSA pelo Filtro de 1º Nível
        (pertence ao alfabeto válido) e deve ser considerado na montagem
        do átomo corrente.

        Retorna False se o caractere deve ser DESCARTADO silenciosamente
        (não é delimitador, não conta para os 30 chars).
        """
        return is_valid_char(ch)

    # =========================================================================
    # FILTRO DE 2º NÍVEL
    # =========================================================================
    # Intercepta e descarta estruturas válidas mas irrelevantes para a sintaxe:
    #   • Espaços em branco, tabs e quebras de linha (delimitadores)
    #   • Comentários de bloco  /* … */
    #   • Comentários de linha  // …
    #
    # Chamado em loop ANTES de qualquer tentativa de montar um átomo.
    # Nada do que for descartado aqui aparece no .LEX.
    # O filtro NÃO possui limite de tamanho (comentários podem ser enormes).
    # =========================================================================

    def _f2_skip_whitespace(self) -> None:
        """
        [F2 — espaços/quebras de linha]
        Consome toda sequência contígua de espaços, tabs, \r e \n.
        Esses caracteres funcionam como delimitadores (encerram o token
        anterior), mas são completamente descartados após cumprir esse papel.
        """
        while not self._eof() and self._peek() in " \t\r\n":
            self._advance()

    def _f2_skip_block_comment(self) -> None:
        """
        [F2 — comentário de bloco]
        Consome tudo após '/*' até encontrar '*/' ou EOF.
        Conforme a especificação: se não houver fechamento, o arquivo inteiro
        é consumido (sem erro — o filtro apenas esgota o fonte).
        Não há limite de tamanho: comentários podem ter qualquer comprimento.
        """
        while not self._eof():
            ch = self._advance()
            if ch == "*" and self._peek() == "/":
                self._advance()   # consome o '/' de fechamento
                return
        # EOF atingido sem fechar: comportamento correto — arquivo consumido.

    def _f2_skip_line_comment(self) -> None:
        """
        [F2 — comentário de linha]
        Consome tudo após '//' até o fim da linha (\n) ou EOF.
        Se não houver fim de linha, o restante do arquivo é consumido.
        """
        while not self._eof():
            ch = self._advance()
            if ch == "\n":
                return   # \n já foi contado pelo _advance()

    def _filtro_nivel2(self) -> None:
        """
        [FILTRO DE 2º NÍVEL — ponto de entrada]
        Roda em loop até que não haja mais nenhuma estrutura irrelevante
        à frente. Ao retornar, o cursor aponta para o início de um átomo
        real ou para o EOF.

        Ordem de verificação:
          1. Espaços / tabs / quebras de linha → _f2_skip_whitespace()
          2. Comentário de bloco  /*           → _f2_skip_block_comment()
          3. Comentário de linha  //           → _f2_skip_line_comment()

        O loop repete porque um comentário pode ser imediatamente seguido
        de espaços, que podem ser seguidos de outro comentário, etc.
        """
        while not self._eof():
            ch = self._peek()

            # ── Caso 1: espaço, tab ou quebra de linha ──────────────────────
            if ch in " \t\r\n":
                self._f2_skip_whitespace()
                continue

            # ── Caso 2: comentário de bloco  /* ─────────────────────────────
            if ch == "/" and self._peek(1) == "*":
                self._advance()   # consome '/'
                self._advance()   # consome '*'
                self._f2_skip_block_comment()
                continue

            # ── Caso 3: comentário de linha  // ─────────────────────────────
            if ch == "/" and self._peek(1) == "/":
                self._advance()   # consome primeiro '/'
                self._advance()   # consome segundo '/'
                self._f2_skip_line_comment()
                continue

            # ── Nenhuma estrutura irrelevante encontrada: sair do loop ───────
            break

    # ─────────────────────────────────────────────────────────────────────────
    # Leitores de categoria específica (montagem de átomos)
    # Os Filtros de 1º e 2º Nível já foram aplicados antes de chegar aqui.
    # ─────────────────────────────────────────────────────────────────────────

    def _read_identifier_or_keyword(self, first_char: str) -> Token:
        """
        Monta identificador ou palavra reservada.
        first_char: primeiro caractere já consumido, em CAIXA ALTA.

        Filtro de 1º Nível aplicado internamente: caracteres inválidos
        intercalados (ex: letras com acentos) são pulados sem contar nos 30.
        Truncamento: após MAX_ATOM_LEN chars válidos, o restante é consumido
        e descartado até o próximo delimitador real.
        """
        raw_chars: list[str] = [first_char]
        total_valid = 1          # total de chars válidos lidos (antes do corte)
        token_line = self._line

        while not self._eof():
            ch = self._peek()
            ch_up = ch.upper()

            if ch_up.isalpha() or ch.isdigit() or ch == "_":
                self._advance()

                # ── FILTRO DE 1º NÍVEL ───────────────────────────────────────
                # Char inválido dentro do identificador: descarta, não conta.
                if not self._filtro_nivel1(ch):
                    continue

                total_valid += 1
                if total_valid <= MAX_ATOM_LEN:
                    raw_chars.append(ch_up)
                # else: excedeu 30 — consome mas não acrescenta ao átomo
            else:
                # Char não pertence ao padrão de identificador → delimitador
                break

        lexeme = "".join(raw_chars)       # CAIXA ALTA, ≤ 30 chars
        qtd_apos_trunc = len(lexeme)
        qtd_antes_trunc = total_valid

        if lexeme in RESERVED_WORDS:
            return Token(
                lexeme=lexeme,
                codigo=RESERVED_WORDS[lexeme],
                line=token_line,
            )

        entry = self._sym.insert(
            codigo=TOKEN_CODES["variable"],
            lexeme=lexeme,
            qtd_antes_trunc=qtd_antes_trunc,
            qtd_apos_trunc=qtd_apos_trunc,
            line=token_line,
        )
        return Token(
            lexeme=lexeme,
            codigo=TOKEN_CODES["variable"],
            line=token_line,
            sym_entry=entry,
        )

    def _read_number(self, first_char: str) -> Token:
        """
        Monta intConst ou realConst.
        Filtro de 1º Nível aplicado internamente.
        Truncamento em MAX_ATOM_LEN chars válidos.
        """
        raw_chars: list[str] = [first_char]
        total_valid = 1
        is_real = False
        token_line = self._line

        while not self._eof():
            ch = self._peek()

            if ch.isdigit():
                self._advance()
                # ── FILTRO DE 1º NÍVEL ───────────────────────────────────────
                if not self._filtro_nivel1(ch):
                    continue
                total_valid += 1
                if total_valid <= MAX_ATOM_LEN:
                    raw_chars.append(ch)

            elif ch == "." and not is_real and self._peek(1).isdigit():
                is_real = True
                self._advance()
                total_valid += 1
                if total_valid <= MAX_ATOM_LEN:
                    raw_chars.append(".")

            elif ch.upper() == "E" and is_real:
                self._advance()
                total_valid += 1
                if total_valid <= MAX_ATOM_LEN:
                    raw_chars.append("E")
                nxt = self._peek()
                if nxt in ("+", "-"):
                    self._advance()
                    total_valid += 1
                    if total_valid <= MAX_ATOM_LEN:
                        raw_chars.append(nxt)
                if not self._peek().isdigit():
                    break
            else:
                break

        lexeme = "".join(raw_chars)
        categoria = "realConst" if is_real else "intConst"
        codigo = TOKEN_CODES[categoria]

        entry = self._sym.insert(
            codigo=codigo,
            lexeme=lexeme,
            qtd_antes_trunc=total_valid,
            qtd_apos_trunc=len(lexeme),
            line=token_line,
        )
        return Token(lexeme=lexeme, codigo=codigo, line=token_line, sym_entry=entry)

    def _read_string_const(self, quote_char: str) -> Token:
        """
        Monta stringConst (aspas duplas) ou charConst (aspas simples).
        Aspas de abertura e fechamento contam nos 30 chars.
        Truncamento forçado: posição 30 recebe a aspa de fechamento.
        Dentro da string o Filtro de 2º Nível NÃO é aplicado
        (espaços fazem parte do conteúdo).
        """
        token_line = self._line
        raw_chars: list[str] = [quote_char]
        total_valid = 1

        MIOLO_VALID = set(
            "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
            "0123456789 $_."
        )

        while not self._eof():
            # ── Truncamento forçado na posição MAX_ATOM_LEN ──────────────────
            if total_valid >= MAX_ATOM_LEN:
                raw_chars[MAX_ATOM_LEN - 1] = quote_char   # fecha na pos 30
                while not self._eof():
                    ch = self._advance()
                    if ch == quote_char:
                        break
                break

            ch = self._advance()

            if ch == quote_char:
                total_valid += 1
                if total_valid <= MAX_ATOM_LEN:
                    raw_chars.append(quote_char)
                break
            elif ch == "\n":
                break
            else:
                ch_up = ch.upper()
                valid_ch = ch_up if ch_up in MIOLO_VALID else ch
                if valid_ch in MIOLO_VALID:
                    total_valid += 1
                    if total_valid <= MAX_ATOM_LEN:
                        raw_chars.append(ch_up if ch.isalpha() else ch)
                # ── FILTRO DE 1º NÍVEL dentro de string ─────────────────────
                # chars fora do miolo-cadeia são descartados silenciosamente

        lexeme = "".join(raw_chars)
        categoria = "stringConst" if quote_char == '"' else "charConst"
        codigo = TOKEN_CODES[categoria]

        entry = self._sym.insert(
            codigo=codigo,
            lexeme=lexeme,
            qtd_antes_trunc=total_valid,
            qtd_apos_trunc=len(lexeme),
            line=token_line,
        )
        return Token(lexeme=lexeme, codigo=codigo, line=token_line, sym_entry=entry)

    def _read_operator(self, first_char: str) -> Token | None:
        """
        Reconhece operadores/delimitadores.
        Greedy: testa 2 chars antes de 1.
        """
        token_line = self._line

        if not self._eof():
            two = first_char + self._peek()
            if two in OPERATORS:
                self._advance()
                return Token(lexeme=two, codigo=OPERATORS[two], line=token_line)

        if first_char in OPERATORS:
            return Token(lexeme=first_char, codigo=OPERATORS[first_char], line=token_line)

        return None

    # ─────────────────────────────────────────────────────────────────────────
    # Máquina principal
    # ─────────────────────────────────────────────────────────────────────────

    def _next_token(self) -> Token | None:
        """
        Retorna o próximo átomo do fonte, ou None no EOF.

        Fluxo:
          ┌─────────────────────────────────────────────┐
          │  1. FILTRO DE 2º NÍVEL                      │
          │     Consome espaços, quebras e comentários   │
          │     até encontrar o início de um átomo real  │
          └──────────────────────┬──────────────────────┘
                                 │
          ┌──────────────────────▼──────────────────────┐
          │  2. Identifica o caractere inicial           │
          │     (com FILTRO DE 1º NÍVEL para inválidos)  │
          └──────────────────────┬──────────────────────┘
                                 │
          ┌──────────────────────▼──────────────────────┐
          │  3. Roteamento para o leitor correto         │
          │     letra → identificador/palavra reservada  │
          │     dígito → número                          │
          │     " ou ' → constante de cadeia             │
          │     símbolo → operador/delimitador           │
          └─────────────────────────────────────────────┘
        """

        # ══ PASSO 1: FILTRO DE 2º NÍVEL ══════════════════════════════════════
        # Elimina tudo que não é átomo: espaços, tabs, \n, \r e comentários.
        # Ao retornar, o cursor está no início de um átomo real ou no EOF.
        self._filtro_nivel2()

        if self._eof():
            return None

        # ══ PASSO 2: lê o primeiro caractere do átomo ════════════════════════
        ch = self._peek()

        # FILTRO DE 1º NÍVEL: descarta chars inválidos que ainda estejam
        # no caminho (não são delimitadores, não foram tratados pelo F2).
        while not self._filtro_nivel1(ch):
            self._advance()
            if self._eof():
                return None
            ch = self._peek()

        ch = self._advance()

        # ══ PASSO 3: roteamento ═══════════════════════════════════════════════

        ch_up = ch.upper()

        if ch_up.isalpha():
            return self._read_identifier_or_keyword(ch_up)

        if ch.isdigit():
            return self._read_number(ch)

        if ch == '"':
            return self._read_string_const('"')

        if ch == "'":
            return self._read_string_const("'")

        # Operador ou delimitador
        tok = self._read_operator(ch)
        if tok:
            return tok

        # Char válido mas não reconhecido como início de átomo: descarta
        return self._next_token()
