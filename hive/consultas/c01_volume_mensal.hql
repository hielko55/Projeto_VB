-- Consulta 1: tendência mensal de comentários (volume, sentimento e intenção de compra)
SELECT ano_mes,
       COUNT(*)                                                          AS comentarios,
       SUM(IF(sentimento = 'positivo', 1, 0))                            AS positivos,
       SUM(IF(sentimento = 'negativo', 1, 0))                            AS negativos,
       ROUND(AVG(score_sentimento), 3)                                   AS score_medio,
       SUM(intencao_compra)                                              AS intencao_compra
FROM drones_agro.comentarios
GROUP BY ano_mes
ORDER BY ano_mes;
