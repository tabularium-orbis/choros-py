# Changelog

All notable changes to this package are documented in this file. Versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.8.0] - 2027-01-02

### Added

- Serbia (`RS`): state and Orthodox religious non-working holidays for 2026–2030 under the Law on State and Other Holidays, with Art. 3a Sunday-to-next-working-day transfers for state holidays.
- Monaco (`MC`): 12 legal public holidays for 2026–2030 under Loi n° 798 du 18 février 1966, with Monday observed days for the 6 transferable dates when they fall on a Sunday.
- Liechtenstein (`LI`): 15 statutory public holidays (`"national"`) plus 5 LLV government/bank closure days (`"government"`: Jan 2 *Berchtoldstag*, *Fasnachtsdienstag*, *Karfreitag*, Dec 24 *Heiligabend*, and Dec 31 *Silvester*) for 2026–2030.
- The holiday catalog now covers 63 countries (and 141 subdivisions).

### Changed

- Updated bundled data export to `v1.20270102.2`.

## [1.7.0] - 2027-01-02

### Added

- Denmark (`DK`): Friday after Ascension Day (`Banklukkedag`), Constitution Day (`Grundlovsdag`, June 5 — noted on Whit Monday in 2028), Christmas Eve (`Juleaftensdag`), and New Year's Eve (`Nytårsaftensdag`) for 2026–2030 with type `"bank"` from Danmarks Nationalbank.
- Sweden (`SE`): Midsummer Eve (`Midsommarafton`), Christmas Eve (`Julafton`), and New Year's Eve (`Nyårsafton`) for 2026–2030 with type `"bank"` under Lag (1930:173) § 2.
- Japan (`JP`): December 31, January 2, and January 3 (`銀行休業日`) for 2021–2027 with type `"bank"` from the Bank of Japan schedule, preserving existing national substitute holidays (such as `2023-01-02`).
- Costa Rica (`CR`), Ecuador (`EC`), and Panama (`PA`) national holiday calendars for 2026–2030, bringing the holiday catalog to 60 countries (and 141 subdivisions).

### Changed

- Updated bundled data export to `v1.20270102.1`.
- `is_holiday` now returns `True` on the added `DK`, `SE`, and `JP` `"bank"` dates, and business-day functions skip them. Filter by `type` to keep only `"national"` holidays.

## [1.6.0] - 2027-01-02

### Added

- Greece (`GR`): Clean Monday, Good Friday, Holy Saturday and Whit Monday for 2026–2030, with type `"government"` because only public services must close.
- Mexico (`MX`): Maundy Thursday, Good Friday, November 2 and December 12 for 2026–2030, with type `"bank"` because only financial institutions must close. Dates for 2026–2027 have status `"confirmed"` from the yearly CNBV orders and later years have status `"calculated"`.

### Changed

- Updated bundled data export to `v1.20270102.0`.
- `is_holiday` now returns `True` on the added `GR` and `MX` dates, and business-day functions skip them. Filter by `type` to keep only `"national"` holidays.

## [1.5.0] - 2027-01-01

### Added

- France: 11 regional calendars (`FR-*`) for 2026–2031. Alsace-Moselle adds Good Friday and December 26, and Guadeloupe, Martinique, French Guiana, Réunion, Mayotte, Saint-Barthélemy and Saint-Martin add their abolition of slavery day.
- New Zealand: calendars for all 17 regions (`NZ-*`) for 2026–2030 with provincial anniversary days. Days observed in only part of a region have type `"optional"`.
- The holiday catalog now covers 141 subdivisions.

### Changed

- Updated bundled data export to `v1.20270101.1`.

### Fixed

- `US`, `GB`, `GB-*` and `NZ` calendars now list a holiday's own date when it falls on a weekend, as well as its substitute day. `is_holiday` returned false for Christmas Day 2027 and New Year's Day 2028 in these calendars. The added dates have status `"calculated"` and are not `observed`. Business-day results do not change, but `holidays`, `between` and `next_holiday` now include these dates.

## [1.4.0] - 2027-01-01

### Added

- Saudi Arabia (`SA`) private and non-profit sector holidays for 2026–2027 under Article 24 of the Labor Law implementing regulations. Eid al-Adha 2027 is marked `Calculated` pending official moon sighting.
- Philippines (`PH`) nationwide regular and special non-working holidays for 2026–2027 under Proclamations 1006, 1189, 1264, and 1427. The 2027 Eid dates are `Provisional` estimates. Local holidays are excluded.
- Thailand (`TH`) national and government holidays for 2026–2027, including Bank of Thailand substitute dates and provisional 2027 government-only dates.
- The holiday catalog now covers 57 countries.

### Changed

- `generate.py` accepts data exports that list iso-codes by commit only, without a release number.
- Updated bundled data export to `v1.20270101.0`.

## [1.3.0] - 2026-12-31

### Added

- China (`CN`) national holidays for 2026–2027 from State Council General Office notices (`国办发明电〔2025〕7号` and `国办发明电〔2026〕10号`), including 6 make-up workdays in 2026 and 5 in 2027.
- Russia (`RU`) statutory non-working holidays under Labor Code Art. 112 with transferred rest days for 2026 (Decree No. 1466) and 2027 (Decree No. 1187), including the Saturday `2027-02-20` make-up workday.
- Iran (`IR`) public holidays for 2026–2027 from the University of Tehran Institute of Geophysics official calendar (1405/1406 SH), with fixed solar dates and 2026 lunar dates marked `Confirmed` and 2027 lunar dates marked `Calculated` pending official moon sighting.
- The holiday catalog now covers 54 countries.

### Changed

- Updated bundled data export to `v1.20261231.4`.

## [1.2.1] - 2026-12-31

### Changed

- Updated bundled data export to `v1.20261231.3`, adding Hungary (`HU`) 2026 rest days (January 2 and August 21) and Saturday make-up workdays (January 10 and August 8) from 10/2025. (IV. 30.) NGM rendelet, along with conformance cases for `holidays.makeup_workdays` and `holidays.is_makeup_workday`.

## [1.2.0] - 2026-12-31

### Added

- Make-up workdays: weekend dates that a government turns into working days. `Calendar.makeup_workdays()` and `Calendar.is_makeup_workday()`, with matching functions in `choros.holidays`, list and check them as `MakeupWorkday` records. The bundled data has none yet.
- Paraguay (`PY`) and Bolivia (`BO`) national holidays for 2026–2030, calculated from statute, with the 2026 transfers and extra holidays set by decree. The holiday catalog now covers 51 countries.

### Changed

- `is_business_day()`, `next_business_day()`, `add_business_days()` and `business_days_between()` count make-up workdays as working days.
- `generate.py` reads data exports with `schema_version` 1 or 2.
- Updated bundled data export to `v1.20261231.2`.

## [1.1.0] - 2026-12-31

### Added

- Hong Kong (`HK`) general holidays for 2025–2027 from the government's 1823 calendar feed.
- Uruguay (`UY`) national holidays for 2026–2030. Paid holidays close business days; other national holidays, including Carnival and Tourism Week, are optional. The holiday catalog now covers 49 countries.

### Changed

- Updated bundled data export to `v1.20261231.1`.

## [1.0.1] - 2026-12-31

### Changed

- Updated bundled data export to `v1.20261231.0`, confirming Brazil's 2027 national holiday calendar from Portaria MGI nº 10.334/2026 (all 20 Art. 1º entries, including `Dia do Servidor Público federal` observed on `2027-11-01` and the two Brasília-scoped Presidential Inauguration optional days on `2027-01-04` and `2027-01-05`).

## [1.0.0] - 2026-12-30

### Changed

- First stable `1.0.0` release with full 15-catalog parity against Choros `v1.20261230.1` (4,823 conformance vectors across 112 functions), zero runtime dependencies, lazy imports, and `mypy --strict` typing (`py.typed`).
- Added explicit `__all__` exports to every public module (`geo`, `historic`, `phone`, `preferences`, `travel`) and widened `choros.locale.match_accept_language` to accept `collections.abc.Sequence[Tag]`.
- Added public API export, docstring, and `py.typed` verification tests (`tests/test_public_api.py`).
- Updated `pyproject.toml` (`description`, `keywords`, `Development Status :: 5 - Production/Stable`) and `README.md` for full 15-catalog parity.

## [0.9.0] - 2026-12-30

### Added

- The lazy-loaded `address` module (`choros.address`: `all`, `by_country`, `requires_field`, `subdivisions`, `by_subdivision`, `validate_postal_code`, `validate_subdivision_postal_code`, `render`, `render_latin`, and `validate`) backed by Google Address Data Service (`libaddressinput`, CC BY 4.0).
- `choros.search.subdivisions(query, countries=())` backed by a separate lazy `_generated_search_subdivisions.py` table for ranked, typo-tolerant ISO 3166-2 and `libaddressinput` subdivision lookup with optional country filtering and local-suffix matching.
- Updated bundled data export to `v1.20261230.1`, completing 15/15 catalog parity with the Go library (4,823 conformance cases across 112 functions).
- Declared `CC-BY-4.0` in SPDX package license metadata alongside `LICENSES/CC-BY-4.0.txt` and `NOTICE` attribution.

## [0.8.0] - 2026-12-30

### Added

- The lazy-loaded `phone` module (`choros.phone`: `all`, `by_country`, `validate_national`, `validate_e164`, `classify`, `format_e164`, `format_national`, `format_international`, `format_dialing`, `parse_e164`, `parse_e164_candidates`, `parse`, `parse_with_extension`, and `format_rfc3966`) covering 243 territories.
- Updated bundled data export to `v1.20261230.0`, including 329 `phone.*` conformance cases (4,669 total across 102 functions).

## [0.7.0] - 2026-12-29

### Added

- The lazy-loaded `geo` module (`choros.geo`: `neighbors`, `neighbor_countries`, `shares_border`, `has_land_borders`, `is_landlocked`, `landlocked`, `distance_km`, `distance_miles`, `bearing`, and `nearest`), plus `Coordinates.distance_miles()` and `Coordinates.bearing()`.
- The lazy-loaded `historic` module (`choros.historic`: `all`, `by_code`, `by_former_alpha2`, and `by_successor`) covering ISO 3166-3 formerly used country codes.
- The lazy-loaded `preferences` module (`choros.preferences`: `all`, `by_country`, `is_weekend`, `is_business_day`, `next_business_day`, `add_business_days`, `add_business_days_fn`, and `business_days_between`) covering CLDR regional defaults.
- The lazy-loaded `travel` module (`choros.travel`: `all`, `by_country`, `by_driving_side`, `by_plug_type`, `is_emergency_number`, `electrical_supplies`, `plug_details`, `plug_description`, `socket_details`, and `plug_usages`).
- Updated bundled data export to `v1.20261229.5`, including 603 new conformance cases (4,340 total across 89 functions).

## [0.6.0] - 2026-12-29

### Added

- The lazy-loaded `group` module (`choros.group`) covering 24 geopolitical, economic, customs, military, and regional groupings.
- The lazy-loaded `locale` module (`choros.locale`) covering 7,989 ISO 639 languages, 226 ISO 15924 scripts, CLDR speaker demographics, BCP 47 parsing, UTS #35 `maximize`/`minimize`, and RFC 9110 `Accept-Language` negotiation.
- Extended `choros.names` with `group()`, `language()`, `script()`, and `native_language()`, and extended `choros.search` with `languages()`, `scripts()`, and `groups()`.
- Updated bundled data export to `v1.20261229.4`, including 390 new conformance cases (3,737 total across 62 functions).

## [0.5.0] - 2026-12-29

### Added

- The lazy-loaded `search` module (`choros.search.countries`, `currencies`, and `timezones`) for ranked, typo-tolerant multilingual lookup with exact identifier, symbol, TLD, flag, and calling-code precedence.
- Updated bundled data export to `v1.20261229.3`, including 136 ranked search conformance cases.

## [0.4.0] - 2026-12-29

### Added

- The lazy-loaded `names` module for localized country names, short forms, endonyms, region names, currency names and symbols, and timezone cities. Use `supported_locales()` to list available locales and `country_entry()` to access alternate forms.
- Updated bundled data export to `v1.20261229.2`, including 89 localized name conformance cases.

## [0.3.0] - 2026-12-29


### Added
- The lazy-loaded `timezone` module (`choros.timezone`, `Zone`, `all`, `is_valid`, `by_id`, `canonical`, `resolve`, `is_alias`, `aliases`, `countries_for`, `by_country`, `from_windows`, `to_windows`, `nearest`, and `Zone.to_zoneinfo()`) covering 312 canonical IANA zones, 237 legacy aliases, and 141 CLDR Windows timezone mappings, plus `Coordinates.distance_km()`.
- Updated bundled data export to `v1.20261229.1`.

## [0.2.0] - 2026-12-29

### Added
- The lazy-loaded `holidays` module (`choros.holidays`), with `Calendar`, `Holiday`, `HolidaySource`, and `NoCoverageError` across 47 countries and 113 subdivisions, verified against the Go conformance suite.

## [0.1.0] - 2026-12-29

### Added
- The `country`, `currency` and `subdivision` modules, with offline lookups for ISO 3166-1, ISO 4217 and ISO 3166-2.
- `country.by_name()` and `currency.by_name()`, ignoring case and Latin diacritics. A country matches its name, official name and aliases.
- `choros.subdivision` loads on first use, so `import choros` does not read the subdivision table.
- `DATA_VERSION`, the Choros release that the bundled data comes from.
- Kosovo, under its user-assigned code `XK`. It has no ISO numeric code, so its `numeric` is empty.
- Full country records: aliases, demonym, capital, region, currencies, languages, calling codes, top-level domain, IOC, FIFA and vehicle codes, and whether the country is independent.
- Country `coordinates`: position of the country's primary time zone city (such as São Paulo for Brazil, Sydney for Australia, Moscow for Russia). Bouvet Island and Heard Island and McDonald Islands have none.
- Currency symbols, decimal places and the countries that use each currency.

### Changed
- Country and currency lookups moved from the package root into the `country` and `currency` modules: `by_alpha2()` is `country.by_alpha2()`, `by_country_numeric()` is `country.by_numeric()`, `by_currency_code()` is `currency.by_code()`, `by_currency_numeric()` is `currency.by_numeric()`, and `countries()` and `currencies()` are `country.all()` and `currency.all()`.
- `subdivision.all_subdivisions()` is `subdivision.all()`, the same name as in the other modules.
- Country and currency code lookups ignore surrounding space, as subdivision lookups do.
- Data comes from the Choros data export `v1.20261229.0` instead of separate ISO snapshots. Countries are now sorted by two-letter code.

### Fixed
- `subdivision.by_name()` ignores the diacritics in letters such as `ı`, `đ` and `ł`, so `nam dinh` finds `Nam Định`.
