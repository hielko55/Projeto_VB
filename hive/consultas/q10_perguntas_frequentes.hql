-- Q10 - Perguntas mais curtidas do público (insumo para FAQ e abordagem comercial)
SELECT
  c.texto, c.likes, c.ano_mes, c.sentimento, c.marcas
FROM drones.comentarios c
WHERE c.texto_norm RLIKE '\\?|quanto|qual|como|onde|vale a pena'
  AND c.eh_resposta = 0
  AND length(c.texto) BETWEEN 15 AND 300
ORDER BY c.likes DESC
LIMIT 30
