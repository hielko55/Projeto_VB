-- =====================================================================
-- 01 - Criação do banco e das tabelas no Hive
-- Camada "staging": tabelas EXTERNAL apontando para os TSV no HDFS
-- Camada "analítica": tabela ORC particionada por ano (formato colunar)
-- =====================================================================
CREATE DATABASE IF NOT EXISTS drones_agro;
USE drones_agro;

-- ---------------------------------------------------------- staging
DROP TABLE IF EXISTS stg_comentarios;
CREATE EXTERNAL TABLE stg_comentarios (
  id_comentario     STRING,
  id_video          STRING,
  id_autor_hash     STRING,
  eh_resposta       INT,
  data_publicacao   STRING,
  ano_mes           STRING,
  ano               INT,
  mes               INT,
  dia_semana        INT,
  hora              INT,
  curtidas          INT,
  texto             STRING,
  texto_norm        STRING,
  qtd_palavras      INT,
  sentimento        STRING,
  score_sentimento  INT,
  marcas            STRING,
  temas             STRING,
  culturas          STRING,
  ufs               STRING,
  intencao_compra   INT,
  perfil_autor      STRING
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/user/hive/drones_agro/staging/comentarios';

DROP TABLE IF EXISTS videos;
CREATE EXTERNAL TABLE videos (
  id_video          STRING,
  titulo            STRING,
  canal             STRING,
  id_canal          STRING,
  data_publicacao   STRING,
  ano_mes           STRING,
  visualizacoes     BIGINT,
  curtidas          BIGINT,
  qtd_comentarios   BIGINT,
  duracao_seg       INT,
  termo_busca       STRING,
  marcas            STRING
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/user/hive/drones_agro/staging/videos';

DROP TABLE IF EXISTS stopwords;
CREATE EXTERNAL TABLE stopwords (palavra STRING)
STORED AS TEXTFILE
LOCATION '/user/hive/drones_agro/ref/stopwords';

-- ---------------------------------------------------------- camada analítica (ORC + partição)
SET hive.exec.dynamic.partition = true;
SET hive.exec.dynamic.partition.mode = nonstrict;

DROP TABLE IF EXISTS comentarios;
CREATE TABLE comentarios (
  id_comentario     STRING,
  id_video          STRING,
  id_autor_hash     STRING,
  eh_resposta       INT,
  data_publicacao   TIMESTAMP,
  ano_mes           STRING,
  mes               INT,
  dia_semana        INT,
  hora              INT,
  curtidas          INT,
  texto             STRING,
  texto_norm        STRING,
  qtd_palavras      INT,
  sentimento        STRING,
  score_sentimento  INT,
  marcas            ARRAY<STRING>,
  temas             ARRAY<STRING>,
  culturas          ARRAY<STRING>,
  ufs               ARRAY<STRING>,
  intencao_compra   INT,
  perfil_autor      STRING
)
PARTITIONED BY (ano INT)
STORED AS ORC;

INSERT OVERWRITE TABLE comentarios PARTITION (ano)
SELECT id_comentario, id_video, id_autor_hash, eh_resposta,
       CAST(data_publicacao AS TIMESTAMP), ano_mes, mes, dia_semana, hora, curtidas,
       texto, texto_norm, qtd_palavras, sentimento, score_sentimento,
       -- string "a|b" -> ARRAY('a','b'); vazio -> NULL (explode ignora NULL)
       split(IF(marcas   = '', NULL, marcas),   '\\|'),
       split(IF(temas    = '', NULL, temas),    '\\|'),
       split(IF(culturas = '', NULL, culturas), '\\|'),
       split(IF(ufs      = '', NULL, ufs),      '\\|'),
       intencao_compra, perfil_autor,
       ano
FROM stg_comentarios;

-- conferência
SHOW PARTITIONS comentarios;
SELECT 'comentarios' AS tabela, COUNT(*) AS linhas FROM comentarios
UNION ALL
SELECT 'videos' AS tabela, COUNT(*) AS linhas FROM videos;
