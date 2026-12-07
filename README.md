# Inteligência de Mercado com Big Data — Drones de Pulverização Agrícola (Goiás)

Projeto extensionista de Big Data: coleta de dados públicos de mídias sociais (YouTube), armazenamento no
**Apache Hadoop (HDFS)**, análise com **Apache Hive (HiveQL)** e dashboard em **Streamlit**, para apoiar
decisões comerciais de uma revenda de drones agrícolas de pulverização em Goiás.

## Problema de negócio
> O que produtores rurais e prestadores de serviço falam nas redes sobre drones de pulverização, e como
> usar isso para vender mais e melhor em Goiás?

Perguntas analíticas: tendência e sazonalidade do interesse · marcas mais citadas e sua percepção ·
objeções de compra (preço, bateria, assistência, regulamentação...) · culturas associadas · perfil do
público (produtor x prestador de serviço) · intenção de compra · canais de maior alcance.

## Arquitetura

```
 YouTube Data API v3
        │  (Python: src/coletar_youtube.py)
        ▼
 data/raw/*.jsonl  ── dados brutos, autores anonimizados (hash)
        │  (Python: src/tratar_dados.py  → limpeza, sentimento, marcas, temas, culturas, UF, intenção)
        ▼
 data/processed/*.tsv
        │  (hdfs dfs -put)
        ▼
 HDFS /user/hive/drones_agro/staging/...        ┐
        │  tabelas EXTERNAL (TEXTFILE)          │  Docker: namenode, datanode,
        ▼                                       │  hive-metastore (+PostgreSQL),
 Hive: drones_agro.comentarios (ORC, particionada por ano, colunas ARRAY)  │  hive-server
        │  13 consultas HiveQL (hive/consultas)  ┘
        ▼
 data/resultados/*.tsv  ──►  Dashboard Streamlit (dashboard/app.py)
```

## Estrutura do repositório

| Caminho | Conteúdo |
|---|---|
| `src/config.py` | Termos de busca e dicionários de domínio (marcas, temas, culturas, UFs, léxico de sentimento) |
| `src/coletar_youtube.py` | Coleta de vídeos e comentários (YouTube Data API v3) |
| `src/tratar_dados.py` | Limpeza, enriquecimento e geração dos TSV |
| `docker/` | `docker-compose.yml` do cluster Hadoop + Hive |
| `hive/01_criar_tabelas.hql` | Banco, tabelas externas (staging) e tabela ORC particionada |
| `hive/consultas/*.hql` | Consultas analíticas (c00 a c13) |
| `scripts/pipeline.ps1` | Orquestra todas as etapas |
| `dashboard/app.py` | Dashboard analítico |
| `ref/stopwords_pt.txt` | Stopwords em português (usadas no Hive) |

> Os datasets (`data/`) **não** são versionados, conforme orientação da atividade.

## Pré-requisito comum
Chave gratuita da **YouTube Data API v3** (Google Cloud Console → APIs e serviços → Ativar "YouTube Data API v3" → Credenciais → Criar chave de API).

## Opção A (recomendada) — GitHub Codespaces, sem instalar nada
O repositório já contém `.devcontainer/` com Python + Docker configurados.

1. Cadastre a chave como secret: GitHub → **Settings → Codespaces → Secrets → New secret**
   nome `YOUTUBE_API_KEY`, repositório `Projeto_VB`.
2. No repositório: **Code → Codespaces → Create codespace on main** (aguarde a criação, ~3 min).
3. No terminal do Codespace:
   ```bash
   ./scripts/pipeline.sh            # tudo: cluster, coleta, tratamento, HDFS, Hive e dashboard
   # ou por etapa: ./scripts/pipeline.sh cluster|coleta|tratamento|hdfs|hive|dashboard
   ```
4. O dashboard abre pela aba **Ports** (porta 8501). HDFS: porta 50070.
5. Ao terminar, pare o Codespace (github.com/codespaces → Stop) para não consumir horas gratuitas.

## Opção B — Windows local com Docker Desktop
Requer **Docker Desktop** (WSL2, ~6 GB de RAM livres) e **Python 3.11+**.

```powershell
# 1. Ambiente Python
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Configurar a chave da API
copy .env.example .env      # edite o .env e cole sua YOUTUBE_API_KEY

# 3. Rodar tudo (sobe cluster, coleta, trata, carrega no HDFS, roda Hive e abre o dashboard)
powershell -ExecutionPolicy Bypass -File scripts\pipeline.ps1
```

Ou etapa por etapa:

```powershell
scripts\pipeline.ps1 -Etapa cluster      # docker compose up + espera o HiveServer2
scripts\pipeline.ps1 -Etapa coleta       # ~2.000-4.000 unidades da cota diária (10.000)
scripts\pipeline.ps1 -Etapa tratamento
scripts\pipeline.ps1 -Etapa hdfs
scripts\pipeline.ps1 -Etapa hive
scripts\pipeline.ps1 -Etapa dashboard    # http://localhost:8501
```

Interfaces úteis: HDFS http://localhost:50070 · HiveServer2 http://localhost:10002

Consulta interativa no Hive:
```powershell
docker exec -it hive-server beeline -u jdbc:hive2://localhost:10000
```

Desligar o cluster: `docker compose -f docker\docker-compose.yml down` (acrescente `-v` para apagar os dados do HDFS).

## Consultas HiveQL

| Arquivo | Pergunta respondida | Recursos Hive |
|---|---|---|
| c00_kpis | Indicadores gerais | agregações condicionais |
| c01_volume_mensal | Tendência mensal de volume, sentimento e intenção | GROUP BY temporal |
| c02_ranking_marcas | Share of voice das marcas | LATERAL VIEW explode, JOIN, window function |
| c03_sentimento_marca | Percepção por marca | explode + HAVING |
| c04_temas_objecoes | Objeções e temas mais discutidos | explode + CROSS JOIN |
| c05_culturas | Culturas associadas ao uso de drones | explode |
| c06_intencao_compra | Sazonalidade da intenção de compra | taxa por mês |
| c07_perfil_autor | Produtor x prestador de serviço | segmentação |
| c08_estados | Estados citados (destaque GO) | explode |
| c09_canais_engajamento | Canais com maior alcance/engajamento | JOIN + subconsulta |
| c10_termos_negativos | Termos dos comentários negativos | explode(split) + anti-join stopwords |
| c11_termos_geral | Termos mais frequentes | explode(split) + anti-join |
| c12_dia_hora | Dia/horário de maior interação | GROUP BY duplo |
| c13_comentarios_intencao | Comentários de intenção mais curtidos | filtro + ordenação |

## Metodologia de classificação
- **Sentimento:** léxico de domínio em português (palavras e expressões positivas/negativas), tratamento de
  negação ("não vale a pena", "não funciona") e emojis. Resultado: positivo / neutro / negativo.
- **Marcas, temas, culturas, UF, intenção de compra e perfil:** dicionários com expressões regulares em
  `src/config.py` aplicados ao texto normalizado (minúsculo, sem acentos).
- Limitação: abordagem baseada em regras (não capta ironia). Uma amostra para validação manual é gerada em
  `data/processed/amostra_conferencia.csv`.

## Ética e LGPD
- Somente dados **públicos**, obtidos pela API oficial, respeitando os Termos de Serviço do YouTube.
- Autores de comentários identificados apenas por **hash SHA-256 com salt** — nomes e fotos não são coletados.
  Apenas o nome público dos canais (publicadores de conteúdo) é mantido, para a análise de alcance.
- Datasets não são publicados; o repositório contém apenas código.
