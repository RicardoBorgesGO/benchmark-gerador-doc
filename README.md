# Gerador Automatizado de Guias de Projeto de Software com LLMs Locais

> **Pesquisa Aplicada — Instituto de Informática (INF) / Universidade Federal de Goiás (UFG) & Centro de Competência Embrapii em Tecnologias Imersivas (AKCIT)**
>
> **Autores:** André Mobaier de Oliveira, Ricardo Henricki Dias Borges, Tadeu dos Santos Jerônimo

## 1. Sobre o Projeto e o Experimento

A ausência ou defasagem de documentação técnica aumenta a curva de aprendizado e dificulta o *onboarding* de novos desenvolvedores em projetos de software. Embora Modelos de Linguagem de Grande Porte (LLMs) sejam amplamente adotados no desenvolvimento, soluções proprietárias em nuvem impõem barreiras de privacidade de código-fonte, custos recorrentes de API e dependência externa.

Este projeto faz parte de uma pesquisa experimental que investiga a **geração automatizada de Guias de Projeto de Software em nível de repositório utilizando LLMs de código aberto executados 100% localmente** via **Ollama** em hardware de baixo custo. A estruturação dos artefatos combina:

* **Taxonomia Diátaxis:** organização funcional orientada às necessidades do leitor (*Tutoriais*, *Guias Práticos*, *Referência* e *Explicação*).
* **Modelo C4:** decomposição arquitetural hierárquica em três níveis (*Contexto*, *Contêineres* e *Componentes*).

### Escopo Experimental

Embora o *pipeline* possa ser executado com qualquer modelo e qualquer configuração de hardware compatível, os dados de pesquisa presentes nos experimentos realizados seguem o escopo abaixo:

* **Modelos avaliados (7 arquiteturas abertas):** `qwen2.5-coder:7b`, `qwen2.5:7b`, `deepseek-coder:6.7b`, `qwen2.5-coder:14b`, `deepseek-coder-v2:16b`, `gemma4:12b` e `qwen3.6:27b`.
* **Base de código:** 11 repositórios Git de diferentes domínios de software.
* **Infraestrutura:** 3 configurações de hardware local de baixo custo, avaliando restrições de memória de vídeo (VRAM), limites de janela de contexto, latência e uso de tokens.
* **Avaliação multidimensional:** combina auditoria qualitativa via *LLM-as-a-Judge* (notas de 1 a 5 em *Coerência com o Repositório*, *Adesão aos Frameworks*, *Utilidade para Onboarding* e *Clareza do Conteúdo*), métricas automáticas de NLP (**METEOR** e **BERTScore**) e métricas computacionais de geração.

## 2. Estrutura do Repositório

```text
├── autodoc/                              # Diretório padrão de saída do pipeline e das avaliações
│   ├── generation_metrics.csv            # Métricas computacionais de geração (tokens e tempo)
│   ├── nlp_metrics.csv                   # Métricas lexicais/semânticas (METEOR e BERTScore)
│   └── <modelo_normalizado>/             # Ex.: qwen2.5-coder_7b
│       └── <repositorio>/                # Ex.: SlidingPuzzle
│           ├── 01_tutorials.md           # Artefato Diátaxis: Tutorial
│           ├── 02_how_to_guide.md        # Artefato Diátaxis: Guia Prático
│           ├── 03_reference.md           # Artefato Diátaxis: Referência Técnica
│           ├── 04_explanation.md         # Artefato Diátaxis: Explicação Arquitetural
│           ├── C4_architecture_level1.md # Artefato C4: Nível 1 (Contexto)
│           ├── C4_architecture_level2.md # Artefato C4: Nível 2 (Contêineres)
│           ├── C4_architecture_level3.md # Artefato C4: Nível 3 (Componentes)
│           ├── llm_metrics.json          # Notas e sugestões do juiz (LLM-as-a-Judge)
│           └── README.*                  # Cópia do README original do repositório analisado
├── notebooks/
│   └── generate_report_data.ipynb        # Notebook de consolidação, estatísticas e gráficos
├── translated_readme/                    # Arquivos README traduzidos utlizados no experimento
└── src/
    ├── config.py                         # Repositórios, modelos, URL do Ollama e regras de filtragem
    ├── prompts.py                        # Prompts de sistema (Diátaxis/C4) e prompts de auditoria
    ├── pipeline.py                       # Pipeline principal: clone, filtragem, inferência e métricas
    ├── api.py                            # API REST local em FastAPI (/models e /generate)
    ├── streamlit.py                      # Aplicação web local em Streamlit
    ├── file_filter_report.py             # Diagnóstico de arquivos válidos por repositório
    ├── nlp_eval.py                       # Cálculo de METEOR e BERTScore
    └── llm_eval.py                       # Execução do LLM-as-a-Judge

```

## 3. Como Rodar o App Localmente

Toda a solução foi projetada para rodar **100% localmente**, sem envio de código-fonte para APIs externas. Contudo, APIs Ollama não locais também podem ser utilizadas.

### ⚠️ 3.1. Avisos de Requisitos de Sistema e Modelos Ollama

* **Hardware e memória (VRAM / RAM):** executar LLMs localmente exige espaço em disco para os pesos dos modelos e memória suficiente (VRAM de GPU e/ou RAM do sistema) para acomodar o modelo e a janela de contexto. Em máquinas com pouca VRAM, modelos maiores ou contextos extensos podem sofrer queda de desempenho ou *offloading* para CPU/RAM.
* **Disponibilidade dos modelos no Ollama:** o aplicativo lista e utiliza **apenas modelos já baixados localmente** no seu Ollama (`ollama list`). Antes de gerar documentação com um modelo específico, garanta que ele foi baixado com `ollama pull <nome_do_modelo>` e que o serviço do Ollama está ativo na porta padrão (`http://localhost:11434`).
* **Acesso ao Git e repositórios:** a clonagem dos repositórios exige **Git** instalado na máquina e acesso à internet (ou ao repositório remoto configurado). Além disso, o pipeline atual espera encontrar um arquivo `README.*` na raiz do repositório clonado para copiá-lo para a pasta de saída.
* **Ambiente Python:** recomenda-se **Python 3.10+** e **Git** instalados no sistema, com as dependências do projeto instaladas no seu ambiente virtual.

No terminal execute os comandos abaixo:

Ver modelos disponíveis (e baixar o qwen2.5-coder caso necessário)
```powershell
ollama list
ollama pull qwen2.5-coder:7b # Modelo de exemplo caso não tenha nenhum
```
Instalar dependências Python 

```powershell
pip install -r requirements.txt
```

### 3.2. Configurações em `src/config.py`

> ⚠️ **Atenção:** os valores padrão definidos em `src/config.py` correspondem às configurações utilizadas para **reproduzir o experimento do TCC**. Altere-os para testar outros repositórios, modelos, diretórios ou filtros de arquivos. 

As principais configurações que podem ser alteradas em `src/config.py` são:

* **`REPOSITORIES`**: lista de URLs dos repositórios Git avaliados no experimento em lote (`pipeline.py`).
* **`OLLAMA_MODELS`**: lista de modelos locais do Ollama utilizados nas execuções em lote do pipeline.
* **`OLLAMA_API_URL`**: endereço HTTP do servidor local do Ollama (padrão: `http://localhost:11434`).
* **`JUDGE_MODEL`**: modelo local utilizado como avaliador na auditoria qualitativa (`src/llm_eval.py`).
* **`TEMP_REPO_DIR`**: diretório temporário onde os repositórios são clonados antes da varredura.
* **`VALID_FILE_EXTENSIONS`**: conjunto de extensões de código/configuração/documentação incluídas na leitura do repositório.
* **`IGNORABLE_FOLDERS`**: conjunto de pastas ignoradas durante a varredura (ex.: dependências, ambientes virtuais, caches e diretórios de build).

#### 3.2.1 Alterando os prompts de sistema 

Se quiser alterar os prompts de geração ou de avaliação, modifique-os diretamente em `prompts.py`. Nos arquivos `llm_eval.py` e `pipeline.py` há construções delicadas de prompt que combinam o prompt de usuário e de sistema. Estes também podem ser alterados como desejar.

### 3.3. Subindo a API e a Interface Web (para execução local)

Certifique-se de que o serviço do **Ollama** esteja ativo em segundo plano (`ollama serve` ou aplicativo desktop aberto). Todos os comandos abaixo devem ser executados a partir da pasta `src/`:

1. **Terminal 1 — Iniciar o backend FastAPI (`src/api.py`):**

   ```bash
   streamlit run src/api.py --server.port 8000
   ```

   * `GET http://localhost:8000/models`: consulta `OLLAMA_API_URL/api/tags` e lista os modelos locais disponíveis no Ollama.
   * `POST http://localhost:8000/generate`: recebe `{"github_url": "...", "model": "..."}` e dispara a geração via `run_pipeline`.

2. **Terminal 2 — Iniciar a interface Streamlit (`src/streamlit.py`):**

   ```bash
   streamlit run src/streamlit.py
   ```

   * Acesse o endereço local exibido no terminal (por padrão, `http://localhost:8501`).
   * Selecione um dos modelos locais listados do Ollama, informe a URL de um repositório Git e clique em **Gerar Documentação**.
   * Ao concluir, os 7 arquivos Markdown gerados são exibidos em abas interativas com opção de download individual.

### 3.4. Execução em Lote (Benchmark Completo)

Para rodar a geração em lote sobre todos os repositórios e modelos configurados em `src/config.py`:

```powershell
python src/pipeline.py
```
Aqui será executado iterativamente sobre os modelos e repositórios APENAS a geração de documentação.

## 4. Documentos Gerados por Repositório

Ao rodar o `pipeline.py`, cada combinação de modelo e repositório, o pipeline cria o diretório `autodoc/<modelo>/<repositorio>/` contendo os **7 artefatos padronizados** em Markdown (além de uma cópia do `README.*` original do projeto):

| Arquivo | Framework | Finalidade |
| :--- | :--- | :--- |
| `01_tutorials.md` | Diátaxis | Guia passo a passo orientado ao aprendizado inicial e execução do projeto. |
| `02_how_to_guide.md` | Diátaxis | Receitas práticas para resolver tarefas e fluxos específicos no sistema. |
| `03_reference.md` | Diátaxis | Descrição técnica objetiva de módulos, classes, funções, rotas e configurações. |
| `04_explanation.md` | Diátaxis | Discussão conceitual sobre decisões de design, arquitetura e funcionamento interno. |
| `C4_architecture_level1.md` | Modelo C4 | **Nível 1 (Contexto):** visão macro do sistema, usuários e sistemas externos. |
| `C4_architecture_level2.md` | Modelo C4 | **Nível 2 (Contêineres):** divisão em aplicações, serviços, bancos de dados e comunicação. |
| `C4_architecture_level3.md` | Modelo C4 | **Nível 3 (Componentes):** organização interna dos principais módulos e responsabilidades. |

## 5. Arquivos de Output do Pipeline e das Avaliações

### 5.1. Outputs do Pipeline (`src/pipeline.py`)

* **`autodoc/generation_metrics.csv`**: registra o desempenho computacional de cada execução, contendo:
  * `repository`: URL do repositório analisado.
  * `model`: identificador do modelo no Ollama.
  * `document`: nome do artefato Markdown gerado.
  * `prompt_tokens`: quantidade de tokens enviados no prompt.
  * `eval_tokens`: quantidade de tokens gerados na resposta.
  * `eval_duration_sec`: tempo total de inferência em segundos.

### 5.2. Outputs dos Scripts de Avaliação (`src/nlp_eval.py` e `src/llm_eval.py`)

* **`autodoc/nlp_metrics.csv`** *(gerado por `src/nlp_eval.py`)*: compara os documentos gerados contra os `README`s de referência em `translated_readme/`, armazenando:
  * `repository`, `model`, `document`
  * `meteor`: pontuação de alinhamento lexical METEOR.
  * `bertscore_precision`, `bertscore_recall`, `bertscore_f1`: similaridade semântica calculada com `bert-base-multilingual-cased`.

* **`autodoc/<modelo>/<repositorio>/llm_metrics.json`** *(gerado por `src/llm_eval.py`)*: relatório estruturado da auditoria *LLM-as-a-Judge* por arquivo gerado, contendo:
  * `scores`: notas de `1` a `5` para `coerencia_repositorio`, `adesao_frameworks`, `utilidade_onboarding` e `clareza_conteudo`.
  * `suggestions`: lista de apontamentos qualitativos, falhas identificadas e sugestões de melhoria geradas pelo modelo avaliador.

## 6. Outputs do Notebook de Análise (`notebooks/generate_report_data.ipynb`)

O notebook lê os dados de `../autodoc/` e exporta os seguintes arquivos consolidados e plots na pasta `notebooks/`:

* **`scores_llm_consolidado.csv`**: tabela unificada de todas as avaliações presentes nos arquivos `llm_metrics.json`, incluindo codinomes dos modelos e `score_medio` por documento.
* **`llm_suggestoes.txt`**: compilado textual de todas as sugestões qualitativas emitidas pelo modelo juiz durante a auditoria.
* **`boxplot_score_medio.png`**: distribuição do score médio geral por modelo.
* **`boxplot_por_categoria_e_modelo.png`**: distribuição das notas desagregadas pelos quatro critérios de avaliação (*Coerência*, *Frameworks*, *Onboarding* e *Clareza*) por modelo.
* **`heatmap_score_medio_codinomes.png`**: mapa de calor cruzando repositórios e modelos LLM.
* **`barplot_janelas_contexto_mediana.png`**: gráfico de barras horizontais da mediana de `prompt_tokens` por repositório, com marcações de referência de janelas de contexto de **4k**, **8k** e **16k**.