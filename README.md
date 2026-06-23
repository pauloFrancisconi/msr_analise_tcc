# Evolução da Complexidade Arquitetural em Aplicações Web Open Source

Pipeline automatizado em Python para **mineração de repositórios de software (MSR)** que
coleta, por *release*, métricas evolutivas, estruturais e tecnológicas de aplicações web
open source e as organiza em um dataset tabular (`data/metrics.csv`).

Este repositório é o artefato de pesquisa do Projeto Final de Curso (PFC) em Engenharia de
Software (Centro Universitário UniSATC, 2026) intitulado *"Evolução da Complexidade
Arquitetural em Aplicações Web Open Source"*, de Gabriel Rona Guzzatti e Paulo Ronchi
Francisconi (orientador: Prof. Ramon Venson).

> **Estado do histórico analisado:** todas as métricas foram calculadas sobre os
> repositórios clonados em **16 de maio de 2026**. Como cada métrica é calculada por *tag*
> de *major release* (referências imutáveis), os valores das releases listadas abaixo são
> reproduzíveis independentemente da data de re-clonagem.

---

## Sumário

- [Requisitos](#requisitos)
- [Instalação](#instalação)
- [Como executar](#como-executar)
- [Repositórios e versões analisadas](#repositórios-e-versões-analisadas)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Dicionário de variáveis do dataset](#dicionário-de-variáveis-do-dataset)
- [Limitações do parser estrutural](#limitações-do-parser-estrutural)
- [Reprodutibilidade](#reprodutibilidade)
- [Como citar](#como-citar)
- [Licença](#licença)

---

## Requisitos

- **Python** ≥ 3.11
- **Git** (acessível via linha de comando)
- **[uv](https://github.com/astral-sh/uv)** para gerenciamento de dependências e ambiente
- Espaço em disco suficiente para clonar os repositórios analisados (vários GB no total)

Principais bibliotecas (ver `pyproject.toml`): `pandas`, `matplotlib`, `networkx`,
`requests`, `lxml`.

## Instalação

```bash
# clonar este repositório
git clone https://github.com/pauloFrancisconi/msr_analise_tcc.git
cd msr_analise_tcc

# criar o ambiente e instalar dependências
uv sync
```

## Como executar

O pipeline tem duas etapas. Os repositórios a analisar são definidos em
[`scripts/config.py`](scripts/config.py) (lista `REPOS`).

```bash
# 1) Clona localmente (em ./repos) todos os repositórios de scripts/config.py
uv run scripts/clone_repos.py

# 2) Para cada repositório: identifica as major releases (X.0.0), faz checkout de cada
#    tag, extrai as métricas e consolida tudo em data/metrics.csv
uv run scripts/analyze_all.py
```

O diretório `repos/` é ignorado pelo controle de versão (`.gitignore`); apenas o dataset
resultante (`data/metrics.csv`) é versionado.

A análise exploratória e as visualizações (figuras do artigo) foram produzidas a partir do
`data/metrics.csv` em ambiente Google Colab, com `pandas`, `matplotlib` e `seaborn`.

## Repositórios e versões analisadas

Amostra intencional de dez aplicações web open source hospedadas no GitHub. A coluna
*Linguagem predominante* (segundo o GitHub Linguist) é relevante para interpretar as
métricas estruturais — ver [Limitações do parser estrutural](#limitações-do-parser-estrutural).

| Repositório | Domínio | Linguagem predominante | Major releases analisadas |
|---|---|---|---|
| [Ghost](https://github.com/TryGhost/Ghost) | Publicação / Blog | JavaScript / TypeScript | 1.0.0, 2.0.0, 3.0.0, v4.0.0, v5.0.0, v6.0.0 |
| [Rocket.Chat](https://github.com/RocketChat/Rocket.Chat) | Comunicação | TypeScript / JavaScript | 1.0.0, 2.0.0, 3.0.0, 4.0.0, 5.0.0, 7.0.0, 8.0.0 |
| [Discourse](https://github.com/discourse/discourse) | Fórum / Comunidade | **Ruby** | v1.0.0, v2.0.0, v3.0.0 |
| [Saleor](https://github.com/saleor/saleor) | API / E-commerce | Python | 2.0.0 |
| [Mattermost](https://github.com/mattermost/mattermost) | Colaboração / Chat | **Go** + TypeScript | v1.0.0, v2.0.0, v3.0.0, v4.0.0, v5.0.0, v6.0.0, v7.0.0, v8.0.0, v9.0.0, v10.0.0 |
| [Strapi](https://github.com/strapi/strapi) | CMS | JavaScript / TypeScript | v3.0.0, v4.0.0 |
| [Directus](https://github.com/directus/directus) | CMS | TypeScript | v8.0.0, v9.0.0, v10.0.0, v11.0.0 |
| [Vendure](https://github.com/vendurehq/vendure) | Framework / E-commerce | TypeScript | v1.0.0, v2.0.0, v3.0.0 |
| [Payload](https://github.com/payloadcms/payload) | CMS | TypeScript | v1.0.0, v2.0.0, v3.0.0 |
| [Budibase](https://github.com/Budibase/budibase) | Automação / Low-code | JavaScript / TypeScript | v1.0.0, v2.0.0, 3.0.0 |

> Apenas *major releases* (`X.0.0`) foram consideradas. A nomenclatura de tags varia entre
> projetos (algumas com prefixo `v`), refletindo a convenção de cada repositório.

## Estrutura do projeto

```
.
├── data/
│   └── metrics.csv            # dataset consolidado (uma linha por release)
├── scripts/
│   ├── config.py              # lista de repositórios analisados (REPOS)
│   ├── clone_repos.py         # etapa 1: clonagem local
│   ├── analyze_all.py         # etapa 2: orquestra a análise e gera o CSV
│   └── analyze_repo.py        # análise de um repositório (seleção de tags + checkout)
├── utils/
│   ├── git_utils.py           # wrappers de comandos Git
│   ├── metrics_process.py     # métricas evolutivas + acoplamento evolutivo
│   ├── metrics_structure.py   # grafo de dependências + fan-in/fan-out/instabilidade
│   └── metrics_tech.py        # diversidade de linguagens + proporção de commits técnicos
├── CITATION.cff
├── LICENSE
└── pyproject.toml
```

## Dicionário de variáveis do dataset

Cada linha de `data/metrics.csv` corresponde a uma *release*; cada coluna, a uma métrica.

| Variável | Definição | Fórmula / Composição | Unidade |
|---|---|---|---|
| `repo` | Identificador do repositório | — | texto |
| `release` | Tag da *major release* | — | texto |
| `revisions` | Commits acumulados até a release | `len(commits)` | contagem |
| `authors` | Autores distintos até a release | nº de autores únicos | contagem |
| `loc_added` | Linhas adicionadas (todos os commits até a release) | soma de adições (`git numstat`) | linhas |
| `loc_deleted` | Linhas removidas (todos os commits até a release) | soma de remoções (`git numstat`) | linhas |
| `code_churn` | Volume total de alteração de código | `loc_added + loc_deleted` | linhas |
| `max_changeset` | Maior nº de arquivos alterados em um único commit | máximo de arquivos por commit | contagem |
| `change_coupling` | Acoplamento evolutivo | soma, sobre todos os pares distintos de arquivos, do nº de commits em que o par ocorre junto | contagem (coocorrências) |
| `avg_fan_in` | Média do *fan-in* sobre os nós do grafo | (Σ fan-in dos nós) / (nº de nós) | contagem média |
| `avg_fan_out` | Média do *fan-out* sobre os nós do grafo | (Σ fan-out dos nós) / (nº de nós) | contagem média |
| `avg_instability` | Média da instabilidade (Martin) por nó | média de `fan_out / (fan_in + fan_out)` por nó | adimensional (0–1) |
| `languages` | Nº de extensões de linguagem distintas reconhecidas | contagem de extensões em `{py, js, ts, java, php}` | contagem |
| `tech_ratio` | Proporção de commits que tocam arquivos técnicos | commits técnicos / total de commits | proporção (0–1) |

**Transformações:** a única transformação aplicada é a ordenação das releases por número
de *major release*; não há normalização, padronização ou escalonamento. As variáveis
derivadas compõem-se a partir das demais (`code_churn = loc_added + loc_deleted`;
`tech_ratio = commits técnicos / total de commits`).

> **Nota:** por construção, `avg_fan_in` e `avg_fan_out` são iguais em cada release — ambos
> equivalem ao número de arestas do grafo dividido pelo mesmo número de nós.

## Limitações do parser estrutural

As métricas estruturais (`avg_fan_in`, `avg_fan_out`, `avg_instability`) são calculadas por
análise estática baseada em expressões regulares, restrita às extensões reconhecidas pelo
pipeline: `.py .js .jsx .ts .tsx .java .php` (ver
[`utils/metrics_structure.py`](utils/metrics_structure.py)).

Consequências a considerar na interpretação:

- **Discourse** (predominantemente Ruby) apresenta `avg_fan_in/avg_fan_out/avg_instability = 0`
  em todas as releases, pois `.rb` não é reconhecido.
- **Mattermost** (servidor em Go) tem suas métricas estruturais influenciadas pela parcela
  em TypeScript; a parte em Go (`.go`) não é contabilizada.
- A métrica `languages` mede a **diversidade de linguagens visível ao parser** (subconjunto
  de extensões), e não a diversidade tecnológica total do repositório.

Comparações estruturais entre projetos de linguagens distintas devem, portanto, ser lidas
com cautela. Trabalhos futuros podem substituir as heurísticas por *parsers* AST
especializados por linguagem.

## Reprodutibilidade

1. Instale os requisitos (`uv sync`).
2. Confirme/ajuste a lista `REPOS` em `scripts/config.py`.
3. Execute `clone_repos.py` e depois `analyze_all.py`.
4. O `data/metrics.csv` será (re)gerado. Como as métricas são calculadas por tag imutável,
   as releases já listadas reproduzem os mesmos valores; releases publicadas após
   16/05/2026 podem ser adicionadas ao conjunto.

## Como citar

Use os metadados de [`CITATION.cff`](CITATION.cff) (formato *Citation File Format*; Druskat
et al., 2021). O GitHub exibe automaticamente a sugestão de citação a partir desse arquivo.

## Licença

Distribuído sob a [Licença MIT](LICENSE).
