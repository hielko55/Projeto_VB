-- KPIs gerais da base
SELECT COUNT(*)                                                         AS total_comentarios,
       COUNT(DISTINCT id_video)                                         AS videos_com_comentarios,
       COUNT(DISTINCT id_autor_hash)                                    AS autores_unicos,
       ROUND(100 * SUM(IF(sentimento = 'positivo', 1, 0)) / COUNT(*), 1) AS pct_positivo,
       ROUND(100 * SUM(IF(sentimento = 'negativo', 1, 0)) / COUNT(*), 1) AS pct_negativo,
       SUM(intencao_compra)                                             AS comentarios_intencao_compra,
       ROUND(100 * SUM(intencao_compra) / COUNT(*), 1)                  AS pct_intencao_compra,
       MIN(data_publicacao)                                             AS primeiro_comentario,
       MAX(data_publicacao)                                             AS ultimo_comentario
FROM drones_agro.comentarios;
