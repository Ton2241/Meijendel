-- Besluit Ton, 9 december 2026. Bron: Meijendel-vogels-per-habitatcode.xlsx,
-- werkblad 3, Matig en landelijk. SHA-256: bb2061d237b205028609c650d078893fc8d60378fbb51a2f38b96976d7aa67ca
-- Alleen de expliciet benoemde soort-codeparen. De landelijke lijst houdt haar bronstatus.
-- Toets op 9 december 2026: bestaande bronsoort naar centraal taxonID en TaxonConcept.
-- https://dwc.tdwg.org/terms/#dwc:taxonID ; https://tcs.tdwg.org/terms/
-- De lokale bindingssterkte verandert, de identiteit en waarnemingen blijven behouden.
-- Draai via de batchclient zonder --force.

CREATE TEMPORARY TABLE habitat_sterkte_controle (
    akkoord TINYINT NOT NULL CHECK (akkoord = 1)
);
INSERT INTO habitat_sterkte_controle
VALUES (DATABASE() = 'meijendel' AND GET_LOCK('import_meijendel_soorten_habitattypen',10) = 1);
CREATE TEMPORARY TABLE habitat_sterkte_doel (
    soort_id INT NOT NULL,
    habitattype_id INT NOT NULL,
    euring_code INT NOT NULL,
    taxon_id BIGINT UNSIGNED NOT NULL,
    habitat_code VARCHAR(20) NOT NULL,
    bronkolom ENUM('matig','landelijk') NOT NULL,
    bestemming ENUM('sterk','zwak') NOT NULL,
    PRIMARY KEY (soort_id, habitattype_id)
);
INSERT INTO habitat_sterkte_doel VALUES
    (156, 1, 10110, 394, 'H2110', 'matig', 'zwak'),
    (173, 1, 11460, 410, 'H2110', 'matig', 'zwak'),
    (172, 2, 11390, 409, 'H2120', 'matig', 'zwak'),
    (155, 31, 10090, 393, 'H2130', 'matig', 'zwak'),
    (193, 31, 12750, 428, 'H2130', 'matig', 'zwak'),
    (135, 31, 7780, 376, 'H2130', 'matig', 'zwak'),
    (172, 31, 11390, 409, 'H2130', 'matig', 'zwak'),
    (97, 31, 5410, 346, 'H2130', 'matig', 'zwak'),
    (173, 3, 11460, 410, 'H2130A', 'landelijk', 'sterk'),
    (173, 4, 11460, 410, 'H2130B', 'landelijk', 'sterk'),
    (133, 4, 7680, 375, 'H2130B', 'landelijk', 'sterk'),
    (200, 5, 13120, 434, 'H2160', 'matig', 'zwak'),
    (249, 5, 18570, 480, 'H2160', 'matig', 'zwak'),
    (219, 5, 15150, 451, 'H2160', 'matig', 'zwak'),
    (236, 5, 16490, 467, 'H2160', 'matig', 'zwak'),
    (175, 5, 11870, 412, 'H2160', 'matig', 'zwak'),
    (198, 5, 13110, 432, 'H2160', 'matig', 'zwak'),
    (177, 5, 12000, 414, 'H2160', 'matig', 'zwak'),
    (167, 5, 11040, 404, 'H2160', 'landelijk', 'sterk'),
    (170, 32, 11220, 407, 'H2180', 'matig', 'zwak'),
    (208, 32, 14400, 441, 'H2180', 'matig', 'zwak'),
    (142, 32, 8560, 382, 'H2180', 'matig', 'zwak'),
    (60, 32, 2670, 316, 'H2180', 'matig', 'zwak'),
    (122, 32, 6680, 365, 'H2180', 'matig', 'zwak'),
    (209, 32, 14420, 442, 'H2180', 'matig', 'zwak'),
    (166, 32, 10990, 403, 'H2180', 'matig', 'zwak'),
    (61, 32, 2690, 317, 'H2180', 'matig', 'zwak'),
    (164, 32, 10660, 401, 'H2180', 'matig', 'zwak'),
    (177, 32, 12000, 414, 'H2180', 'matig', 'zwak'),
    (144, 6, 8760, 384, 'H2180A', 'landelijk', 'sterk'),
    (144, 13, 8760, 384, 'H2180B', 'landelijk', 'sterk'),
    (144, 7, 8760, 384, 'H2180C', 'landelijk', 'sterk'),
    (94, 7, 5290, 343, 'H2180C', 'landelijk', 'sterk'),
    (1, 8, 70, 264, 'H2190A', 'landelijk', 'sterk'),
    (171, 9, 11370, 408, 'H2190B', 'landelijk', 'sterk'),
    (182, 9, 12360, 419, 'H2190B', 'landelijk', 'sterk'),
    (171, 10, 11370, 408, 'H2190C', 'landelijk', 'sterk'),
    (182, 10, 12360, 419, 'H2190C', 'landelijk', 'sterk'),
    (97, 10, 5410, 346, 'H2190C', 'landelijk', 'sterk'),
    (1, 11, 70, 264, 'H2190D', 'landelijk', 'sterk'),
    (182, 11, 12360, 419, 'H2190D', 'landelijk', 'sterk'),
    (17, 27, 1520, 277, 'H3140', 'matig', 'zwak'),
    (34, 27, 1820, 293, 'H3140', 'matig', 'zwak'),
    (78, 27, 4290, 331, 'H3140', 'matig', 'zwak'),
    (40, 27, 1940, 299, 'H3140', 'matig', 'zwak'),
    (35, 27, 1840, 294, 'H3140', 'matig', 'zwak'),
    (39, 27, 1910, 298, 'H3140', 'matig', 'zwak'),
    (168, 34, 11060, 405, 'H6430', 'matig', 'zwak'),
    (187, 34, 12500, 422, 'H6430', 'matig', 'zwak'),
    (180, 34, 12200, 417, 'H6430', 'matig', 'zwak'),
    (167, 34, 11040, 404, 'H6430', 'matig', 'zwak'),
    (186, 34, 12430, 421, 'H6430', 'matig', 'zwak'),
    (187, 12, 12500, 422, 'H6430A', 'landelijk', 'sterk');

START TRANSACTION;
INSERT INTO habitat_sterkte_controle
SELECT COUNT(*) = 53
FROM habitat_sterkte_doel d
JOIN soorten s ON s.id=d.soort_id AND s.euring_code=d.euring_code
JOIN taxa_bronkoppeling b ON b.koppeling_id=s.taxon_bronkoppeling_id
    AND b.taxon_id=d.taxon_id AND b.koppelstatus IN ('bevestigd','kandidaat')
JOIN taxa t ON t.taxon_id=b.taxon_id
JOIN habitattypen h ON h.id=d.habitattype_id AND h.habitat_code=d.habitat_code
LEFT JOIN soort_habitat l ON l.soort_id=d.soort_id AND l.habitat_id=d.habitattype_id
LEFT JOIN soorten_habitattypen k ON k.soort_id=d.soort_id AND k.habitattype_id=d.habitattype_id
WHERE (d.bronkolom='landelijk' AND l.id IS NOT NULL AND (k.id IS NULL OR k.koppelingsterkte='sterk'))
   OR (d.bronkolom='matig' AND k.koppelingsterkte IN ('matig','zwak'));

UPDATE soorten_habitattypen k
JOIN habitat_sterkte_doel d ON d.soort_id=k.soort_id AND d.habitattype_id=k.habitattype_id
SET k.koppelingsterkte='zwak'
WHERE d.bronkolom='matig' AND k.koppelingsterkte='matig';
SELECT ROW_COUNT() AS aangepast;

INSERT INTO soorten_habitattypen (soort_id,habitattype_id,koppelingsterkte)
SELECT d.soort_id,d.habitattype_id,'sterk'
FROM habitat_sterkte_doel d
LEFT JOIN soorten_habitattypen k ON k.soort_id=d.soort_id AND k.habitattype_id=d.habitattype_id
WHERE d.bronkolom='landelijk' AND k.id IS NULL
ORDER BY d.habitattype_id,d.soort_id;
SELECT ROW_COUNT() AS ingevoegd;

INSERT INTO habitat_sterkte_controle
SELECT COUNT(*) = 53
FROM habitat_sterkte_doel d
JOIN soorten_habitattypen k ON k.soort_id=d.soort_id AND k.habitattype_id=d.habitattype_id
WHERE CAST(k.koppelingsterkte AS CHAR)=CAST(d.bestemming AS CHAR);
COMMIT;
DO RELEASE_LOCK('import_meijendel_soorten_habitattypen');
