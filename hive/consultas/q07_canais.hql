-- Q07 - Canais mais influentes (potenciais parceiros / influenciadores do agro)
SELECT
  canal,
  COUNT(*)                                                          AS videos,
  SUM(views)                                                        AS views,
  ROUND(AVG(views))                                                 AS views_medias,
  ROUND(100 * SUM(likes + n_comentarios) / SUM(views), 2)           AS taxa_engajamento_pct,
  MAX(menciona_goias)                                               AS ja_falou_de_goias
FROM drones.videos
WHERE views > 0
GROUP BY canal
HAVING SUM(views) >= 5000
ORDER BY views DESC
LIMIT 20
