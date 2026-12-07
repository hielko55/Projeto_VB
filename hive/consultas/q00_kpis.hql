-- Q00 - Indicadores gerais da base coletada
SELECT
  v.total_videos, v.total_views, v.total_canais, v.videos_goias,
  c.total_comentarios, c.autores_distintos,
  ROUND(100 * c.positivos / c.total_comentarios, 1) AS pct_positivo,
  ROUND(100 * c.negativos / c.total_comentarios, 1) AS pct_negativo,
  v.data_inicial, v.data_final
FROM (
  SELECT COUNT(*) AS total_videos, SUM(views) AS total_views,
         COUNT(DISTINCT canal) AS total_canais, SUM(menciona_goias) AS videos_goias,
         MIN(data_publicacao) AS data_inicial, MAX(data_publicacao) AS data_final
  FROM drones.videos
) v
CROSS JOIN (
  SELECT COUNT(*) AS total_comentarios, COUNT(DISTINCT autor_hash) AS autores_distintos,
         SUM(CASE WHEN sentimento = 'positivo' THEN 1 ELSE 0 END) AS positivos,
         SUM(CASE WHEN sentimento = 'negativo' THEN 1 ELSE 0 END) AS negativos
  FROM drones.comentarios
) c
