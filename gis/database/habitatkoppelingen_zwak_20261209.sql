-- Besluit Ton, 9 december 2026. Zie Beoordeling-19-vogel-habitatparen.md.
-- Provincie Zuid-Holland, Bijlage 2 Meijendel & Berkheide, pp. 6–12.
-- https://www.zuid-holland.nl/publish/pages/20056/bijlage2-overzichtverspreidingtypischesoortenperhabitattype.pdf
-- Darwin Core ResourceRelationship / relationshipAccordingTo, geraadpleegd 2026-12-09.
-- https://dwc.tdwg.org/terms/#dwc:ResourceRelationship
-- TDWG TCS 2025-12-11. Behoud taxonconcept en bronidentiteit via het centrale register.
-- https://tcs.tdwg.org/terms/
-- De reikwijdte is een lokale relatie tussen bestaand vogeltaxon en habitatcode.
-- Gebruik de batchclient zonder --force, met de bedoelde database geselecteerd.

CREATE TEMPORARY TABLE habitat_migratiecontrole (
    akkoord TINYINT NOT NULL CHECK (akkoord = 1)
);
INSERT INTO habitat_migratiecontrole
VALUES (DATABASE() = 'meijendel' AND GET_LOCK(CONCAT(DATABASE(), ':habitatkoppelingen:20261209'), 5) = 1);

CREATE TEMPORARY TABLE habitat_migratiebron (
    euring_code INT NOT NULL,
    habitat_code VARCHAR(20) NOT NULL,
    voeg_hoofdcode_toe BOOLEAN NOT NULL,
    PRIMARY KEY (euring_code, habitat_code)
);

-- De 19 beoordeelde paren met uitbreiding naar de hoofdcode.
INSERT INTO habitat_migratiebron VALUES
    (4930, 'H2130A', TRUE), (16600, 'H2130A', TRUE),
    (4930, 'H2130B', TRUE), (16600, 'H2130B', TRUE),
    (17100, 'H2160', TRUE), (11390, 'H2160', TRUE), (6870, 'H2160', TRUE),
    (2870, 'H2180A', TRUE),
    (2870, 'H2180C', TRUE), (13080, 'H2180C', TRUE), (13350, 'H2180C', TRUE),
    (4690, 'H2190A', TRUE), (1940, 'H2190A', TRUE),
    (4930, 'H2190B', TRUE), (4690, 'H2190B', TRUE), (5460, 'H2190B', TRUE),
    (2600, 'H2190D', TRUE), (4690, 'H2190D', TRUE), (1940, 'H2190D', TRUE);

-- De 25 provinciale subtypeparen met een bestaande hoofdcodekoppeling.
INSERT INTO habitat_migratiebron VALUES
    (10110, 'H2130A', FALSE), (11390, 'H2130A', FALSE), (9760, 'H2130A', FALSE),
    (10110, 'H2130B', FALSE), (11390, 'H2130B', FALSE), (9760, 'H2130B', FALSE),
    (14790, 'H2180A', FALSE), (11220, 'H2180A', FALSE), (14400, 'H2180A', FALSE),
    (8560, 'H2180A', FALSE), (6680, 'H2180A', FALSE), (5290, 'H2180A', FALSE),
    (6680, 'H2180B', FALSE), (5290, 'H2180B', FALSE), (14420, 'H2180B', FALSE),
    (15080, 'H2180B', FALSE),
    (14790, 'H2180C', FALSE), (11220, 'H2180C', FALSE), (14400, 'H2180C', FALSE),
    (8560, 'H2180C', FALSE), (6680, 'H2180C', FALSE),
    (11060, 'H2190B', FALSE), (12510, 'H2190B', FALSE), (12430, 'H2190B', FALSE),
    (4070, 'H2190D', FALSE);

CREATE TEMPORARY TABLE habitat_migratiedoelen LIKE habitat_migratiebron;
INSERT INTO habitat_migratiedoelen SELECT * FROM habitat_migratiebron;
INSERT INTO habitat_migratiedoelen
SELECT DISTINCT euring_code, LEFT(habitat_code, 5), TRUE
FROM habitat_migratiebron
WHERE voeg_hoofdcode_toe AND CHAR_LENGTH(habitat_code) = 6;

INSERT INTO habitat_migratiecontrole
SELECT COUNT(*) = 44 AND SUM(voeg_hoofdcode_toe) = 19 FROM habitat_migratiebron;
INSERT INTO habitat_migratiecontrole
SELECT COUNT(*) = 54 FROM habitat_migratiedoelen;

CREATE TEMPORARY TABLE habitat_migratie_ids (
    soort_id INT NOT NULL,
    habitattype_id INT NOT NULL,
    PRIMARY KEY (soort_id, habitattype_id)
);
INSERT INTO habitat_migratie_ids
SELECT s.id, h.id
FROM habitat_migratiedoelen d
JOIN soorten s ON s.euring_code = d.euring_code
JOIN habitattypen h ON h.habitat_code = d.habitat_code
JOIN taxa_bronkoppeling b ON b.koppeling_id = s.taxon_bronkoppeling_id
JOIN taxa t ON t.taxon_id = b.taxon_id
-- De bestaande centrale route accepteert bereikbare kandidaat- en bevestigde koppelingen.
WHERE b.koppelstatus IN ('kandidaat','bevestigd') AND b.ingetrokken_op IS NULL;

INSERT INTO habitat_migratiecontrole SELECT COUNT(*) = 54 FROM habitat_migratie_ids;
INSERT INTO habitat_migratiecontrole
SELECT COUNT(*) = 25
FROM habitat_migratiebron d
JOIN soorten s ON s.euring_code = d.euring_code
JOIN habitattypen h ON h.habitat_code = LEFT(d.habitat_code, 5)
JOIN soorten_habitattypen r ON r.soort_id = s.id AND r.habitattype_id = h.id
WHERE NOT d.voeg_hoofdcode_toe AND r.koppelingsterkte IN ('sterk','matig');

INSERT INTO habitat_migratiecontrole
SELECT COUNT(*) = 0
FROM habitat_migratie_ids d
JOIN soorten_habitattypen r USING (soort_id, habitattype_id)
WHERE r.koppelingsterkte <> 'zwak';

SELECT COLUMN_TYPE INTO @habitat_enum
FROM information_schema.COLUMNS
WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'soorten_habitattypen'
  AND COLUMN_NAME = 'koppelingsterkte';
INSERT INTO habitat_migratiecontrole
VALUES (@habitat_enum IN ('enum(''sterk'',''matig'')','enum(''sterk'',''matig'',''zwak'')'));

SET @habitat_ddl = IF(@habitat_enum = 'enum(''sterk'',''matig'')',
    'ALTER TABLE soorten_habitattypen
     MODIFY koppelingsterkte ENUM(''sterk'',''matig'',''zwak'') NOT NULL,
     COMMENT = ''Sterke, matige en zwakke koppelingen tussen vogelsoorten en habitattypen''',
    'DO 0');
PREPARE habitat_schema FROM @habitat_ddl;
EXECUTE habitat_schema;
DEALLOCATE PREPARE habitat_schema;

START TRANSACTION;
INSERT INTO soorten_habitattypen (soort_id, habitattype_id, koppelingsterkte)
SELECT d.soort_id, d.habitattype_id, 'zwak'
FROM habitat_migratie_ids d
LEFT JOIN soorten_habitattypen r USING (soort_id, habitattype_id)
WHERE r.id IS NULL
ORDER BY d.habitattype_id, d.soort_id;
SELECT ROW_COUNT() AS ingevoegd;

INSERT INTO habitat_migratiecontrole
SELECT COUNT(*) = 54
FROM habitat_migratie_ids d
JOIN soorten_habitattypen r USING (soort_id, habitattype_id)
WHERE r.koppelingsterkte = 'zwak';
COMMIT;

SELECT koppelingsterkte, COUNT(*) AS rijen
FROM soorten_habitattypen GROUP BY koppelingsterkte;
DO RELEASE_LOCK(CONCAT(DATABASE(), ':habitatkoppelingen:20261209'));
