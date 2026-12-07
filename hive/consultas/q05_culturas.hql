-- Q05 - Culturas agrícolas mais associadas à pulverização com drone
SELECT
  cultura,
  SUM(videos)       AS videos,
  SUM(views)        AS views,
  SUM(comentarios)  AS mencoes_comentarios
FROM (
  SELECT cultura, 1 AS videos, views, 0 AS comentarios
  FROM drones.videos LATERAL VIEW explode(split(culturas, '\\|')) e AS cultura
  WHERE cultura <> ''
  UNION ALL
  SELECT cultura, 0 AS videos, 0 AS views, 1 AS comentarios
  FROM drones.comentarios LATERAL VIEW explode(split(culturas, '\\|')) e AS cultura
  WHERE cultura <> ''
) x
GROUP BY cultura
ORDER BY views DESC
