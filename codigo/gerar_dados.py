"""Gera 02_dados.sql com dados fictícios de notas.

Cada turma tem um "perfil" (média e dispersão diferentes) para que a
comparação entre turmas mostre diferenças reais. A P2 é correlacionada
com a P1, para o diagrama de dispersão fazer sentido.
Semente fixa: rodar de novo gera exatamente os mesmos dados.
"""
import random
from pathlib import Path

random.seed(2026)
# Gerador à parte só para trocar sobrenome repetido ("Barbosa Barbosa") sem mexer na sequência das notas
rng_nomes = random.Random(7)

CURSO = "Ciência da Computação"
SEMESTRE = "2026.2"
PROFESSORES = ["Ana Ribeiro", "Carlos Mendes", "Fernanda Lima", "Ricardo Souza"]

# disciplina -> lista de turmas (código, professor, média esperada, desvio)
DISCIPLINAS = {
    "Banco de Dados": [("A", 0, 7.0, 1.4), ("B", 1, 6.0, 2.0), ("C", 2, 5.2, 1.8)],
    "Estatística":    [("A", 3, 6.4, 1.6), ("B", 0, 5.6, 2.2)],
    "Algoritmos":     [("A", 1, 6.8, 1.2), ("B", 2, 5.9, 1.9)],
}
ALUNOS_POR_TURMA = (28, 40)

NOMES = ["Ana", "Bruno", "Camila", "Diego", "Eduarda", "Felipe", "Gabriela", "Henrique",
         "Isabela", "João", "Larissa", "Lucas", "Mariana", "Matheus", "Natália", "Pedro",
         "Rafaela", "Rodrigo", "Sofia", "Thiago", "Vitória", "Gustavo", "Beatriz", "Caio",
         "Juliana", "Leonardo", "Amanda", "Vinícius", "Letícia", "Daniel"]
SOBRENOMES = ["Silva", "Santos", "Oliveira", "Souza", "Rodrigues", "Ferreira", "Alves",
              "Pereira", "Lima", "Gomes", "Costa", "Ribeiro", "Martins", "Carvalho",
              "Almeida", "Lopes", "Soares", "Fernandes", "Vieira", "Barbosa"]


def nota(media, desvio):
    """Nota entre 0 e 10, arredondada a 0,5 (como uma correção real, e dá moda)."""
    v = max(0.0, min(10.0, random.gauss(media, desvio)))
    return round(v * 2) / 2


def q(s):
    return "'" + s.replace("'", "''") + "'"


def main():
    linhas = ["-- Gerado por gerar_dados.py (dados fictícios)", "BEGIN;"]
    ins = linhas.append

    ins(f"INSERT INTO curso (id, nome) VALUES (1, {q(CURSO)});")
    for i, p in enumerate(PROFESSORES, 1):
        ins(f"INSERT INTO professor (id, nome) VALUES ({i}, {q(p)});")

    # Um aluno pode cursar mais de uma disciplina, então o cadastro é compartilhado
    total_alunos = 220
    alunos = []
    usados = set()
    for i in range(1, total_alunos + 1):
        while True:
            nome = f"{random.choice(NOMES)} {random.choice(SOBRENOMES)} {random.choice(SOBRENOMES)}"
            if nome not in usados:
                usados.add(nome)
                break
        partes = nome.split()
        while partes[2] == partes[1]:
            partes[2] = rng_nomes.choice(SOBRENOMES)
        nome = " ".join(partes)
        ra = f"2026{i:04d}"
        alunos.append(i)
        ins(f"INSERT INTO aluno (id, ra, nome) VALUES ({i}, {q(ra)}, {q(nome)});")

    turma_id = matricula_id = avaliacao_id = 0
    for disc_id, (disc, turmas) in enumerate(DISCIPLINAS.items(), 1):
        ins(f"INSERT INTO disciplina (id, curso_id, nome) VALUES ({disc_id}, 1, {q(disc)});")
        livres = alunos[:]
        random.shuffle(livres)  # cada aluno cai em no máximo uma turma por disciplina
        for codigo, prof, media, desvio in turmas:
            turma_id += 1
            ins(f"INSERT INTO turma (id, disciplina_id, professor_id, codigo, semestre) "
                f"VALUES ({turma_id}, {disc_id}, {prof + 1}, {q(codigo)}, {q(SEMESTRE)});")
            ids_av = {}
            for nome_av in ("P1", "P2"):
                avaliacao_id += 1
                ids_av[nome_av] = avaliacao_id
                ins(f"INSERT INTO avaliacao (id, turma_id, nome, peso) "
                    f"VALUES ({avaliacao_id}, {turma_id}, {q(nome_av)}, 1);")

            for _ in range(random.randint(*ALUNOS_POR_TURMA)):
                matricula_id += 1
                aluno_id = livres.pop()
                ins(f"INSERT INTO matricula (id, aluno_id, turma_id) "
                    f"VALUES ({matricula_id}, {aluno_id}, {turma_id});")
                p1 = nota(media, desvio)
                # P2 = 70% do desempenho na P1 + ruído: correlação positiva, mas não perfeita
                p2 = nota(0.7 * p1 + 0.3 * media + random.uniform(-0.3, 0.6), desvio * 0.6)
                ins(f"INSERT INTO nota VALUES ({matricula_id}, {ids_av['P1']}, {p1});")
                ins(f"INSERT INTO nota VALUES ({matricula_id}, {ids_av['P2']}, {p2});")

    ins("COMMIT;")
    destino = Path(__file__).with_name("02_dados.sql")
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"{destino.name}: {turma_id} turmas, {matricula_id} matrículas, {matricula_id * 2} notas")


if __name__ == "__main__":
    main()
