-- Besluit Ton, 9 december 2026. Beoordeling van 77 vogelvermeldingen in Meijendel.
-- Bron-CSV habitatbeoordeling-77-vogels.csv, SHA-256:
-- 62c65c27ddf669c31034a482c8ea629370c862abb977c4b090d46722c5223a56
-- 38 specifieke voorstellen en 19 afgeleide hoofdcodes, alle zwak.
-- H2110 en H2120 voor Kleine Mantelmeeuw volgen uit Natura 2000-kernopgave 2.01
-- en de historische kolonie in Meijendel. Lokale historische nestvlakken ontbreken.
-- Toetsingsbasis op 9 december 2026: https://dwc.tdwg.org/terms/#dwc:taxonID
-- en https://tcs.tdwg.org/terms/ (TaxonConcept, taxonName, accordingTo).
-- Soort-ID, EURING en centraal taxon-ID worden tegen de bestaande registratie getoetst.
-- Uitvoeren met de batchclient zonder --force.

CREATE TEMPORARY TABLE habitat_controle (
    akkoord TINYINT NOT NULL CHECK (akkoord = 1)
);
INSERT INTO habitat_controle
VALUES (DATABASE() = 'meijendel' AND GET_LOCK('import_meijendel_soorten_habitattypen', 10) = 1);

CREATE TEMPORARY TABLE habitat_proposal (
    soort_id INT NOT NULL,
    euring_code INT NOT NULL,
    taxon_id BIGINT UNSIGNED NOT NULL,
    habitat_code VARCHAR(20) NOT NULL,
    herleiding ENUM('specifiek','hoofdcode') NOT NULL,
    PRIMARY KEY (soort_id, habitat_code)
);
INSERT INTO habitat_proposal VALUES
    (107, 5910, 356, 'H2110', 'specifiek'),
    (107, 5910, 356, 'H2120', 'specifiek'),
    (123, 6700, 366, 'H2180B', 'specifiek'),
    (123, 6700, 366, 'H2180', 'hoofdcode'),
    (123, 6700, 366, 'H2160', 'specifiek'),
    (123, 6700, 366, 'H2180A', 'specifiek'),
    (123, 6700, 366, 'H2180C', 'specifiek'),
    (126, 7120, 369, 'H2180', 'hoofdcode'),
    (126, 7120, 369, 'H2180A', 'specifiek'),
    (162, 10201, 399, 'H2130A', 'specifiek'),
    (162, 10201, 399, 'H2130', 'hoofdcode'),
    (179, 12020, 416, 'H2180', 'hoofdcode'),
    (179, 12020, 416, 'H2180A', 'specifiek'),
    (207, 14370, 440, 'H2180', 'hoofdcode'),
    (207, 14370, 440, 'H2160', 'specifiek'),
    (207, 14370, 440, 'H2180A', 'specifiek'),
    (21, 1610, 281, 'H2190', 'hoofdcode'),
    (21, 1610, 281, 'H2190A', 'specifiek'),
    (213, 14620, 446, 'H2180B', 'specifiek'),
    (213, 14620, 446, 'H2180', 'hoofdcode'),
    (213, 14620, 446, 'H2160', 'specifiek'),
    (213, 14620, 446, 'H2180A', 'specifiek'),
    (213, 14620, 446, 'H2180C', 'specifiek'),
    (214, 14640, 447, 'H2180B', 'specifiek'),
    (214, 14640, 447, 'H2180', 'hoofdcode'),
    (214, 14640, 447, 'H2180A', 'specifiek'),
    (214, 14640, 447, 'H2180C', 'specifiek'),
    (222, 15390, 453, 'H2180', 'hoofdcode'),
    (222, 15390, 453, 'H2180A', 'specifiek'),
    (222, 15390, 453, 'H2180C', 'specifiek'),
    (223, 15490, 454, 'H2180', 'hoofdcode'),
    (223, 15490, 454, 'H2160', 'specifiek'),
    (223, 15490, 454, 'H2180A', 'specifiek'),
    (224, 15600, 455, 'H2180', 'hoofdcode'),
    (224, 15600, 455, 'H2180A', 'specifiek'),
    (224, 15600, 455, 'H2180C', 'specifiek'),
    (226, 15671, 457, 'H2180B', 'specifiek'),
    (226, 15671, 457, 'H2180', 'hoofdcode'),
    (226, 15671, 457, 'H2160', 'specifiek'),
    (226, 15671, 457, 'H2180A', 'specifiek'),
    (229, 15820, 460, 'H2180', 'hoofdcode'),
    (229, 15820, 460, 'H2160', 'specifiek'),
    (229, 15820, 460, 'H2180A', 'specifiek'),
    (233, 16360, 464, 'H2180B', 'specifiek'),
    (233, 16360, 464, 'H2180', 'hoofdcode'),
    (233, 16360, 464, 'H2180A', 'specifiek'),
    (233, 16360, 464, 'H2180C', 'specifiek'),
    (27, 1700, 287, 'H2190', 'hoofdcode'),
    (27, 1700, 287, 'H2190A', 'specifiek'),
    (36, 1860, 295, 'H2190', 'hoofdcode'),
    (36, 1860, 295, 'H2190A', 'specifiek'),
    (5, 720, 268, 'H2180', 'hoofdcode'),
    (5, 720, 268, 'H2180A', 'specifiek'),
    (71, 3940, 326, 'H2130A', 'specifiek'),
    (71, 3940, 326, 'H2130', 'hoofdcode'),
    (77, 4240, 330, 'H2190D', 'specifiek'),
    (77, 4240, 330, 'H2190', 'hoofdcode');

CREATE TEMPORARY TABLE habitat_doel (
    soort_id INT NOT NULL,
    habitattype_id INT NOT NULL,
    PRIMARY KEY (soort_id, habitattype_id)
);
START TRANSACTION;
INSERT INTO habitat_doel
SELECT p.soort_id, h.id
FROM habitat_proposal p
JOIN soorten s ON s.id = p.soort_id AND s.euring_code = p.euring_code
JOIN taxa_bronkoppeling b ON b.koppeling_id = s.taxon_bronkoppeling_id
  AND b.taxon_id = p.taxon_id AND b.koppelstatus IN ('bevestigd','kandidaat')
JOIN taxa t ON t.taxon_id = b.taxon_id
JOIN habitattypen h ON h.habitat_code = p.habitat_code;
INSERT INTO habitat_controle SELECT COUNT(*) = 57 FROM habitat_doel;
INSERT INTO habitat_controle
SELECT COUNT(*) = 0
FROM habitat_doel d
JOIN soorten_habitattypen h USING (soort_id, habitattype_id)
WHERE h.koppelingsterkte <> 'zwak';

INSERT INTO soorten_habitattypen (soort_id, habitattype_id, koppelingsterkte)
SELECT d.soort_id, d.habitattype_id, 'zwak'
FROM habitat_doel d
LEFT JOIN soorten_habitattypen h USING (soort_id, habitattype_id)
WHERE h.id IS NULL
ORDER BY d.soort_id, d.habitattype_id;
SELECT ROW_COUNT() AS ingevoegd;

INSERT INTO habitat_controle
SELECT COUNT(*) = 57 FROM habitat_doel d
JOIN soorten_habitattypen h USING (soort_id, habitattype_id)
WHERE h.koppelingsterkte = 'zwak';
COMMIT;
DO RELEASE_LOCK('import_meijendel_soorten_habitattypen');
