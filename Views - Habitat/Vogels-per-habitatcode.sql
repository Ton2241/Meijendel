-- Actuele sterke en zwakke vogel-habitatkoppelingen in Meijendel.
-- De soortselectie gebruikt de koppeltabel en heeft geen territoriumfilter.
-- Een hoofdcode toont de rechtstreeks op die code geregistreerde koppelingen.

SET SESSION group_concat_max_len = 1048576;

SELECT
    h.habitat_code AS `Habitatcode`,
    COALESCE(GROUP_CONCAT(
        DISTINCT CASE WHEN k.koppelingsterkte = 'sterk' THEN s.soort_naam END
        ORDER BY s.soort_naam SEPARATOR ', '
    ), '') AS `Sterke binding in database`,
    COALESCE(GROUP_CONCAT(
        DISTINCT CASE WHEN k.koppelingsterkte = 'zwak' THEN s.soort_naam END
        ORDER BY s.soort_naam SEPARATOR ', '
    ), '') AS `Zwakke binding in database`
FROM Meijendel.habitattypen AS h
LEFT JOIN Meijendel.soorten_habitattypen AS k
    ON k.habitattype_id = h.id
   AND k.koppelingsterkte IN ('sterk', 'zwak')
LEFT JOIN Meijendel.soorten AS s
    ON s.id = k.soort_id
GROUP BY h.id, h.habitat_code
ORDER BY LEFT(h.habitat_code, 5), CHAR_LENGTH(h.habitat_code), h.habitat_code;
