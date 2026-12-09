# ATWI Forensics: Erster CI-Lauf und sichere Release-Vorbereitung

## A. Repository vorbereiten
1. Ein **privates** GitHub-Repository anlegen. Noch keine realen Ermittlungsdaten hochladen.
2. Alle Dateien einschließlich `.github/workflows/` in das Repository übernehmen.
3. Rust lokal installieren und im Verzeichnis `core` einmal `cargo generate-lockfile` ausführen. Die entstandene `Cargo.lock` **committen**.
4. Unter GitHub **Settings > Actions > General** die Ausführung von Actions erlauben; die minimal nötigen Berechtigungen verwenden.
5. Unter **Settings > Branches/Rulesets** für `main` Pull-Request-Reviews und erfolgreiche Checks verlangen.

## B. Ersten CI-Lauf starten
1. Änderungen in Branch `develop` pushen oder einen Pull Request öffnen.
2. Unter **Actions** den Workflow `ATWI Secure Core CI` öffnen und den Windows- und Ubuntu-Job prüfen.
3. Den Workflow `ATWI Security and SBOM` öffnen. Dort Rust-/Python-Abhängigkeitsprüfungen und die SPDX-SBOM kontrollieren.
4. Bei Fehlern die **erste fehlgeschlagene Prüfung** öffnen, Logs sichern, Ursache beheben und erneut pushen.
5. Nach Erfolg unter **Artifacts** die unsignierten QA-Bundles und die SBOM herunterladen.

## C. Was ein grüner Workflow bedeutet
- Rust-Formatierung, Clippy, Unit-Tests, Build, Qt-Offscreen und lokale API-Integration liefen auf GitHub-Runnern.
- Sicherheitsprüfungen fanden keine nach ihren Regeln blockierenden Befunde.
- **Nicht**: Windows-11-Desktopvalidierung, Penetrationstest, Zertifizierung oder Verkaufsfreigabe.

## D. Sicherheitschecks
- `cargo audit`: Rust-Abhängigkeiten; bei Warnungen wird blockiert.
- `pip-audit`: Python-Abhängigkeiten; bei gefundenen Schwachstellen wird blockiert.
- `bandit`: Python-Code, Schweregrad mittel/hoch; Findings werden als JSON archiviert.
- `anchore/sbom-action`: SPDX-JSON-SBOM der Quellcode-Umgebung.
- Dependency Review: prüft neue Abhängigkeiten bei Pull Requests; bei privaten Repositories können GitHub-Sicherheitsfunktionen bzw. Lizenzen erforderlich sein.

## E. Signierte Builds vorbereiten (noch nicht aktiviert)
1. Repository-Environment `production-signing` mit **verpflichtenden Reviewern** anlegen.
2. Ein vertrauenswürdiges Windows-Code-Signing-Zertifikat beschaffen und in einem geschützten Signierdienst/Zertifikatsspeicher bereitstellen. Secret `WINDOWS_CERT_THUMBPRINT` muss auf ein dort vorhandenes Zertifikat zeigen. **Keinen privaten Schlüssel im Repository ablegen.**
3. Für Linux ein dediziertes GPG-Release-Signaturpaar einrichten. Die Beispielpipeline erwartet `LINUX_GPG_PRIVATE_KEY_B64` und `LINUX_GPG_KEY_FINGERPRINT` als Secrets. Für produktiven Einsatz besser HSM/KMS oder isolierte Signing-Runner einsetzen.
4. Für den Signierlauf sind alle Freigaben **außer den Signaturnachweisen** erforderlich. Nach erfolgreicher Signierung müssen auch die beiden Signaturprüfungen nachgetragen und die finale Release-Prüfung ausgeführt werden. Erst nach realer Prüfung die Vorlage `release-evidence.template.json` zu `release-evidence.json` kopieren und jede Prüfung mit `PASS` **und echtem Nachweis** dokumentieren.
5. Den Workflow `ATWI Signed Release Candidate` manuell starten. Er verweigert ohne vollständige Freigaben die Signierung.
6. Windows Authenticode-Signatur mit `signtool verify`, Linux GPG-Signatur mit `gpg --verify` prüfen.

## F. Release-Gates
Pflichtnachweise: Windows-/Linux-CI, Security-Scan, SBOM-Review, Windows-/Linux-Signierung, manuelle Windows-11-/Linux-Tests, Penetrationstest, forensische Validierung und Rechtsprüfung.
`python scripts/release_gate.py --evidence release-evidence.template.json` liefert bewusst **NO-GO**.

## G. Bekannte Einschränkungen
- Der Workflow ist als Vorlage implementiert, aber noch nicht auf GitHub ausgeführt.
- Rust und Qt konnten in der Erstellungsumgebung nicht vollständig kompiliert/getestet werden.
- `cargo fmt`/`clippy` können Fehler im bestehenden Rust-Prototyp offenlegen.
- Der Release-Workflow signiert **Rust-Binärdateien**, nicht die gesamte Qt-Desktop-App oder einen MSI/DEB-Installer.
- Eine GitHub-Provenance-Attestierung ist noch nicht aktiviert; GitHub stellt dafür `actions/attest` bereit. Bei privaten Repositories hängen Verfügbarkeit und Berechtigungen vom GitHub-Plan ab.
- Vor Produktion GitHub Actions auf Commit-SHAs pinnen, Signaturdienste härten, SBOM des **fertigen Distributionspakets** erstellen und unabhängige Sicherheitsprüfungen durchführen.
