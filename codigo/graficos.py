"""Gera os gráficos do projeto a partir de notas.db, na pasta ../graficos.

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
FAIXAS = np.arange(0, 11, 1)

plt.rcParams.update({"figure.dpi": 120, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False})


def carregar():
    con = sqlite3.connect(PASTA / "notas.db")
    df = pd.read_sql("SELECT disciplina, turma, ra, aluno, p1, p2 FROM v_p1_p2", con)
    con.close()
    df["final"] = (df["p1"] + df["p2"]) / 2
    return df


def salvar(fig, nome):
    fig.tight_layout()
    fig.savefig(SAIDA / nome)
    plt.close(fig)
    print("gerado:", nome)


def histograma_curso(df):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(df["final"], bins=FAIXAS, color="#4C72B0", edgecolor="white")
    media = df["final"].mean()
    ax.axvline(media, color="#C44E52", linestyle="--", label=f"média = {media:.2f}")
    ax.axvline(APROVACAO, color="gray", linestyle=":", label="nota mínima = 6")
    ax.set(title="Distribuição das notas finais do curso", xlabel="Nota final",
           ylabel="Número de alunos", xticks=FAIXAS)
    ax.legend()
    salvar(fig, "01_histograma_curso.png")


def histograma_por_turma(df):
    disciplinas = sorted(df["disciplina"].unique())
    fig, eixos = plt.subplots(1, len(disciplinas), figsize=(14, 4.5), sharey=True)
    for ax, disc in zip(eixos, disciplinas):
        sub = df[df["disciplina"] == disc]
        turmas = sorted(sub["turma"].unique())
        ax.hist([sub[sub["turma"] == t]["final"] for t in turmas], bins=FAIXAS,
                label=[f"Turma {t}" for t in turmas], edgecolor="white")
        ax.set(title=disc, xlabel="Nota final", xticks=FAIXAS)
        ax.legend()
    eixos[0].set_ylabel("Número de alunos")
    fig.suptitle("Histograma das notas finais por turma")
    salvar(fig, "02_histograma_turmas.png")


def boxplot_turmas(df):
    disciplinas = sorted(df["disciplina"].unique())
    fig, eixos = plt.subplots(1, len(disciplinas), figsize=(14, 5), sharey=True)
    for ax, disc in zip(eixos, disciplinas):
        sub = df[df["disciplina"] == disc]
        turmas = sorted(sub["turma"].unique())
        ax.boxplot([sub[sub["turma"] == t]["final"] for t in turmas],
                   tick_labels=[f"Turma {t}" for t in turmas], showmeans=True,
                   meanprops={"marker": "D", "markerfacecolor": "#C44E52", "markeredgecolor": "#C44E52"})
        ax.axhline(APROVACAO, color="gray", linestyle=":")
        ax.set_title(disc)
    eixos[0].set(ylabel="Nota final", ylim=(0, 10.5))
    fig.suptitle("Boxplot das notas finais por turma (losango = média; pontilhado = nota 6)")
    salvar(fig, "03_boxplot_turmas.png")


def comparacao_turmas(df):
    resumo = (df.assign(aprovado=df["final"] >= APROVACAO)
                .groupby(["disciplina", "turma"])
                .agg(media=("final", "mean"), aprovacao=("aprovado", "mean"))
                .reset_index())
    rotulos = resumo["disciplina"] + " " + resumo["turma"]
    x = np.arange(len(resumo))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    for ax in (ax1, ax2):
        ax.grid(axis="x", visible=False)
        ax.tick_params(axis="x", labelrotation=30, labelsize=9)
        plt.setp(ax.get_xticklabels(), ha="right")
    ax1.bar(x, resumo["media"], color="#4C72B0")
    ax1.axhline(APROVACAO, color="gray", linestyle=":")
    ax1.set(title="Média final por turma", ylim=(0, 10), xticks=x, xticklabels=rotulos)
    ax1.bar_label(ax1.containers[0], fmt="%.2f")
    ax2.bar(x, resumo["aprovacao"] * 100, color="#55A868")
    ax2.set(title="Aprovação por turma (%)", ylim=(0, 105), xticks=x, xticklabels=rotulos)
    ax2.bar_label(ax2.containers[0], fmt="%.0f%%")
    salvar(fig, "04_comparacao_turmas.png")


def dispersao_p1_p2(df):
    disciplinas = sorted(df["disciplina"].unique())
    fig, eixos = plt.subplots(1, len(disciplinas), figsize=(15, 5), sharex=True, sharey=True)
    for ax, disc in zip(eixos, disciplinas):
        sub = df[df["disciplina"] == disc]
        for t in sorted(sub["turma"].unique()):
            st = sub[sub["turma"] == t]
            # pequeno deslocamento aleatório para pontos repetidos não se esconderem
            jitter = np.random.default_rng(0).uniform(-0.1, 0.1, (2, len(st)))
            ax.scatter(st["p1"] + jitter[0], st["p2"] + jitter[1], alpha=0.7,
                       label=f"Turma {t}")
        a, b = np.polyfit(sub["p1"], sub["p2"], 1)
        xs = np.array([0, 10])
        r = sub["p1"].corr(sub["p2"])
        ax.plot(xs, a * xs + b, color="black", linewidth=1,
                label=f"tendência (r = {r:.2f})")
        ax.set(title=disc, xlabel="Nota da P1", xlim=(0, 10.5), ylim=(0, 10.5))
        ax.legend(fontsize=8)
    eixos[0].set_ylabel("Nota da P2")
    fig.suptitle("Diagrama de dispersão: P1 × P2")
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
