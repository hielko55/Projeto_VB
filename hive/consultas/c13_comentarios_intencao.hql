-- Consulta 13: comentários com intenção de compra mais curtidos (leitura qualitativa)
SELECT c.ano_mes AS ano_mes, c.curtidas AS curtidas, c.sentimento AS sentimento, concat_ws(',', c.temas) AS temas,
       concat_ws(',', c.marcas) AS marcas, substr(c.texto, 1, 300) AS texto
FROM drones_agro.comentarios c
WHERE c.intencao_compra = 1
ORDER BY curtidas DESC
LIMIT 50;
