-- =====================================================================
-- PI V-B | Inteligência de mercado - Drones agrícolas de pulverização
-- DDL: tabelas externas sobre o HDFS (camada bruta) + tabelas ORC (camada analítica)
-- Pré-requisito: arquivos enviados para /projeto/drones/<tabela>/ no HDFS
-- =====================================================================
SET hive.mapred.mode=nonstrict;
SET hive.strict.checks.cartesian.product=false;
CREATE DATABASE IF NOT EXISTS drones;
USE drones;

-- ---------- Camada bruta (EXTERNAL TABLE apontando para o HDFS) ----------
DROP TABLE IF EXISTS videos_raw;
CREATE EXTERNAL TABLE videos_raw (
  video_id        STRING,
  termos_busca    STRING,
  titulo          STRING,
  canal           STRING,
  data_publicacao STRING,
  ano_mes         STRING,
  views           BIGINT,
  likes           BIGINT,
  n_comentarios   BIGINT,
  duracao_seg     INT,
  marcas          STRING,
  culturas        STRING,
  menciona_goias  INT,
  texto_norm      STRING
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/projeto/drones/videos';

DROP TABLE IF EXISTS comentarios_raw;
CREATE EXTERNAL TABLE comentarios_raw (
  comment_id      STRING,
  video_id        STRING,
  autor_hash      STRING,
  texto           STRING,
  texto_norm      STRING,
  likes           INT,
  data_publicacao STRING,
  ano_mes         STRING,
  eh_resposta     INT,
  sent_score      INT,
  sentimento      STRING,
  marcas          STRING,
  culturas        STRING,
  menciona_goias  INT
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/projeto/drones/comentarios';

DROP TABLE IF EXISTS dim_temas;
CREATE EXTERNAL TABLE dim_temas (tema STRING, regex STRING)
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/projeto/drones/dim_temas';

DROP TABLE IF EXISTS dim_intencao;
CREATE EXTERNAL TABLE dim_intencao (regex STRING)
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/projeto/drones/dim_intencao';

-- ---------- Camada analítica (ORC, colunar e comprimido) ----------
DROP TABLE IF EXISTS videos;
CREATE TABLE videos STORED AS ORC AS
SELECT * FROM videos_raw WHERE video_id IS NOT NULL AND video_id <> '';

DROP TABLE IF EXISTS comentarios;
CREATE TABLE comentarios STORED AS ORC AS
SELECT * FROM comentarios_raw WHERE comment_id IS NOT NULL AND comment_id <> '';

-- Tabela de fatos comentário x tema (um comentário pode ter vários temas)
DROP TABLE IF EXISTS comentario_tema;
CREATE TABLE comentario_tema STORED AS ORC AS
SELECT c.comment_id, c.video_id, c.ano_mes, c.likes, c.sent_score, c.sentimento,
       c.menciona_goias, t.tema
FROM comentarios c CROSS JOIN dim_temas t
WHERE c.texto_norm RLIKE t.regex;
