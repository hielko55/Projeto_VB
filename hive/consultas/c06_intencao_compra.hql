-- Consulta 6: sazonalidade da intenção de compra (mês do ano, todos os anos somados)
SELECT mes,
       COUNT(*)                                          AS comentarios,
       SUM(intencao_compra)                              AS intencao_compra,
       ROUND(100 * SUM(intencao_compra) / COUNT(*), 2)   AS taxa_intencao_pct
FROM drones_agro.comentarios
GROUP BY mes
ORDER BY mes;
