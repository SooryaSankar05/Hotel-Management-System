# Changelog

All notable changes to this project are documented in this file.

## [Unreleased]

Existing databases need `database/upgrade_history.sql`. See the README.

### Added
- Room service orders are saved and added to the check-out bill
- Closed bookings are kept, with the amount charged and the closing time
- GitHub Actions runs the tests against MySQL, including one stay through the real screens

### Fixed
- Dashboard bookings are shown in a table, so the columns line up
- The status migration also fixes the old "not checked in." value
- Bookings can no longer start in the past
- Dropdowns no longer accept typed text, which could search the wrong room type
- The dashboard shows an error and keeps its last numbers when the database is unreachable
- A future booking no longer blocks the room from today
- Two PCs can no longer book the same room for the same dates
- A second PC no longer shows old data
- Check-in is refused once the booking has ended, or while the last guest is still in the room
- Booking code stays on screen after confirming, and the next vacant room is no longer pre-filled
- Checked-in guests can no longer be cancelled for the 10% charge
- Tests refuse to run unless `DB_NAME` ends in `_test`

### Changed
- Enter dates before searching for rooms
- Room service is only for checked-in guests
- New booking codes have 6 digits; existing codes still work
- `DB_PASSWORD` is now required; there is no default
- `schema.sql` no longer creates or selects a database; pass the name to `mysql`

### Removed
- Unused `tabulate` and `Pillow` packages, unused helpers, and two services that only passed calls along
- The `legacy/` console scripts, which 2.0.0 replaced and which contained hard-coded database logins

## [2.0.0] - 2026-06-15

### Added
- CustomTkinter GUI with sidebar navigation and dashboard
- Layered architecture: `database/`, `models/`, `services/`, `ui/`, `utils/`
- Centralized `DatabaseManager` with transaction support
- Environment-based configuration (`.env` / `.env.example`)
- Parameterized SQL queries across all services
- Input validation utilities for names, dates, and booking codes
- Integration test suite covering full booking lifecycle
- `README.md`, `requirements.txt`, `.gitignore`
- Database schema with indexes and foreign keys (`database/schema.sql`)
- Status normalization for legacy data (`database/migrate_statuses.py`)

### Fixed
- Days calculation now uses actual date difference instead of day-of-month subtraction
- Check-out no longer deletes guest records when validation fails
- Check-out invalid code no longer redirects to check-in flow
- Removed recursive calls that could cause stack overflow
- Replaced `exit()` calls that terminated the entire application
- Fixed inverted date comparison logic in update module
- Fixed stale room data loaded once at module import
- Fixed food dish category mismatch (`Soup` vs `Soups`)
- Normalized inconsistent status strings (`Checked in` vs `Checked In`)
- Fixed broken `ges.py` referencing undefined variables

### Changed
- Replaced hardcoded database credentials with environment variables
- Consolidated duplicate search/display logic into `GuestService`
- Moved legacy console modules to `legacy/` folder
- Entry point changed from `menu.py` to `main.py`

### Security
- Eliminated SQL injection vectors from string-formatted queries
- Removed plaintext password duplication across 8+ files

## [1.0.0] - Original

- Console-based hotel management system
- Basic booking, check-in, check-out, room service, search, update, cancel
