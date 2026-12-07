-- Consulta 8: estados (UF) citados nos comentários - destaque para Goiás
SELECT uf,
       COUNT(*)                                                           AS mencoes,
       ROUND(100 * SUM(IF(sentimento = 'positivo', 1, 0)) / COUNT(*), 1) AS pct_positivo,
       SUM(intencao_compra)                                               AS com_intencao_compra
FROM drones_agro.comentarios LATERAL VIEW explode(ufs) u AS uf
GROUP BY uf
ORDER BY mencoes DESC;
