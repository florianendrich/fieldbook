# 01 — Plan

> Status: ✅ approved
> Rule: after each step, STOP, report what was done + how to test, wait for review.

## Steps (each testable)

1. **Foundation** — repo, deps, `config.py`/`.env`, Ruff/pytest config, Alembic, empty Flask app
   with `ProxyFix` + secure cookies, health route.
   *Test: app boots, `ruff check` clean, `pytest` runs.*

2. **Fix DNS + deploy skeleton** — resolv.conf fix, venv, gunicorn+systemd unit (single prod
   instance, `:5000`), `fieldbook` user, backup timer (empty DB).
   *Test: service runs, backup file appears.*

3. **Data model + migrations** — all models (resources, booking_types, bookers, contacts,
   booker_contacts, bookings, booking_series, holidays, settings, users).
   *Test: `alembic upgrade head`, `alembic check` clean.*

4. **Area + conflict logic** — pure functions + service, with thorough tests (all area combos,
   time overlaps, same-resource-only, mixed areas, blocks-as-bookings).
   *Test: pytest conflict suite green.*

5. **Auth** — login/logout, create-admin CLI, hardened per security review.
   *Test: login flow, unauthenticated redirect, CSRF.*

6. **Resources, booking types, bookers + contacts, settings** — admin CRUD (incl. club name +
   colors in settings).
   *Test: create/edit field, type (color + is_block), booker with contacts, set grid/region/colors.*

7. **Single bookings + blocks** — create/edit/delete with conflict validation, title/booker/
   contact/size (pre-filled), `show_public` default true, mobile-first day view.
   *Test: create booking, reject overlap; a block type hard-blocks.*

8. **Recurring bookings** — series form with preview (holidays + conflicts), `interval` 1–4,
   materialize, per-occurrence edit/cancel/skip.
   *Test: create weekly + bi-weekly series, skip one occurrence.*

9. **Public/private separation + i18n** — public day/week/month views, detail, public filter
   (booker/type/date), language switcher, guarantee no leak (phone/email/internal-note/size).
   *Test: public page shows only allowed fields.*

10. **Holidays** — API fetch + cache + region setting + refresh CLI.
    *Test: cache populated, offline works.*

11. **Print export + polish** — public/internal print views (grid + tabular roster), docs, final
    backup/restore walkthrough.
    *Test: both layouts render with correct labels.*
