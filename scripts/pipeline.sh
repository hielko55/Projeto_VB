#!/usr/bin/env bash
# Pipeline completo (Linux / GitHub Codespaces).
# Uso: ./scripts/pipeline.sh [todas|cluster|coleta|tratamento|hdfs|hive|dashboard]
set -euo pipefail
cd "$(dirname "$0")/.."
ETAPA="${1:-todas}"
COMPOSE="docker compose -f docker/docker-compose.yml"
BEELINE="beeline -u jdbc:hive2://localhost:10000 --silent=true --showHeader=true --outputformat=tsv2"
BASE="/user/hive/drones_agro"
PY="${PYTHON:-python}"

titulo() { echo -e "\n\033[36m==== $1 ====\033[0m"; }

subir_cluster() {
  titulo "Subindo cluster Hadoop/Hive"
  $COMPOSE up -d
  echo "Aguardando HiveServer2 (1-3 min)..."
  for _ in $(seq 1 60); do
    if docker exec hive-server bash -c "$BEELINE -e 'show databases;' >/dev/null 2>&1"; then
      echo "HiveServer2 pronto."; return 0
    fi
    sleep 5
  done
  echo "HiveServer2 não respondeu. Veja: docker logs hive-server"; exit 1
}

carregar_hdfs() {
  titulo "Carregando dados no HDFS"
  docker exec namenode hdfs dfsadmin -safemode wait
  docker exec namenode hdfs dfs -mkdir -p "$BASE/staging/comentarios" "$BASE/staging/videos" "$BASE/ref/stopwords"
  docker exec namenode hdfs dfs -put -f /dados/processed/comentarios.tsv "$BASE/staging/comentarios/"
  docker exec namenode hdfs dfs -put -f /dados/processed/videos.tsv "$BASE/staging/videos/"
  docker exec namenode hdfs dfs -put -f /dados/ref/stopwords_pt.txt "$BASE/ref/stopwords/"
  docker exec namenode hdfs dfs -ls -R -h "$BASE"
}

executar_hive() {
  titulo "Criando tabelas no Hive"
  docker exec hive-server bash -c "$BEELINE -f /hive/01_criar_tabelas.hql"
  titulo "Executando consultas analíticas"
  for arq in hive/consultas/*.hql; do
    nome="$(basename "$arq" .hql)"
    echo "  -> $nome"
    if docker exec hive-server bash -c "$BEELINE -f /hive/consultas/$nome.hql > /resultados/$nome.tsv 2>/resultados/$nome.log"; then
      rm -f "data/resultados/$nome.log"
    else
      echo "  [!] $nome falhou - veja data/resultados/$nome.log"
    fi
  done
  echo "Resultados em data/resultados/"
}

dashboard() { $PY -m streamlit run dashboard/app.py --server.headless true; }

case "$ETAPA" in
  cluster)    subir_cluster ;;
  coleta)     $PY src/coletar_youtube.py ;;
  tratamento) $PY src/tratar_dados.py ;;
  hdfs)       carregar_hdfs ;;
  hive)       executar_hive ;;
  dashboard)  dashboard ;;
  todas)
    subir_cluster
    [ -f data/raw/comentarios.jsonl ] || $PY src/coletar_youtube.py
    $PY src/tratar_dados.py
    carregar_hdfs
    executar_hive
    dashboard ;;
  *) echo "Etapa desconhecida: $ETAPA"; exit 1 ;;
esac
