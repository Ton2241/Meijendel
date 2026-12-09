-- Besluit Ton, 9 december 2026. Bron: Meijendel-vogelhabitat-webvalidatie.xlsx.
-- SHA-256 baf8b3e6534b1f0ed3ed42bcc92c0825fdf674c40d4fa84ee25283d56571d880
-- Negen geadviseerde paren: vijf wijzigingen en vier aanvullingen.
-- Krooneend/H3140 en Bosrietzanger/H6430 alleen aanvullen bij afwezigheid.
-- Acht aanvullingen uit Andere codes beschrijven ook habitatgebruik buiten Meijendel.
-- De cataloguscodes zijn classificaties, geen lokale kaartvlakken of gebiedsdoelen.
-- De referentiekoppelingen staan in soorten_habitattypen; soort_habitat blijft landelijke profielen bewaren.
-- TDWG toetsingsbasis 9 december 2026: behoud bronsoort en concept via dwc:taxonID en tcs:TaxonConcept.
-- https://dwc.tdwg.org/terms/#dwc:taxonID ; https://tcs.tdwg.org/terms/
-- Batchclient zonder --force.

CREATE TEMPORARY TABLE habitat_validatie_controle (
    akkoord TINYINT NOT NULL CHECK (akkoord = 1)
);
INSERT INTO habitat_validatie_controle
VALUES (DATABASE() = 'meijendel' AND GET_LOCK('import_meijendel_soorten_habitattypen', 10) = 1);

CREATE TEMPORARY TABLE habitat_validatie_codes (
    code VARCHAR(20) NOT NULL PRIMARY KEY, naam VARCHAR(255) NOT NULL, beschrijving VARCHAR(255) NOT NULL
);
INSERT INTO habitat_validatie_codes VALUES
    ('H1140', 'Slik- en zandplaten', 'Droogvallende getijdenplaten.'),
    ('H1330A', 'Schorren en zilte graslanden (buitendijks)', 'Buitendijkse schorren en zilte graslanden.'),
    ('H2330', 'Zandverstuivingen', 'Open, zandige begroeiingen van binnenlandse stuifduinen.'),
    ('H3150', 'Meren met krabbenscheer en fonteinkruiden', 'Stilstaand, vegetatierijk zoet water met drijvende en ondergedoken waterplanten.'),
    ('H6510B', 'Glanshaver- en vossenstaarthooilanden (grote vossenstaart)', 'Vossenstaarthooilanden in onder meer uiterwaarden en polders.');

CREATE TEMPORARY TABLE habitat_validatie_doel (
    soort_id INT NOT NULL,
    euring_code INT NOT NULL,
    taxon_id BIGINT UNSIGNED NOT NULL,
    code VARCHAR(20) NOT NULL,
    gewenste_sterkte ENUM('sterk','zwak') NOT NULL,
    handeling ENUM('aanpassen','aanvullen') NOT NULL,
    PRIMARY KEY (soort_id,code)
);
INSERT INTO habitat_validatie_doel VALUES
    (82, 4560, 334, 'H1140', 'zwak', 'aanvullen'),
    (80, 4500, 333, 'H1140', 'zwak', 'aanvullen'),
    (108, 5920, 357, 'H1140', 'zwak', 'aanvullen'),
    (29, 1730, 289, 'H1330A', 'sterk', 'aanvullen'),
    (82, 4560, 334, 'H1330A', 'sterk', 'aanvullen'),
    (192, 12740, 427, 'H2160', 'zwak', 'aanpassen'),
    (193, 12750, 428, 'H2160', 'zwak', 'aanpassen'),
    (165, 10840, 402, 'H2160', 'zwak', 'aanpassen'),
    (127, 7240, 370, 'H2160', 'zwak', 'aanvullen'),
    (195, 12770, 430, 'H2160', 'zwak', 'aanpassen'),
    (248, 17170, 479, 'H2180', 'zwak', 'aanvullen'),
    (217, 14870, 449, 'H2180', 'zwak', 'aanpassen'),
    (25, 1661, 285, 'H2190', 'zwak', 'aanvullen'),
    (25, 1661, 285, 'H2190A', 'zwak', 'aanvullen'),
    (154, 10050, 392, 'H2330', 'sterk', 'aanvullen'),
    (41, 1960, 300, 'H3140', 'sterk', 'aanvullen'),
    (120, 6270, 363, 'H3150', 'sterk', 'aanvullen'),
    (187, 12500, 422, 'H6430', 'zwak', 'aanvullen'),
    (76, 4210, 329, 'H6510B', 'zwak', 'aanvullen');

START TRANSACTION;
INSERT INTO habitattypen (habitat_code,habitat_naam,beschrijving)
SELECT d.code,d.naam,d.beschrijving
FROM habitat_validatie_codes d
LEFT JOIN habitattypen h ON h.habitat_code=d.code
WHERE h.id IS NULL
ORDER BY d.code;
SELECT ROW_COUNT() AS cataloguscodes_toegevoegd;

INSERT INTO habitat_validatie_controle
SELECT COUNT(*) = 19
FROM habitat_validatie_doel d
JOIN soorten s ON s.id=d.soort_id AND s.euring_code=d.euring_code
JOIN taxa_bronkoppeling b ON b.koppeling_id=s.taxon_bronkoppeling_id
    AND b.taxon_id=d.taxon_id AND b.koppelstatus IN ('bevestigd','kandidaat')
JOIN taxa t ON t.taxon_id=b.taxon_id
JOIN habitattypen h ON h.habitat_code=d.code
LEFT JOIN soorten_habitattypen k ON k.soort_id=d.soort_id AND k.habitattype_id=h.id
WHERE (d.handeling='aanpassen' AND k.koppelingsterkte IN ('sterk','zwak'))
   OR (d.handeling='aanvullen' AND
       (k.id IS NULL OR CAST(k.koppelingsterkte AS CHAR)=CAST(d.gewenste_sterkte AS CHAR)));

UPDATE soorten_habitattypen k
JOIN habitattypen h ON h.id=k.habitattype_id
JOIN habitat_validatie_doel d ON d.soort_id=k.soort_id AND d.code=h.habitat_code
SET k.koppelingsterkte='zwak'
WHERE d.handeling='aanpassen' AND k.koppelingsterkte='sterk';
SELECT ROW_COUNT() AS aangepaste_koppelingen;

INSERT INTO soorten_habitattypen (soort_id,habitattype_id,koppelingsterkte)
SELECT d.soort_id,h.id,d.gewenste_sterkte
FROM habitat_validatie_doel d
JOIN habitattypen h ON h.habitat_code=d.code
LEFT JOIN soorten_habitattypen k ON k.soort_id=d.soort_id AND k.habitattype_id=h.id
WHERE d.handeling='aanvullen' AND k.id IS NULL
ORDER BY h.id,d.soort_id;
SELECT ROW_COUNT() AS nieuwe_koppelingen;

INSERT INTO habitat_validatie_controle
SELECT COUNT(*) = 19
FROM habitat_validatie_doel d
JOIN habitattypen h ON h.habitat_code=d.code
JOIN soorten_habitattypen k ON k.soort_id=d.soort_id AND k.habitattype_id=h.id
WHERE CAST(k.koppelingsterkte AS CHAR)=CAST(d.gewenste_sterkte AS CHAR);
COMMIT;
DO RELEASE_LOCK('import_meijendel_soorten_habitattypen');
