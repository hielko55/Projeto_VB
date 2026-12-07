-- Q02 - Share of voice e percepção por marca (vídeos + comentários)
SELECT
  m.marca,
  COALESCE(v.videos, 0)                     AS videos,
  COALESCE(v.views, 0)                      AS views,
  COALESCE(c.comentarios, 0)                AS mencoes_comentarios,
  COALESCE(c.sent_medio, 0)                 AS sentimento_medio,
  COALESCE(c.pct_positivo, 0)               AS pct_positivo,
  COALESCE(c.pct_negativo, 0)               AS pct_negativo
FROM (
  SELECT DISTINCT marca FROM drones.videos LATERAL VIEW explode(split(marcas, '\\|')) e AS marca
  WHERE marca <> ''
  UNION
  SELECT DISTINCT marca FROM drones.comentarios LATERAL VIEW explode(split(marcas, '\\|')) e AS marca
  WHERE marca <> ''
) m
LEFT JOIN (
  SELECT marca, COUNT(*) AS videos, SUM(views) AS views
  FROM drones.videos LATERAL VIEW explode(split(marcas, '\\|')) e AS marca
  WHERE marca <> '' GROUP BY marca
) v ON m.marca = v.marca
LEFT JOIN (
  SELECT marca, COUNT(*) AS comentarios, ROUND(AVG(sent_score), 3) AS sent_medio,
         ROUND(100 * AVG(CASE WHEN sentimento = 'positivo' THEN 1 ELSE 0 END), 1) AS pct_positivo,
         ROUND(100 * AVG(CASE WHEN sentimento = 'negativo' THEN 1 ELSE 0 END), 1) AS pct_negativo
  FROM drones.comentarios LATERAL VIEW explode(split(marcas, '\\|')) e AS marca
  WHERE marca <> '' GROUP BY marca
) c ON m.marca = c.marca
ORDER BY views DESC
