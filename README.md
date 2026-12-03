# Análise estatística de notas com banco de dados

Projeto interdisciplinar (Banco de Dados + Estatística) do curso de Ciência da Computação.

Um banco relacional guarda as notas de várias turmas. Consultas SQL calculam as medidas estatísticas, e Python monta um relatório interativo e gráficos estáticos.

**Relatório e manual:** leia [`RELATORIO.md`](RELATORIO.md) (modelo, consultas, resultados, passo a passo e uso de IA).

**Relatório interativo:** abra `docs/index.html` no navegador. Funciona no computador e no celular, em modo claro e escuro.

## O que o projeto mostra
- Média, moda, variância e desvio padrão das notas, por turma e do curso inteiro
- Tabela de frequência (absoluta, relativa e acumulada) por faixa de nota
- Quartis e mediana por turma em SQL (a base do boxplot)
- Histograma, boxplot por turma e comparação entre turmas da mesma disciplina
- Diagrama de dispersão entre a 1ª e a 2ª prova, com a correlação de Pearson

## Modelo do banco
```mermaid
erDiagram
    CURSO ||--o{ DISCIPLINA : tem
    DISCIPLINA ||--o{ TURMA : "é oferecida em"
    PROFESSOR ||--o{ TURMA : leciona
    ALUNO ||--o{ MATRICULA : faz
    TURMA ||--o{ MATRICULA : recebe
    TURMA ||--o{ AVALIACAO : aplica
    MATRICULA ||--o{ NOTA : recebe
    AVALIACAO ||--o{ NOTA : gera
```

- Uma disciplina tem várias turmas, o que permite comparar turmas da mesma disciplina.
- Avaliações (P1, P2) são linhas, não colunas fixas: dá para incluir novas provas sem mudar o banco.
- A visão `v_p1_p2` coloca P1 e P2 lado a lado para a análise de dispersão.

## Estrutura
| Arquivo | O que faz |
|---|---|
| `codigo/01_schema.sql` | Cria tabelas e visões |
| `codigo/gerar_dados.py` | Gera `02_dados.sql` com dados fictícios (semente fixa) |
| `codigo/02_dados.sql` | Dados: 3 disciplinas, 7 turmas, 229 matrículas, 458 notas |
| `codigo/03_consultas.sql` | Consultas estatísticas |
| `codigo/rodar.py` | Monta o banco SQLite e imprime as consultas |
| `codigo/relatorio.py` | Gera o relatório interativo `docs/index.html` |
| `codigo/relatorio_modelo.html` | Modelo visual do relatório |
| `codigo/graficos.py` | Gera os gráficos estáticos (PNG) em `graficos/`, para documentos e slides |

As fórmulas estatísticas são escritas com `AVG`, `SUM` e `COUNT`, sem funções prontas. O SQL roda em SQLite e PostgreSQL.

## Como rodar
Requer Python 3.10 ou mais novo.

```bash
pip install -r requirements.txt
cd codigo
python rodar.py       # cria o banco e mostra as consultas
python relatorio.py   # gera docs/index.html
python graficos.py    # gera os PNGs
```

## Gráficos
![Boxplot por turma](graficos/03_boxplot_turmas.png)
![Comparação entre turmas](graficos/04_comparacao_turmas.png)
![Dispersão P1 x P2](graficos/05_dispersao_p1_p2.png)

Os dados são fictícios, gerados para o projeto.
