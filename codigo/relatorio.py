"""Gera o relatório interativo docs/index.html a partir do banco.

As medidas vêm das consultas de 03_consultas.sql; a página só desenha.
Uso:  python relatorio.py
"""
import json
from datetime import date
from pathlib import Path

from rodar import PASTA, consultas, criar_banco

MODELO = PASTA / "relatorio_modelo.html"
SAIDA = PASTA.parent / "docs" / "index.html"


def linhas(cur):
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, l)) for l in cur.fetchall()]


def main():
    con = criar_banco()
    r = {nome: linhas(con.execute(sql)) for nome, sql in consultas()}

    # Junta as medidas de cada turma num único registro
    chave = lambda l: (l["disciplina"], l["turma"])
    aprov = {chave(l): l for l in r["comparacao_turmas"]}
    corr = {chave(l): l["r"] for l in r["correlacao_p1_p2"]}
    modas = {}
    for l in r["moda_por_turma"]:
        modas.setdefault(chave(l), []).append(l["moda"])
    turmas = [{**l,
               "aprovacao_pct": aprov[chave(l)]["aprovacao_pct"],
               "media_p1": aprov[chave(l)]["media_p1"],
               "media_p2": aprov[chave(l)]["media_p2"],
               "moda": modas[chave(l)],
               "r": corr[chave(l)]}
              for l in r["medidas_por_turma"]]

    alunos = linhas(con.execute(
        "SELECT disciplina, turma, p1, p2 FROM v_p1_p2 ORDER BY disciplina, turma"))
    semestre = con.execute("SELECT MAX(semestre) FROM turma").fetchone()[0]
    con.close()

    dados = {
        "semestre": semestre,
        "gerado_em": date.today().strftime("%d/%m/%Y"),
        "curso": r["medidas_curso"][0],
        "frequencia": r["tabela_frequencia"],
        "turmas": turmas,
        "alunos": alunos,
    }
    html = MODELO.read_text(encoding="utf-8").replace(
        "/*DADOS*/null", json.dumps(dados, ensure_ascii=False))
    SAIDA.parent.mkdir(exist_ok=True)
    SAIDA.write_text(html, encoding="utf-8")
    print(f"gerado: {SAIDA.relative_to(PASTA.parent)}")


if __name__ == "__main__":
    main()
