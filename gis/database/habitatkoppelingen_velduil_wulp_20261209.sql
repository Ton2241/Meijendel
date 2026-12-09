-- Besluit Ton, 9 december 2026: sterke hoofdcodes H2130 en H2190.
-- Afgeleid van Velduil–H2130B (K) en Wulp–H2190C (Cab) in de landelijke profielen.
-- https://www.natura2000.nl/sites/default/files/profielen/Habitattypen_profielen/Profiel_habitattype_2130.pdf
-- https://www.natura2000.nl/sites/default/files/profielen/Habitattypen_profielen/Profiel_habitattype_2190.pdf
-- Toetsingsbasis op 9 december 2026: dwc:taxonID, tcs:TaxonConcept.
-- https://dwc.tdwg.org/terms/#dwc:taxonID ; https://tcs.tdwg.org/terms/
-- Batchclient zonder --force.

CREATE TEMPORARY TABLE habitat_hoofdcodes_controle (
    akkoord TINYINT NOT NULL CHECK (akkoord = 1)
);
INSERT INTO habitat_hoofdcodes_controle
VALUES (DATABASE() = 'meijendel' AND GET_LOCK('import_meijendel_soorten_habitattypen', 10) = 1);

CREATE TEMPORARY TABLE habitat_hoofdcodes_doel (
    soort_id INT NOT NULL,
    euring_code INT NOT NULL,
    taxon_id BIGINT UNSIGNED NOT NULL,
    hoofdcode VARCHAR(20) NOT NULL,
    subcode VARCHAR(20) NOT NULL,
    PRIMARY KEY (soort_id, hoofdcode)
);
INSERT INTO habitat_hoofdcodes_doel VALUES
    (133, 7680, 375, 'H2130', 'H2130B'),
    (97, 5410, 346, 'H2190', 'H2190C');

START TRANSACTION;
INSERT INTO habitat_hoofdcodes_controle
SELECT COUNT(*) = 2
FROM habitat_hoofdcodes_doel d
JOIN soorten s ON s.id = d.soort_id AND s.euring_code = d.euring_code
JOIN taxa_bronkoppeling b ON b.koppeling_id = s.taxon_bronkoppeling_id
  AND b.taxon_id = d.taxon_id AND b.koppelstatus IN ('bevestigd','kandidaat')
JOIN taxa t ON t.taxon_id = b.taxon_id
JOIN habitattypen sub ON sub.habitat_code = d.subcode
JOIN habitattypen hoofd ON hoofd.habitat_code = d.hoofdcode
JOIN soorten_habitattypen w ON w.soort_id = d.soort_id AND w.habitattype_id = sub.id
WHERE w.koppelingsterkte = 'sterk';

INSERT INTO soorten_habitattypen (soort_id, habitattype_id, koppelingsterkte)
SELECT d.soort_id, h.id, 'sterk'
FROM habitat_hoofdcodes_doel d
JOIN habitattypen h ON h.habitat_code = d.hoofdcode
LEFT JOIN soorten_habitattypen k ON k.soort_id = d.soort_id AND k.habitattype_id = h.id
WHERE k.id IS NULL
ORDER BY h.habitat_code;
SELECT ROW_COUNT();

INSERT INTO habitat_hoofdcodes_controle
SELECT COUNT(*) = 2
FROM habitat_hoofdcodes_doel d
JOIN habitattypen h ON h.habitat_code = d.hoofdcode
JOIN soorten_habitattypen k ON k.soort_id = d.soort_id AND k.habitattype_id = h.id
WHERE k.koppelingsterkte = 'sterk';
COMMIT;
DO RELEASE_LOCK('import_meijendel_soorten_habitattypen');
