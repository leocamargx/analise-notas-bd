-- Projeto Interdisciplinar: banco de notas para análise estatística
-- SQL portável: roda em SQLite e PostgreSQL sem alterações.

DROP VIEW IF EXISTS v_p1_p2;
DROP VIEW IF EXISTS v_notas;
DROP TABLE IF EXISTS nota;
DROP TABLE IF EXISTS avaliacao;
DROP TABLE IF EXISTS matricula;
DROP TABLE IF EXISTS turma;
DROP TABLE IF EXISTS aluno;
DROP TABLE IF EXISTS professor;
DROP TABLE IF EXISTS disciplina;
DROP TABLE IF EXISTS curso;

CREATE TABLE curso (
    id    INTEGER PRIMARY KEY,
    nome  VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE disciplina (
    id        INTEGER PRIMARY KEY,
    curso_id  INTEGER NOT NULL REFERENCES curso(id),
    nome      VARCHAR(100) NOT NULL,
    UNIQUE (curso_id, nome)
);

CREATE TABLE professor (
    id    INTEGER PRIMARY KEY,
    nome  VARCHAR(100) NOT NULL
);

CREATE TABLE aluno (
    id    INTEGER PRIMARY KEY,
    ra    VARCHAR(20)  NOT NULL UNIQUE,
    nome  VARCHAR(100) NOT NULL
);

-- Uma disciplina tem várias turmas (ex.: turma A e B no mesmo semestre)
CREATE TABLE turma (
    id             INTEGER PRIMARY KEY,
    disciplina_id  INTEGER NOT NULL REFERENCES disciplina(id),
    professor_id   INTEGER NOT NULL REFERENCES professor(id),
    codigo         VARCHAR(10) NOT NULL,
    semestre       VARCHAR(6)  NOT NULL,          -- ex.: 2026.2
    UNIQUE (disciplina_id, codigo, semestre)
);

-- Aluno matriculado em uma turma
CREATE TABLE matricula (
    id        INTEGER PRIMARY KEY,
    aluno_id  INTEGER NOT NULL REFERENCES aluno(id),
    turma_id  INTEGER NOT NULL REFERENCES turma(id),
    UNIQUE (aluno_id, turma_id)
);

-- Avaliações de cada turma (P1, P2...)
CREATE TABLE avaliacao (
    id        INTEGER PRIMARY KEY,
    turma_id  INTEGER NOT NULL REFERENCES turma(id),
    nome      VARCHAR(20) NOT NULL,
    peso      NUMERIC(3,2) NOT NULL DEFAULT 1,
    UNIQUE (turma_id, nome)
);

CREATE TABLE nota (
    matricula_id  INTEGER NOT NULL REFERENCES matricula(id),
    avaliacao_id  INTEGER NOT NULL REFERENCES avaliacao(id),
    valor         NUMERIC(4,2) NOT NULL CHECK (valor BETWEEN 0 AND 10),
    PRIMARY KEY (matricula_id, avaliacao_id)
);

-- Visão "achatada": uma linha por nota, com tudo que a análise precisa
CREATE VIEW v_notas AS
SELECT d.nome      AS disciplina,
       t.id        AS turma_id,
       t.codigo    AS turma,
       t.semestre,
       p.nome      AS professor,
       a.ra,
       a.nome      AS aluno,
       av.nome     AS avaliacao,
       n.valor
FROM nota n
JOIN matricula  m  ON m.id  = n.matricula_id
JOIN aluno      a  ON a.id  = m.aluno_id
JOIN avaliacao  av ON av.id = n.avaliacao_id
JOIN turma      t  ON t.id  = m.turma_id
JOIN disciplina d  ON d.id  = t.disciplina_id
JOIN professor  p  ON p.id  = t.professor_id;

-- Uma linha por aluno/turma com P1 e P2 lado a lado (para o diagrama de dispersão)
CREATE VIEW v_p1_p2 AS
SELECT disciplina, turma_id, turma, semestre, ra, aluno,
       MAX(CASE WHEN avaliacao = 'P1' THEN valor END) AS p1,
       MAX(CASE WHEN avaliacao = 'P2' THEN valor END) AS p2
FROM v_notas
GROUP BY disciplina, turma_id, turma, semestre, ra, aluno;
