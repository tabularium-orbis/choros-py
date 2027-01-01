#!/usr/bin/env python3
"""Generate static Python catalog tables from the Choros data export."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PACKAGE = ROOT / "src" / "choros"

# The export layouts that this generator reads. Version 2 added make-up workdays.
SCHEMA_VERSIONS = (1, 2)


def load_manifest() -> dict:
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    schema = manifest["schema_version"]
    if schema not in SCHEMA_VERSIONS:
        raise ValueError(f"manifest.json: unsupported schema_version {schema}")
    return manifest


def load_json(name: str, manifest: dict) -> object:
    """Read a JSON file after checking it against the manifest."""
    raw = (DATA / name).read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != manifest["files"][name]["sha256"]:
        raise ValueError(f"{name}: checksum {actual} does not match manifest.json")
    return json.loads(raw)


def load_records(name: str, manifest: dict) -> list[dict]:
    """Read an array of records after checking the file against the manifest."""
    data = load_json(name, manifest)
    if not isinstance(data, list):
        raise TypeError(f"{name}: expected JSON array")
    return data


def makeup_workday_lines(calendars: list[dict]) -> list[str]:
    """Write the make-up workdays of the calendars that have any."""
    lines = ["MAKEUP_WORKDAYS: dict[str, tuple[MakeupWorkday, ...]] = {"]
    for cal in calendars:
        days = [day for year in cal["years"] for day in year.get("makeup_workdays", ())]
        if not days:
            continue
        lines.append(f"    {cal['code']!r}: (")
        for day in days:
            y, m, d = (int(part) for part in day["date"].split("-"))
            lines.append(
                "        MakeupWorkday("
                f"date=datetime.date({y}, {m}, {d}), "
                f"country={cal['country']!r}, "
                f"subdivision={cal.get('subdivision')!r}, "
                f"note={day.get('note')!r}, "
                f"source={day['source']!r}, "
                f"status={day['status']!r}),"
            )
        lines.append("    ),")
    lines.append("}")
    return lines


def flag(alpha2: str) -> str:
    """Build a flag emoji from the regional indicators for a two-letter code."""
    return "".join(chr(0x1F1E6 + ord(letter) - ord("A")) for letter in alpha2)


def coordinates(record: dict | None) -> str:
    """Write a position, checking that it is on the globe."""
    if record is None:
        return "None"
    latitude, longitude = float(record["latitude"]), float(record["longitude"])
    if not (abs(latitude) <= 90 and abs(longitude) <= 180):
        raise ValueError(f"invalid coordinates {record}")
    if latitude == longitude == 0:
        return "None"
    return f"Coordinates(latitude={latitude!r}, longitude={longitude!r})"


WEEKDAYS = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}


def weekend_mask(days: list[str]) -> int:
    """Encode weekend weekday names as a Mon=0..Sun=6 bitmask."""
    mask = 0
    for name in days:
        if name not in WEEKDAYS:
            raise ValueError(f"unknown weekday {name!r}")
        mask |= 1 << WEEKDAYS[name]
    return mask


def iso_codes_source(upstream: dict[str, Any]) -> str:
    """Name the iso-codes snapshot.

    Exports omit the release when they pin an unreleased commit.
    """
    release = upstream.get("source_releases", {}).get("iso-codes")
    name = f"iso-codes {release}" if release else "iso-codes"
    return f"{name} at commit {upstream['iso_codes_ref']}"


def generate() -> dict[str, str]:
    """Return the text of each generated module by file name.

    Subdivisions and holidays are the largest tables, so each has its own
    module, which is imported only when used.
    """
    manifest = load_manifest()
    data_version = manifest["data_version"]
    iso_codes = iso_codes_source(manifest["upstream"])
    countries = load_records("countries.json", manifest)
    subdivisions = load_records("subdivisions.json", manifest)
    currencies = load_records("currencies.json", manifest)
    holidays_data = load_records("holidays.json", manifest)
    timezones_data = load_json("timezones.json", manifest)
    if not isinstance(timezones_data, dict):
        raise TypeError("timezones.json: expected JSON object")
    groups_data = load_records("groups.json", manifest)
    locales_data = load_json("locales.json", manifest)
    if not isinstance(locales_data, dict):
        raise TypeError("locales.json: expected JSON object")
    geo_data = load_json("geo.json", manifest)
    if not isinstance(geo_data, dict):
        raise TypeError("geo.json: expected JSON object")
    historic_data = load_records("historic.json", manifest)
    preferences_data = load_records("preferences.json", manifest)
    travel_data = load_json("travel.json", manifest)
    if not isinstance(travel_data, dict):
        raise TypeError("travel.json: expected JSON object")
    phone_data = load_records("phone.json", manifest)
    address_data = load_json("address.json", manifest)
    if not isinstance(address_data, dict):
        raise TypeError("address.json: expected JSON object")
    names_data = load_json("names.json", manifest)
    if not isinstance(names_data, dict):
        raise TypeError("names.json: expected JSON object")

    header = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        f"# It includes {iso_codes}.",
        "# License: LGPL-2.1-or-later for iso-codes data,",
        "# copyright (C) 2016 Dr. Tobias Quathamer;",
        "# Unicode-3.0 for Unicode CLDR data; Apache-2.0 for the rest.",
        "",
    ]
    lines = [
        *header,
        "from ._models import Coordinates, Country, Currency",
        "",
        f"DATA_VERSION = {data_version!r}",
        "",
        "COUNTRIES: tuple[Country, ...] = (",
    ]
    for country in countries:
        # User-assigned codes such as XK have no ISO numeric code.
        lines.append(
            "    Country("
            f"alpha2={country['alpha2']!r}, "
            f"alpha3={country['alpha3']!r}, "
            f"numeric={country.get('numeric', '')!r}, "
            f"name={country['name']!r}, "
            f"official_name={country.get('official_name')!r}, "
            f"flag={flag(country['alpha2'])!r}, "
            f"aliases={tuple(country.get('aliases', ()))!r}, "
            f"demonym={country.get('demonym')!r}, "
            f"capital={country.get('capital')!r}, "
            f"coordinates={coordinates(country.get('coordinates'))}, "
            f"region={country['region']!r}, "
            f"region_name={country['region_name']!r}, "
            f"subregion={country['subregion']!r}, "
            f"subregion_name={country['subregion_name']!r}, "
            f"currencies={tuple(country.get('currencies', ()))!r}, "
            f"languages={tuple(country.get('languages', ()))!r}, "
            f"calling_codes={tuple(country.get('calling_codes', ()))!r}, "
            f"tld={country.get('tld')!r}, "
            f"ioc={country.get('ioc')!r}, "
            f"fifa={country.get('fifa')!r}, "
            f"vehicle_code={country.get('vehicle_code')!r}, "
            f"independent={country['independent']!r}, "
            f"user_assigned={country.get('user_assigned', False)!r}),"
        )
    lines.extend([")", "", "CURRENCIES: tuple[Currency, ...] = ("])
    for currency in currencies:
        lines.append(
            "    Currency("
            f"code={currency['code']!r}, "
            f"numeric={currency['numeric']!r}, "
            f"name={currency['name']!r}, "
            f"symbol={currency['symbol'] or None!r}, "
            f"minor_units={currency['minor_units']!r}, "
            f"countries={tuple(currency.get('countries', ()))!r}),"
        )
    lines.extend([")", ""])

    subdivision_lines = [
        *header,
        "from ._models import Subdivision",
        "",
        "SUBDIVISIONS: tuple[Subdivision, ...] = (",
    ]
    for subdivision in subdivisions:
        subdivision_lines.append(
            "    Subdivision("
            f"code={subdivision['code']!r}, "
            f"country={subdivision['country']!r}, "
            f"name={subdivision['name']!r}, "
            f"category={subdivision['category']!r}, "
            f"parent={subdivision.get('parent')!r}),"
        )
    subdivision_lines.extend([")", ""])

    sorted_cals = sorted(holidays_data, key=lambda cal: cal["code"])
    supported_countries = tuple(cal["code"] for cal in sorted_cals if "-" not in cal["code"])
    supported_subdivisions = tuple(cal["code"] for cal in sorted_cals if "-" in cal["code"])
    holiday_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# License: Apache-2.0 for Choros holiday tables; Unicode-3.0 for CLDR weekend data.",
        "",
        "import datetime",
        "",
        "from ._models import Holiday, HolidaySource, MakeupWorkday",
        "",
        f"SUPPORTED_COUNTRIES: tuple[str, ...] = {supported_countries!r}",
        f"SUPPORTED_SUBDIVISIONS: tuple[str, ...] = {supported_subdivisions!r}",
        "",
        "CALENDARS: dict[str, tuple[str, str | None, int, tuple[HolidaySource, ...], dict[int, tuple[Holiday, ...]]]] = {",
    ]
    for cal in sorted_cals:
        code = cal["code"]
        country_code = cal["country"]
        sub_code = cal.get("subdivision")
        mask = weekend_mask(cal["weekend"])
        sources_src = ", ".join(
            "HolidaySource("
            f"country={src['country']!r}, "
            f"url={src['url']!r}, "
            f"published={src.get('published')!r})"
            for src in cal["sources"]
        )
        if len(cal["sources"]) == 1:
            sources_src += ","
        holiday_lines.append(
            f"    {code!r}: ({country_code!r}, {sub_code!r}, {mask:#04x}, ({sources_src}), {{"
        )
        for year_entry in cal["years"]:
            year = int(year_entry["year"])
            holiday_lines.append(f"        {year}: (")
            for h in year_entry["holidays"]:
                hy, hm, hd = (int(part) for part in h["date"].split("-"))
                holiday_lines.append(
                    "            Holiday("
                    f"date=datetime.date({hy}, {hm}, {hd}), "
                    f"name={h['name']!r}, "
                    f"english_name={h['english_name']!r}, "
                    f"country={country_code!r}, "
                    f"subdivision={sub_code!r}, "
                    f"type={h['type']!r}, "
                    f"observed={h['observed']!r}, "
                    f"note={h.get('note')!r}, "
                    f"source={h['source']!r}, "
                    f"status={h['status']!r}),"
                )
            holiday_lines.append("        ),")
        holiday_lines.append("    }),")
    holiday_lines.extend(["}", "", *makeup_workday_lines(sorted_cals), ""])

    timezone_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# License: Public domain for IANA Time Zone Database;",
        "# Unicode-3.0 for CLDR windowsZones.json; Apache-2.0 for the rest.",
        "",
        "from ._models import Coordinates, Zone",
        "",
        "ZONES: tuple[Zone, ...] = (",
    ]
    for zone in timezones_data["zones"]:
        zcoords = zone["coordinates"]
        lat, lon = float(zcoords["latitude"]), float(zcoords["longitude"])
        if not (abs(lat) <= 90 and abs(lon) <= 180):
            raise ValueError(f"invalid zone coordinates {zcoords}")
        timezone_lines.append(
            "    Zone("
            f"id={zone['id']!r}, "
            f"countries={tuple(zone.get('countries', ()))!r}, "
            f"coordinates=Coordinates(latitude={lat!r}, longitude={lon!r}), "
            f"comment={zone.get('comment')!r}, "
            f"aliases={tuple(zone.get('aliases', ()))!r}, "
            f"windows={zone.get('windows')!r}),"
        )
    timezone_lines.extend(
        [")", "", "WINDOWS_ZONES: tuple[tuple[str, str, dict[str, str]], ...] = ("]
    )
    for win in timezones_data["windows"]:
        terrs = dict(sorted(win.get("territories", {}).items()))
        timezone_lines.append(f"    ({win['name']!r}, {win['default']!r}, {terrs!r}),")
    timezone_lines.extend([")", ""])

    names_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# License: Unicode-3.0 for CLDR data; Apache-2.0 for the rest.",
        "",
        f"SUPPORTED_LOCALES: tuple[str, ...] = {tuple(names_data['locales'])!r}",
        "",
    ]
    for field, const in (
        ("countries", "COUNTRIES_BY_LOCALE"),
        ("regions", "REGIONS_BY_LOCALE"),
        ("groups", "GROUPS_BY_LOCALE"),
        ("currencies", "CURRENCIES_BY_LOCALE"),
        ("symbols", "SYMBOLS_BY_LOCALE"),
        ("languages", "LANGUAGES_BY_LOCALE"),
        ("scripts", "SCRIPTS_BY_LOCALE"),
        ("timezone_cities", "TIMEZONE_CITIES_BY_LOCALE"),
    ):
        names_lines.append(f"{const}: dict[str, dict[str, object]] = {{")
        for locale_data in names_data[field]:
            rows = {row["Key"]: row["Value"] for row in locale_data["Rows"]}
            names_lines.append(f"    {locale_data['Locale']!r}: {rows!r},")
        names_lines.extend(["}", ""])
    for field, const in (
        ("aliases", "LOCALE_ALIASES"),
        ("parents", "PARENT_LOCALES"),
        ("native_countries", "NATIVE_COUNTRIES"),
        ("native_languages", "NATIVE_LANGUAGES"),
    ):
        mapping = {row["Key"]: row["Value"] for row in names_data[field]}
        names_lines.extend([f"{const}: dict[str, str] = {mapping!r}", ""])

    group_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# License: Apache-2.0 for Choros group tables.",
        "",
        "from ._models import Group",
        "",
        "GROUPS: tuple[Group, ...] = (",
    ]
    for grp in groups_data:
        group_lines.append(
            "    Group("
            f"code={grp['code']!r}, "
            f"name={grp['name']!r}, "
            f"category={grp['category']!r}, "
            f"members={tuple(grp.get('members', ()))!r}),"
        )
    group_lines.extend([")", ""])

    locale_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# License: LGPL-2.1-or-later for iso-codes; Unicode-3.0 for CLDR;",
        "# CC0-1.0 for IANA Language Subtag Registry; Apache-2.0 for the rest.",
        "",
        "from ._models import CountryLanguage, Language, Script",
        "",
        "LANGUAGES: tuple[Language, ...] = (",
    ]
    for lang in locales_data["languages"]:
        locale_lines.append(
            "    Language("
            f"code={lang['code']!r}, "
            f"alpha2={lang.get('alpha2') or None!r}, "
            f"alpha3={lang.get('alpha3') or None!r}, "
            f"name={lang['name']!r}, "
            f"scope={lang.get('scope') or None!r}, "
            f"type={lang.get('type') or None!r}, "
            f"countries={tuple(lang.get('countries', ()))!r}),"
        )
    locale_lines.extend([")", "", "SCRIPTS: tuple[Script, ...] = ("])
    for sc in locales_data["scripts"]:
        locale_lines.append(
            "    Script("
            f"code={sc['code']!r}, "
            f"numeric={sc['numeric']!r}, "
            f"name={sc['name']!r}, "
            f"direction={sc['direction']!r}),"
        )
    locale_lines.extend(
        [
            ")",
            "",
            f"LANGUAGE_ALIASES: dict[str, str] = {dict(sorted(locales_data['language_aliases'].items()))!r}",
            "",
            f"LIKELY_SUBTAGS: dict[str, str] = {dict(sorted(locales_data['likely_subtags'].items()))!r}",
            "",
            "SPOKEN_BY_COUNTRY: dict[str, tuple[CountryLanguage, ...]] = {",
        ]
    )
    for cc, entries in sorted(locales_data["spoken_by_country"].items()):
        items = ", ".join(
            "CountryLanguage("
            f"language={e['language']!r}, "
            f"population_percent={float(e['population_percent'])!r}, "
            f"status={e.get('status', '')!r})"
            for e in entries
        )
        if len(entries) == 1:
            items += ","
        locale_lines.append(f"    {cc!r}: ({items}),")
    locale_lines.extend(
        [
            "}",
            "",
            f"REGIONS: tuple[str, ...] = {tuple(locales_data['regions'])!r}",
            "",
        ]
    )

    text_spec = importlib.util.spec_from_file_location("_text", PACKAGE / "_text.py")
    if text_spec is None or text_spec.loader is None:
        raise RuntimeError("failed to load _text.py")
    text_mod = importlib.util.module_from_spec(text_spec)
    text_spec.loader.exec_module(text_mod)
    fold_words = text_mod.words
    fold_mask = text_mod.rune_mask

    country_index_by_a2: dict[str, int] = {}
    country_by_ioc: dict[str, int] = {}
    country_by_fifa: dict[str, int] = {}
    country_by_tld: dict[str, int] = {}
    country_by_cc: dict[str, list[int]] = {}
    country_label_sets: list[set[str]] = [set() for _ in countries]

    def add_word(dst: set[str], raw: str | None) -> None:
        if raw:
            w = fold_words(raw)
            if w:
                dst.add(w)

    for idx, c in enumerate(countries):
        country_index_by_a2[c["alpha2"]] = idx
        if c.get("ioc"):
            country_by_ioc.setdefault(c["ioc"], idx)
        if c.get("fifa"):
            country_by_fifa.setdefault(c["fifa"], idx)
        if c.get("tld"):
            country_by_tld.setdefault(c["tld"].lower(), idx)
        for cc in c.get("calling_codes", ()):
            if cc:
                country_by_cc.setdefault(cc, []).append(idx)
        lbls = country_label_sets[idx]
        add_word(lbls, c["name"])
        add_word(lbls, c.get("official_name"))
        add_word(lbls, c.get("demonym"))
        for alias in c.get("aliases", ()):
            add_word(lbls, alias)

    for row in names_data["native_countries"]:
        idx_opt = country_index_by_a2.get(row["Key"])
        if idx_opt is not None:
            add_word(country_label_sets[idx_opt], row["Value"])
    for loc in names_data["countries"]:
        for row in loc["Rows"]:
            idx_opt = country_index_by_a2.get(row["Key"])
            if idx_opt is not None:
                val = row["Value"]
                add_word(country_label_sets[idx_opt], val.get("Name"))
                alt = val.get("Alt") or {}
                add_word(country_label_sets[idx_opt], alt.get("Short"))
                add_word(country_label_sets[idx_opt], alt.get("Variant"))

    country_by_cc_frozen = {
        cc: tuple(sorted(set(idxs))) for cc, idxs in sorted(country_by_cc.items())
    }

    cur_index_by_code: dict[str, int] = {}
    cur_adoption: list[int] = []
    cur_label_sets: list[set[str]] = [set() for _ in currencies]
    cur_by_sym: dict[str, list[int]] = {}
    cur_by_sym_lower: dict[str, list[int]] = {}

    def add_sym(sym: str | None, idx: int) -> None:
        if not sym:
            return
        exact_list = cur_by_sym.setdefault(sym, [])
        if idx not in exact_list:
            exact_list.append(idx)
        low_list = cur_by_sym_lower.setdefault(sym.lower(), [])
        if idx not in low_list:
            low_list.append(idx)

    for idx, cur in enumerate(currencies):
        cur_index_by_code[cur["code"]] = idx
        cur_adoption.append(len(cur.get("countries", ())))
        add_word(cur_label_sets[idx], cur["name"])
        add_sym(cur.get("symbol"), idx)

    for loc in names_data["currencies"]:
        for row in loc["Rows"]:
            idx_opt = cur_index_by_code.get(row["Key"])
            if idx_opt is not None:
                add_word(cur_label_sets[idx_opt], row["Value"])
    for loc in names_data["symbols"]:
        for row in loc["Rows"]:
            idx_opt = cur_index_by_code.get(row["Key"])
            if idx_opt is not None:
                add_sym(row["Value"], idx_opt)

    cur_by_sym_frozen = {
        sym: tuple(sorted(idxs, key=lambda i: (-cur_adoption[i], i)))
        for sym, idxs in sorted(cur_by_sym.items())
    }
    cur_by_sym_lower_frozen = {
        sym: tuple(sorted(idxs, key=lambda i: (-cur_adoption[i], i)))
        for sym, idxs in sorted(cur_by_sym_lower.items())
    }

    zones = timezones_data["zones"]
    tz_index_by_id: dict[str, int] = {}
    tz_label_sets: list[set[str]] = [set() for _ in zones]
    tz_country_indices: list[tuple[int, ...]] = []

    def add_zone_labels(dst: set[str], zid: str) -> None:
        add_word(dst, zid.replace("_", " "))
        parts = zid.split("/")
        if len(parts) >= 2:
            add_word(dst, parts[-1].replace("_", " "))
        if len(parts) >= 3:
            add_word(dst, f"{parts[-2]} {parts[-1]}".replace("_", " "))

    for idx, zone in enumerate(zones):
        zid = zone["id"]
        tz_index_by_id[zid] = idx
        add_zone_labels(tz_label_sets[idx], zid)
        for alias in zone.get("aliases", ()):
            add_zone_labels(tz_label_sets[idx], alias)
        add_word(tz_label_sets[idx], zone.get("comment"))
        tz_country_indices.append(
            tuple(
                country_index_by_a2[cc]
                for cc in zone.get("countries", ())
                if cc in country_index_by_a2
            )
        )

    for loc in names_data["timezone_cities"]:
        for row in loc["Rows"]:
            idx_opt = tz_index_by_id.get(row["Key"])
            if idx_opt is not None:
                add_word(tz_label_sets[idx_opt], row["Value"])

    def encode_labels(sets: list[set[str]]) -> list[str]:
        rows: list[str] = []
        for s in sets:
            entries = tuple((fold_mask(lbl), lbl) for lbl in sorted(s))
            rows.append(f"    {entries!r},")
        return rows

    search_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# License: LGPL-2.1-or-later for iso-codes data, Unicode-3.0 for CLDR,",
        "# Public domain for IANA tzdb, Apache-2.0 for the rest.",
        "",
        f"COUNTRY_BY_IOC: dict[str, int] = {dict(sorted(country_by_ioc.items()))!r}",
        f"COUNTRY_BY_FIFA: dict[str, int] = {dict(sorted(country_by_fifa.items()))!r}",
        f"COUNTRY_BY_TLD: dict[str, int] = {dict(sorted(country_by_tld.items()))!r}",
        f"COUNTRY_BY_CALLING_CODE: dict[str, tuple[int, ...]] = {country_by_cc_frozen!r}",
        "",
        "COUNTRY_LABELS: tuple[tuple[tuple[int, str], ...], ...] = (",
        *encode_labels(country_label_sets),
        ")",
        "",
        f"CURRENCY_BY_SYMBOL: dict[str, tuple[int, ...]] = {cur_by_sym_frozen!r}",
        f"CURRENCY_BY_SYMBOL_LOWER: dict[str, tuple[int, ...]] = {cur_by_sym_lower_frozen!r}",
        "",
        "CURRENCY_LABELS: tuple[tuple[tuple[int, str], ...], ...] = (",
        *encode_labels(cur_label_sets),
        ")",
        "",
        "TIMEZONE_LABELS: tuple[tuple[tuple[int, str], ...], ...] = (",
        *encode_labels(tz_label_sets),
        ")",
        "",
        f"TIMEZONE_COUNTRY_INDICES: tuple[tuple[int, ...], ...] = {tuple(tz_country_indices)!r}",
        "",
    ]

    lang_index_by_code: dict[str, int] = {}
    lang_label_sets: list[set[str]] = [set() for _ in locales_data["languages"]]
    for idx, lang in enumerate(locales_data["languages"]):
        lang_index_by_code[lang["code"]] = idx
        add_word(lang_label_sets[idx], lang["name"])
    for row in names_data["native_languages"]:
        idx_opt = lang_index_by_code.get(row["Key"])
        if idx_opt is not None:
            add_word(lang_label_sets[idx_opt], row["Value"])
    for loc in names_data["languages"]:
        for row in loc["Rows"]:
            idx_opt = lang_index_by_code.get(row["Key"])
            if idx_opt is not None:
                add_word(lang_label_sets[idx_opt], row["Value"])

    script_index_by_code: dict[str, int] = {}
    script_label_sets: list[set[str]] = [set() for _ in locales_data["scripts"]]
    for idx, sc in enumerate(locales_data["scripts"]):
        script_index_by_code[sc["code"]] = idx
        add_word(script_label_sets[idx], sc["name"])
    for loc in names_data["scripts"]:
        for row in loc["Rows"]:
            idx_opt = script_index_by_code.get(row["Key"])
            if idx_opt is not None:
                add_word(script_label_sets[idx_opt], row["Value"])

    group_index_by_code: dict[str, int] = {}
    group_label_sets: list[set[str]] = [set() for _ in groups_data]
    for idx, grp in enumerate(groups_data):
        group_index_by_code[grp["code"]] = idx
        add_word(group_label_sets[idx], grp["code"])
        add_word(group_label_sets[idx], grp["name"])
        add_word(group_label_sets[idx], grp.get("category"))
    for loc in names_data["groups"]:
        for row in loc["Rows"]:
            idx_opt = group_index_by_code.get(row["Key"])
            if idx_opt is not None:
                add_word(group_label_sets[idx_opt], row["Value"])

    search_locales_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# License: LGPL-2.1-or-later for iso-codes; Unicode-3.0 for CLDR;",
        "# CC0-1.0 for IANA and Wikidata labels; Apache-2.0 for the rest.",
        "",
        "LANGUAGE_LABELS: tuple[tuple[tuple[int, str], ...], ...] = (",
        *encode_labels(lang_label_sets),
        ")",
        "",
        "SCRIPT_LABELS: tuple[tuple[tuple[int, str], ...], ...] = (",
        *encode_labels(script_label_sets),
        ")",
        "",
        "GROUP_LABELS: tuple[tuple[tuple[int, str], ...], ...] = (",
        *encode_labels(group_label_sets),
        ")",
        "",
    ]

    sub_extras: dict[str, list[str]] = {}
    for subs_list in address_data["subdivisions"].values():
        for entry in subs_list:
            sub_code = entry.get("code")
            if sub_code:
                vals = sub_extras.setdefault(sub_code, [])
                if entry.get("name"):
                    vals.append(entry["name"])
                if entry.get("latin_name"):
                    vals.append(entry["latin_name"])

    sub_label_sets: list[set[str]] = [set() for _ in subdivisions]
    sub_country_ranges: dict[str, tuple[int, int]] = {}
    active_cc: str | None = None
    cc_start = 0
    for idx, sub in enumerate(subdivisions):
        cc = sub["country"]
        if active_cc is None:
            active_cc = cc
            cc_start = idx
        elif cc != active_cc:
            sub_country_ranges[active_cc] = (cc_start, idx)
            active_cc = cc
            cc_start = idx
        lbls = sub_label_sets[idx]
        name = sub["name"]
        add_word(lbls, name)
        if "[" in name:
            before, rest = name.split("[", 1)
            add_word(lbls, before)
            if "]" in rest:
                alt, _ = rest.split("]", 1)
                add_word(lbls, alt)
        if "," in name:
            before, _ = name.split(",", 1)
            add_word(lbls, before)
        for extra in sub_extras.get(sub["code"], ()):
            add_word(lbls, extra)
    if active_cc is not None:
        sub_country_ranges[active_cc] = (cc_start, len(subdivisions))

    search_subdivisions_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# License: LGPL-2.1-or-later for iso-codes; CC-BY-4.0 for Google Address Data Service",
        "# (libaddressinput); Apache-2.0 for the rest.",
        "",
        "SUBDIVISION_LABELS: tuple[tuple[tuple[int, str], ...], ...] = (",
        *encode_labels(sub_label_sets),
        ")",
        "",
        f"SUBDIVISION_COUNTRY_RANGES: dict[str, tuple[int, int]] = {dict(sorted(sub_country_ranges.items()))!r}",
        "",
    ]

    geo_borders = {k: tuple(v) for k, v in sorted(geo_data["borders"].items())}
    geo_landlocked = tuple(geo_data["landlocked"])
    geo_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# License: Apache-2.0.",
        "",
        "BORDERS: dict[str, tuple[str, ...]] = {",
        *[f"    {k!r}: {v!r}," for k, v in geo_borders.items()],
        "}",
        "",
        f"LANDLOCKED: tuple[str, ...] = {geo_landlocked!r}",
        "",
    ]

    historic_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# License: LGPL-2.1-or-later for iso-codes; Apache-2.0 for the rest.",
        "",
        "from ._models import HistoricCountry",
        "",
        "HISTORIC_COUNTRIES: tuple[HistoricCountry, ...] = (",
    ]
    for h in historic_data:
        withdrawn = h.get("withdrawn") or None
        successors = tuple(h.get("successors") or ())
        historic_lines.append(
            f"    HistoricCountry(code={h['code']!r}, alpha2={h['alpha2']!r}, "
            f"alpha3={h['alpha3']!r}, numeric={h.get('numeric', '')!r}, "
            f"name={h['name']!r}, withdrawn={withdrawn!r}, successors={successors!r}),"
        )
    historic_lines.extend(
        [
            ")",
            "",
            "BY_CODE: dict[str, HistoricCountry] = {h.code: h for h in HISTORIC_COUNTRIES}",
            "",
            "_by_former_lists: dict[str, list[HistoricCountry]] = {}",
            "_by_succ_lists: dict[str, list[HistoricCountry]] = {}",
            "for _h in HISTORIC_COUNTRIES:",
            "    _by_former_lists.setdefault(_h.alpha2, []).append(_h)",
            "    for _s in _h.successors:",
            "        _by_succ_lists.setdefault(_s, []).append(_h)",
            "BY_FORMER_ALPHA2: dict[str, tuple[HistoricCountry, ...]] = {",
            "    _k: tuple(_v) for _k, _v in _by_former_lists.items()",
            "}",
            "BY_SUCCESSOR: dict[str, tuple[HistoricCountry, ...]] = {",
            "    _k: tuple(_v) for _k, _v in _by_succ_lists.items()",
            "}",
            "del _by_former_lists, _by_succ_lists, _h",
            "",
        ]
    )

    preferences_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# License: Unicode-3.0 for Unicode CLDR data; Apache-2.0 for the rest.",
        "",
        "from ._models import Preferences",
        "",
        "PREFERENCES: tuple[Preferences, ...] = (",
    ]
    for p in preferences_data:
        pref_lang = p.get("preferred_language") or None
        preferences_lines.append(
            f"    Preferences(country={p['country']!r}, preferred_language={pref_lang!r}, "
            f"measurement_system={p['measurement_system']!r}, "
            f"temperature_unit={p['temperature_unit']!r}, paper_size={p['paper_size']!r}, "
            f"currency_pattern={p['currency_pattern']!r}, "
            f"decimal_separator={p['decimal_separator']!r}, "
            f"group_separator={p['group_separator']!r}, hour_cycle={p['hour_cycle']!r}, "
            f"date_order={p['date_order']!r}, date_format={p['date_format']!r}, "
            f"calendar={p['calendar']!r}, numbering_system={p['numbering_system']!r}, "
            f"first_day_of_week={p['first_day_of_week']!r}, "
            f"weekend_start={p['weekend_start']!r}, weekend_end={p['weekend_end']!r}),"
        )
    preferences_lines.extend(
        [
            ")",
            "",
            "BY_COUNTRY: dict[str, Preferences] = {p.country: p for p in PREFERENCES}",
            "",
        ]
    )

    travel_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# License: Apache-2.0.",
        "",
        "from ._models import ElectricalSupply, PlugInfo, PlugUsage, PlugVariant, SocketInfo, TravelInfo",
        "",
        "TRAVEL: tuple[TravelInfo, ...] = (",
    ]
    supply_rows: list[str] = []
    usage_rows: list[str] = []
    for t in travel_data["countries"]:
        cc = t["country"]
        driving = t.get("driving_side") or None
        voltage = int(t.get("voltage", 0))
        freq = int(t.get("frequency", 0))
        plugs = tuple(t.get("plug_types") or ())
        em_nums = tuple(t.get("emergency_numbers") or ())
        em_pat = t.get("emergency_pattern", "")
        travel_lines.append(
            f"    TravelInfo(country={cc!r}, driving_side={driving!r}, voltage={voltage!r}, "
            f"frequency={freq!r}, plug_types={plugs!r}, emergency_numbers={em_nums!r}, "
            f"emergency_pattern={em_pat!r}),"
        )
        supplies = t.get("electrical_supplies") or []
        if supplies:
            sup_str = ", ".join(
                f"ElectricalSupply(voltage={int(s['voltage'])!r}, frequency={int(s['frequency'])!r})"
                for s in supplies
            )
            supply_rows.append(f"    {cc!r}: ({sup_str},),")
        usages = t.get("plug_usages") or []
        if usages:
            u_items = [
                f"PlugUsage(type={u['type']!r}, status={u['status']!r}, "
                f"standard={u.get('standard') or None!r}, scope={u.get('scope') or None!r}, "
                f"authority={u.get('authority') or None!r}, source={u.get('source') or None!r}, "
                f"verified_on={u.get('verified_on') or None!r})"
                for u in usages
            ]
            usage_rows.append(f"    {cc!r}: ({', '.join(u_items)},),")
    travel_lines.extend(
        [
            ")",
            "",
            "BY_COUNTRY: dict[str, TravelInfo] = {t.country: t for t in TRAVEL}",
            "_by_side_lists: dict[str, list[TravelInfo]] = {}",
            "_by_plug_lists: dict[str, list[TravelInfo]] = {}",
            "for _t in TRAVEL:",
            "    if _t.driving_side is not None:",
            "        _by_side_lists.setdefault(_t.driving_side, []).append(_t)",
            "    for _p in _t.plug_types:",
            "        _by_plug_lists.setdefault(_p, []).append(_t)",
            "BY_DRIVING_SIDE: dict[str, tuple[TravelInfo, ...]] = {",
            "    _k: tuple(_v) for _k, _v in _by_side_lists.items()",
            "}",
            "BY_PLUG_TYPE: dict[str, tuple[TravelInfo, ...]] = {",
            "    _k: tuple(_v) for _k, _v in _by_plug_lists.items()",
            "}",
            "del _by_side_lists, _by_plug_lists, _t",
            "",
            "ELECTRICAL_SUPPLIES: dict[str, tuple[ElectricalSupply, ...]] = {",
            *supply_rows,
            "}",
            "",
            "PLUG_USAGES: dict[str, tuple[PlugUsage, ...]] = {",
            *usage_rows,
            "}",
            "",
            "PLUGS: dict[str, PlugInfo] = {",
        ]
    )
    plug_desc_rows: list[str] = []
    for p in travel_data["plugs"]:
        vars_str = ", ".join(
            f"PlugVariant(pins={int(v['pins'])!r}, grounded={bool(v['grounded'])!r}, "
            f"rated_amps={float(v['rated_amps'])!r})"
            for v in p["variants"]
        )
        travel_lines.append(
            f"    {p['type']!r}: PlugInfo(type={p['type']!r}, "
            f"description={p['description']!r}, variants=({vars_str},)),"
        )
        plug_desc_rows.append(f"    {p['type']!r}: {dict(sorted(p['descriptions'].items()))!r},")
    travel_lines.extend(
        [
            "}",
            "",
            "PLUG_DESCRIPTIONS: dict[str, dict[str, str]] = {",
            *plug_desc_rows,
            "}",
            "",
            "SOCKETS: dict[str, SocketInfo] = {",
        ]
    )
    for s in travel_data["sockets"]:
        acc = tuple(s.get("accepts") or ())
        vdep = tuple(s.get("variant_dependent") or ())
        travel_lines.append(
            f"    {s['type']!r}: SocketInfo(type={s['type']!r}, "
            f"accepts={acc!r}, variant_dependent={vdep!r}),"
        )
    travel_lines.extend(["}", ""])

    phone_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# License: Apache-2.0.",
        "",
        "from ._models import PhoneMetadata",
        "",
        "PHONE: tuple[PhoneMetadata, ...] = (",
    ]
    cc_main: dict[str, list[str]] = {}
    cc_other: dict[str, list[str]] = {}
    np_rule_rows: list[str] = []
    specific_rows: list[str] = []
    type_rows: list[str] = []
    format_rows: list[str] = []
    for p in phone_data:
        country = p["country"]
        cc = p["calling_code"]
        main = bool(p.get("main_country", False))
        if main:
            cc_main.setdefault(cc, []).append(country)
        else:
            cc_other.setdefault(cc, []).append(country)
        idd = p.get("international_prefix") or None
        np = p.get("national_prefix") or None
        ld = p.get("leading_digits") or None
        nat_pat = p.get("national_pattern", "")
        lengths = tuple(int(v) for v in (p.get("national_lengths") or ()))
        example = p.get("example_number") or None
        phone_lines.append(
            f"    PhoneMetadata(country={country!r}, calling_code={cc!r}, "
            f"main_country={main!r}, international_prefix={idd!r}, "
            f"national_prefix={np!r}, leading_digits={ld!r}, "
            f"national_pattern={nat_pat!r}, national_lengths={lengths!r}, "
            f"example_number={example!r}),"
        )
        np_rule = p.get("national_prefix_rule")
        if np_rule:
            np_rule_rows.append(
                f"    {country!r}: ({np_rule['pattern']!r}, {np_rule.get('transform', '')!r}),"
            )
        spec = p.get("specific_pattern", "")
        if spec:
            specific_rows.append(f"    {country!r}: {spec!r},")
        types = p.get("types")
        if types:
            tp_clean = {k: v for k, v in sorted(types.items()) if v}
            if tp_clean:
                type_rows.append(f"    {country!r}: {tp_clean!r},")
        fmts = p.get("formats") or []
        if fmts:
            f_tuples = tuple(
                (
                    f["pattern"],
                    f.get("format", ""),
                    f.get("intl_format", ""),
                    f.get("leading_digits", ""),
                    f.get("np_rule", ""),
                )
                for f in fmts
            )
            format_rows.append(f"    {country!r}: {f_tuples!r},")

    by_cc: dict[str, tuple[str, ...]] = {}
    for cc in sorted(set(cc_main) | set(cc_other)):
        by_cc[cc] = tuple(cc_main.get(cc, []) + cc_other.get(cc, []))

    phone_lines.extend(
        [
            ")",
            "",
            "BY_COUNTRY: dict[str, PhoneMetadata] = {p.country: p for p in PHONE}",
            "",
            "BY_CALLING_CODE: dict[str, tuple[str, ...]] = {",
            *[f"    {k!r}: {v!r}," for k, v in by_cc.items()],
            "}",
            "",
            "NATIONAL_PREFIX_RULES: dict[str, tuple[str, str]] = {",
            *np_rule_rows,
            "}",
            "",
            "SPECIFIC_PATTERNS: dict[str, str] = {",
            *specific_rows,
            "}",
            "",
            "TYPE_PATTERNS: dict[str, dict[str, str]] = {",
            *type_rows,
            "}",
            "",
            "FORMATS: dict[str, tuple[tuple[str, str, str, str, str], ...]] = {",
            *format_rows,
            "}",
            "",
        ]
    )

    address_lines = [
        "# @generated by python3 generate.py; do not edit.",
        f"# Source data: Choros data export {data_version}.",
        "# Address metadata from Google Address Data Service (libaddressinput),",
        "# licensed under CC BY 4.0; normalized and adapted by Choros.",
        "",
        "from ._models import AddressFormat, AddressSubdivisionFormat",
        "",
        "FORMATS: tuple[AddressFormat, ...] = (",
    ]
    for fmt in address_data["formats"]:
        address_lines.append(
            "    AddressFormat("
            f"country={fmt['country']!r}, "
            f"template={fmt['template']!r}, "
            f"latin_template={fmt.get('latin_template') or None!r}, "
            f"required={tuple(fmt.get('required') or ())!r}, "
            f"uppercase={tuple(fmt.get('uppercase') or ())!r}, "
            f"postal_code_pattern={fmt.get('postal_code_pattern') or None!r}, "
            f"postal_code_example={fmt.get('postal_code_example') or None!r}, "
            f"postal_code_type={fmt.get('postal_code_type') or None!r}, "
            f"state_type={fmt.get('state_type') or None!r}, "
            f"locality_type={fmt.get('locality_type') or None!r}, "
            f"sublocality_type={fmt.get('sublocality_type') or None!r}),"
        )
    address_lines.extend(
        [
            ")",
            "",
            "FORMATS_BY_COUNTRY: dict[str, AddressFormat] = {f.country: f for f in FORMATS}",
            "",
            "SUBDIVISIONS_BY_COUNTRY: dict[str, tuple[AddressSubdivisionFormat, ...]] = {",
        ]
    )
    for cc, subs_list in sorted(address_data["subdivisions"].items()):
        address_lines.append(f"    {cc!r}: (")
        for s in subs_list:
            sub_cc = s.get("country") or cc
            address_lines.append(
                "        AddressSubdivisionFormat("
                f"country={sub_cc!r}, "
                f"key={s['key']!r}, "
                f"code={s.get('code') or None!r}, "
                f"name={s.get('name') or None!r}, "
                f"latin_name={s.get('latin_name') or None!r}, "
                f"postal_code_pattern={s.get('postal_code_pattern') or None!r}, "
                f"postal_code_example={s.get('postal_code_example') or None!r}),"
            )
        address_lines.append("    ),")
    address_lines.extend(
        [
            "}",
            "",
            "SUBDIVISION_BY_CODE: dict[str, AddressSubdivisionFormat] = {",
            "    s.code: s",
            "    for subs in SUBDIVISIONS_BY_COUNTRY.values()",
            "    for s in subs",
            "    if s.code is not None",
            "}",
            "",
        ]
    )

    return {
        "_generated.py": "\n".join(lines),
        "_generated_subdivisions.py": "\n".join(subdivision_lines),
        "_generated_holidays.py": "\n".join(holiday_lines),
        "_generated_timezones.py": "\n".join(timezone_lines),
        "_generated_groups.py": "\n".join(group_lines),
        "_generated_locales.py": "\n".join(locale_lines),
        "_generated_geo.py": "\n".join(geo_lines),
        "_generated_historic.py": "\n".join(historic_lines),
        "_generated_preferences.py": "\n".join(preferences_lines),
        "_generated_travel.py": "\n".join(travel_lines),
        "_generated_phone.py": "\n".join(phone_lines),
        "_generated_address.py": "\n".join(address_lines),
        "_generated_names.py": "\n".join(names_lines),
        "_generated_search.py": "\n".join(search_lines),
        "_generated_search_locales.py": "\n".join(search_locales_lines),
        "_generated_search_subdivisions.py": "\n".join(search_subdivisions_lines),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit with an error if a generated module is out of date",
    )
    args = parser.parse_args()
    status = 0
    for name, expected in generate().items():
        output = PACKAGE / name
        if not args.check:
            output.write_text(expected, encoding="utf-8")
            print(f"wrote {output.relative_to(ROOT)}")
        elif not output.exists() or output.read_text(encoding="utf-8") != expected:
            print(f"{output.relative_to(ROOT)} is out of date", file=sys.stderr)
            status = 1
    return status


if __name__ == "__main__":
    raise SystemExit(main())
