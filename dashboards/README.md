# Graphical dashboard (experimental v0.3.0)

1. Update the integration from main and restart Home Assistant.
2. Copy iosbackup-card.js to /config/www/iosbackup-card.js (create www if necessary).
3. In Settings > Dashboards > Resources add /local/iosbackup-card.js?v=0.3.0 as JavaScript module. Enable advanced mode if needed. If www was just created, restart HA.
4. In a dashboard add a manual card with YAML:
   ```yaml
   type: custom:iosbackup-card
   ```
   Alternatively paste iosbackup.yaml in the full dashboard raw editor.
5. Refresh the browser.

The card discovers entities through the HA entity registry, uses the current theme and displays actual upstream progress. It does not connect directly to the backup server. No additional HACS cards required. Registry access may require an administrator. Missing progress is displayed as unavailable. Stop requires confirmation. Browser runtime testing is pending. Backup history and storage totals are not implemented.
