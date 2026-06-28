"""
symbol_table.py — Tabela de Símbolos da linguagem BobEnzo2026-1.

Armazena apenas identificadores (programName, variable, functionName,
intConst, realConst, stringConst, charConst).

Estrutura de cada entrada:
  - entrada        : índice único sequencial (começa em 1)
  - codigo         : código do átomo (C01, C02, …)
  - lexeme         : string do token em caixa alta, truncada em 30 chars
  - qtd_antes_trunc: tamanho original antes do corte (apenas chars válidos)
  - qtd_apos_trunc : tamanho após o corte (≤ 30)
  - tipo_simb      : sigla do tipo (FP, IN, ST, CH, BL, VD, AF, AI, AS, AC, AB)
                     vazio '-' quando não determinado
  - linhas         : lista com até 5 primeiras linhas de ocorrência
"""

MAX_LINES = 5   # máximo de linhas armazenadas por símbolo


class SymbolEntry:
    """Representa uma entrada na tabela de símbolos."""

    def __init__(
        self,
        entrada: int,
        codigo: str,
        lexeme: str,
        qtd_antes_trunc: int,
        qtd_apos_trunc: int,
    ):
        self.entrada = entrada
        self.codigo = codigo
        self.lexeme = lexeme                    # já em caixa alta, ≤ 30 chars
        self.qtd_antes_trunc = qtd_antes_trunc  # tamanho original (válidos)
        self.qtd_apos_trunc = qtd_apos_trunc    # tamanho após truncagem
        self.tipo_simb: str = "-"               # preenchido pelo sintático
        self.linhas: list[int] = []             # até MAX_LINES ocorrências

    def add_line(self, line: int) -> None:
        """Registra uma nova linha de ocorrência (máx. MAX_LINES)."""
        if len(self.linhas) < MAX_LINES:
            self.linhas.append(line)

    def __repr__(self) -> str:
        return (
            f"SymbolEntry(entrada={self.entrada}, codigo={self.codigo!r}, "
            f"lexeme={self.lexeme!r}, linhas={self.linhas})"
        )


class SymbolTable:
    """
    Tabela de símbolos dinâmica.
    Garante que cada lexeme apareça apenas uma vez (sem duplicatas).
    """

    def __init__(self):
        # Mapeamento lexeme → entrada (para busca rápida O(1))
        self._index: dict[str, SymbolEntry] = {}
        # Lista ordenada por índice de inserção
        self._entries: list[SymbolEntry] = []
        self._counter = 0   # próximo índice sequencial

    # ------------------------------------------------------------------
    # Interface pública
    # ------------------------------------------------------------------

    def lookup(self, lexeme: str) -> SymbolEntry | None:
        """Busca um lexeme na tabela. Retorna a entrada ou None."""
        return self._index.get(lexeme)

    def insert(
        self,
        codigo: str,
        lexeme: str,
        qtd_antes_trunc: int,
        qtd_apos_trunc: int,
        line: int,
    ) -> SymbolEntry:
        """
        Insere um novo símbolo ou atualiza as linhas de um já existente.
        Retorna a entrada correspondente.
        """
        existing = self._index.get(lexeme)
        if existing is not None:
            # Símbolo já existe: apenas registra a nova linha de ocorrência
            existing.add_line(line)
            # qtd_antes_trunc pode crescer se reaparece com string maior?
            # Spec diz "Esta informação pode ser modificada durante a análise."
            # Atualizamos se o novo valor for maior (tamanho sem truncagem).
            if qtd_antes_trunc > existing.qtd_antes_trunc:
                existing.qtd_antes_trunc = qtd_antes_trunc
            return existing

        # Novo símbolo
        self._counter += 1
        entry = SymbolEntry(
            entrada=self._counter,
            codigo=codigo,
            lexeme=lexeme,
            qtd_antes_trunc=qtd_antes_trunc,
            qtd_apos_trunc=qtd_apos_trunc,
        )
        entry.add_line(line)
        self._index[lexeme] = entry
        self._entries.append(entry)
        return entry

    def get_all(self) -> list[SymbolEntry]:
        """Retorna todas as entradas na ordem de inserção."""
        return list(self._entries)

    def __len__(self) -> int:
        return len(self._entries)
