# 02 — Decisions (resolved)

> Status: ✅ all answered — decisions below are authoritative; update here if anything changes.

## 1. Name
- Repo/folder: `fieldbook`.
- Display name: **configurable** `"<club_name> – Fußballfeld-Buchung"` (club name from settings).
- Club colors are **configurable** (primary + secondary hex) and drive theme + print header.
- **Generic tool** — resources are add/remove entities; not hardcoded to one club.

## 2. Instances
- **Single system, prod only** on `:5000` (715 MB RAM). No dev instance on the VM.
- Dev/testing runs ad-hoc on a laptop (`flask run --reload`).

## 3. PDF / export
- **Browser print-to-PDF** now (HTML + print CSS). WeasyPrint later, optional.
- Output is mostly tabular / "spreadsheet-style" (roster for printing & hanging up, could be daily).
- CSV/Excel download = **backlog, not step 1**.

## 4. Frontend
- **Self-contained hand-written CSS** (`webserver/static/css/app.css`) — no framework, no CDN,
  no build step, no JS dependency. A small design system (CSS variables, sticky header, cards,
  buttons, tables, forms, day/week/month calendar views) with responsive breakpoints.
- Brand colors (`color_primary` / `color_secondary`) are injected as CSS variables from settings
  and drive the whole theme (header, buttons, focus rings); change them in Admin → Einstellungen.
- Supersedes the earlier "self-hosted Bootstrap 5" note — plain CSS was chosen to keep the
  rsync-only deploy (no asset pipeline).

## 5. Recurring
- **Single weekday per series**; Di+Do = two series.
- `interval` 1–4 (weekly, bi-weekly, every 3rd/4th week). No monthly patterns needed.
- **Skip single occurrences** required → per-occurrence cancel (materialized model handles it).

## 6. Bookers & contacts
- Entity is called **`booker`** (not "team"): internal squad / external club / other — one shared
  entity, with `kind` field. Teams are bookers.
- A booking can exist **without** a booker. With a booker, the booking **links live** to it
  (`title` → booker name, `size`/"Personen" → booker size, `contacts` → booker contacts); without
  a booker those fields are entered manually on the booking.
- **`contacts` is its own reusable entity** (name + phone + email), many-to-many with bookers,
  bookings and booking series.
- **Size** lives on `booker`; read live onto the booking when a booker is selected (shown as
  "Personen").
- **Filtering** by booker/team or person: available **both** public and private, but public filter
  offers a reduced field set (booker/type/date — no contact phone).

## 7. Assumptions
- **No cross-midnight** bookings; split into two bookings if ever needed.
- **Views**: day + week + month (month = stacked day views). No separate interactive month view.
- **Blocks ("Sperrung")**: a booking whose type has `is_block`; hard blocker (conflicts like any
  booking). **Publicly viewable by default** — `show_public` defaults to **true** for all bookings.
- Blocked times are part of the same model (block types, color-coded by reason via types).

## 8. Resource divisions (added after plan)
- Each resource has a `divisions` setting: **quarters** (4 lanes, any subset of Q1-Q4),
  **halves** (2 lanes: H1, H2, or both = whole), or **none** (whole field only).
- The area bitmask is unchanged; `divisions` restricts which masks are valid and how many visual
  lanes the day view renders.
- Area selection in the booking/series forms is a **checkbox picker** (with quick-select buttons
  for whole/halves) instead of a shift-click multi-select.

## 9. Shared calendar + admin affordances (added after plan)
- **One view for all**: day/week/month are shared between public and admin. Admins get extra
  affordances on the same pages rather than a separate admin calendar (no separate
  `/admin/bookings` list — the nav links straight to the day view).
- Day view is a **scheduler grid**: vertical time raster (hour gridlines + a time gutter with
  hour labels, `grid_minutes` minor ticks; 1px = 1 minute), resources as cards, area lanes per
  `divisions`.
- Admins see private bookings (lock icon + dashed border); their blocks link to the edit form and
  show time range, type, booker and title.
- **"+" create**: day view hover shows a full-width insert line with a centered "+" over the
  largest free area at the hovered time slot (90 min default, whole field); week/month show a
  "+" per day.
- Deleting a **series occurrence** skips it (recurrence_status=cancelled) instead of hard-deleting
  the row; standalone bookings still hard-delete.
- Week/month remain **pill-based** (no time axis) for now; a per-resource column split is deferred.

## Judgment calls made (verify)
- `bookings.show_public` default **`true`** (public-by-default). ✅ confirmed.
- `title` optional. With a booker the booking links live to it (title→booker name, size→booker
  size, contacts→booker contacts); without a booker title/size/contacts are manual. ✅ confirmed.
- Public visibility **configurable** via settings toggles (booker, contact name, phone, email,
  Personen). `internal_note` always private, `public_note` always public. Booking contacts are
  internal-only (print). ✅ confirmed.
- `booker.kind` = `team` | `club` | `other` (default `team`). ✅ confirmed.
- Series `skip_holidays` skips **public** holidays only; school holidays are flagged "Ferien" but
  not skipped. ✅ confirmed.
- Seed booking types: Training, Externes Training, Spiel, Externes Spiel + Sperrung (block).
- **Seed/demo data**: FV Thüngersheim — club name "FV Thüngersheim", colors `#15803d` /
  `#22c55e` (green).
