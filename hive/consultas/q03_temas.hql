-- Q03 - Principais temas/objeções nos comentários e sentimento associado
SELECT
  t.tema,
  COUNT(DISTINCT t.comment_id)                                            AS comentarios,
  ROUND(100 * COUNT(DISTINCT t.comment_id) / MAX(tot.n), 1)               AS pct_do_total,
  SUM(t.likes)                                                            AS likes_somados,
  ROUND(AVG(t.sent_score), 3)                                             AS sentimento_medio,
  ROUND(100 * AVG(CASE WHEN t.sentimento = 'negativo' THEN 1 ELSE 0 END), 1) AS pct_negativo
FROM drones.comentario_tema t
CROSS JOIN (SELECT COUNT(*) AS n FROM drones.comentarios) tot
GROUP BY t.tema
ORDER BY comentarios DESC
