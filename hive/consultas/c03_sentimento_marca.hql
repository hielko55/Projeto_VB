-- Consulta 3: percepção (sentimento) por marca
SELECT marca,
       COUNT(*)                                                           AS mencoes,
       SUM(IF(sentimento = 'positivo', 1, 0))                             AS positivos,
       SUM(IF(sentimento = 'neutro', 1, 0))                               AS neutros,
       SUM(IF(sentimento = 'negativo', 1, 0))                             AS negativos,
       ROUND(100 * SUM(IF(sentimento = 'positivo', 1, 0)) / COUNT(*), 1) AS pct_positivo,
       ROUND(100 * SUM(IF(sentimento = 'negativo', 1, 0)) / COUNT(*), 1) AS pct_negativo,
       ROUND(100 * (SUM(IF(sentimento = 'positivo', 1, 0)) - SUM(IF(sentimento = 'negativo', 1, 0))) / COUNT(*), 1) AS saldo_liquido
FROM drones_agro.comentarios LATERAL VIEW explode(marcas) m AS marca
GROUP BY marca
HAVING COUNT(*) >= 5
ORDER BY mencoes DESC;
