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
