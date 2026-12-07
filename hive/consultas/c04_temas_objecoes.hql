-- Consulta 4: temas/objeções mais discutidos e o quanto cada um é negativo
SELECT tema,
       IF(tema IN ('preco','financiamento','bateria_autonomia','manutencao_assistencia','regulamentacao',
                   'deriva_qualidade_aplicacao','seguranca_ambiente','operacao_treinamento'), 'objecao', 'assunto') AS tipo,
       COUNT(*)                                                           AS mencoes,
       ROUND(100 * COUNT(*) / MAX(t.total), 1)                            AS pct_dos_comentarios,
       ROUND(100 * SUM(IF(sentimento = 'negativo', 1, 0)) / COUNT(*), 1) AS pct_negativo,
       SUM(intencao_compra)                                               AS com_intencao_compra
FROM drones_agro.comentarios
LATERAL VIEW explode(temas) x AS tema
CROSS JOIN (SELECT COUNT(*) AS total FROM drones_agro.comentarios) t
GROUP BY tema
ORDER BY mencoes DESC;
