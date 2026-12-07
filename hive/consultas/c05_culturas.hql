-- Consulta 5: culturas agrícolas mais associadas ao uso de drones
SELECT cultura,
       COUNT(*)                                                           AS mencoes,
       ROUND(100 * SUM(IF(sentimento = 'positivo', 1, 0)) / COUNT(*), 1) AS pct_positivo,
       SUM(intencao_compra)                                               AS com_intencao_compra
FROM drones_agro.comentarios LATERAL VIEW explode(culturas) c AS cultura
GROUP BY cultura
ORDER BY mencoes DESC;
