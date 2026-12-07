-- Consulta 9: canais/vídeos com maior engajamento (parcerias e mídia)
SELECT v.canal AS canal,
       COUNT(DISTINCT v.id_video)                                           AS videos,
       SUM(v.visualizacoes)                                                 AS visualizacoes,
       SUM(v.curtidas)                                                      AS curtidas,
       ROUND(100 * SUM(v.curtidas) / SUM(v.visualizacoes), 2)               AS taxa_engajamento_pct,
       MAX(c.comentarios_coletados)                                         AS comentarios_coletados,
       MAX(c.pct_positivo)                                                  AS pct_positivo_comentarios
FROM drones_agro.videos v
LEFT JOIN (
  SELECT vv.canal, COUNT(*) AS comentarios_coletados,
         ROUND(100 * SUM(IF(cc.sentimento = 'positivo', 1, 0)) / COUNT(*), 1) AS pct_positivo
  FROM drones_agro.comentarios cc JOIN drones_agro.videos vv ON cc.id_video = vv.id_video
  GROUP BY vv.canal
) c ON v.canal = c.canal
GROUP BY v.canal
HAVING SUM(v.visualizacoes) > 0
ORDER BY visualizacoes DESC
LIMIT 20;
