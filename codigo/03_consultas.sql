-- Consultas estatísticas do projeto
-- Fórmulas escritas "na mão" com AVG/SUM/COUNT: rodam em SQLite e PostgreSQL
-- e mostram de onde cada número vem.
-- Nota final do aluno = média de P1 e P2 (pesos iguais).

-- name: media_final_por_aluno
-- Base das outras consultas: nota final de cada aluno em cada turma
SELECT disciplina, turma, ra, aluno, p1, p2, (p1 + p2) / 2.0 AS nota_final
FROM v_p1_p2
ORDER BY disciplina, turma, aluno;

-- name: medidas_por_turma
-- Média, variância amostral e desvio padrão da nota final, por turma
WITH finais AS (
    SELECT disciplina, turma, (p1 + p2) / 2.0 AS x FROM v_p1_p2
),
medias AS (
    SELECT disciplina, turma, COUNT(*) AS n, AVG(x) AS media,
           MIN(x) AS minimo, MAX(x) AS maximo
    FROM finais GROUP BY disciplina, turma
)
SELECT m.disciplina, m.turma, m.n,
       ROUND(m.media, 2)                                              AS media,
       ROUND(SUM((f.x - m.media) * (f.x - m.media)) / (m.n - 1), 2)   AS variancia,
       ROUND(SQRT(SUM((f.x - m.media) * (f.x - m.media)) / (m.n - 1)), 2) AS desvio_padrao,
       m.minimo, m.maximo
FROM medias m
JOIN finais f ON f.disciplina = m.disciplina AND f.turma = m.turma
GROUP BY m.disciplina, m.turma, m.n, m.media, m.minimo, m.maximo
ORDER BY m.disciplina, m.turma;

-- name: moda_por_turma
-- Nota final mais frequente de cada turma (mostra todas em caso de empate)
WITH finais AS (
    SELECT disciplina, turma, (p1 + p2) / 2.0 AS x FROM v_p1_p2
),
contagem AS (
    SELECT disciplina, turma, x, COUNT(*) AS freq
    FROM finais GROUP BY disciplina, turma, x
)
SELECT c.disciplina, c.turma, c.x AS moda, c.freq
FROM contagem c
WHERE c.freq = (SELECT MAX(c2.freq) FROM contagem c2
                WHERE c2.disciplina = c.disciplina AND c2.turma = c.turma)
ORDER BY c.disciplina, c.turma, c.x;

-- name: medidas_curso
-- As mesmas medidas para o curso inteiro (todas as notas finais)
WITH finais AS (SELECT (p1 + p2) / 2.0 AS x FROM v_p1_p2),
     m AS (SELECT COUNT(*) AS n, AVG(x) AS media FROM finais)
SELECT m.n,
       ROUND(m.media, 2) AS media,
       ROUND(SUM((f.x - m.media) * (f.x - m.media)) / (m.n - 1), 2) AS variancia,
       ROUND(SQRT(SUM((f.x - m.media) * (f.x - m.media)) / (m.n - 1)), 2) AS desvio_padrao
FROM finais f CROSS JOIN m
GROUP BY m.n, m.media;

-- name: tabela_frequencia
-- Frequência absoluta, relativa e acumulada da nota final por faixa (curso inteiro)
WITH finais AS (SELECT (p1 + p2) / 2.0 AS x FROM v_p1_p2),
faixas AS (
    SELECT CASE
             WHEN x < 2 THEN '0 a 2'
             WHEN x < 4 THEN '2 a 4'
             WHEN x < 6 THEN '4 a 6'
             WHEN x < 8 THEN '6 a 8'
             ELSE            '8 a 10'
           END AS faixa
    FROM finais
),
freq AS (SELECT faixa, COUNT(*) AS fi FROM faixas GROUP BY faixa)
SELECT faixa,
       fi,
       ROUND(100.0 * fi / SUM(fi) OVER (), 1)               AS fr_pct,
       SUM(fi) OVER (ORDER BY faixa)                         AS fac,
       ROUND(100.0 * SUM(fi) OVER (ORDER BY faixa) / SUM(fi) OVER (), 1) AS fac_pct
FROM freq
ORDER BY faixa;

-- name: comparacao_turmas
-- Comparação entre turmas da mesma disciplina: média de cada prova e aprovação (nota final >= 6)
SELECT disciplina, turma, COUNT(*) AS n,
       ROUND(AVG(p1), 2) AS media_p1,
       ROUND(AVG(p2), 2) AS media_p2,
       ROUND(AVG((p1 + p2) / 2.0), 2) AS media_final,
       ROUND(100.0 * SUM(CASE WHEN (p1 + p2) / 2.0 >= 6 THEN 1 ELSE 0 END) / COUNT(*), 1) AS aprovacao_pct
FROM v_p1_p2
GROUP BY disciplina, turma
ORDER BY disciplina, media_final DESC;

-- name: correlacao_p1_p2
-- Coeficiente de correlação de Pearson entre P1 e P2, por turma
-- r = (n·Σxy − Σx·Σy) / √[(n·Σx² − (Σx)²)·(n·Σy² − (Σy)²)]
SELECT disciplina, turma, COUNT(*) AS n,
       ROUND((COUNT(*) * SUM(p1 * p2) - SUM(p1) * SUM(p2))
             / SQRT((COUNT(*) * SUM(p1 * p1) - SUM(p1) * SUM(p1))
                  * (COUNT(*) * SUM(p2 * p2) - SUM(p2) * SUM(p2))), 3) AS r
FROM v_p1_p2
GROUP BY disciplina, turma
ORDER BY disciplina, turma;
