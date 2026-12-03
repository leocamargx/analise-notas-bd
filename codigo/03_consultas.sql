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
       ROUND(SQRT(SUM((f.x - m.media) * (f.x - m.media)) / (m.n - 1)), 2) AS desvio_padrao,
       ROUND(100.0 * SUM(CASE WHEN f.x >= 6 THEN 1 ELSE 0 END) / m.n, 1) AS aprovacao_pct
FROM finais f CROSS JOIN m
GROUP BY m.n, m.media;

-- name: moda_curso
-- Nota final mais frequente do curso inteiro (mostra todas em caso de empate)
WITH finais AS (SELECT (p1 + p2) / 2.0 AS x FROM v_p1_p2),
contagem AS (SELECT x, COUNT(*) AS freq FROM finais GROUP BY x)
SELECT x AS moda, freq
FROM contagem
WHERE freq = (SELECT MAX(freq) FROM contagem)
ORDER BY x;

-- name: tabela_frequencia
-- Frequência absoluta, relativa e acumulada da nota final (curso inteiro)
-- Classes de 1 ponto, fechadas à esquerda: [0, 1), [1, 2) ... e a última [9, 10] inclui o 10.
-- A CTE recursiva gera as 10 classes, para que classes vazias apareçam com frequência 0.
WITH RECURSIVE classes(li) AS (
    SELECT 0 UNION ALL SELECT li + 1 FROM classes WHERE li < 9
),
finais AS (SELECT (p1 + p2) / 2.0 AS x FROM v_p1_p2),
freq AS (
    SELECT c.li, COUNT(f.x) AS fi
    FROM classes c
    LEFT JOIN finais f
           ON f.x >= c.li AND (f.x < c.li + 1 OR (c.li = 9 AND f.x = 10))
    GROUP BY c.li
)
SELECT li, li + 1 AS ls,
       fi,
       ROUND(100.0 * fi / SUM(fi) OVER (), 1)                            AS fr_pct,
       SUM(fi) OVER (ORDER BY li)                                         AS fac,
       ROUND(100.0 * SUM(fi) OVER (ORDER BY li) / SUM(fi) OVER (), 1)    AS fac_pct
FROM freq
ORDER BY li;

-- name: quartis_por_turma
-- Mediana, 1º e 3º quartis e limites de outlier da nota final, por turma: os números do boxplot
-- Método por interpolação linear (o mesmo do gráfico): posição = (n − 1)·p na lista ordenada.
-- Ex.: n = 30 → a mediana fica na posição 14,5, entre o 15º e o 16º aluno.
WITH ordenadas AS (
    SELECT disciplina, turma, (p1 + p2) / 2.0 AS x,
           ROW_NUMBER() OVER (PARTITION BY disciplina, turma ORDER BY (p1 + p2) / 2.0) - 1 AS i,
           COUNT(*)     OVER (PARTITION BY disciplina, turma) AS n
    FROM v_p1_p2
),
posicoes AS (
    -- piso = maior posição inteira que não passa de pos (sem FLOOR/CAST, que mudam entre bancos)
    SELECT o.disciplina, o.turma, ps.p, (o.n - 1) * ps.p AS pos, MAX(o.i) AS piso
    FROM ordenadas o, (SELECT 0.25 AS p UNION ALL SELECT 0.50 UNION ALL SELECT 0.75) ps
    WHERE o.i <= (o.n - 1) * ps.p
    GROUP BY o.disciplina, o.turma, o.n, ps.p
),
quartis AS (
    SELECT q.disciplina, q.turma, q.p,
           a.x + (q.pos - q.piso) * (COALESCE(b.x, a.x) - a.x) AS valor
    FROM posicoes q
    JOIN ordenadas a ON a.disciplina = q.disciplina AND a.turma = q.turma AND a.i = q.piso
    LEFT JOIN ordenadas b ON b.disciplina = q.disciplina AND b.turma = q.turma AND b.i = q.piso + 1
)
SELECT disciplina, turma,
       ROUND(MAX(CASE WHEN p = 0.25 THEN valor END), 2) AS q1,
       ROUND(MAX(CASE WHEN p = 0.50 THEN valor END), 2) AS mediana,
       ROUND(MAX(CASE WHEN p = 0.75 THEN valor END), 2) AS q3,
       ROUND(MAX(CASE WHEN p = 0.75 THEN valor END) - MAX(CASE WHEN p = 0.25 THEN valor END), 2) AS amplitude_iq,
       ROUND(MAX(CASE WHEN p = 0.25 THEN valor END)
             - 1.5 * (MAX(CASE WHEN p = 0.75 THEN valor END) - MAX(CASE WHEN p = 0.25 THEN valor END)), 2) AS limite_inferior,
       ROUND(MAX(CASE WHEN p = 0.75 THEN valor END)
             + 1.5 * (MAX(CASE WHEN p = 0.75 THEN valor END) - MAX(CASE WHEN p = 0.25 THEN valor END)), 2) AS limite_superior
FROM quartis
GROUP BY disciplina, turma
ORDER BY disciplina, turma;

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
