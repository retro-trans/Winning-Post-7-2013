"""Generate an English-only catalog from reviewed working JSON."""

import argparse
import json
from pathlib import Path
import re


JAPANESE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f]")


def validate(value):
    if isinstance(value, dict):
        for key, entry in value.items():
            if JAPANESE.search(key):
                raise ValueError(f"Japanese text in output key {key!r}")
            validate(entry)
    elif isinstance(value, str):
        if JAPANESE.search(value):
            raise ValueError("Japanese text remains in an English value")
    else:
        raise ValueError("The preview catalog accepts only objects and translated string values")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    catalog = json.loads(args.source.read_text(encoding="utf-8"))
    if not isinstance(catalog, dict):
        raise ValueError("Catalog must be a JSON object")
    result = {}
    for key, value in catalog.items():
        if isinstance(value, dict) and "en" in value:
            if value["en"]:
                result[key] = value["en"]
        else:
            result[key] = value
    validate(result)
    source_is_english = args.source.name.endswith(".en.json")
    output = args.source if source_is_english else args.source.with_suffix(".en.json")
    print(f"{len(result)} records verified. Output: {output}")
    if args.write:
        if source_is_english:
            raise ValueError("Use a working catalog as the source of a write")
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
