-- Q01 - Tendência de interesse: vídeos publicados, visualizações e comentários por mês
SELECT
  COALESCE(v.ano_mes, c.ano_mes)   AS ano_mes,
  COALESCE(v.videos, 0)            AS videos_publicados,
  COALESCE(v.views, 0)             AS views_dos_videos,
  COALESCE(c.comentarios, 0)       AS comentarios,
  COALESCE(c.sent_medio, 0)        AS sentimento_medio
FROM (
  SELECT ano_mes, COUNT(*) AS videos, SUM(views) AS views
  FROM drones.videos GROUP BY ano_mes
) v
FULL OUTER JOIN (
  SELECT ano_mes, COUNT(*) AS comentarios, ROUND(AVG(sent_score), 3) AS sent_medio
  FROM drones.comentarios GROUP BY ano_mes
) c ON v.ano_mes = c.ano_mes
WHERE COALESCE(v.ano_mes, c.ano_mes) >= '2021-01'
ORDER BY ano_mes
