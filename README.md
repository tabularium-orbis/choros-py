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
currency records, and ISO 3166-2 administrative subdivisions from pinned
`iso-codes` snapshots, with no runtime dependencies or network access.

## Quick start

```python
from choros import by_alpha2, by_currency_code, subdivision

brazil = by_alpha2("br")
assert brazil is not None
assert brazil.name == "Brazil"
assert brazil.numeric == "076"

usd = by_currency_code("usd")
assert usd is not None
assert usd.name == "US Dollar"

sc = subdivision.by_code("br-sc")
assert sc is not None
assert sc.name == "Santa Catarina"
```

Install from a checkout with `python -m pip install .`. The package is not on
PyPI yet.

## API

- `countries()` and `currencies()` return immutable tuples in source order.
- `by_alpha2()` and `by_alpha3()` look up country codes without regard to ASCII
  letter case.
- `by_country_numeric()` looks up the exact three-digit code, preserving
  leading zeroes.
- `by_currency_code()` looks up a currency code without regard to ASCII letter
  case.
- `by_currency_numeric()` looks up the exact three-digit code.
- `choros.subdivision.by_code()` and `by_country()` find ISO 3166-2 records.
- `choros.subdivision.by_name()`, `top_level()`, `children()`, and
  `by_category()` provide subdivision queries.

Lookup functions return a frozen record or `None` when no record matches.
`Country` exposes `alpha2`, `alpha3`, `numeric`, `name`, `official_name`, and
`flag`. `Currency` exposes `code`, `numeric`, and `name`. `Subdivision` exposes
`code`, `country`, `name`, `category`, and `parent`.

## Data generation

The generated catalog is built from the pinned ISO JSON snapshots in `data/`.
`data/MANIFEST.json` records the upstream commit, source URLs, and SHA-256
checksums. From the repository root, run:

```sh
python3 generate.py
python3 generate.py --check
```

The generated module is checked in, so installing and using the package does
not require the generator, Python build tools, or network access.

## Roadmap

The current Python slice covers the country and currency catalogs in the Rust
crate and adds ISO subdivisions from the Go library. The broader Go library is
the parity target for future work, including richer country metadata,
historical codes, localized names, locale preferences, phone and address data,
holidays, time zones, geography, groups, and travel information.

## Licensing

Choros-authored Python code is licensed under Apache-2.0. The bundled ISO snapshots and the
generated country, currency, and subdivision tables derive from `iso-codes`
and are licensed under LGPL-2.1-or-later. See `LICENSES/` and
`data/MANIFEST.json` for license and provenance details.
