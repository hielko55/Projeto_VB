-- Consulta 7: perfil de quem comenta (produtor x prestador de serviço) e seus interesses
SELECT perfil_autor,
       COUNT(*)                                                           AS comentarios,
       ROUND(100 * SUM(IF(sentimento = 'positivo', 1, 0)) / COUNT(*), 1) AS pct_positivo,
       ROUND(100 * SUM(intencao_compra) / COUNT(*), 1)                    AS pct_intencao_compra,
       ROUND(AVG(qtd_palavras), 1)                                        AS media_palavras
FROM drones_agro.comentarios
GROUP BY perfil_autor
ORDER BY comentarios DESC;
