-- Q04 - Evolução do sentimento dos comentários ao longo do tempo
SELECT
  ano_mes,
  COUNT(*)                                                         AS comentarios,
  SUM(CASE WHEN sentimento = 'positivo' THEN 1 ELSE 0 END)         AS positivos,
  SUM(CASE WHEN sentimento = 'neutro'   THEN 1 ELSE 0 END)         AS neutros,
  SUM(CASE WHEN sentimento = 'negativo' THEN 1 ELSE 0 END)         AS negativos,
  ROUND(100 * (SUM(CASE WHEN sentimento = 'positivo' THEN 1 ELSE 0 END)
             - SUM(CASE WHEN sentimento = 'negativo' THEN 1 ELSE 0 END)) / COUNT(*), 1) AS saldo_liquido_pct
FROM drones.comentarios
WHERE ano_mes >= '2021-01'
GROUP BY ano_mes
ORDER BY ano_mes
