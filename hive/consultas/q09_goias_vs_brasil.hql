-- Q09 - Temas discutidos quando Goiás é mencionado vs. demais conversas
SELECT
  tema,
  SUM(CASE WHEN menciona_goias = 1 THEN 1 ELSE 0 END) AS comentarios_goias,
  SUM(CASE WHEN menciona_goias = 0 THEN 1 ELSE 0 END) AS comentarios_outros,
  ROUND(AVG(CASE WHEN menciona_goias = 1 THEN sent_score END), 3) AS sent_goias,
  ROUND(AVG(CASE WHEN menciona_goias = 0 THEN sent_score END), 3) AS sent_outros
FROM drones.comentario_tema
GROUP BY tema
ORDER BY comentarios_outros DESC
