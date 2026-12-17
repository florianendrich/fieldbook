# 00 — Concept (Fußballfeld-Buchungssystem / "fieldbook")

> Status: ✅ approved — decisions logged in `02-open-questions.md`
> Source: task brief + nanoCRM reference + .35 VM inspection + user decisions

## Purpose
Replace Excel-based soccer field bookings with a web app. Separate from nanoCRM:
own database, own users, no data import, no integration. **Generic** — resources (fields,
halls, …) are add/remove entities, so the tool can host any club, not just one.

## Reference stack (from nanoCRM)
- Python 3.13, Flask 3.1, SQLAlchemy 2.0 (`Mapped`/`mapped_column`), SQLite, gunicorn,
  python-dotenv
- Alembic migrations, Flask-Login + Werkzeug hashing, Flask-WTF (CSRF)
- Layered: `webserver/` (view) → `controller/` → `service/` → `database/models/`
  (strict one-way deps, `session` injected into services, `ServiceError` hierarchy)
- Server-rendered HTML with a self-contained CSS design system (`webserver/static/css/app.css` —
  no framework, no CDN, no build step, no JS dependency), German UI, flash-toasts,
  `docs/` numbered markdown
- pytest (throwaway SQLite), Ruff (line-length 100), `pyproject.toml` for both
- systemd + gunicorn as dedicated user (not root), `.env` per env, rsync deploy
- Git: branch `ai` accumulates, `main` = reviewed baseline

## Holidays: library is NOT enough — API needed
- `holidays` Python library covers public holidays (incl. `DE-BY`) but **not school holidays**.
- **OpenHolidays API** (`openholidaysapi.org`) covers **both** public + school holidays, per
  state, in German, free, no API key. Verified working.
- **Decision: OpenHolidays API for both**, cached in a local `holidays` table. App reads only
  from cache; CLI/refresh (+ optional cron) keeps it fresh. Source down → app still works.

## .35 VM state (10.9.11.35 "fieldbook")
- Debian 13 (Trixie), Python 3.13.5, **715 MB RAM**, 39 GB disk (rebuilt 2026-12-17).
- `/var/www/fieldbook` is the app root; nginx has no active sites.
- DNS via `dhcpcd` (`/etc/resolv.conf` → `nameserver 8.8.8.8`).

## Seed / demo data
Dev/demo seed uses **FV Thüngersheim**: club name "FV Thüngersheim", `color_primary=#15803d`,
`color_secondary=#22c55e` (green). Real deployments override these in settings.

## Data model

### resources
Fields and (later) halls/changing rooms — generic, add/remove via admin.
- `id`, `name`, `kind` (`field` | `hall`, default `field`), `size` (free text, e.g. "105 × 68 m"),
  `divisions` (`quarters` | `halves` | `none`, default `quarters`), `active`, `sort_order`
- `divisions` controls how the resource is split on the day view and which area masks are valid:
  `quarters` = 4 lanes (any subset of Q1-Q4), `halves` = 2 lanes (H1, H2, or both = whole),
  `none` = 1 lane (whole field only).

### booking_types
Admin-editable; each type has a name + color. A type can be a **block type** (`is_block`).
Blocks are otherwise ordinary bookings, so "Sperrung" is just a colored booking that hard-blocks
overlaps through the normal conflict rule — no separate block logic.
- `id`, `name`, `color`, `is_block` (bool)
- Seed: Training, Externes Training, Spiel, Externes Spiel (normal) + Sperrung (block type).
  Admin renames/adds/colors freely (e.g. weather = red, maintenance = grey as separate types).

### bookers  (NEW — replaces free-text contact)
The entity that books the field: an internal squad, an external club, or "other". Optional on a
booking, but recommended for filterability.
- `id`, `name` (unique), `kind` (`team` | `club` | `other`, default `team`), `size` (nullable int,
  team/group size), `notes`, `active`

### contacts  (NEW — reusable)
Contact persons, reusable across bookers (a trainer can be contact for several teams).
- `id`, `name`, `phone` (nullable), `email` (nullable), `notes`
- Junction `booker_contacts` (many-to-many): a booker has multiple contacts; a contact can
  belong to many bookers.
- Junction `booking_contacts` (many-to-many): a booking has multiple contacts.
- Junction `booking_series_contacts` (many-to-many): a booking series has multiple contacts.

### bookings
- `resource_id`, `areas_mask` (int), `date` (Date), `start_time`/`end_time` (Time, naive
  wall-clock), `type_id` (required; a block type ⇒ the booking is a block)
- `booker_id` (nullable) — when set, the booking **links live** to the booker: `title` → booker
  name, `size` → booker size, `contacts` → booker contacts. The booking's own title/size/contacts
  are cleared and only used when there is **no** booker.
- `title` (optional free-text label, manual fallback only), `size` (nullable int, "Personen"),
  `contacts` (many-to-many via `booking_contacts`, manual fallback only)
- `internal_note`, `public_note`, `show_public` (**default true** — see public/private section)
- `series_id` (nullable FK), `recurrence_status` (`active|edited|cancelled`)
- **Required fields: only resource, date, start/end time, area, type.** Everything else optional.
  Contacts are picked from the reusable `contacts` entity (never free-floating strings). A booking
  with no booker may still be created with a `title`, `size` and/or `contacts`.

### booking_series
Recurrence template.
- `resource_id`, `areas_mask`, `type_id`, `weekday` (single, e.g. Tuesday),
  `start_date`, `end_date` (until), `start_time`, `end_time`,
  `interval` (**1 = weekly, 2 = bi-weekly, 3, 4**; default 1),
  `title`, `booker_id`, `contacts` (many-to-many via `booking_series_contacts`), `size`,
  `internal_note`, `public_note`, `show_public` (default true), `skip_holidays` (default true)
- Same booker link rule as bookings: with a booker, title/size/contacts are read live; without a
  booker they are stored on the series and copied onto each materialized occurrence.

### holidays (cache)
- `date`, `name`, `kind` (`public|school`), `region`

### settings (singleton)
- `grid_minutes` (default 15), `region` (default `DE-BY`),
  `club_name`, `color_primary`, `color_secondary` (hex; drive theme + print header).
  Logo upload deferred (not step 1).
- **Public visibility (configurable)**: `public_show_booker` (true), `public_show_contact_name`
  (true), `public_show_contact_phone` (false), `public_show_contact_email` (false),
  `public_show_size` (false; labeled "Personen"). `internal_note` is **always** private;
  `public_note` is always public (its purpose). Booking contacts are only shown on the internal
  print sheet (comma-separated names + phones), never on the public views.

### users
- `email`, `password_hash` (identical to nanoCRM). Every logged-in user is admin; no roles.

## Areas & conflict detection (the core rule)
Areas are a **bitmask over the 4 quarters**:
- `Q1=1, Q2=2, Q3=4, Q4=8` · Whole = `15` · Half 1 = `3` (Q1+Q2) · Half 2 = `12` (Q3+Q4)
- Mixing = bitwise OR, e.g. Half 2 + Q1 = `12|1 = 13`

A resource's `divisions` setting restricts which masks are valid (see resources above), and
maps the mask onto visual **lanes** on the day view (quarters=4, halves=2, none=1).

**Conflict** iff (same resource) AND (same date) AND (times overlap) AND
(`mask_a & mask_b != 0`). Pure function, exhaustively unit-tested. Overlap is enforced in the
service layer (SQLite has no exclusion constraints). **Blocks are just bookings**, so the same
rule makes a "Sperrung" a hard blocker — no separate block path. Times are stored **naive
wall-clock Europe/Berlin** — no UTC conversion, so DST is naturally handled (we compare local
clock order, never compute durations). Bookings never cross midnight.

## Recurring bookings
**Materialized occurrences**: creating a series generates one `booking` row per occurrence
(each matching weekday at `interval` 1–4, skipping **public** holidays unless overridden; school
holidays are flagged as "Ferien" but **not** skipped). Per-occurrence
edit/cancel is trivial; each occurrence is conflict-checked individually. Cancel → `recurrence_status=cancelled`
(frees the area); edit → `edited`. **Skip a single occurrence** = cancel just that one (e.g.
"Monday 18:00, but not tomorrow"). The save flow has a **preview step** listing every occurrence,
flagging public holidays-to-skip, school holidays ("Ferien") and conflicts before anything is
written. Multi-day schedules (Di+Do)
= create two series.

## Pages
- **Public (no login)**: day view (scheduler grid: vertical time raster with hour lines + labels
  and `grid_minutes` minor ticks; each resource is a card split into area lanes per its
  `divisions`; bookings as colored blocks) + week view + month view. Click a block for detail
  (time, field, area, type + color, booker name, public note — only if `show_public`).
  **Public filter**: by booker and/or type and/or date (reduced field set).
- **Private (login)**: same day/week/month views with admin affordances — blocks link to the
  edit form, private bookings are visible (lock icon + dashed border), day view shows a hover
  "+" to create a booking at the clicked time (90 min default, whole field), and week/month show
  a "+" per day. Plus booking CRUD (single + series with preview), resource CRUD, type CRUD,
  booker/contact CRUD, block management, settings, holiday cache refresh, print export.
  **Private filter**: booker, contact, type, date range, status.
- **Public visibility** (server-side guarantee, incl. exports) is **configurable** via the
  settings toggles above. `internal_note` is always private; `public_note` always public.
  Defaults: time, resource, area, type (name + color), `title`, booker name are public;
  contact details and `Personen` stay private until enabled.

## Print / PDF export
Browser print-to-PDF (HTML + print CSS), "Öffentliche Version" + "Interne Version". Output should
support a tabular / roster ("spreadsheet-style") layout for printing & hanging up (could be
printed daily). CSV/Excel download = backlog (not step 1). WeasyPrint = optional, later.

## i18n & timezone
Flask-Babel, German default + English, language switcher. Timezone fixed to `Europe/Berlin`
for "today"/"now" lookups only.

## Changing rooms (future — concept only, not step 1)
Keep `Resource` generic (`kind` + `size`); the `areas_mask` concept generalizes (bits become
"rooms" for a hall/changing-rooms resource). Later: a new `kind=changing_room` resource, or an
optional secondary resource on a booking. The model does not block this.

## Deployment
- `.35` VM, venv + gunicorn + systemd, dedicated user `fieldbook`, bind `0.0.0.0:5000`
  (private IP). **Single prod instance only** (715 MB RAM — no dev instance on the VM; dev/test
  runs on a laptop via `flask run --reload`). `ProxyFix` enabled;
  `SESSION_COOKIE_SECURE`/`HTTPONLY`/`SameSite=Lax`; CSRF via Flask-WTF. Public proxy config
  deferred — going public is a later, explicit step.
- Daily backup: systemd timer copies the SQLite DB (WAL checkpoint) to `/var/backups/fieldbook/`,
  keep ~30 days; restore documented.
- Git repo at `~/fieldbook`, branch `ai`, numbered `docs/`.

## Login approach — reuse nanoCRM, with hardening (because this app goes public)
Reuse Flask-Login + Werkzeug. Apply fixes from nanoCRM's own `security-review.md`:
- `SESSION_COOKIE_SECURE` env-driven (on in prod)
- Open-redirect fix in login `next` handling
- `load_user` try/except on non-numeric id
- Password minimum length
- Login rate limiting / lockout
- `ProxyFix` for reverse-proxy headers
