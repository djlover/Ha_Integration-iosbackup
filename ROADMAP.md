# iOS Backup for Home Assistant

Independent integration for razeencheng/iosbackup, initially targeting v1.6.0.

## v0.1.0 — Core
- UI configuration, authenticated HTTP/HTTPS status polling, dynamic Apple device discovery, native sensors, availability, Italian and English translations, HACS packaging and tests.
- Validate against a real Home Assistant installation before release.

## v0.2.0 — Management
- Verify upstream API contracts before implementing start/cancel backup, integrity checks, refresh, progress, history and scheduling where supported.
- Native actions, events, notification blueprints and redacted diagnostics.

## v1.0.0 — Dashboard
- Ready-to-import responsive native Lovelace dashboard for multiple devices, status, controls, history and web console link.
- Documentation, automated tests, Hassfest and HACS validation; prepare catalog submission.

## Scope
No NAS power management, Wake-on-LAN or vendor-specific NAS dependencies. No personal device identifiers, addresses or credentials in the repository.
