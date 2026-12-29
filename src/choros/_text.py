"""Keys for comparing codes and names."""

import unicodedata


def code_key(code: str) -> str:
    """Trim and uppercase a code, leaving other letters unchanged so they match nothing.

    ``str.upper`` maps some other letters to ASCII, such as "ß" to "SS".
    """
    code = code.strip()
    return code.upper() if code.isascii() else code


# Letters and apostrophes that NFKD leaves as they are.
_PLAIN = str.maketrans(
    {
        "æ": "ae",
        "ð": "d",
        "ø": "o",
        "þ": "th",
        "đ": "d",
        "ħ": "h",
        "ı": "i",
        "ĸ": "k",
        "ŀ": "l",
        "ł": "l",
        "ŉ": "n",
        "ŋ": "n",
        "œ": "oe",
        "ŧ": "t",
        "\u2018": "'",
        "\u2019": "'",
        "\u02bc": "'",
    }
)


def name_key(value: str) -> str:
    """Fold a name for comparison: lowercase, without space around it or Latin diacritics."""
    normalized = unicodedata.normalize("NFKD", value.casefold().strip()).translate(_PLAIN)
    return "".join(char for char in normalized if not unicodedata.combining(char))


# Exact Go textfold.foldLatin mapping.
_FOLD_LATIN = str.maketrans(
    {
        "\u2018": "'",
        "\u2019": "'",
        "\u02bc": "'",
        "à": "a",
        "á": "a",
        "â": "a",
        "ã": "a",
        "ä": "a",
        "å": "a",
        "æ": "ae",
        "ç": "c",
        "è": "e",
        "é": "e",
        "ê": "e",
        "ë": "e",
        "ì": "i",
        "í": "i",
        "î": "i",
        "ï": "i",
        "ð": "d",
        "ñ": "n",
        "ò": "o",
        "ó": "o",
        "ô": "o",
        "õ": "o",
        "ö": "o",
        "ø": "o",
        "ù": "u",
        "ú": "u",
        "û": "u",
        "ü": "u",
        "ý": "y",
        "ÿ": "y",
        "þ": "th",
        "ß": "ss",
        "ā": "a",
        "ă": "a",
        "ą": "a",
        "ć": "c",
        "ĉ": "c",
        "ċ": "c",
        "č": "c",
        "ď": "d",
        "đ": "d",
        "ē": "e",
        "ĕ": "e",
        "ė": "e",
        "ę": "e",
        "ě": "e",
        "ĝ": "g",
        "ğ": "g",
        "ġ": "g",
        "ģ": "g",
        "ĥ": "h",
        "ħ": "h",
        "ĩ": "i",
        "ī": "i",
        "ĭ": "i",
        "į": "i",
        "ı": "i",
        "ĳ": "ij",
        "ĵ": "j",
        "ķ": "k",
        "ĸ": "k",
        "ĺ": "l",
        "ļ": "l",
        "ľ": "l",
        "ŀ": "l",
        "ł": "l",
        "ń": "n",
        "ņ": "n",
        "ň": "n",
        "ŉ": "n",
        "ŋ": "n",
        "ō": "o",
        "ŏ": "o",
        "ő": "o",
        "œ": "oe",
        "ŕ": "r",
        "ŗ": "r",
        "ř": "r",
        "ś": "s",
        "ŝ": "s",
        "ş": "s",
        "š": "s",
        "ţ": "t",
        "ť": "t",
        "ŧ": "t",
        "ũ": "u",
        "ū": "u",
        "ŭ": "u",
        "ů": "u",
        "ű": "u",
        "ų": "u",
        "ŵ": "w",
        "ŷ": "y",
        "ź": "z",
        "ż": "z",
        "ž": "z",
        "ơ": "o",
        "ư": "u",
        "ș": "s",
        "ț": "t",
        "ạ": "a",
        "ả": "a",
        "ấ": "a",
        "ầ": "a",
        "ẩ": "a",
        "ẫ": "a",
        "ậ": "a",
        "ắ": "a",
        "ằ": "a",
        "ẳ": "a",
        "ẵ": "a",
        "ặ": "a",
        "ẹ": "e",
        "ẻ": "e",
        "ẽ": "e",
        "ế": "e",
        "ề": "e",
        "ể": "e",
        "ễ": "e",
        "ệ": "e",
        "ỉ": "i",
        "ị": "i",
        "ọ": "o",
        "ỏ": "o",
        "ố": "o",
        "ồ": "o",
        "ổ": "o",
        "ỗ": "o",
        "ộ": "o",
        "ớ": "o",
        "ờ": "o",
        "ở": "o",
        "ỡ": "o",
        "ợ": "o",
        "ụ": "u",
        "ủ": "u",
        "ứ": "u",
        "ừ": "u",
        "ử": "u",
        "ữ": "u",
        "ự": "u",
        "ỳ": "y",
        "ỵ": "y",
        "ỷ": "y",
        "ỹ": "y",
        "ḉ": "c",
        "ḍ": "d",
        "ḥ": "h",
        "ṇ": "n",
        "ṛ": "r",
        "ṣ": "s",
        "ṭ": "t",
        "ẓ": "z",
    }
)

# Nonspacing marks removed by Go's textfold.Fold: Mn in Inherited, Arabic, Hebrew,
# plus Devanagari nukta (U+093C).
_DIACRITIC_RANGES: tuple[tuple[int, int], ...] = (
    (0x0300, 0x036F),
    (0x0485, 0x0486),
    (0x0591, 0x05BD),
    (0x05BF, 0x05BF),
    (0x05C1, 0x05C2),
    (0x05C4, 0x05C5),
    (0x05C7, 0x05C7),
    (0x0610, 0x061A),
    (0x064B, 0x065F),
    (0x0670, 0x0670),
    (0x06D6, 0x06DC),
    (0x06DF, 0x06E4),
    (0x06E7, 0x06E8),
    (0x06EA, 0x06ED),
    (0x0897, 0x089F),
    (0x08CA, 0x08E1),
    (0x08E3, 0x08FF),
    (0x093C, 0x093C),
    (0x0951, 0x0954),
    (0x1AB0, 0x1ABD),
    (0x1ABF, 0x1ADD),
    (0x1AE0, 0x1AEB),
    (0x1CD0, 0x1CD2),
    (0x1CD4, 0x1CE0),
    (0x1CE2, 0x1CE8),
    (0x1CED, 0x1CED),
    (0x1CF4, 0x1CF4),
    (0x1CF8, 0x1CF9),
    (0x1DC0, 0x1DFF),
    (0x20D0, 0x20DC),
    (0x20E1, 0x20E1),
    (0x20E5, 0x20F0),
    (0x302A, 0x302D),
    (0x3099, 0x309A),
    (0xFB1E, 0xFB1E),
    (0xFE00, 0xFE0F),
    (0xFE20, 0xFE2D),
    (0x101FD, 0x101FD),
    (0x102E0, 0x102E0),
    (0x10EFA, 0x10EFF),
    (0x1133B, 0x1133B),
    (0x1CF00, 0x1CF2D),
    (0x1CF30, 0x1CF46),
    (0x1D167, 0x1D169),
    (0x1D17B, 0x1D182),
    (0x1D185, 0x1D18B),
    (0x1D1AA, 0x1D1AD),
    (0xE0100, 0xE01EF),
)

_DIACRITIC_TABLE = {cp: None for lo, hi in _DIACRITIC_RANGES for cp in range(lo, hi + 1)}
_SEARCH_TRANSLATION = {**_DIACRITIC_TABLE, **_FOLD_LATIN}


def fold_search(value: str) -> str:
    """Fold text identically to Go's ``textfold.Fold``."""
    trimmed = value.strip()
    if not trimmed:
        return ""
    if trimmed.isascii():
        return trimmed.lower()
    return trimmed.lower().translate(_SEARCH_TRANSLATION)


def _is_word_char(char: str) -> bool:
    cat = unicodedata.category(char)
    return cat[0] in ("L", "N") or cat in ("Mn", "Mc")


def words(value: str) -> str:
    """Fold text and join maximal runs of letters, numbers, and Mn/Mc marks with spaces."""
    folded = fold_search(value)
    if not folded:
        return ""
    parts: list[str] = []
    current: list[str] = []
    for char in folded:
        if _is_word_char(char):
            current.append(char)
        elif current:
            parts.append("".join(current))
            current.clear()
    if current:
        parts.append("".join(current))
    return " ".join(parts)


def rune_mask(value: str) -> int:
    """Return a 64-bit rune fingerprint matching Go's ``textfold.RuneMask``."""
    mask = 0
    for char in value:
        mask |= 1 << (ord(char) & 63)
    return mask
