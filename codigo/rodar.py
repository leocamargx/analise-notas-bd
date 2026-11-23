"""Cria notas.db (SQLite) a partir dos scripts e imprime cada consulta de 03_consultas.sql.

Uso:  python rodar.py
"""
import math
import sqlite3
from pathlib import Path

PASTA = Path(__file__).parent


def consultas():
    """Separa 03_consultas.sql em blocos marcados com '-- name: ...'."""
    texto = (PASTA / "03_consultas.sql").read_text(encoding="utf-8")
    for bloco in texto.split("-- name: ")[1:]:
        nome, sql = bloco.split("\n", 1)
        yield nome.strip(), sql


def imprimir(cur, limite=15):
    cols = [c[0] for c in cur.description]
    linhas = cur.fetchall()
    larg = [max(len(str(c)), *(len(str(l[i])) for l in linhas)) if linhas else len(c)
            for i, c in enumerate(cols)]
    print("  ".join(str(c).ljust(w) for c, w in zip(cols, larg)))
    for l in linhas[:limite]:
        print("  ".join(str(v).ljust(w) for v, w in zip(l, larg)))
    if len(linhas) > limite:
        print(f"... ({len(linhas)} linhas)")


def criar_banco():
    """Recria notas.db a partir do schema e dos dados e devolve a conexão."""
    con = sqlite3.connect(PASTA / "notas.db")
    con.execute("PRAGMA foreign_keys = ON")
    # Algumas versões do SQLite não trazem SQRT; registramos a função para o script rodar em qualquer uma.
    con.create_function("SQRT", 1, lambda x: None if x is None else math.sqrt(x))
    for script in ("01_schema.sql", "02_dados.sql"):
        con.executescript((PASTA / script).read_text(encoding="utf-8"))
    return con


def main():
    con = criar_banco()
    for nome, sql in consultas():
        print(f"\n=== {nome}")
        imprimir(con.execute(sql))
    con.close()


if __name__ == "__main__":
    main()
