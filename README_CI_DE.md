# ATWI Forensics: CI für Windows 11-kompatible und Linux-Systeme

## Einrichtung
1. Dieses Verzeichnis als Inhalt des GitHub-Repositories einchecken.
2. GitHub Actions unter **Actions** aktivieren.
3. Workflow: `.github/workflows/ci-windows-linux.yml`.
4. Push auf `main`/`develop`, Pull Request oder manueller Start führt beide Plattform-Jobs aus.

## Prüfungen
- Windows Server 2022 GitHub Runner (nicht Windows 11 Desktop) und Ubuntu 24.04.
- Rust: Formatierung, Clippy, Unit-Tests, Release-Build.
- Python: Syntax, Unittests, Qt-Offscreen-Smoke-Test.
- Rust/Qt-Transport: echter Rust-Prozess, lokale Verbindung, Fallanlage und unbekannte API-Operation.
- Unsigned QA-Bundle als GitHub Actions Artifact.

## Wichtige Grenzen
- Das QA-Bundle ist **kein eigenständiger Installer** und benötigt PySide6/Python für Qt.
- Windows Server 2022 Runner ersetzt **keinen Windows-11-Praxistest**.
- Qt-Offscreen ersetzt keine interaktive GUI-, DPI- oder Accessibility-Prüfung.
- Keine Signierung, kein Penetrationstest, keine echte Geräteforensik.
- Keine kommerzielle Freigabe. Die bestehende Rust-Speicherung ist unverschlüsselt.
- Die Rust-Toolchain und PySide6 waren in der Erstellungsumgebung nicht installiert; vollständiger Workflow muss erstmals auf GitHub Actions ausgeführt werden.
- Cargo.lock ist für reproduzierbare `--locked`-Builds erforderlich. Das Paket enthält keinen generierten Cargo.lock, da Cargo hier nicht verfügbar war. Der Workflow erzeugt bei fehlendem Cargo.lock einmalig eine Lockdatei. Für reproduzierbare Folge-Builds lokal `cd core && cargo generate-lockfile` ausführen und Cargo.lock committen.

## Empfohlene Ergänzungen vor Release
- Self-hosted Windows-11-Runner und weitere Linux-Distribution.
- GitHub Actions SHA-Pinning und Dependency-Review.
- Security-Scanning, SBOM, Fuzzing, SAST und signierte Builds.
- End-to-End-Tests mit Betriebssystem-ACLs und geschützten IPC-Mechanismen.
- Testberichte, die für jede Freigabe nachvollziehbar archiviert werden.
