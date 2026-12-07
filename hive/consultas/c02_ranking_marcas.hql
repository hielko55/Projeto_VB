-- Consulta 2: share of voice - marcas mais citadas nos comentários e nos títulos dos vídeos
SELECT c.marca AS marca,
       c.mencoes_comentarios AS mencoes_comentarios,
       ROUND(100 * c.mencoes_comentarios / SUM(c.mencoes_comentarios) OVER (), 1) AS share_of_voice_pct,
       c.curtidas_comentarios AS curtidas_comentarios,
       COALESCE(v.videos, 0)        AS videos_sobre_marca,
       COALESCE(v.visualizacoes, 0) AS visualizacoes_videos
FROM (
  SELECT marca, COUNT(*) AS mencoes_comentarios, SUM(curtidas) AS curtidas_comentarios
  FROM drones_agro.comentarios LATERAL VIEW explode(marcas) m AS marca
  GROUP BY marca
) c
LEFT JOIN (
  SELECT marca, COUNT(*) AS videos, SUM(visualizacoes) AS visualizacoes
  FROM drones_agro.videos LATERAL VIEW explode(split(IF(marcas = '', NULL, marcas), '\\|')) m AS marca
  GROUP BY marca
) v ON c.marca = v.marca
ORDER BY mencoes_comentarios DESC;
