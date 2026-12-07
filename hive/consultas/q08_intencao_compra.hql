-- Q08 - Sinais de intenção de compra (pedidos de preço, contato, financiamento) por mês
SELECT
  c.ano_mes,
  COUNT(*)                                                   AS comentarios,
  SUM(CASE WHEN c.texto_norm RLIKE d.regex THEN 1 ELSE 0 END) AS com_intencao_compra,
  ROUND(100 * AVG(CASE WHEN c.texto_norm RLIKE d.regex THEN 1 ELSE 0 END), 2) AS pct_intencao
FROM drones.comentarios c
CROSS JOIN drones.dim_intencao d
WHERE c.ano_mes >= '2021-01'
GROUP BY c.ano_mes
ORDER BY c.ano_mes
