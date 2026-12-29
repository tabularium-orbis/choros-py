<p align="center">
  <a href="https://github.com/tabularium-orbis">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/tabularium-orbis/.github/main/brand/banners/choros-py-light.png">
      <img src="https://raw.githubusercontent.com/tabularium-orbis/.github/main/brand/banners/choros-py-dark.png" width="100%" alt="Choros for Python, by Tabularium Orbis">
    </picture>
  </a>
</p>

# Choros for Python

An experimental Python implementation of Choros's offline country, currency,
and subdivision catalogs. It provides ISO 3166-1 country records, ISO 4217
currency records, and ISO 3166-2 administrative subdivisions from a pinned
Choros data export, with no runtime dependencies or network access.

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

Install from a checkout with `python -m pip install .`. The package is not on
PyPI yet.

## API

- `choros.country`: `by_alpha2()`, `by_alpha3()`, `by_numeric()` and `by_name()`.
- `choros.currency`: `by_code()`, `by_numeric()` and `by_name()`.
- `choros.subdivision`: `by_code()`, `by_country()`, `by_name()`, `top_level()`,
  `children()`, `by_category()` and `country_for_code()`.

`import choros` loads countries and currencies. The larger subdivision table loads when
`choros.subdivision` is first used.

Each module also has `all()`, which returns every record as a tuple sorted by code.
Code lookups ignore surrounding space and ASCII letter case. Numeric codes are
three-digit strings, including leading zeroes. Name lookups ignore case and Latin
diacritics. A country matches its name, official name and aliases.

Functions that find one record return it frozen, or `None` when nothing matches.

- `Country` exposes `alpha2`, `alpha3`, `numeric`, `name`, `official_name`, `flag`,
  `aliases`, `demonym`, `capital`, `coordinates`, `region`, `region_name`,
  `subregion`, `subregion_name`, `currencies`, `languages`, `calling_codes`, `tld`,
  `ioc`, `fifa`, `vehicle_code`, `independent`, and `user_assigned`. `coordinates` is
  a reference `latitude` and `longitude`: usually the city of the first IANA time zone listed
  for the country. It is not the country's centre and can be far from the capital: for
  Brazil it is the island of Fernando de Noronha. It is `None` for two uninhabited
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
scripts/update-data.sh v1.20261228.3
python3 generate.py
```

Without a version, `scripts/update-data.sh` downloads the pinned release again
and checks it. The generator itself works offline.

`python3 generate.py --check` fails if a generated module is out of date. The
modules are checked in, so installing and using the package does not require the
generator, Python build tools, or network access.

## Roadmap

The Python package and the Rust crate cover the same country, currency and
subdivision catalogs. The broader Go library is the parity target for future
work, including historical codes, localized names, locale preferences, phone and
address data, holidays, time zones, geography, groups, and travel information.

## Licensing

Choros-authored Python code and data are licensed under Apache-2.0. The
generated country, currency, and subdivision tables and the export files in
`data/` contain `iso-codes` data under LGPL-2.1-or-later and Unicode CLDR data
under Unicode-3.0. The package metadata declares all three licenses. See
`LICENSES/`, `data/data-licenses.md` and `data/manifest.json` for license and
provenance details.
