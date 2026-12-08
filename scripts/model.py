"""Generate RepairIQ's TMDL model and DAX reference."""
from base64 import b64encode
from csv import reader
from gzip import compress
import json
from textwrap import wrap
from uuid import NAMESPACE_URL, uuid5

from clean import MODEL, ROOT

POWERBI = ROOT / "powerbi"
SEMANTIC = POWERBI / "RepairIQ.SemanticModel"
DEFINITION = SEMANTIC / "definition"
MICROSOFT = "https://developer.microsoft.com/json-schemas/fabric"
COUNT, PCT, DECIMAL = "#,0", "0.0%", "0.0"
MEASURES = {}


def metric(name, description, code, fmt=COUNT, folder="Repairs", hidden=False):
    MEASURES[name] = (description, code.strip(), fmt, folder, hidden)


metric("Attempts", "One row per unique community repair attempt in the current filters.", "COUNTROWS('Repair')")
for name, outcome in [("Fixed", "Fixed"), ("Repairable", "Repairable"), ("End of life", "End of life"),
                      ("Unknown outcome", "Unknown")]:
    metric(name, f"Attempts reported as {outcome}. Zero when the cohort exists but has none.", f"""
VAR Matching = CALCULATE([Attempts], KEEPFILTERS('Outcome'[Outcome] = "{outcome}"))
RETURN IF(NOT ISBLANK([Attempts]), COALESCE(Matching, 0))
""")
metric("Success rate", "Fixed divided by all attempts, including unknown outcomes.", "DIVIDE([Fixed], [Attempts])", PCT)
metric("End-of-life rate", "End of life divided by all attempts.", "DIVIDE([End of life], [Attempts])", PCT)
metric("Unsuccessful", "Combined Repairable and End of life. Unknown outcomes are excluded from the numerator.",
       "[Repairable] + [End of life]")
metric("Locations", "Distinct country or territory keys represented by the selected attempts.",
       "DISTINCTCOUNT('Repair'[CountryKey])")
metric("Brand coverage", "Attempts with a named normalized brand divided by all attempts.", """
VAR Known = CALCULATE([Attempts], KEEPFILTERS('Brand'[Brand] <> "Unknown"))
RETURN DIVIDE(COALESCE(Known, 0), [Attempts])
""", PCT)
for table in ["Category", "Country"]:
    metric(f"{table} attempts rank", f"Ranks {table.lower()} values by attempts within the external selection.", f"""
IF(NOT ISBLANK([Attempts]), RANKX(ALLSELECTED('{table}'[{table}]), [Attempts], , DESC, DENSE))
""", folder="Display filters", hidden=True)
metric("Known brand attempts", "Attempt counts for named brands. Unknown brand is excluded.", """
CALCULATE([Attempts], KEEPFILTERS('Brand'[Brand] <> "Unknown"))
""", folder="Display filters", hidden=True)
metric("Brand attempts rank", "Ranks named brands with at least 25 attempts by attempt count within the external selection.", """
VAR CurrentAttempts = [Known brand attempts]
RETURN
    IF(
        CurrentAttempts >= 25,
        RANKX(
            FILTER(ALLSELECTED('Brand'[Brand]), [Known brand attempts] >= 25),
            [Known brand attempts], CurrentAttempts, DESC, DENSE
        )
    )
""", folder="Display filters", hidden=True)
metric("Eligible success rate", "Success rate displayed for segments with at least 500 attempts.", """
IF([Attempts] >= 500, [Success rate])
""", PCT, "Decisions")
metric("Priority end-of-life rank", "Ranks categories with at least 500 attempts and some end-of-life outcomes by their end-of-life count.", """
VAR CurrentEOL = [End of life]
RETURN
    IF(
        [Attempts] >= 500 && CurrentEOL > 0,
        RANKX(
            FILTER(ALLSELECTED('Category'[Category]), [Attempts] >= 500 && [End of life] > 0),
            [End of life], CurrentEOL, DESC, DENSE
        )
    )
""", folder="Decisions")
metric("Share of selected end-of-life", "Category end-of-life count divided by end-of-life attempts across externally selected categories.", """
DIVIDE([End of life], CALCULATE([End of life], ALLSELECTED('Category'[Category])))
""", PCT, "Decisions")
metric("Logged barriers", "End-of-life attempts with one of the six documented ORDS barrier reasons.", """
CALCULATE(
    [Attempts],
    KEEPFILTERS('Outcome'[Outcome] = "End of life"),
    KEEPFILTERS(NOT ('Barrier'[Barrier] IN {"Not recorded", "Not applicable"}))
)
""", folder="Barriers")
metric("Barrier coverage", "Logged barriers divided by all end-of-life attempts in the current filters.", """
DIVIDE(COALESCE([Logged barriers], 0), [End of life])
""", PCT, "Barriers")
metric("Parts barriers", "End-of-life attempts citing unavailable or expensive spare parts.", """
CALCULATE(
    [Attempts],
    KEEPFILTERS('Outcome'[Outcome] = "End of life"),
    KEEPFILTERS('Barrier'[Barrier] IN {"Spare parts not available", "Spare parts too expensive"})
)
""", folder="Barriers")
for label, reason in [
    ("Parts unavailable", "Spare parts not available"),
    ("Parts too expensive", "Spare parts too expensive"),
]:
    metric(label, f"End-of-life attempts with the documented reason: {reason}.", f"""
CALCULATE([Parts barriers], KEEPFILTERS('Barrier'[Barrier] = "{reason}"))
""", folder="Barriers")

metric("Parts barrier category rank", "Ranks categories with recorded parts barriers by their count within the external selection.", """
IF(
    [Parts barriers] > 0,
    RANKX(ALLSELECTED('Category'[Category]), [Parts barriers], , DESC, DENSE)
)
""", folder="Display filters", hidden=True)
metric("Parts share of logged barriers", "Parts barriers divided by end-of-life attempts with known barrier.", """
DIVIDE(COALESCE([Parts barriers], 0), [Logged barriers])
""", PCT, "Barriers")
metric("Cumulative barrier share", "Share of selected logged barriers at or above the current reason's count. Tied counts share the same cumulative value.", """
VAR ThisCount = [Logged barriers]
VAR Ranked =
    FILTER(
        ADDCOLUMNS(ALLSELECTED('Barrier'[Barrier]), "@BarrierCount", [Logged barriers]),
        [@BarrierCount] > 0
    )
RETURN
    IF(
        NOT ISBLANK(ThisCount),
        DIVIDE(
            SUMX(FILTER(Ranked, [@BarrierCount] >= ThisCount), [@BarrierCount]),
            SUMX(Ranked, [@BarrierCount])
        )
    )
""", PCT, "Barriers")
metric("Attempts with notes", "Attempts supplying any nonempty free-text repair note.", """
CALCULATE([Attempts], KEEPFILTERS('Fault'[Fault Signal] <> "No note"))
""", folder="Notes")
metric("Classified notes", "Attempts whose notes matched a keyword rule. Each attempt is assigned at most one signal.", """
CALCULATE([Attempts], KEEPFILTERS(NOT ('Fault'[Fault Signal] IN {"No note", "Unclassified note"})))
""", folder="Notes")
metric("Note classification coverage", "Classified notes divided by all nonempty repair notes.", """
DIVIDE(COALESCE([Classified notes], 0), [Attempts with notes])
""", PCT, "Notes")
metric("Known age", "Attempts with a valid, reported age estimate.", "COUNT('Repair'[Device Age])", folder="Lifecycle")
metric("Age coverage", "Known-age attempts divided by all selected attempts.",
       "DIVIDE(COALESCE([Known age], 0), [Attempts])", PCT, "Lifecycle")
metric("Median age", "Median age in years at the repair event, using known age only.",
       "MEDIAN('Repair'[Device Age])", DECIMAL, "Lifecycle")


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def save_text(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8", newline="\n")


def tag(name):
    return str(uuid5(NAMESPACE_URL, "repairiq/" + name))


def tname(name):
    return name if name.replace("_", "").isalnum() and not name[0].isdigit() else "'" + name.replace("'", "''") + "'"


def column_kind(col):
    if col in {"Date", "Event Date"}:
        return "dateTime", "type date", "yyyy-MM-dd"
    if col == "Device Age":
        return "double", "type number", DECIMAL
    if col.endswith("Key") or col in {"Year", "Month Number"}:
        return "int64", "Int64.Type", "0"
    return "string", "type text", None


def bundled_source(name):
    csv = (MODEL / f"{name}.csv").read_bytes()
    payload = b64encode(compress(csv, compresslevel=6, mtime=0)).decode("ascii")
    parts = ",\n".join(f'\t\t\t\t        "{part}"' for part in wrap(payload, width=16000))
    return [
        '\t\t\t\t    Source = if DataFolder = null or Text.Trim(DataFolder) = "" then',
        '\t\t\t\t        Binary.Decompress(Binary.FromText(Text.Combine({',
        parts,
        '\t\t\t\t        }), BinaryEncoding.Base64), Compression.GZip)',
        f'\t\t\t\t    else File.Contents(DataFolder & "{name}.csv"),',
    ]


def table_definition(name, fields):
    table = [f"table {name}", f"\tlineageTag: {tag(name)}"]
    if name == "Calendar":
        table += ["\tdataCategory: Time"]
    if name == "Repair":
        for measure, (description, code, fmt, folder, hidden) in MEASURES.items():
            table += ["", "\t/// " + description]
            if "\n" in code:
                table += [f"\tmeasure {tname(measure)} ="] + ["\t\t\t" + line if line else "" for line in code.splitlines()]
            else:
                table += [f"\tmeasure {tname(measure)} = {code}"]
            table += [f"\t\tformatString: {fmt}", f"\t\tdisplayFolder: {folder}", f"\t\tlineageTag: {tag('measure/' + measure)}"]
            if hidden:
                table += ["\t\tisHidden"]
    csv_types = []
    sorted_by = {"Age Band": "AgeKey", "Month": "Month Number", "Year Month": "Year Month Key"}
    for index, col in enumerate(fields):
        tmdl_type, m_type, fmt = column_kind(col)
        table += ["", f"\tcolumn {tname(col)}", f"\t\tdataType: {tmdl_type}"]
        if index == 0 and name != "Repair":
            table += ["\t\tisKey"]
        if col.endswith("Key") or col in {"Month Number", "Device Age", "Event Date"}:
            table += ["\t\tisHidden"]
        if fmt:
            table += [f"\t\tformatString: {fmt}"]
        if col in sorted_by:
            table += [f"\t\tsortByColumn: {tname(sorted_by[col])}"]
        if col == "Country":
            table += ["\t\tdataCategory: Country"]
        table += [f"\t\tlineageTag: {tag(name + '/' + col)}", "\t\tsummarizeBy: none", f"\t\tsourceColumn: {col}"]
        if tmdl_type == "dateTime":
            table += ["", "\t\tannotation UnderlyingDateTimeDataType = Date"]
        csv_types.append(f'{{"{col}", {m_type}}}')
    hierarchies = {"Calendar": ("Event Calendar", ["Year", "Quarter", "Month", "Date"]),
                   "Category": ("Device Categories", ["Category Family", "Category"])}
    if name in hierarchies:
        hierarchy, levels = hierarchies[name]
        table += ["", f"\thierarchy {tname(hierarchy)}", f"\t\tlineageTag: {tag(hierarchy)}"]
        for level in levels:
            table += ["", f"\t\tlevel {tname(level)}", f"\t\t\tlineageTag: {tag(hierarchy + '/' + level)}",
                      f"\t\t\tcolumn: {tname(level)}"]
    table += [
        "", f"\tpartition {name} = m", "\t\tmode: import", "\t\tsource =",
        "\t\t\t\tlet",
        *bundled_source(name),
        f'\t\t\t\t    Raw = Csv.Document(Source, [Delimiter=",", Columns={len(fields)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        '\t\t\t\t    Headers = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),',
        '\t\t\t\t    Typed = Table.TransformColumnTypes(Headers, {' + ", ".join(csv_types) + '}, "en-US")',
        "\t\t\t\t    in",
        "\t\t\t\t        Typed",
        "", "\tannotation PBI_ResultType = Table", "",
    ]
    return "\n".join(table)


def write_model():
    tables = {}
    for path in sorted(MODEL.glob("*.csv")):
        with path.open(encoding="utf-8", newline="") as stream:
            tables[path.stem] = next(reader(stream))
    save_json(SEMANTIC / "definition.pbism", {
        "$schema": MICROSOFT + "/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.2", "settings": {},
    })
    save_text(DEFINITION / "database.tmdl", "database\n\tcompatibilityLevel: 1567\n")
    model = [
        "model Model", "\tculture: en-US", "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: en-US", "", "annotation __PBI_TimeIntelligenceEnabled = 0",
        "annotation PBI_QueryOrder = " + json.dumps(["DataFolder", *tables]),
        'annotation PBI_ProTooling = ["DevMode"]', "",
        *[f"ref table {name}" for name in tables], "",
    ]
    save_text(DEFINITION / "model.tmdl", "\n".join(model))
    save_text(DEFINITION / "expressions.tmdl", '''/// Leave blank to refresh from the embedded snapshot. For external CSVs, use an absolute folder path with a final separator.
expression DataFolder = "" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=false]

\tannotation PBI_ResultType = Text
''')
    relationships = []
    for name, cols in tables.items():
        save_text(DEFINITION / "tables" / f"{name}.tmdl", table_definition(name, cols))
        if name != "Repair":
            key = cols[0]
            fact_key = "Event Date" if name == "Calendar" else key
            relationships += [f"relationship {tag('repair-to-' + name)}",
                              f"\tfromColumn: Repair.{tname(fact_key)}",
                              f"\ttoColumn: {name}.{tname(key)}", ""]
    save_text(DEFINITION / "relationships.tmdl", "\n".join(relationships) + "\n")
    doc = ["# RepairIQ DAX measures", "",
           "All measures live on the Repair fact table. Filters on the nine dimensions flow into this table.",
           "Counts and shares refer to community repair attempts. For an empty cohort, rates return blank.",
           "See the [KPI reference](../analysis/kpi_reference.json) for unfiltered validation values.",
           "", "## Measures", ""]
    fence = chr(96) * 3
    for measure, (description, code, fmt, folder, hidden) in MEASURES.items():
        visibility = " (hidden helper)" if hidden else ""
        doc += [f"### {measure}{visibility}", "", description, "", f"Format {fmt}. Display folder {folder}.", "",
                fence + "dax", f"{measure} = {code}", fence, ""]
    save_text(ROOT / "docs" / "DAX-measures.md", "\n".join(doc))


if __name__ == "__main__":
    write_model()
