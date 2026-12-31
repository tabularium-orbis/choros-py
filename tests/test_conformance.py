"""Run every test case of the data export, which record the results of the Go library."""

import datetime
import json
import unittest
from pathlib import Path
from typing import Any

from choros import (
    AddressInput,
    Coordinates,
    address,
    country,
    currency,
    geo,
    group,
    historic,
    holidays,
    locale,
    names,
    phone,
    preferences,
    search,
    subdivision,
    timezone,
    travel,
)

CASES = Path(__file__).resolve().parent.parent / "data" / "conformance.json"
MODULES = {"country": country, "currency": currency, "subdivision": subdivision}
CODES = {"country": "alpha2", "currency": "code", "subdivision": "code"}


def _call_holiday(function: str, args: list[Any]) -> tuple[Any, str | None]:
    cal = holidays.calendar(str(args[0]))
    try:
        if function == "coverage":
            return list(cal.coverage()), None
        if function == "is_holiday":
            return cal.is_holiday(datetime.date.fromisoformat(args[1])), None
        if function == "makeup_workdays":
            return [m.date.isoformat() for m in cal.makeup_workdays(int(args[1]))], None
        if function == "is_makeup_workday":
            return cal.is_makeup_workday(datetime.date.fromisoformat(args[1])), None
        if function == "is_business_day":
            return cal.is_business_day(datetime.date.fromisoformat(args[1])), None
        if function == "business_days_between":
            return (
                cal.business_days_between(
                    datetime.date.fromisoformat(args[1]),
                    datetime.date.fromisoformat(args[2]),
                ),
                None,
            )
        if function == "add_business_days":
            result = cal.add_business_days(datetime.date.fromisoformat(args[1]), int(args[2]))
            return result.isoformat(), None
        if function == "next_holiday":
            return cal.next_holiday(datetime.date.fromisoformat(args[1])).date.isoformat(), None
    except holidays.NoCoverageError:
        return None, "no_coverage"
    raise AssertionError(f"unhandled holiday function {function}")


def _call_timezone(function: str, args: list[Any]) -> Any:
    if function == "by_id":
        z = timezone.by_id(str(args[0]))
        return z.id if z is not None else None
    if function == "canonical":
        return timezone.canonical(str(args[0]))
    if function == "resolve":
        z = timezone.resolve(str(args[0]))
        return z.id if z is not None else None
    if function == "is_alias":
        return timezone.is_alias(str(args[0]))
    if function == "aliases":
        return list(timezone.aliases(str(args[0])))
    if function == "countries_for":
        return list(timezone.countries_for(str(args[0])))
    if function == "by_country":
        return [z.id for z in timezone.by_country(str(args[0]))]
    if function == "from_windows":
        territory = str(args[1]) if len(args) > 1 else None
        return timezone.from_windows(str(args[0]), territory)
    if function == "to_windows":
        return timezone.to_windows(str(args[0]))
    if function == "nearest":
        res = timezone.nearest(Coordinates(latitude=float(args[0]), longitude=float(args[1])))
        return res[0].id if res is not None else None
    raise AssertionError(f"unhandled timezone function {function}")


def _call_group(function: str, args: list[Any]) -> Any:
    if function == "by_code":
        g = group.by_code(str(args[0]))
        return g.code if g is not None else None
    if function == "members":
        return list(group.members(str(args[0])))
    if function == "is_member":
        return group.is_member(str(args[0]), str(args[1]))
    if function == "by_country":
        return [g.code for g in group.by_country(str(args[0]))]
    if function == "by_category":
        return [g.code for g in group.by_category(str(args[0]))]
    raise AssertionError(f"unhandled group function {function}")


def _call_locale(function: str, args: list[Any]) -> tuple[Any, str | None]:
    if function == "by_language":
        lang = locale.by_language(str(args[0]))
        return (lang.code if lang is not None else None), None
    if function == "by_script":
        sc = locale.by_script(str(args[0]))
        return (sc.code if sc is not None else None), None
    if function == "likely_script":
        sc = locale.likely_script(str(args[0]))
        return (sc.code if sc is not None else None), None
    if function == "by_country":
        return [lang.code for lang in locale.by_country(str(args[0]))], None
    if function == "spoken_in":
        return [entry.language for entry in locale.spoken_in(str(args[0]))], None
    if function == "official_in":
        return [lang.code for lang in locale.official_in(str(args[0]))], None
    if function == "parse_bcp47":
        try:
            return str(locale.parse_bcp47(str(args[0]))), None
        except locale.InvalidTagError:
            return None, "invalid_tag"
    if function == "maximize":
        return str(locale.parse_bcp47(str(args[0])).maximize()), None
    if function == "minimize":
        return str(locale.parse_bcp47(str(args[0])).minimize()), None
    if function == "script_direction":
        return locale.parse_bcp47(str(args[0])).script_direction(), None
    if function == "match_accept_language":
        supported = [locale.parse_bcp47(str(tag)) for tag in args[1]]
        matched = locale.match_accept_language(str(args[0]), supported)
        return (str(matched) if matched is not None else None), None
    raise AssertionError(f"unhandled locale function {function}")


def _call_geo(function: str, args: list[Any]) -> Any:
    if function == "neighbors":
        return list(geo.neighbors(str(args[0])))
    if function == "shares_border":
        return geo.shares_border(str(args[0]), str(args[1]))
    if function == "has_land_borders":
        return geo.has_land_borders(str(args[0]))
    if function == "is_landlocked":
        return geo.is_landlocked(str(args[0]))
    if function == "landlocked":
        return list(geo.landlocked())
    if function == "distance_km":
        return geo.distance_km(str(args[0]), str(args[1]))
    if function == "distance_miles":
        return geo.distance_miles(str(args[0]), str(args[1]))
    if function == "bearing":
        return geo.bearing(str(args[0]), str(args[1]))
    if function == "nearest":
        res = geo.nearest(Coordinates(latitude=float(args[0]), longitude=float(args[1])))
        return res[0].alpha2 if res is not None else None
    raise AssertionError(f"unhandled geo function {function}")


def _call_historic(function: str, args: list[Any]) -> Any:
    if function == "by_code":
        entry = historic.by_code(str(args[0]))
        return entry.code if entry is not None else None
    if function == "by_former_alpha2":
        return [h.code for h in historic.by_former_alpha2(str(args[0]))]
    if function == "by_successor":
        return [h.code for h in historic.by_successor(str(args[0]))]
    raise AssertionError(f"unhandled historic function {function}")


def _call_preferences(function: str, args: list[Any]) -> Any:
    if function == "by_country":
        entry = preferences.by_country(str(args[0]))
        return entry.country if entry is not None else None
    if function == "is_weekend":
        return preferences.is_weekend(str(args[0]), datetime.date.fromisoformat(args[1]))
    if function == "is_business_day":
        return preferences.is_business_day(str(args[0]), datetime.date.fromisoformat(args[1]))
    if function == "next_business_day":
        return preferences.next_business_day(
            str(args[0]), datetime.date.fromisoformat(args[1])
        ).isoformat()
    if function == "add_business_days":
        return preferences.add_business_days(
            str(args[0]), datetime.date.fromisoformat(args[1]), int(args[2])
        ).isoformat()
    if function == "business_days_between":
        return preferences.business_days_between(
            str(args[0]),
            datetime.date.fromisoformat(args[1]),
            datetime.date.fromisoformat(args[2]),
        )
    raise AssertionError(f"unhandled preferences function {function}")


def _call_travel(function: str, args: list[Any]) -> Any:
    if function == "by_country":
        entry = travel.by_country(str(args[0]))
        return entry.country if entry is not None else None
    if function == "by_driving_side":
        return [t.country for t in travel.by_driving_side(str(args[0]))]
    if function == "by_plug_type":
        return [t.country for t in travel.by_plug_type(str(args[0]))]
    if function == "is_emergency_number":
        return travel.is_emergency_number(str(args[0]), str(args[1]))
    if function == "electrical_supplies":
        return [[s.voltage, s.frequency] for s in travel.electrical_supplies(str(args[0]))]
    if function == "plug_details":
        p = travel.plug_details(str(args[0]))
        return p.type if p is not None else None
    if function == "plug_description":
        return travel.plug_description(str(args[0]), str(args[1]))
    if function == "socket_details":
        s = travel.socket_details(str(args[0]))
        if s is None:
            return None
        return {"accepts": list(s.accepts), "variant_dependent": list(s.variant_dependent)}
    if function == "plug_usages":
        return [[u.type, u.status] for u in travel.plug_usages(str(args[0]))]
    raise AssertionError(f"unhandled travel function {function}")


def _call_phone(function: str, args: list[Any]) -> tuple[Any, str | None]:
    if function == "by_country":
        m = phone.by_country(str(args[0]))
        return (m.country if m is not None else None), None
    if function == "validate_national":
        return phone.validate_national(str(args[0]), str(args[1])), None
    if function == "validate_e164":
        return phone.validate_e164(str(args[0])), None
    if function == "classify":
        return phone.classify(str(args[0]), str(args[1])), None
    if function == "format_e164":
        return phone.format_e164(str(args[0]), str(args[1])), None
    if function == "format_national":
        return phone.format_national(str(args[0]), str(args[1])), None
    if function == "format_international":
        return phone.format_international(str(args[0]), str(args[1])), None
    if function == "format_dialing":
        return phone.format_dialing(str(args[0]), str(args[1]), str(args[2])), None
    if function == "rfc3966":
        return phone.format_rfc3966(str(args[0]), str(args[1])), None
    try:
        if function == "parse_e164":
            n = phone.parse_e164(str(args[0]))
            return {"country": n.country, "e164": n.e164, "type": n.type}, None
        if function == "parse_e164_candidates":
            return [n.country for n in phone.parse_e164_candidates(str(args[0]))], None
        if function == "parse":
            n = phone.parse(str(args[0]), str(args[1]))
            return {"country": n.country, "e164": n.e164, "type": n.type}, None
        if function == "parse_with_extension":
            n, ext = phone.parse_with_extension(str(args[0]), str(args[1]))
            return {
                "country": n.country,
                "e164": n.e164,
                "type": n.type,
                "extension": ext,
            }, None
    except phone.InvalidNumberError:
        return None, "invalid_number"
    raise AssertionError(f"unhandled phone function {function}")


def _address_input(raw: dict[str, Any]) -> AddressInput:
    return AddressInput(
        name=str(raw.get("name", "")),
        organization=str(raw.get("organization", "")),
        street_lines=tuple(str(line) for line in (raw.get("street_lines") or ())),
        dependent_locality=str(raw.get("dependent_locality", "")),
        city=str(raw.get("city", "")),
        state=str(raw.get("state", "")),
        postal_code=str(raw.get("postal_code", "")),
        sorting_code=str(raw.get("sorting_code", "")),
    )


def _call_address(function: str, args: list[Any]) -> Any:
    if function == "by_country":
        fmt = address.by_country(str(args[0]))
        return fmt.country if fmt is not None else None
    if function == "requires_field":
        return address.requires_field(str(args[0]), str(args[1]))
    if function == "subdivisions":
        return [s.key for s in address.subdivisions(str(args[0]))]
    if function == "by_subdivision":
        sub = address.by_subdivision(str(args[0]))
        return sub.key if sub is not None else None
    if function == "validate_postal_code":
        return address.validate_postal_code(str(args[0]), str(args[1]))
    if function == "validate_subdivision_postal_code":
        return address.validate_subdivision_postal_code(str(args[0]), str(args[1]), str(args[2]))
    if function == "render":
        return list(address.render(str(args[0]), _address_input(args[1])))
    if function == "render_latin":
        return list(address.render_latin(str(args[0]), _address_input(args[1])))
    if function == "validate":
        return [
            [iss.field or "", iss.code]
            for iss in address.validate(str(args[0]), _address_input(args[1]))
        ]
    raise AssertionError(f"unhandled address function {function}")


class ConformanceTest(unittest.TestCase):
    def test_lookups_and_holidays_match_the_go_library(self) -> None:
        checked = 0
        for case in json.loads(CASES.read_text(encoding="utf-8")):
            module, function = case["function"].split(".")
            args = case["args"] or []
            with self.subTest(function=case["function"], args=args):
                if module == "holidays":
                    got, got_error = _call_holiday(function, args)
                    want_error = case.get("error")
                    self.assertEqual(got_error, want_error)
                    if want_error is None:
                        self.assertEqual(got, case["want"])
                elif module == "timezone":
                    self.assertEqual(_call_timezone(function, args), case["want"])
                elif module == "group":
                    self.assertEqual(_call_group(function, args), case["want"])
                elif module == "locale":
                    got, got_error = _call_locale(function, args)
                    want_error = case.get("error")
                    self.assertEqual(got_error, want_error)
                    if want_error is None:
                        self.assertEqual(got, case["want"])
                elif module == "geo":
                    got = _call_geo(function, args)
                    want = case["want"]
                    if isinstance(want, (int, float)) and not isinstance(want, bool):
                        self.assertIsNotNone(got)
                        self.assertAlmostEqual(got, want, delta=1e-6)
                    else:
                        self.assertEqual(got, want)
                elif module == "historic":
                    self.assertEqual(_call_historic(function, args), case["want"])
                elif module == "preferences":
                    self.assertEqual(_call_preferences(function, args), case["want"])
                elif module == "travel":
                    self.assertEqual(_call_travel(function, args), case["want"])
                elif module == "phone":
                    got, got_error = _call_phone(function, args)
                    want_error = case.get("error")
                    self.assertEqual(got_error, want_error)
                    if want_error is None:
                        self.assertEqual(got, case["want"])
                elif module == "address":
                    self.assertEqual(_call_address(function, args), case["want"])
                elif module == "names":
                    got = getattr(names, function)(*args)
                    self.assertEqual(got, case["want"])
                elif module == "search":
                    records = getattr(search, function)(*args)
                    attr = {
                        "countries": "alpha2",
                        "currencies": "code",
                        "timezones": "id",
                        "languages": "code",
                        "scripts": "code",
                        "groups": "code",
                        "subdivisions": "code",
                    }[function]
                    self.assertEqual([getattr(r, attr) for r in records], case["want"])
                else:
                    got = getattr(MODULES[module], function)(*args)
                    if isinstance(got, tuple):
                        got = [getattr(record, CODES[module]) for record in got]
                    elif got is not None:
                        got = getattr(got, CODES[module])
                    self.assertEqual(got, case["want"])
            checked += 1
        self.assertGreater(checked, 4700)


if __name__ == "__main__":
    unittest.main()
