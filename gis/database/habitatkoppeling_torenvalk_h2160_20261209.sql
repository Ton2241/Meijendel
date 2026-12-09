-- Besluit Ton, 9 december 2026: Torenvalk–H2160, zwak.
-- Vier BMP-jachtregistraties in 2010, 2012 en 2014 op vlakken met uitsluitend H2160
-- in de NDVH T0-kaart, veldjaar 2011. De registratie uit 2014 bevat een prooivangst.
-- Definitietabel habitattypen 2014, blad definiëring habitattypen, rijen 146–151.
-- Bestaande taxonroute: Darwin Core taxonID en TDWG TCS TaxonConcept,
-- getoetst op 9 december 2026. Zie https://dwc.tdwg.org/terms/#dwc:taxonID
-- en https://tcs.tdwg.org/terms/. Geen nieuw taxonconcept of waarneming.
-- Uitvoeren met de batchclient zonder --force.

CREATE TEMPORARY TABLE torenvalk_habitat_controle (
    akkoord TINYINT NOT NULL CHECK (akkoord = 1)
);
INSERT INTO torenvalk_habitat_controle
VALUES (DATABASE() = 'meijendel' AND GET_LOCK('import_meijendel_soorten_habitattypen', 10) = 1);
START TRANSACTION;

INSERT INTO torenvalk_habitat_controle
SELECT COUNT(*) = 1
FROM soorten s
JOIN taxa_bronkoppeling b ON b.koppeling_id = s.taxon_bronkoppeling_id
JOIN taxa t ON t.taxon_id = b.taxon_id
JOIN habitattypen h ON h.id = 5 AND h.habitat_code = 'H2160'
WHERE s.id = 64 AND s.euring_code = 3040 AND s.soort_naam = 'Torenvalk'
  AND t.taxon_id = 320 AND b.koppelstatus IN ('bevestigd','kandidaat');

INSERT INTO soorten_habitattypen (soort_id, habitattype_id, koppelingsterkte)
SELECT 64, 5, 'zwak'
WHERE NOT EXISTS (
    SELECT 1 FROM soorten_habitattypen WHERE soort_id = 64 AND habitattype_id = 5
);
SELECT ROW_COUNT() AS ingevoegd;

INSERT INTO torenvalk_habitat_controle
SELECT COUNT(*) = 1 FROM soorten_habitattypen
WHERE soort_id = 64 AND habitattype_id = 5 AND koppelingsterkte = 'zwak';
COMMIT;
DO RELEASE_LOCK('import_meijendel_soorten_habitattypen');
