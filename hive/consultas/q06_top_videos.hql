-- Q06 - Conteúdos de maior alcance e engajamento (referência para marketing de conteúdo)
SELECT
  video_id, titulo, canal, data_publicacao, views, likes, n_comentarios,
  ROUND(duracao_seg / 60.0, 1)                                      AS duracao_min,
  ROUND(100 * (likes + n_comentarios) / views, 2)                   AS taxa_engajamento_pct,
  marcas, menciona_goias
FROM drones.videos
WHERE views >= 1000
ORDER BY views DESC
LIMIT 25
