-- Consulta 12: em que dia da semana e horário o público mais interage (1 = segunda ... 7 = domingo)
SELECT dia_semana, hora, COUNT(*) AS comentarios
FROM drones_agro.comentarios
GROUP BY dia_semana, hora
ORDER BY dia_semana, hora;
