<#
  Pipeline completo do projeto. Execute a partir da raiz do projeto:
      powershell -ExecutionPolicy Bypass -File scripts\pipeline.ps1 [-Etapa todas|cluster|coleta|tratamento|hdfs|hive|dashboard]

  Etapas:
    cluster    -> sobe HDFS + Hive no Docker
    coleta     -> coleta YouTube (src/coletar_youtube.py)
    tratamento -> limpeza/enriquecimento (src/tratar_dados.py)
    hdfs       -> envia os TSV para o HDFS
    hive       -> cria tabelas e executa as consultas HiveQL, exportando resultados
    dashboard  -> abre o Streamlit
#>
param([string]$Etapa = "todas")
$ErrorActionPreference = "Stop"
$Raiz = Split-Path -Parent $PSScriptRoot
Set-Location $Raiz
$Py = if (Test-Path ".venv\Scripts\python.exe") { ".venv\Scripts\python.exe" } else { "py" }
$Compose = "docker\docker-compose.yml"
$Beeline = "beeline -u jdbc:hive2://localhost:10000 --silent=true --showHeader=true --outputformat=tsv2"

function Titulo($t) { Write-Host "`n==== $t ====" -ForegroundColor Cyan }

function Subir-Cluster {
    Titulo "Subindo cluster Hadoop/Hive"
    docker compose -f $Compose up -d
    Write-Host "Aguardando HiveServer2 ficar pronto (pode levar 1-3 min)..."
    for ($i = 0; $i -lt 60; $i++) {
        docker exec hive-server bash -c "$Beeline -e 'show databases;' >/dev/null 2>&1"
        if ($LASTEXITCODE -eq 0) { Write-Host "HiveServer2 pronto." -ForegroundColor Green; return }
        Start-Sleep -Seconds 5
    }
    throw "HiveServer2 não respondeu. Veja: docker logs hive-server"
}

function Carregar-HDFS {
    Titulo "Carregando dados no HDFS"
    $base = "/user/hive/drones_agro"
    docker exec namenode hdfs dfsadmin -safemode wait
    docker exec namenode hdfs dfs -mkdir -p "$base/staging/comentarios" "$base/staging/videos" "$base/ref/stopwords"
    docker exec namenode hdfs dfs -put -f /dados/processed/comentarios.tsv "$base/staging/comentarios/"
    docker exec namenode hdfs dfs -put -f /dados/processed/videos.tsv "$base/staging/videos/"
    docker exec namenode hdfs dfs -put -f /dados/ref/stopwords_pt.txt "$base/ref/stopwords/"
    docker exec namenode hdfs dfs -ls -R -h $base
}

function Executar-Hive {
    Titulo "Criando tabelas no Hive"
    docker exec hive-server bash -c "$Beeline -f /hive/01_criar_tabelas.hql"
    if ($LASTEXITCODE -ne 0) { throw "Falha ao criar tabelas no Hive" }
    Titulo "Executando consultas analíticas"
    Get-ChildItem "hive\consultas\*.hql" | Sort-Object Name | ForEach-Object {
        $nome = $_.BaseName
        Write-Host "  -> $nome"
        docker exec hive-server bash -c "$Beeline -f /hive/consultas/$nome.hql > /resultados/$nome.tsv 2>/resultados/$nome.log"
        if ($LASTEXITCODE -ne 0) { Write-Warning "Consulta $nome falhou - veja data\resultados\$nome.log" }
        else { Remove-Item "data\resultados\$nome.log" -ErrorAction SilentlyContinue }
    }
    Write-Host "Resultados em data\resultados\" -ForegroundColor Green
}

switch ($Etapa) {
    "cluster"    { Subir-Cluster }
    "coleta"     { & $Py src\coletar_youtube.py }
    "tratamento" { & $Py src\tratar_dados.py }
    "hdfs"       { Carregar-HDFS }
    "hive"       { Executar-Hive }
    "dashboard"  { & $Py -m streamlit run dashboard\app.py }
    "todas" {
        Subir-Cluster
        if (-not (Test-Path "data\raw\comentarios.jsonl")) { & $Py src\coletar_youtube.py }
        & $Py src\tratar_dados.py
        Carregar-HDFS
        Executar-Hive
        & $Py -m streamlit run dashboard\app.py
    }
    default { throw "Etapa desconhecida: $Etapa" }
}
