# 03 — Backup & Restore

## Automatisches Backup
- `fieldbook-backup.timer` läuft täglich um 03:00 Uhr (systemd, `Persistent=true`).
- `fieldbook-backup.service` (oneshot) ruft `scripts/backup.py` auf — ein Online-Backup über die
  SQLite-Backup-API (WAL-sicher) nach `/var/backups/fieldbook/fieldbook-YYYY-MM-DD.db`.
- Aufbewahrung: 30 Tage (ältere Dateien werden automatisch entfernt).

## Manuelles Backup
```bash
ssh root@10.9.11.35 'systemctl start fieldbook-backup.service'
# oder direkt:
ssh root@10.9.11.35 'su -s /bin/bash fieldbook -c "/var/www/fieldbook/.venv/bin/python /var/www/fieldbook/scripts/backup.py --source /var/www/fieldbook/fieldbook.db --dest-dir /var/backups/fieldbook"'
```

## Restore
```bash
# 1) Optional vorher ein aktuelles Backup anlegen (siehe oben).
# 2) Dienst stoppen:
ssh root@10.9.11.35 'systemctl stop fieldbook'
# 3) Sicherung zurückspielen:
ssh root@10.9.11.35 'cp /var/backups/fieldbook/fieldbook-YYYY-MM-DD.db /var/www/fieldbook/fieldbook.db && chown fieldbook:fieldbook /var/www/fieldbook/fieldbook.db'
# 4) Dienst starten:
ssh root@10.9.11.35 'systemctl start fieldbook'
```

Hinweis: `YYYY-MM-DD` durch das gewünschte Backup-Datum ersetzen.
