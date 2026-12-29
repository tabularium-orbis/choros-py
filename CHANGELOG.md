# Changelog

All notable changes to this package are documented in this file. Versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Offline lookups for ISO 3166-1 countries, ISO 4217 currencies and ISO 3166-2 subdivisions.
- `DATA_VERSION`, the Choros release that the bundled data comes from.
- Kosovo, under its user-assigned code `XK`. It has no ISO numeric code, so its `numeric` is empty.

### Changed
- Data comes from the Choros data export `v1.20261228.2` instead of separate ISO snapshots. Countries are now sorted by two-letter code.
