# Inteligência de mercado para drones agrícolas de pulverização

**Projeto Integrador V-B · Big Data e Inteligência Artificial · PUC Goiás (2026)**

**Dashboard on-line:** https://projetovb-z7yzjsnhadmmjb6uluw287.streamlit.app/
· **Relatório técnico:** [docs/Relatorio_Tecnico_PI5B_Drones_Agricolas.docx](docs/Relatorio_Tecnico_PI5B_Drones_Agricolas.docx)

Solução de Big Data que coleta dados públicos do YouTube sobre drones agrícolas de pulverização,
armazena no **Hadoop HDFS**, analisa com **Apache Hive (HiveQL)** e apresenta os indicadores em um
**dashboard Streamlit**. O objetivo é apoiar a tomada de decisão de uma empresa de Goiás
que comercializa drones de pulverização (faixa de R$ 20 mil a R$ 80 mil).

> ⚠️ **Sobre os dados desta entrega:** os resultados apresentados vêm de uma **base simulada (fictícia)**,
> gerada por `src/gerar_dados_simulados.py` no mesmo formato da YouTube Data API. Ela demonstra
> a arquitetura e o método de análise, mas **não representa o mercado real**. O coletor real
> (`src/coleta_youtube.py`) está pronto: basta configurar a chave da API e rodá-lo no lugar do gerador.
> O restante do pipeline não muda.

## Perguntas de negócio

1. O interesse por pulverização com drones está crescendo?
2. Quais marcas dominam a atenção do público e como cada uma é percebida?
3. Quais dúvidas e objeções aparecem com mais frequência (preço, bateria, legislação, assistência...)?
4. Em quais culturas o drone é mais discutido (soja, milho, cana...)?
5. Quantos comentários demonstram intenção de compra?
6. Quais canais e conteúdos têm mais alcance, como possíveis parceiros de divulgação?

## Arquitetura

```
YouTube Data API v3
        │  (Python · requests)            src/coleta_youtube.py
        ▼
data/raw/*.jsonl  ── autores anonimizados (hash SHA-256)
        │  (Python · pandas)              src/tratamento.py
        ▼                                 limpeza, filtro de relevância, marcas,
data/processed/*.tsv                      culturas, região, sentimento (léxico pt-BR)
        │  hdfs dfs -put                  src/pipeline_hive.py
        ▼
HDFS /projeto/drones/{videos,comentarios,dim_temas,dim_intencao}
        │  EXTERNAL TABLES -> ORC         hive/01_ddl.hql
        ▼
Apache Hive · 11 consultas HiveQL         hive/consultas/q00..q10.hql
        │  beeline --outputformat=csv2
        ▼
results/*.csv ──► Dashboard Streamlit     dashboard/app.py
```

| Camada | Tecnologia |
|---|---|
| Coleta | Python 3.12, YouTube Data API v3 (gratuita) |
| Tratamento | pandas, regex, léxico de sentimento |
| Armazenamento | Apache Hadoop 2.7.4 (HDFS) via Docker |
| Processamento/Análise | Apache Hive 2.3.2 (HiveQL), tabelas ORC, metastore PostgreSQL |
| Visualização | Streamlit + Plotly |

## Consultas HiveQL

| Arquivo | Análise |
|---|---|
| `q00_kpis` | Indicadores gerais (vídeos, views, canais, comentários, % sentimento) |
| `q01_tendencia_mensal` | Evolução mensal de vídeos, views e comentários (FULL OUTER JOIN) |
| `q02_marcas` | Share of voice e sentimento por marca (LATERAL VIEW explode) |
| `q03_temas` | Temas e objeções nos comentários (cruzamento com dicionário via RLIKE) |
| `q04_sentimento_mensal` | Sentimento positivo/neutro/negativo ao longo do tempo |
| `q05_culturas` | Culturas agrícolas mais associadas ao drone |
| `q06_top_videos` | Conteúdos de maior alcance e taxa de engajamento |
| `q07_canais` | Canais mais influentes (possíveis parceiros) |
| `q08_intencao_compra` | Comentários pedindo preço, contato ou financiamento |
| `q09_goias_vs_brasil` | Temas em conversas que mencionam Goiás x demais |
| `q10_perguntas_frequentes` | Perguntas mais curtidas do público (insumo para FAQ) |

## Como executar

**Pré-requisitos:** Docker Desktop, Python 3.10+ e uma chave gratuita da YouTube Data API v3
(Google Cloud Console → APIs e serviços → Biblioteca → *YouTube Data API v3* → Credenciais → Chave de API).

```bash
# 1. Dependências Python
pip install -r requirements.txt

# 2. Configurar a chave da API
cp .env.example .env        # e preencha YOUTUBE_API_KEY

# 3. Subir o ambiente Hadoop + Hive (a primeira vez baixa ~2 GB de imagens)
docker compose up -d

# 4. Coleta e tratamento: escolha UMA das fontes
python src/gerar_dados_simulados.py   # base SIMULADA (fictícia), usada nesta entrega
# python src/coleta_youtube.py        # coleta REAL (requer YOUTUBE_API_KEY no .env)
python src/tratamento.py

# 5. HDFS + Hive (envia os dados, cria tabelas e executa as consultas)
python src/pipeline_hive.py

# 6. Dashboard
streamlit run dashboard/app.py
```

Interfaces web: HDFS NameNode em http://localhost:50070 · HiveServer2 em http://localhost:10002

Consultas interativas: `docker exec -it hive-server beeline -u jdbc:hive2://localhost:10000`

## Ética, LGPD e termos de uso

- Coletados apenas dados **públicos** pela API oficial, respeitando a cota e os termos do YouTube.
- Nome e ID do autor de cada comentário **não são armazenados**: apenas um hash SHA-256 com *salt*,
  usado para contar autores distintos.
- Os datasets (`data/`) **não são versionados** neste repositório (`.gitignore`).
- Os resultados são agregados. Nenhuma análise é feita sobre indivíduos.

## Limitações

- O sentimento usa um léxico simples em português, que não capta ironia e pode errar em contextos técnicos.
- A identificação de marca e de região por palavras-chave pode ter falsos positivos (ex.: "T40" fora de contexto).
- O YouTube representa parte do público. Produtores que não comentam online não aparecem.

## Estrutura

```
├── docker-compose.yml / hadoop-hive.env   ambiente HDFS + Hive
├── src/
│   ├── config.py           termos de busca e dicionários
│   ├── coleta_youtube.py   etapa 1 - coleta
│   ├── tratamento.py       etapa 2 - limpeza e enriquecimento
│   └── pipeline_hive.py    etapas 3/4 - HDFS + Hive
├── hive/01_ddl.hql, hive/consultas/*.hql
├── dashboard/app.py
└── docs/                   relatório técnico
```
