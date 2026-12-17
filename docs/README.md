# fieldbook — Fußballfeld-Buchungssystem

Docs for the soccer field booking system (replaces Excel). Separate from nanoCRM: own DB,
own users, no integration.

## Status
✅ All 11 plan steps implemented, tested (113 pytest tests, ruff clean), and deployed to
`10.9.11.35` (single prod instance, gunicorn + systemd). Beyond the original plan: resource
`divisions` (quarters/halves/none), checkbox area picker, day view as a real scheduler grid
(time gutter + area lanes + hover "+" insert), admin affordances on the shared calendar views,
searchable contact multi-select, bookings/series link title/Personen/contacts live from a booker,
and public-vs-school holiday distinction in the series preview.

## Quick start
- **Public day view**: `http://10.9.11.35:5000/` (also `/week/<date>`, `/month/<YYYY-MM>`)
- **Admin**: `http://10.9.11.35:5000/admin` (login required)
- **Print**: `/print/<date>` (Öffentliche Version) · `/admin/print/<date>` (Interne Version)
- **Health**: `/health`
- **Holiday cache**: `su -s /bin/bash fieldbook -c "cd /var/www/fieldbook && .venv/bin/flask --app wsgi refresh-holidays"`
- **Demo data**: `PYTHONPATH=/var/www/fieldbook .venv/bin/python scripts/seed_demo.py`

## Docs
- `00-concept.md` — full concept (stack, data model, areas/conflict, holidays, deployment)
- `01-plan.md` — step plan (all steps implemented)
- `02-open-questions.md` — resolved decisions log
- `03-backup-restore.md` — backup & restore walkthrough

## Deploy / update
See `~/ai-archive/infrastructure/servers/10.9.11.35-fieldbook/index.md` for the rsync deploy
flow, systemd units, and server layout.
