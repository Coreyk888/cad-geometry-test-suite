# CAD Geometry Test Suite

[English](README.md) · [日本語](README.ja.md)

Diese Sammlung enthält 50 CAD-Testdateien für die Lehre sowie für Import- und Regressionstests: 24 DXF-, 15 STEP- und 11 JWW/JWC-Dateien. Im [Manifest](fixtures/manifest.json) stehen zu jeder Datei die Sollwerte, Einheiten, Toleranzen, Herleitung, Herkunft und SHA-256-Prüfsumme.

| Format | Typische Prüffälle |
| --- | --- |
| [DXF herunterladen](https://github.com/Coreyk888/cad-geometry-test-suite/releases/download/v0.2.0/cad-geometry-dxf-v0.2.0.zip) | Geschlossene Konturen, Anschlusstoleranzen, Blocktransformationen, Modell- und Papierbereich, CP1252 |
| [STEP herunterladen](https://github.com/Coreyk888/cad-geometry-test-suite/releases/download/v0.2.0/cad-geometry-step-v0.2.0.zip) | AP203, AP214, AP242, Zoll-Einheiten, positionierte Baugruppen und Drahtgeometrie |
| [JWW/JWC herunterladen](https://github.com/Coreyk888/cad-geometry-test-suite/releases/download/v0.2.0/cad-geometry-jww-jwc-v0.2.0.zip) | Japanische Beschriftungen, Ebenengruppen, gemischte Maßstäbe und ein älteres JWC-Profil |

Zum Einstieg eignet sich [dieses DXF-Langloch](docs/previews/dxf-slot.png). Sein Umfang beträgt 100 + 20π mm: zwei gerade Strecken von je 50 mm und zwei Halbkreise mit Radius 10 mm. Auch absichtlich beschädigte Dateien sind enthalten. Das Manifest dokumentiert das jeweils erwartete Verhalten.

Die [englische Anleitung](README.md#run-the-checks) enthält die Befehle für Python und Node.js. DXF-Kurven werden stellenweise numerisch abgetastet. Der STEP-Export und der Prüflauf verwenden OCCT. Die JWW/JWC-Tests decken ausgewählte Datenstrukturen und Zeichenkodierungen ab. Die Eignung einer Zeichnung für eine konkrete Maschine ist separat zu prüfen.

Der Quellcode und die selbst erzeugten Dateien stehen unter der [MIT-Lizenz](LICENSE). Für die zusätzliche JWC-Datei gilt der [MIT-Lizenzhinweis des ezjww-Projekts](THIRD_PARTY_NOTICES.md). Die Sammlung wird von OnlineCADTools gepflegt. Bitte bei Verwendung die konkrete [Version zitieren](CITATION.cff).
