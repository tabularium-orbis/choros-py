<p align="center">
  <a href="https://github.com/tabularium-orbis">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/tabularium-orbis/.github/main/brand/banners/choros-py-light.png">
      <img src="https://raw.githubusercontent.com/tabularium-orbis/.github/main/brand/banners/choros-py-dark.png" width="100%" alt="Choros for Python, by Tabularium Orbis">
    </picture>
  </a>
</p>

<h1 align="center">Choros for Python</h1>

[![PyPI](https://img.shields.io/pypi/v/choros.svg)](https://pypi.org/project/choros/)
[![CI](https://github.com/tabularium-orbis/choros-py/actions/workflows/ci.yml/badge.svg)](https://github.com/tabularium-orbis/choros-py/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](#)

A zero-dependency Python library built from a pinned Choros data export. It
provides lazy-loaded, offline lookups across 15 catalogs — countries,
currencies, subdivisions, holidays, timezones, localized names, groups,
locales, search, geography, historic codes, regional preferences, travel, phone
numbers, and postal addresses — with no runtime dependencies or network access.

## Installation

Requires Python 3.10 or later.

```sh
pip install choros
```

## Quick start

```python
from choros import country, currency, subdivision

brazil = country.by_alpha2("br")
assert brazil is not None
assert brazil.name == "Brazil"
assert brazil.numeric == "076"
assert brazil.capital == "Brasília"
assert brazil.calling_codes == ("55",)

ivory_coast = country.by_name("Cote d'Ivoire")
assert ivory_coast is not None
assert ivory_coast.alpha2 == "CI"

usd = currency.by_code("usd")
assert usd is not None
assert usd.name == "US Dollar"
assert usd.minor_units == 2

sc = subdivision.by_code("br-sc")
assert sc is not None
assert sc.name == "Santa Catarina"
```

## API

- `choros.country`: `by_alpha2()`, `by_alpha3()`, `by_numeric()` and `by_name()`.
- `choros.currency`: `by_code()`, `by_numeric()` and `by_name()`.
- `choros.subdivision`: `by_code()`, `by_country()`, `by_name()`, `top_level()`,
  `children()`, `by_category()` and `country_for_code()`.
- `choros.holidays`: `for_country()`, `for_subdivision()`, `calendar()`,
  `supported_countries()`, `supported_subdivisions()`, `is_holiday()`, `holiday_on()`,
  `next_holiday()`, `between()`, `is_business_day()`, `add_business_days()`,
  `business_days_between()`, `makeup_workdays()` and `is_makeup_workday()` for the
  countries and subdivisions in the bundled data. `next_holiday()`, `between()` and the
  business-day functions raise `NoCoverageError` for uncovered years. Make-up workdays are weekend dates that a government turned into
  working days; the business-day functions count them as working days.
- `choros.timezone`: `by_id()`, `canonical()`, `resolve()`, `is_alias()`, `aliases()`,
  `by_country()`, `countries_for()`, `from_windows()`, `to_windows()`, `nearest()`,
  `is_valid()`, and `Zone.to_zoneinfo()` across 312 canonical IANA zones, 237 legacy
  aliases, and 141 CLDR Windows mappings.
- `choros.names`: `supported_locales()`, `country_entry()`, `country()`,
  `country_short()`, `region()`, `group()`, `currency()`, `currency_symbol()`,
  `language()`, `script()`, `timezone_city()`, `native_country()`, and
  `native_language()` across 26 CLDR locales.
- `choros.group`: `all()`, `by_code()`, `members()`, `member_countries()`,
  `is_member()`, `by_country()`, and `by_category()` across 24 geopolitical,
  economic, customs, military, and regional groupings.
- `choros.locale`: `all_languages()`, `all_scripts()`, `by_language()`,
  `by_script()`, `likely_script()`, `by_country()`, `spoken_in()`,
  `official_in()`, `parse_bcp47()`, `parse_accept_language()`, and
  `match_accept_language()`, plus `Tag.maximize()`, `Tag.minimize()`, and
  `Tag.script_direction()`.
- `choros.search`: `countries()`, `currencies()`, `timezones()`, `languages()`,
  `scripts()`, `groups()`, and `subdivisions()` for ranked, typo-tolerant
  multilingual lookup with exact identifier, symbol, TLD, flag, and calling-code
  precedence.
- `choros.geo`: `neighbors()`, `neighbor_countries()`, `shares_border()`,
  `has_land_borders()`, `is_landlocked()`, `landlocked()`, `distance_km()`,
  `distance_miles()`, `bearing()`, and `nearest()`.
- `choros.historic`: `all()`, `by_code()`, `by_former_alpha2()`, and
  `by_successor()` for ISO 3166-3 formerly used country codes.
- `choros.preferences`: `all()`, `by_country()`, `is_weekend()`,
  `is_business_day()`, `next_business_day()`, `add_business_days()`,
  `add_business_days_fn()`, and `business_days_between()` for CLDR regional defaults.
- `choros.travel`: `all()`, `by_country()`, `by_driving_side()`, `by_plug_type()`,
  `is_emergency_number()`, `electrical_supplies()`, `plug_details()`,
  `plug_description()`, `socket_details()`, and `plug_usages()`.
- `choros.phone`: `all()`, `by_country()`, `validate_national()`, `validate_e164()`,
  `classify()`, `format_e164()`, `format_national()`, `format_international()`,
  `format_dialing()`, `parse_e164()`, `parse_e164_candidates()`, `parse()`,
  `parse_with_extension()`, and `format_rfc3966()`.
- `choros.address`: `all()`, `by_country()`, `requires_field()`, `subdivisions()`,
  `by_subdivision()`, `validate_postal_code()`, `validate_subdivision_postal_code()`,
  `render()`, `render_latin()`, and `validate()` backed by Google Address Data
  Service (`libaddressinput`, CC BY 4.0).

`import choros` loads countries and currencies. The larger subdivision, holiday,
timezone, group, locale, geo, historic, preferences, travel, phone, address,
localized name, and search tables load on first use.

Localized name lookups apply BCP 47 locale fallback, including script, region,
CLDR parent locale, and Chinese script rules. Timezone city lookup resolves legacy
IANA aliases and derives omitted CLDR exemplar cities from canonical IDs. Native
country names use each country's preferred official language.

Each module also has `all()`, which returns every record as a tuple sorted by code.
Code lookups ignore surrounding space and ASCII letter case. Numeric codes are
three-digit strings, including leading zeroes. Name lookups ignore case and Latin
diacritics. A country matches its name, official name and aliases.

Functions that find one record return it frozen, or `None` when nothing matches.

- `Country` exposes `alpha2`, `alpha3`, `numeric`, `name`, `official_name`, `flag`,
  `aliases`, `demonym`, `capital`, `coordinates`, `region`, `region_name`,
  `subregion`, `subregion_name`, `currencies`, `languages`, `calling_codes`, `tld`,
  `ioc`, `fifa`, `vehicle_code`, `independent`, and `user_assigned`. `coordinates` is
  the position of the country's primary time zone city (for Brazil it is São Paulo;
  for Australia, Sydney; for Russia, Moscow). It is `None` for two uninhabited
  territories without a time zone, `BV` and `HM`.
- `Currency` exposes `code`, `numeric`, `name`, `symbol`, `minor_units`, and
  `countries`. `minor_units` follows Unicode CLDR where available, which can differ
  from ISO 4217: the Hungarian forint has 0, not 2.
- `Subdivision` exposes `code`, `country`, `name`, `category`, and `parent`.

Countries cover ISO 3166-1 plus Kosovo, under its user-assigned code `XK`. Kosovo
has no ISO numeric code, so its `numeric` is empty. `DATA_VERSION` is the Choros
release that the data comes from.

## Data generation

The files in `data/` come from a [Choros](https://github.com/tabularium-orbis/choros)
release. `data/choros-data.sha256` pins the release archive by checksum, and
`data/manifest.json` records the checksum of each file and the upstream sources.
To move to another release and rebuild the tables, run from the repository root:

```sh
scripts/update-data.sh v1.20261230.1
python3 generate.py
```

Without a version, `scripts/update-data.sh` downloads the pinned release again
and checks it. The generator itself works offline.

`python3 generate.py --check` fails if a generated module is out of date. The
modules are checked in, so installing and using the package does not require the
generator, Python build tools, or network access.

## Roadmap

The Python package and the Rust crate have full catalog parity with the Go
library across all 15 packages: country, currency, subdivision, holiday,
timezone, localized names, group, locale, search (including subdivisions), geo,
historic, preferences, travel, phone, and address.

## Licensing

Choros-authored Python code and data are licensed under Apache-2.0. The
generated tables and the export files in `data/` contain `iso-codes` data under
LGPL-2.1-or-later, Unicode CLDR data under Unicode-3.0, and Google Address Data
Service (`libaddressinput`) address metadata under CC-BY-4.0. The package
metadata declares all four licenses. See `LICENSES/`, `NOTICE`,
`data/data-licenses.md`, and `data/manifest.json` for license and provenance
details.
