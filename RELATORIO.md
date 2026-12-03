# Relatório e manual: análise estatística de notas com banco de dados

Projeto Interdisciplinar (Banco de Dados + Estatística) · Ciência da Computação · 2026.2
Autor: Leonardo Camargo
Repositório: https://github.com/leocamargx/analise-notas-bd

---

## 1. Resumo

O projeto guarda as notas de várias turmas em um banco de dados relacional e usa consultas SQL para calcular as medidas estatísticas pedidas: média, moda, variância, tabela de frequência e correlação. Python gera os gráficos (histograma, boxplot, comparação entre turmas e diagrama de dispersão) e um relatório interativo que abre no navegador.

Os dados são fictícios, gerados por um script com semente fixa. Cada turma foi criada com um perfil diferente de média e dispersão, para que a comparação entre turmas da mesma disciplina mostre diferenças reais.

## 2. Objetivos (o que foi pedido)

| Item pedido | Onde está |
|---|---|
| Média, moda e variância das notas do curso | Consultas `medidas_curso`, `moda_curso`, `medidas_por_turma`, `moda_por_turma` |
| Tabela de frequência | Consulta `tabela_frequencia` |
| Histograma | `graficos/01_histograma_curso.png` e `02_histograma_turmas.png` |
| Boxplot de uma turma ou de todas as turmas da disciplina | Consulta `quartis_por_turma` e `graficos/03_boxplot_turmas.png` |
| Comparação entre turmas da mesma disciplina | Consulta `comparacao_turmas` e `graficos/04_comparacao_turmas.png` |
| Dispersão entre a 1ª e a 2ª prova | Consulta `correlacao_p1_p2` e `graficos/05_dispersao_p1_p2.png` |

## 3. Modelo do banco de dados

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

### Tabelas

| Tabela | Função | Chaves e restrições |
|---|---|---|
| `curso` | Curso (Ciência da Computação) | `nome` único |
| `disciplina` | Disciplinas do curso | `(curso_id, nome)` único |
| `professor` | Professores | |
| `aluno` | Alunos | `ra` único |
| `turma` | Oferta de uma disciplina em um semestre | `(disciplina_id, codigo, semestre)` único |
| `matricula` | Aluno matriculado em uma turma | `(aluno_id, turma_id)` único |
| `avaliacao` | Provas de cada turma (P1, P2) com peso | `(turma_id, nome)` único |
| `nota` | Nota de uma matrícula em uma avaliação | Chave `(matricula_id, avaliacao_id)`; `valor` entre 0 e 10 |

### Decisões de projeto

- **Uma disciplina tem várias turmas.** É isso que permite comparar turmas da mesma disciplina.
- **Avaliações são linhas, não colunas.** Em vez de `p1` e `p2` fixas na tabela, cada prova é um registro de `avaliacao`. Dá para incluir P3 ou trabalhos sem alterar a estrutura.
- **Integridade.** Todas as relações usam chave estrangeira, as combinações que não podem repetir têm restrição `UNIQUE` e a nota tem `CHECK` entre 0 e 10.
- **Duas visões (views) simplificam as consultas:**
  - `v_notas`: uma linha por nota, com disciplina, turma, semestre, professor, aluno e avaliação já juntos.
  - `v_p1_p2`: uma linha por aluno e turma, com P1 e P2 lado a lado. É a base do diagrama de dispersão e da nota final.
- **Nota final** = média simples de P1 e P2: `(p1 + p2) / 2`.

## 4. Dados

O script `codigo/gerar_dados.py` gera `codigo/02_dados.sql` com semente fixa (`random.seed(2026)`): rodar de novo produz exatamente os mesmos dados.

| Disciplina | Turmas |
|---|---|
| Banco de Dados | A, B, C |
| Estatística | A, B |
| Algoritmos | A, B |

Total: 3 disciplinas, 7 turmas, 229 matrículas e 458 notas (P1 e P2 de cada matrícula). Há 220 alunos cadastrados, dos quais 163 estão matriculados; um mesmo aluno pode cursar mais de uma disciplina, por isso as medidas do curso contam 229 notas finais (uma por matrícula), não 229 alunos. A P2 de cada aluno é correlacionada com a P1, para que o diagrama de dispersão faça sentido. Nomes, RAs e notas são fictícios.

## 5. Consultas estatísticas

Todas estão em `codigo/03_consultas.sql`. As fórmulas são escritas com `AVG`, `SUM`, `COUNT` e `SQRT`, sem funções estatísticas prontas, para mostrar de onde cada número vem. O SQL é portável entre SQLite e PostgreSQL.

| Consulta | O que calcula |
|---|---|
| `media_final_por_aluno` | P1, P2 e nota final de cada aluno |
| `medidas_por_turma` | n, média, variância amostral, desvio padrão, mínimo e máximo por turma |
| `moda_por_turma` | Nota final mais frequente de cada turma (mostra todas em caso de empate) |
| `medidas_curso` | Média, variância, desvio padrão e % de aprovação do curso inteiro |
| `moda_curso` | Nota final mais frequente do curso inteiro |
| `tabela_frequencia` | Frequência absoluta, relativa e acumulada, em 10 classes de 1 ponto |
| `quartis_por_turma` | 1º quartil, mediana, 3º quartil, amplitude interquartil e limites de outlier por turma (os números do boxplot) |
| `comparacao_turmas` | Média de P1, de P2 e final, e % de aprovação por turma |
| `correlacao_p1_p2` | Coeficiente de correlação de Pearson entre P1 e P2, por turma |

### Fórmulas

- Média: `x̄ = Σx / n`
- Variância amostral: `s² = Σ(x − x̄)² / (n − 1)`
- Desvio padrão: `s = √s²`
- Moda: valor com maior frequência na turma
- Quartis: posição `(n − 1)·p` na lista ordenada (p = 0,25, 0,50 e 0,75), com interpolação linear entre os dois vizinhos; a mediana é o quartil de 0,50
- Amplitude interquartil: `AIQ = Q3 − Q1`; outlier é a nota abaixo de `Q1 − 1,5·AIQ` ou acima de `Q3 + 1,5·AIQ`
- Correlação de Pearson: `r = (n·Σxy − Σx·Σy) / √[(n·Σx² − (Σx)²)·(n·Σy² − (Σy)²)]`

### Tabela de frequência

As classes têm 1 ponto e são fechadas à esquerda: `[0,1)`, `[1,2)`, ... e a última `[9,10]` inclui o 10. Uma consulta recursiva gera as 10 classes, de modo que classes vazias aparecem com frequência 0. Aprovação considerada: nota final maior ou igual a 6.

## 6. Resultados

### Curso inteiro (229 notas finais)

| Média | Moda | Variância | Desvio padrão | Aprovação |
|---|---|---|---|---|
| 6,07 | 6,25 (24 alunos) | 2,68 | 1,64 | 59,4% |

Média (6,07) e moda (6,25) ficam próximas, logo acima da nota de aprovação: o aluno típico do curso passa por pouco.

### Por turma

| Disciplina | Turma | n | Média | Variância | Desvio | Aprovação | r (P1 × P2) |
|---|---|---|---|---|---|---|---|
| Algoritmos | A | 30 | 6,98 | 1,11 | 1,05 | 93,3% | 0,712 |
| Algoritmos | B | 37 | 5,54 | 3,44 | 1,85 | 40,5% | 0,725 |
| Banco de Dados | A | 28 | 6,71 | 2,11 | 1,45 | 71,4% | 0,853 |
| Banco de Dados | B | 29 | 5,85 | 2,53 | 1,59 | 55,2% | 0,660 |
| Banco de Dados | C | 32 | 4,96 | 2,78 | 1,67 | 31,3% | 0,800 |
| Estatística | A | 37 | 6,53 | 1,72 | 1,31 | 73,0% | 0,725 |
| Estatística | B | 36 | 6,07 | 2,41 | 1,55 | 55,6% | 0,663 |

### Moda por turma (nota final)

| Disciplina | Turma | Moda | Frequência |
|---|---|---|---|
| Algoritmos | A | 6,0; 6,25; 6,5 | 4 cada |
| Algoritmos | B | 7,25 | 5 |
| Banco de Dados | A | 6,25 | 6 |
| Banco de Dados | B | 6,5 | 5 |
| Banco de Dados | C | 3,5; 4,25 | 4 cada |
| Estatística | A | 6,0; 6,25; 6,5 | 4 cada |
| Estatística | B | 4,25; 5,75; 6,25; 7,0 | 3 cada |

Várias turmas têm mais de uma moda, e com frequência baixa (3 a 6 alunos). Isso acontece porque a nota final varia de 0,25 em 0,25 e cada turma tem só 28 a 37 alunos. Por isso a moda é a medida menos estável aqui. Um exemplo: em Algoritmos B a moda é 7,25, bem acima da média de 5,54. Para descrever o centro da turma, a média e a mediana (no boxplot) são mais confiáveis.

### Tabela de frequência (nota final, curso inteiro)

| Classe | fi | fr (%) | Acumulada | Acum. (%) |
|---|---|---|---|---|
| [0, 1) | 0 | 0,0 | 0 | 0,0 |
| [1, 2) | 2 | 0,9 | 2 | 0,9 |
| [2, 3) | 1 | 0,4 | 3 | 1,3 |
| [3, 4) | 21 | 9,2 | 24 | 10,5 |
| [4, 5) | 35 | 15,3 | 59 | 25,8 |
| [5, 6) | 34 | 14,8 | 93 | 40,6 |
| [6, 7) | 64 | 27,9 | 157 | 68,6 |
| [7, 8) | 38 | 16,6 | 195 | 85,2 |
| [8, 9) | 28 | 12,2 | 223 | 97,4 |
| [9, 10] | 6 | 2,6 | 229 | 100,0 |

A classe mais frequente é `[6, 7)`, com 27,9% das notas. Cerca de 40% das notas ficam abaixo de 6.

### Quartis por turma (base do boxplot)

| Disciplina | Turma | Q1 | Mediana | Q3 | AIQ | Limites de outlier |
|---|---|---|---|---|---|---|
| Algoritmos | A | 6,25 | 6,75 | 7,75 | 1,50 | 4,00 a 10,00 |
| Algoritmos | B | 4,25 | 5,50 | 7,00 | 2,75 | 0,13 a 11,13 |
| Banco de Dados | A | 5,75 | 6,50 | 7,75 | 2,00 | 2,75 a 10,75 |
| Banco de Dados | B | 4,75 | 6,25 | 6,50 | 1,75 | 2,13 a 9,13 |
| Banco de Dados | C | 3,69 | 4,63 | 6,06 | 2,38 | 0,13 a 9,63 |
| Estatística | A | 5,75 | 6,50 | 7,50 | 1,75 | 3,13 a 10,13 |
| Estatística | B | 4,75 | 6,25 | 7,06 | 2,31 | 1,28 a 10,53 |

Os quartis são calculados em SQL e conferem com o boxplot gerado pelo Python. Nenhuma nota fica fora dos limites, então não há outliers. Em Banco de Dados C, até o 3º quartil (6,06) mal passa da nota 6: três em cada quatro alunos ficam perto ou abaixo da aprovação. Em Algoritmos A, a caixa inteira (6,25 a 7,75) está acima de 6.

## 7. Comparação entre turmas da mesma disciplina

Os dados foram gerados com perfis diferentes por turma, então as diferenças abaixo são esperadas. Elas mostram como a análise as revela.

- **Algoritmos:** a turma A (média 6,98; 93,3% de aprovação) é bem melhor que a B (5,54; 40,5%). A B também tem variância três vezes maior (3,44 contra 1,11): notas mais espalhadas, do 1,75 ao 10. A turma A é mais homogênea.
- **Banco de Dados:** há uma escada clara: A (6,71), B (5,85) e C (4,96). A turma C tem só 31,3% de aprovação e a nota mais baixa do curso (1,0).
- **Estatística:** diferença menor entre A (6,53) e B (6,07), com aprovação de 73,0% contra 55,6%.
- **P1 contra P2:** a média da P2 é levemente maior que a da P1 em seis das sete turmas (a exceção é Banco de Dados B, 5,88 contra 5,83), então as turmas mantiveram ou melhoraram o desempenho entre as provas.

## 8. Dispersão entre P1 e P2

A correlação de Pearson entre P1 e P2 é positiva e forte em todas as turmas (de 0,660 a 0,853). Quem vai bem na 1ª prova tende a ir bem na 2ª. A correlação mais alta está em Banco de Dados A (0,853) e a mais baixa em Banco de Dados B (0,660). Correlação mostra associação, não causa.

## 9. Conclusão

- O banco relacional respondeu a todas as perguntas da análise só com SQL. Separar as avaliações em linhas (em vez de colunas P1 e P2) deixou as consultas simples e o modelo pronto para receber mais provas.
- O curso tem média 6,07 e 59,4% de aprovação. Duas em cada cinco notas finais ficam abaixo de 6.
- Turmas da mesma disciplina podem ter resultados muito diferentes. Em Algoritmos a aprovação vai de 40,5% (turma B) a 93,3% (turma A). Comparar só a média do curso esconderia essa diferença.
- A variância mostra o que a média não mostra: Algoritmos B, a turma mais fraca da disciplina, é também a mais desigual do curso (variância 3,44), com notas do 1,75 ao 10. A turma com a menor média do curso é Banco de Dados C (4,96).
- A P1 prevê bem a P2 (r entre 0,66 e 0,85). Na prática, a P1 serve de alerta: quem vai mal nela merece acompanhamento antes da P2.

## 10. Gráficos

Gerados por `codigo/graficos.py`, com uma cor fixa por turma e vírgula decimal, na pasta `graficos/`:

1. `01_histograma_curso.png`: histograma da nota final do curso
2. `02_histograma_turmas.png`: histograma por turma
3. `03_boxplot_turmas.png`: boxplot por turma (caixa do 1º ao 3º quartil, mediana em linha cheia, média tracejada, linha cinza na nota 6)
4. `04_comparacao_turmas.png`: comparação entre turmas da mesma disciplina
5. `05_dispersao_p1_p2.png`: dispersão P1 × P2

O relatório interativo está em `docs/index.html`: abre no navegador, no computador ou no celular, em modo claro e escuro, com filtro por disciplina.

## 11. Manual de uso

### Requisitos
- Python 3.10 ou mais novo
- Bibliotecas: pandas, matplotlib e numpy (`requirements.txt`)
- O banco é SQLite, que já vem com o Python. Não precisa instalar servidor.

### Passo a passo

```bash
# 1. Clonar o repositório
git clone https://github.com/leocamargx/analise-notas-bd.git
cd analise-notas-bd

# 2. Instalar as bibliotecas
pip install -r requirements.txt

# 3. Entrar na pasta do código
cd codigo

# 4. Criar o banco e ver todas as consultas no terminal
python rodar.py

# 5. Gerar o relatório interativo (docs/index.html)
python relatorio.py

# 6. Gerar os gráficos (pasta graficos/)
python graficos.py
```

No Windows, se aparecerem caracteres estranhos no terminal, rode com `python -X utf8 rodar.py`.

### Estrutura de arquivos

| Arquivo | O que faz |
|---|---|
| `codigo/01_schema.sql` | Cria as tabelas e as visões |
| `codigo/gerar_dados.py` | Gera os dados fictícios (semente fixa) |
| `codigo/02_dados.sql` | Dados prontos: 3 disciplinas, 7 turmas, 229 matrículas, 458 notas |
| `codigo/03_consultas.sql` | Consultas estatísticas |
| `codigo/rodar.py` | Monta o banco SQLite e imprime as consultas |
| `codigo/relatorio.py` | Gera o relatório interativo |
| `codigo/relatorio_modelo.html` | Modelo visual do relatório |
| `codigo/graficos.py` | Gera os gráficos em PNG |
| `docs/index.html` | Relatório interativo pronto |

### Rodar em PostgreSQL (opcional)
O SQL usa só recursos comuns (`AVG`, `SUM`, `COUNT`, `SQRT`, CTE, função de janela), então roda em PostgreSQL. Crie o banco, execute `01_schema.sql` e `02_dados.sql` e depois cada consulta de `03_consultas.sql`.

### Trocar os dados por dados reais
Basta inserir as linhas reais nas tabelas `curso`, `disciplina`, `professor`, `aluno`, `turma`, `matricula`, `avaliacao` e `nota`, respeitando o esquema. As consultas e os gráficos funcionam sem mudança.

## 12. Limitações

- Os dados são fictícios; os resultados mostram o método, não a realidade de uma turma.
- A nota final é média simples de P1 e P2. A coluna `peso` existe em `avaliacao`, mas as consultas não a usam.
- A moda é calculada sobre a nota final, que tem muitos valores distintos; por isso há empates frequentes e várias modas por turma.

## 13. Uso de ferramentas de IA

Este projeto contou com o apoio do assistente de IA Claude (Anthropic) como ferramenta de desenvolvimento: sugestão de estrutura do banco, escrita e revisão das consultas SQL e dos scripts em Python, geração dos gráficos e do relatório interativo, e redação deste documento. As decisões sobre o escopo, a escolha das medidas e a revisão do resultado foram do autor, que revisou o material e responde por ele.
