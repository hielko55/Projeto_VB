-- Consulta 11: palavras mais frequentes em todos os comentários (excluindo stopwords)
SELECT p.palavra AS palavra, COUNT(*) AS frequencia
FROM (
  SELECT palavra
  FROM drones_agro.comentarios LATERAL VIEW explode(split(texto_norm, ' ')) w AS palavra
) p
LEFT JOIN drones_agro.stopwords s ON p.palavra = s.palavra
WHERE s.palavra IS NULL AND length(p.palavra) > 2 AND NOT p.palavra RLIKE '^[0-9]+$'
GROUP BY p.palavra
ORDER BY frequencia DESC
LIMIT 60;
