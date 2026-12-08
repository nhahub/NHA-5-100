"""Set the PBIP model's CSV location for the current machine before opening it."""
import argparse
from pathlib import Path
import os
import re

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "data" / "clean" / "model"
EXPRESSIONS = (ROOT / "powerbi" / "RepairIQ.SemanticModel" / "definition" / "expressions.tmdl")
TABLES = {"Age", "Barrier", "Brand", "Calendar", "Category", "Country", "Fault", "Outcome", "Provider", "Repair"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", action="store_true", help="Print the directory without editing the model.")
    args = parser.parse_args()
    for table in sorted(TABLES):
        if not (FOLDER / (table + ".csv")).is_file():
            parser.error(f"Missing {table}.csv in {FOLDER}")
    location = str(FOLDER.resolve()) + os.sep
    print(location)
    if args.show:
        return
    literal = location.replace("#", "#(#)").replace('"', '""')
    old = EXPRESSIONS.read_text(encoding="utf-8")
    new, matches = re.subn(r'^expression DataFolder = ".*" meta ', lambda _: f'expression DataFolder = "{literal}" meta ',
                           old, flags=re.MULTILINE)
    if matches != 1:
        parser.error("The model's DataFolder expression could not be located.")
    EXPRESSIONS.write_text(new, encoding="utf-8", newline="\n")
    print("DataFolder set. Open powerbi/RepairIQ.pbip and refresh all tables.")


if __name__ == "__main__":
    main()
