"""Validate PBIP/PBIR schemas, report wiring, canvas bounds and data contracts."""
from base64 import b64decode
from gzip import decompress
import json
import re
from pathlib import Path
import sys
import tempfile
from urllib.parse import urlparse
from urllib.request import urlopen

from jsonschema.validators import validator_for
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

from clean import MODEL
from model import DEFINITION, MEASURES, POWERBI, ROOT
from report import DEF, PAGES

SCHEMAS = "https://developer.microsoft.com/json-schemas/"
SCHEMA_MIRROR = "https://raw.githubusercontent.com/microsoft/json-schemas/main/"
THEME = ("https://raw.githubusercontent.com/microsoft/powerbi-desktop-samples/main/"
         "Report%20Theme%20JSON%20Schema/reportThemeSchema-2.149.json")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate_schema(document, url, cache):
    def retrieve(uri):
        if uri.startswith(SCHEMAS):
            source = SCHEMA_MIRROR + uri.removeprefix(SCHEMAS)
        elif uri == THEME:
            source = uri
        else:
            raise ValueError(f"Unexpected schema reference {uri}")
        key = urlparse(source).path.lstrip("/")
        path = cache / key
        if not path.exists():
            with urlopen(source, timeout=35) as response:
                payload = response.read()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
        return Resource.from_contents(load(path), default_specification=DRAFT7)
    spec = retrieve(url).contents
    registry = Registry(retrieve=retrieve).with_resource(url, retrieve(url))
    return list(validator_for(spec)(spec, registry=registry).iter_errors(document))


def model_fields():
    import csv
    tables = {}
    for path in MODEL.glob("*.csv"):
        with path.open(encoding="utf-8", newline="") as stream:
            tables[path.stem] = set(next(csv.reader(stream)))
    return tables


def walk(value, aliases=None):
    if isinstance(value, dict):
        if "From" in value:
            aliases = {source["Name"]: source["Entity"] for source in value["From"]}
        yield value, aliases or {}
        for child in value.values():
            yield from walk(child, aliases)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child, aliases)


def check_embedded_snapshot(fields):
    for name in fields:
        table = (DEFINITION / "tables" / f"{name}.tmdl").read_text(encoding="utf-8")
        source, separator, _ = table.partition("}), BinaryEncoding.Base64)")
        assert separator and "Binary.Decompress" in source, name
        _, separator, payload = source.partition("Binary.FromText(Text.Combine({")
        assert separator, name
        chunks = re.findall(r'"([A-Za-z0-9+/=]+)"', payload)
        embedded = decompress(b64decode("".join(chunks), validate=True))
        assert embedded == (MODEL / f"{name}.csv").read_bytes(), name
    print(f"Reconstructed and verified all {len(fields)} embedded CSVs against the model exports.")


def report_contract():
    fields = model_fields()
    check_embedded_snapshot(fields)
    metadata = load(PAGES / "pages.json")
    folders = {p.name for p in PAGES.iterdir() if p.is_dir()}
    assert set(metadata["pageOrder"]) == folders and len(folders) == 7
    assert metadata["activePageName"] == metadata["pageOrder"][0]
    visible = count = 0
    for name in metadata["pageOrder"]:
        folder = PAGES / name
        page = load(folder / "page.json")
        assert page["name"] == name
        visible += page.get("visibility") != "HiddenInViewMode"
        boxes = []
        names = set()
        for file in folder.glob("visuals/*/visual.json"):
            viz = load(file)
            assert file.parent.name == viz["name"]
            names.add(viz["name"])
            count += 1
            pos = viz["position"]
            x, y, w, h = (pos[k] for k in ("x", "y", "width", "height"))
            assert x >= 0 and y >= 0 and x + w <= page["width"] and y + h <= page["height"], file
            assert not any(x < right and left < x+w and y < bottom and top < y+h
                           for left, top, right, bottom in boxes), file
            boxes.append((x, y, x+w, y+h))
            for node, local_filters in walk(viz):
                for kind in ("Column", "Measure"):
                    if kind in node:
                        member = node[kind]
                        src = member["Expression"]["SourceRef"]
                        entity = src.get("Entity") or local_filters[src["Source"]]
                        assert member["Property"] in (fields[entity] if kind == "Column" else MEASURES), (file, member)
                if "HierarchyLevel" in node:
                    hierarchy = node["HierarchyLevel"]
                    entity = hierarchy["Expression"]["Hierarchy"]["Expression"]["SourceRef"]["Entity"]
                    assert hierarchy["Level"] in fields[entity], (file, hierarchy)
                if "visualTooltip" in node:
                    target = node["visualTooltip"][0]["properties"]["section"]["expr"]["Literal"]["Value"].strip("'")
                    assert target in folders and load(PAGES / target / "page.json")["type"] == "Tooltip"
        for interaction in page.get("visualInteractions", []):
            assert {interaction["source"], interaction["target"]} <= names
            assert interaction["source"] != interaction["target"]
        if "pageBinding" in page:
            bound = page["pageBinding"]["parameters"][0]["boundFilter"]
            assert any(f["name"] == bound for f in page["filterConfig"]["filters"])
    assert visible == 5 and count > 70
    project = load(POWERBI / "RepairIQ.pbip")
    report = POWERBI / project["artifacts"][0]["report"]["path"]
    assert (report / load(report / "definition.pbir")["datasetReference"]["byPath"]["path"]).is_dir()
    manifest = load(DEF / "report.json")
    for package in manifest["resourcePackages"]:
        for item in package["items"]:
            assert (report / "StaticResources" / package["name"] / item["path"]).is_file()
    return visible, count


def main():
    cache = Path(tempfile.gettempdir()) / "repairiq-schema-cache"
    schema_files = [*POWERBI.rglob("*.json"), *POWERBI.glob("*.pbip"), *POWERBI.rglob("*.pbir"), *POWERBI.rglob("*.pbism")]
    failures = []
    checked = 0
    for file in sorted(schema_files):
        document = load(file)
        url = document.get("$schema")
        if file.name.endswith(".theme.json"):
            url = THEME
        if url:
            checked += 1
            for error in validate_schema(document, url, cache):
                location = "/".join(map(str, error.absolute_path))
                failures.append(f"{file.relative_to(ROOT)} @ {location}: {error.message[:200]}")
    if failures:
        sys.exit("\n".join(dict.fromkeys(failures)))
    pages, visuals = report_contract()
    print(f"Validated {checked} PBIP/PBIR/theme files, {pages} visible pages and {visuals} visual definitions.")
    print("Confirmed report and model paths, visual field references, hidden tooltip and drill-through binding, and nonoverlapping canvas positions.")


if __name__ == "__main__":
    main()
