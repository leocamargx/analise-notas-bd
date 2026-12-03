"""Gera os gráficos estáticos (PNG) a partir de notas.db, na pasta ../graficos.

Mesmas cores e convenções do relatório HTML, para usar em documentos e slides.
Rode antes `python rodar.py` para criar o banco.
Uso:  python graficos.py
"""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PASTA = Path(__file__).parent
SAIDA = PASTA.parent / "graficos"
APROVACAO = 6

# Uma cor fixa por turma (a mesma do relatório HTML)
COR_TURMA = {"A": "#2a78d6", "B": "#eb6834", "C": "#1baf7a"}
TINTA, TINTA_2, TINTA_3 = "#0b0b0b", "#52514e", "#898781"
GRADE, EIXO = "#e1e0d9", "#c3c2b7"

plt.rcParams.update({
    "figure.dpi": 150, "figure.facecolor": "white", "savefig.bbox": "tight",
    "font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans"], "font.size": 10,
    "text.color": TINTA, "axes.labelcolor": TINTA_2, "axes.titlesize": 11, "axes.titleweight": "semibold",
    "axes.titlelocation": "left", "axes.titlepad": 10,
    "axes.edgecolor": EIXO, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRADE, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "xtick.color": TINTA_3, "ytick.color": TINTA_3,
    "xtick.labelcolor": TINTA_2, "ytick.labelcolor": TINTA_2,
    "legend.frameon": False, "axes.formatter.use_locale": False,
})


def br(v, casas=2):
    """Número no formato brasileiro (vírgula decimal)."""
    return f"{v:.{casas}f}".replace(".", ",")


def carregar():
    con = sqlite3.connect(PASTA / "notas.db")
    df = pd.read_sql("SELECT disciplina, turma, p1, p2 FROM v_p1_p2", con)
    con.close()
    df["final"] = (df["p1"] + df["p2"]) / 2
    return df


def contar(notas):
    """Frequência por classe de 1 ponto; a última classe inclui o 10 (mesma regra do SQL)."""
    return np.bincount(np.minimum(np.floor(notas).astype(int), 9), minlength=10)


def linha_aprovacao(ax, vertical=True):
    (ax.axvline if vertical else ax.axhline)(APROVACAO, color=TINTA_3, linewidth=1, zorder=1)


def barras_frequencia(ax, notas, cor):
    ax.bar(np.arange(10) + 0.5, contar(notas), width=0.72, color=cor, zorder=2)
    ax.set_xlim(0, 10)
    ax.set_xticks(range(11))
    linha_aprovacao(ax)


def salvar(fig, nome):
    fig.savefig(SAIDA / nome)
    plt.close(fig)
    print("gerado:", nome)


def histograma_curso(df):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    barras_frequencia(ax, df["final"], COR_TURMA["A"])
    ax.text(APROVACAO + 0.08, ax.get_ylim()[1], "aprovação", color=TINTA_3, fontsize=9, va="top")
    ax.set(title=f"Notas finais do curso (média {br(df['final'].mean())}, n = {len(df)})",
           xlabel="Nota final", ylabel="Frequência")
    salvar(fig, "01_histograma_curso.png")


def histograma_por_turma(df):
    disciplinas = sorted(df["disciplina"].unique())
    fig, eixos = plt.subplots(1, len(disciplinas), figsize=(13, 3.8), sharey=True)
    for ax, disc in zip(eixos, disciplinas):
        sub = df[df["disciplina"] == disc]
        turmas = sorted(sub["turma"].unique())
        largura = 0.8 / len(turmas)
        for i, t in enumerate(turmas):
            x = np.arange(10) + 0.1 + largura * (i + 0.5)
            ax.bar(x, contar(sub[sub["turma"] == t]["final"]), width=largura * 0.85,
                   color=COR_TURMA[t], label=f"Turma {t}", zorder=2)
        ax.set_xlim(0, 10)
        ax.set_xticks(range(0, 11, 2))
        linha_aprovacao(ax)
        ax.set(title=disc, xlabel="Nota final")
        ax.legend(loc="upper left", fontsize=9)
    eixos[0].set_ylabel("Alunos")
    salvar(fig, "02_histograma_turmas.png")


def boxplot_turmas(df):
    disciplinas = sorted(df["disciplina"].unique())
    fig, eixos = plt.subplots(1, len(disciplinas), figsize=(13, 4.2), sharey=True)
    for ax, disc in zip(eixos, disciplinas):
        sub = df[df["disciplina"] == disc]
        turmas = sorted(sub["turma"].unique())
        caixas = ax.boxplot([sub[sub["turma"] == t]["final"] for t in turmas],
                            tick_labels=[f"Turma {t}" for t in turmas], widths=0.45,
                            patch_artist=True, showmeans=True, meanline=True)
        for i, t in enumerate(turmas):
            cor = COR_TURMA[t]
            caixas["boxes"][i].set(facecolor=cor + "24", edgecolor=cor, linewidth=1.6)
            caixas["medians"][i].set(color=cor, linewidth=2)
            caixas["means"][i].set(color=cor, linewidth=1.4, linestyle=(0, (3, 2)))
            for parte in ("whiskers", "caps"):
                for linha in caixas[parte][2 * i:2 * i + 2]:
                    linha.set(color=cor, linewidth=1.4)
            caixas["fliers"][i].set(markerfacecolor=cor, markeredgecolor="white", markersize=6)
        linha_aprovacao(ax, vertical=False)
        ax.set(title=disc, ylim=(0, 10.4))
        ax.tick_params(axis="x", length=0)
    eixos[0].set_ylabel("Nota final")
    fig.text(0.01, -0.02, "Caixa do 1º ao 3º quartil; linha cheia na mediana, tracejada na média; linha cinza na nota 6.",
             color=TINTA_3, fontsize=9)
    salvar(fig, "03_boxplot_turmas.png")


def comparacao_turmas(df):
    resumo = (df.assign(aprovado=df["final"] >= APROVACAO)
                .groupby(["disciplina", "turma"])
                .agg(media=("final", "mean"), aprovacao=("aprovado", "mean"))
                .reset_index())
    rotulos = resumo["disciplina"] + " " + resumo["turma"]
    cores = [COR_TURMA[t] for t in resumo["turma"]]
    y = np.arange(len(resumo))[::-1]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
    for ax, valores, titulo, fmt, limite in (
            (ax1, resumo["media"], "Média final", lambda v: br(v), 10),
            (ax2, resumo["aprovacao"] * 100, "Aprovação (%)", lambda v: br(v, 0) + "%", 100)):
        barras = ax.barh(y, valores, height=0.55, color=cores, zorder=2)
        ax.bar_label(barras, labels=[fmt(v) for v in valores], padding=4, color=TINTA_2, fontsize=9)
        ax.set(title=titulo, xlim=(0, limite * 1.08))
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
        ax.tick_params(axis="y", length=0)
    ax1.set_yticks(y, rotulos)
    salvar(fig, "04_comparacao_turmas.png")


def dispersao_p1_p2(df):
    disciplinas = sorted(df["disciplina"].unique())
    fig, eixos = plt.subplots(1, len(disciplinas), figsize=(13, 4.6), sharex=True, sharey=True)
    for ax, disc in zip(eixos, disciplinas):
        sub = df[df["disciplina"] == disc]
        for t in sorted(sub["turma"].unique()):
            st = sub[sub["turma"] == t]
            r = st["p1"].corr(st["p2"])
            ax.scatter(st["p1"], st["p2"], s=34, color=COR_TURMA[t], alpha=0.85,
                       edgecolors="white", linewidths=0.8, label=f"Turma {t} · r = {br(r)}", zorder=3)
        a, b = np.polyfit(sub["p1"], sub["p2"], 1)
        ax.plot([0, 10], [b, a * 10 + b], color=TINTA_3, linewidth=1.5, label="Tendência", zorder=2)
        ax.set(title=disc, xlabel="Nota da P1", xlim=(0, 10.4), ylim=(0, 10.4))
        ax.set_xticks(range(0, 11, 2))
        ax.set_yticks(range(0, 11, 2))
        ax.grid(True, axis="both")
        ax.legend(loc="upper left", fontsize=8.5)
    eixos[0].set_ylabel("Nota da P2")
    salvar(fig, "05_dispersao_p1_p2.png")


def main():
    SAIDA.mkdir(exist_ok=True)
    df = carregar()
    histograma_curso(df)
    histograma_por_turma(df)
    boxplot_turmas(df)
    comparacao_turmas(df)
    dispersao_p1_p2(df)


if __name__ == "__main__":
    main()
