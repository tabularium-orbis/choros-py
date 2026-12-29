# Changelog

All notable changes to this package are documented in this file. Versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Offline lookups for ISO 3166-1 countries, ISO 4217 currencies and ISO 3166-2 subdivisions.
- `DATA_VERSION`, the Choros release that the bundled data comes from.
- Kosovo, under its user-assigned code `XK`. It has no ISO numeric code, so its `numeric` is empty.
- Full country records: aliases, demonym, capital, region, currencies, languages, calling codes, top-level domain, IOC, FIFA and vehicle codes, and whether the country is independent.
- Currency symbols, decimal places and the countries that use each currency.

### Changed
- Data comes from the Choros data export `v1.20261228.3` instead of separate ISO snapshots. Countries are now sorted by two-letter code.

### Fixed
- `subdivision.by_name()` ignores the diacritics in letters such as `ı`, `đ` and `ł`, so `nam dinh` finds `Nam Định`.
