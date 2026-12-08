"""Generate the native Power BI report definition, visuals and theme."""
from hashlib import sha256
import re

from model import MICROSOFT, POWERBI, save_json

REPORT = POWERBI / "RepairIQ.Report"
DEF = REPORT / "definition"
PAGES = DEF / "pages"
INK = "#EAF3FC"
MUTED = "#9DB1C8"
CANVAS = "#091424"
PANEL = "#112238"
LINE = "#29435C"
BLUE = "#5D92FF"
CYAN = "#4CDBED"
ORANGE = "#FFB25B"
RED = "#FF7786"
GRAY = "#8499B2"
FONT = "Segoe UI"
THEME_NAME = "RepairIQ Industrial"
PERCENT_AXIS = {"end": 1, "start": 0, "labelDisplayUnits": 1}


def schema(item, ver):
    return f"{MICROSOFT}/item/report/definition/{item}/{ver}/schema.json"


def internal(name):
    return sha256(name.encode()).hexdigest()[:20]


def lit(value):
    if isinstance(value, bool):
        raw = str(value).lower()
    elif isinstance(value, int):
        raw = f"{value}L"
    elif isinstance(value, float):
        raw = f"{value}D"
    else:
        raw = "'" + value.replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": raw}}}


def rgb(value):
    return {"solid": {"color": lit(value)}}


def props(values, selector=None):
    obj = {"properties": {k: rgb(v) if isinstance(v, str) and re.fullmatch("#[0-9a-fA-F]{6}", v) else lit(v)
                          for k, v in values.items()}}
    if selector is not None:
        obj["selector"] = selector
    return obj


def objects(groups):
    return {name: [props(group)] for name, group in groups.items()}


def field(table, name, kind="Column"):
    return {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}


def hierarchy(table, name, levels):
    return [{"HierarchyLevel": {
        "Expression": {"Hierarchy": {"Expression": {"SourceRef": {"Entity": table}}, "Hierarchy": name}},
        "Level": level,
    }} for level in levels]


def measure(name):
    return field("Repair", name, "Measure")


def ref(f):
    definition = next(iter(f.values()))
    if "Level" in definition:
        h = definition["Expression"]["Hierarchy"]
        return ".".join([h["Expression"]["SourceRef"]["Entity"], h["Hierarchy"], definition["Level"]])
    return definition["Expression"]["SourceRef"]["Entity"] + "." + definition["Property"]


def q(roles, sorting=None, ascending=False):
    query = {"queryState": {}}
    for role, fields in roles.items():
        projections = []
        for i, f in enumerate(fields):
            label = None
            if isinstance(f, tuple):
                f, label = f
            p = {"field": f, "queryRef": ref(f)}
            if "Measure" not in f:
                p["active"] = "HierarchyLevel" not in f or i == 0 or role == "Rows"
            if label:
                p["displayName"] = label
            projections.append(p)
        query["queryState"][role] = {"projections": projections}
    if sorting:
        query["sortDefinition"] = {"sort": [{"field": sorting, "direction": "Ascending" if ascending else "Descending"}]}
    return query


def filter_field(f, alias):
    kind, part = next(iter(f.items()))
    return {kind: {"Expression": {"SourceRef": {"Source": alias}}, "Property": part["Property"]}}


def filtered(f, condition, type_, name=None):
    return {
        "name": name or internal("filter-" + ref(f)), "field": f, "type": type_, "howCreated": "User",
        "filter": {"Version": 2, "From": [{"Name": "a", "Entity": ref(f).split(".")[0], "Type": 0}],
                   "Where": [{"Condition": condition}]},
    }


def exclude(f, values):
    inside = {"In": {"Expressions": [filter_field(f, "a")],
                     "Values": [[lit(v)["expr"]] for v in values]}}
    return filtered(f, {"Not": {"Expression": inside}}, "Categorical")


def ranked(name, ceiling):
    f = measure(name)
    condition = {"Between": {"Expression": filter_field(f, "a"),
                              "LowerBound": lit(1)["expr"], "UpperBound": lit(ceiling)["expr"]}}
    return filtered(f, condition, "Advanced")


def compare(f, comparison, value):
    condition = {"Comparison": {"ComparisonKind": comparison, "Left": filter_field(f, "a"),
                                "Right": lit(value)["expr"]}}
    return filtered(f, condition, "Advanced")


class Page:
    def __init__(self, key, title, width=1440, height=900, **extras):
        self.key, self.title = key, title
        self.folder = PAGES / key
        self.visuals = []
        self.meta = {"$schema": schema("page", "2.0.0"), "name": key, "displayName": title,
                     "displayOption": "FitToPage", "width": width, "height": height,
                     "objects": objects({"background": {"color": CANVAS, "transparency": 0},
                                         "outspace": {"color": CANVAS}}), **extras}

    def visual(self, key, kind, pos, title=None, query=None, style=None, container=None,
               filters=(), mode=None, tip=False):
        if not query and kind not in {"textbox", "pageNavigator", "actionButton"}:
            raise ValueError(key)
        name = internal(self.key + "/" + key)
        x, y, w, h = pos
        order = (len(self.visuals) + 1) * 1000
        body = {"visualType": kind}
        if query:
            body["query"] = query
        if style:
            body["objects"] = style
        card = {}
        if title:
            card = objects({
                "title": {"show": True, "text": title, "fontColor": INK, "fontFamily": FONT, "fontSize": 12,
                          "bold": True, "background": PANEL, "alignment": "left"},
                "background": {"show": True, "color": PANEL, "transparency": 0},
                "border": {"show": True, "color": LINE, "radius": 8},
                "general": {"altText": title},
            })
        card.update(container or {})
        if tip:
            card["visualTooltip"] = [props({"show": True, "section": TOOLTIP})]
        if card:
            body["visualContainerObjects"] = card
        if mode:
            body["drillFilterOtherVisuals"] = True
        obj = {"$schema": schema("visualContainer", "2.2.0"), "name": name, "visual": body,
               "position": {"x": x, "y": y, "z": order, "height": h, "width": w, "tabOrder": order}}
        if filters:
            obj["filterConfig"] = {"filters": list(filters)}
        self.visuals.append((key, obj))
        return name

    def text(self, key, pos, lines, panel=False):
        paragraphs = []
        for line, size, color, bold in lines:
            style = {"fontFamily": FONT, "fontSize": f"{size}pt", "color": color}
            if bold:
                style["fontWeight"] = "bold"
            paragraphs.append({"textRuns": [{"value": line, "textStyle": style}]})
        container = objects({"background": {"show": panel, "color": PANEL, "transparency": 0},
                             "border": {"show": panel, "color": LINE, "radius": 8}})
        return self.visual(key, "textbox", pos, style={"general": [{"properties": {"paragraphs": paragraphs}}]},
                           container=container)

    def header(self, subtitle, slicers):
        self.text("product", (26, 14, 185, 61), [("RepairIQ", 25, CYAN, True), ("ELECTRONICS REPAIR", 9, MUTED, True)])
        self.text("title", (223, 14, 1191, 68), [(self.title, 26, INK, True), (subtitle, 10, MUTED, False)])
        navigator = objects({
            "layout": {"orientation": 2, "cellPadding": 8},
            "pages": {"showHiddenPages": False, "showTooltipPages": False},
            "shape": {"tileShape": "rectangleRounded", "rectangleRoundedCurve": 8},
        })
        navigator["fill"] = [props({"show": True, "fillColor": color}, {"id": state})
                             for state, color in [("default", PANEL), ("hover", LINE), ("selected", "#18525F")]]
        navigator["text"] = [props({"show": True, "fontColor": color, "fontSize": 11, "bold": True, "fontFamily": FONT},
                                   {"id": state}) for state, color in [("default", INK), ("hover", INK), ("selected", CYAN)]]
        self.visual("navigation", "pageNavigator", (26, 91, 1388, 44), style=navigator)
        width = 338
        for index, (label, f) in enumerate(slicers):
            self.visual(f"filter-{index}", "slicer", (26 + index * 350, 150, width, 62), label, q({"Values": [f]}),
                        objects({"data": {"mode": "Dropdown"}, "header": {"show": False},
                                 "items": {"fontColor": INK, "background": PANEL, "textSize": 11},
                                 "selection": {"selectAllCheckboxEnabled": True}}))
        self.text("source", (26, 871, 1388, 24),
                  [("Open Repair Alliance · October 2026 EEE release · Event data through 31 Jul 2026 · CC BY-SA 4.0", 9, MUTED, False)])

    def cards(self, cards):
        for i, (title, name, color) in enumerate(cards):
            self.card("kpi-" + str(i), (26 + i * 350, 226, 338, 86), title, name, color)

    def card(self, key, pos, title, name, color):
        return self.visual(key, "card", pos, title, q({"Values": [measure(name)]}),
                           objects({"labels": {"color": color, "fontSize": 28, "labelDisplayUnits": 1, "fontFamily": FONT},
                                    "categoryLabels": {"show": False}}))

    def chart(self, key, kind, pos, title, axes, values, color=CYAN, line=None, series=None, sort=None,
              asc=False, filters=(), tip=False, percent=False, drill=False, tooltips=(),
              second_color=BLUE, show_labels=False):
        cats = axes if isinstance(axes, list) else [axes]
        values = [measure(v) if isinstance(v, str) else v for v in values]
        roles = {"Category": cats, "Y": values}
        if line:
            roles["Y2"] = [measure(line)]
        if series:
            roles["Series"] = [series]
        if tooltips:
            roles["Tooltips"] = [measure(m) for m in tooltips]
        axis = {"labelColor": MUTED, "fontSize": 10, "showAxisTitle": False}
        val = axis | {"gridlineColor": LINE, "gridlineShow": True}
        if percent:
            val |= PERCENT_AXIS
        formatting = objects({
            "categoryAxis": axis | {"axisType": "Categorical"},
            "valueAxis": val,
            "legend": {"show": bool(series or line or len(values)>1 or kind == "donutChart"),
                       "position": "Top", "showTitle": False, "labelColor": MUTED, "fontSize": 10},
            "labels": {"show": show_labels, "color": INK, "fontSize": 10},
        })
        if show_labels:
            formatting["labels"] = [props({"show": True, "color": INK, "fontSize": 10,
                                            "labelDisplayUnits": 1, "labelPrecision": 0})]
        if kind not in {"donutChart"} and not series:
            if len(values) == 1 and not line:
                formatting["dataPoint"] = [props({"fill": color})]
            else:
                formatting["dataPoint"] = [props({"fill": color}, {"metadata": ref(values[0])}),
                                           props({"fill": ORANGE if line else second_color},
                                                 {"metadata": ref(measure(line) if line else values[1])})]
        if kind == "donutChart" or series == OUTCOME:
            color_rules = []
            for label, paint in [("Fixed", CYAN), ("Repairable", BLUE), ("End of life", ORANGE), ("Unknown", GRAY)]:
                eq = {"Comparison": {"ComparisonKind": 0, "Left": OUTCOME, "Right": lit(label)["expr"]}}
                color_rules.append(props({"fill": paint}, {"data": [{"scopeId": eq}]}))
            formatting["dataPoint"] = color_rules
        if kind in {"lineChart", "lineStackedColumnComboChart"}:
            formatting["lineStyles"] = [props({"strokeWidth": 3.0, "showMarker": True, "markerSize": 5})]
        if line:
            formatting["valueAxis"][0] = props(val | {"secShow": True, "secStart": 0.0, "secEnd": 1.0,
                                                       "secLabelColor": MUTED, "secShowAxisTitle": False})
        if isinstance(sort, str):
            sort = measure(sort)
        return self.visual(key, kind, pos, title, q(roles, sort if sort else None if drill else values[0], asc),
                           formatting, filters=filters, tip=tip, mode=drill)

    def table(self, key, pos, title, columns, sort_name, filters=(), rows=None):
        projections = [(measure(f) if isinstance(f, str) else f, label) for f, label in columns]
        roles = {"Values": projections}
        if rows:
            roles["Rows"] = rows
        formatting = objects({
            "columnHeaders": {"fontColor": CYAN, "backColor": PANEL, "fontSize": 11, "bold": True},
            "values": {"fontColorPrimary": INK, "fontColorSecondary": INK,
                       "backColorPrimary": PANEL, "backColorSecondary": "#152B43", "fontSize": 11},
            "grid": {"gridHorizontal": True, "gridHorizontalColor": LINE, "gridVertical": False, "rowPadding": 5},
            "total": {"totals": False},
        })
        if rows:
            formatting.pop("total")
            formatting.update(objects({"rowHeaders": {"fontColor": INK, "backColor": PANEL, "fontSize": 11,
                                                       "showExpandCollapseButtons": True},
                                       "subTotals": {"rowSubtotals": False, "columnSubtotals": False}}))
        return self.visual(key, "pivotTable" if rows else "tableEx", pos, title, q(roles, measure(sort_name)),
                           formatting, filters=filters, mode=bool(rows))

    def cross_filter(self, source, *targets):
        names = {key: visual["name"] for key, visual in self.visuals}
        interactions = self.meta.setdefault("visualInteractions", [])
        interactions.extend({"source": names[source], "target": names[target], "type": "DataFilter"}
                            for target in targets)

    def write(self):
        save_json(self.folder / "page.json", self.meta)
        for key, visual in self.visuals:
            save_json(self.folder / "visuals" / visual["name"] / "visual.json", visual)


YEAR = field("Calendar", "Year")
COUNTRY = field("Country", "Country")
CATEGORY = field("Category", "Category")
BRAND = field("Brand", "Brand")
PROVIDER = field("Provider", "Provider")
FAULT = field("Fault", "Fault Signal")
BARRIER = field("Barrier", "Barrier")
OUTCOME = field("Outcome", "Outcome")
AGE = field("Age", "Age Band")
DATES = hierarchy("Calendar", "Event Calendar", ["Year", "Quarter", "Month", "Date"])
CATEGORIES = hierarchy("Category", "Device Categories", ["Category Family", "Category"])
TOOLTIP = "ReportSectionTooltip"
DRILL = "ReportSectionCategoryDetail"
RECORDED = exclude(BARRIER, ["Not applicable", "Not recorded"])
CLASSIFIED = exclude(FAULT, ["No note", "Unclassified note"])
KNOWN_AGE = exclude(AGE, ["Unknown"])
TOP_CATEGORIES = ranked("Category attempts rank", 10)
TOP_BRANDS = ranked("Brand attempts rank", 10)
TOP_COUNTRIES = ranked("Country attempts rank", 10)


def create_pages():
    overview = Page("ReportSectionOverview", "Executive Overview")
    overview.header("Volume, outcomes and trends across community electronics repairs.",
                    [("Event year", YEAR), ("Device category", CATEGORY), ("Country or territory", COUNTRY), ("Contributor", PROVIDER)])
    overview.cards([("Repair attempts", "Attempts", BLUE), ("Successful repairs", "Fixed", CYAN),
                    ("Repair success rate", "Success rate", CYAN), ("End of life", "End of life", ORANGE)])
    overview.chart("volume-trend", "lineChart", (26, 328, 788, 272), "Repair activity over time", DATES,
                   ["Attempts", "Fixed"], color=CYAN, drill=True)
    overview.chart("outcomes", "donutChart", (830, 328, 584, 272), "Reported outcomes", OUTCOME, ["Attempts"])
    overview.chart("leading-categories", "barChart", (26, 616, 788, 240), "Leading categories by attempts",
                   CATEGORY, ["Attempts"], filters=[TOP_CATEGORIES], tip=True)
    overview.text("reading-notes", (830, 616, 584, 240), [
        ("How to read this report", 15, INK, True),
        ("Success rate is Fixed divided by all attempts, including Unknown outcomes.", 12, MUTED, False),
        ("Attempts reflect participation, coverage and the mix of devices brought to repair events.", 12, MUTED, False),
        ("2026 includes January–July. Right-click a device category to drill through to its profile.", 12, CYAN, False)], panel=True)

    device = Page("ReportSectionDevices", "Device & Brand")
    device.header("Compare device groups and named brands within the same repair cohort.",
                  [("Event year", YEAR), ("Device category", CATEGORY), ("Brand", BRAND), ("Country or territory", COUNTRY)])
    device.cards([("Attempts", "Attempts", BLUE), ("Success rate", "Success rate", CYAN),
                  ("End-of-life rate", "End-of-life rate", ORANGE), ("Brand coverage", "Brand coverage", CYAN)])
    device.chart("category-success", "barChart", (26, 328, 688, 268), "Success by device family · drill to category",
                 CATEGORIES, ["Eligible success rate"], drill=True, percent=True, tip=True)
    device.chart("brand-volume", "barChart", (730, 328, 684, 268), "Named brands · top 10, minimum 25 attempts",
                 BRAND, ["Attempts"], color=BLUE, filters=[TOP_BRANDS, exclude(BRAND, ["Unknown"])],
                 tip=True)
    device.table("category-brand", (26, 612, 1388, 244),
                 "Category and brand detail · cohorts with 500+ attempts",
                 [("Attempts", "Attempts"), ("Fixed", "Fixed"), ("Eligible success rate", "Success rate"),
                  ("End-of-life rate", "End-of-life rate"), ("Repairable", "Repairable")],
                 "Attempts", rows=[CATEGORY, BRAND], filters=[compare(measure("Attempts"), 2, 500)])

    barriers = Page("ReportSectionBarriers", "Failure & Repair Barriers")
    barriers.header("Understand documented obstacles and review recurring mentions in repair notes.",
                    [("Event year", YEAR), ("Device category", CATEGORY), ("Country or territory", COUNTRY), ("Contributor", PROVIDER)])
    barriers.cards([("Unsuccessful attempts", "Unsuccessful", RED), ("Barrier coverage", "Barrier coverage", ORANGE),
                    ("Spare parts barriers", "Parts barriers", ORANGE),
                    ("Part barriers / logged", "Parts share of logged barriers", CYAN)])
    barriers.chart("pareto", "lineStackedColumnComboChart", (26, 328, 778, 294),
                   "Barrier Pareto · documented end-of-life reasons", BARRIER, ["Logged barriers"],
                   ORANGE, line="Cumulative barrier share", filters=[RECORDED])
    barriers.chart("notes", "barChart", (820, 328, 594, 294),
                   "Most frequent classified note signals", FAULT, ["Classified notes"],
                   filters=[CLASSIFIED], tooltips=["Success rate", "End-of-life rate"])
    barriers.chart("unsuccessful", "barChart", (26, 638, 778, 218),
                   "Unsuccessful attempts by note signal", FAULT, ["End of life", "Repairable"],
                   RED, filters=[CLASSIFIED], sort="End of life", tooltips=["Unsuccessful"])
    barriers.text("coverage", (820, 638, 594, 218), [
        ("Prioritize parts and diagnostic information", 15, INK, True),
        ("Parts barriers combine unavailable and expensive spares. Pareto excludes missing reasons.", 12, MUTED, False),
        ("Repairable means further work is needed. Unknown outcomes are excluded from unsuccessful attempts.", 12, MUTED, False),
        ("Note signals use multilingual keyword rules and can reflect the fix, the fault or both.", 12, CYAN, False)], panel=True)

    maintenance = Page("ReportSectionMaintenance", "Maintenance & Decisions")
    maintenance.header("Plan support using observed workload, end-of-life volume and coverage.",
                       [("Event year", YEAR), ("Device category", CATEGORY), ("Country or territory", COUNTRY), ("Contributor", PROVIDER)])
    maintenance.cards([("Countries and territories", "Locations", BLUE), ("End-of-life attempts", "End of life", RED),
                       ("Still repairable", "Repairable", CYAN), ("End-of-life rate", "End-of-life rate", ORANGE)])
    maintenance.chart(
        "spare-parts-comparison", "clusteredBarChart", (26, 328, 849, 294),
        "Spare parts barriers by category · top six ranks",
        CATEGORY, ["Parts unavailable", "Parts too expensive"], color=CYAN, second_color=ORANGE,
        sort="Parts barriers", filters=[ranked("Parts barrier category rank", 6)],
        tooltips=["Parts barriers", "Logged barriers", "Barrier coverage"], show_labels=True,
    )
    maintenance.chart("geography", "barChart", (891, 328, 523, 294), "Highest-volume countries and territories",
                      COUNTRY, ["Attempts"], filters=[TOP_COUNTRIES], tip=True)
    maintenance.table("priority", (26, 636, 849, 209), "Priority categories · ranked by end-of-life volume",
                      [(CATEGORY, "Category"), ("End of life", "End of life"), ("End-of-life rate", "EOL rate"),
                       ("Share of selected end-of-life", "EOL share"), ("Parts barriers", "Parts barriers")],
                      "End of life", filters=[ranked("Priority end-of-life rank", 8)])
    maintenance.chart("period", "lineChart", (891, 636, 523, 209), "Annual end-of-life and repairable volumes",
                      YEAR, ["End of life", "Repairable"], ORANGE, sort=YEAR, asc=True)
    maintenance.text("decision", (26, 849, 1388, 20), [
        ("Counts cover documented end-of-life reasons. Hover to check barrier coverage. Compare partial years over matching months.", 10, MUTED, False)])

    lifecycle = Page("ReportSectionLifecycle", "Lifecycle & Repairability")
    lifecycle.header("Measure age at the repair event and compare outcomes within comparable device groups.",
                     [("Event year", YEAR), ("Device category", CATEGORY), ("Brand", BRAND), ("Country or territory", COUNTRY)])
    lifecycle.cards([("Known device ages", "Known age", BLUE), ("Age coverage", "Age coverage", ORANGE),
                     ("Median age at repair · years", "Median age", CYAN), ("Success rate · all attempts", "Success rate", CYAN)])
    lifecycle.chart("age-outcomes", "columnChart", (26, 328, 795, 276), "Attempt outcomes by reported age band",
                    AGE, ["Attempts"], series=OUTCOME, filters=[KNOWN_AGE], sort=AGE, asc=True)
    lifecycle.chart("age-success", "lineChart", (837, 328, 577, 276), "Repair success by reported age band",
                    AGE, ["Success rate"], filters=[KNOWN_AGE], sort=AGE, asc=True, percent=True,
                    tooltips=["Known age", "End-of-life rate"])
    lifecycle.table("age-categories", (26, 620, 795, 236), "Repairability by category and age · 500+ known-age attempts",
                    [("Known age", "Known age"), ("Median age", "Median years"), ("Eligible success rate", "Success rate"),
                     ("End-of-life rate", "EOL rate")], "Known age",
                    rows=[CATEGORY, AGE], filters=[KNOWN_AGE, compare(measure("Known age"), 2, 500)])
    lifecycle.text("design", (837, 620, 577, 236), [
        ("Design for serviceability", 15, INK, True),
        ("Make batteries, switches and drive components replaceable. Publish disassembly instructions and keep common spares available.", 12, MUTED, False),
        ("Age is reported or estimated at the event. The sample cannot establish product lifespan or environmental savings.", 12, MUTED, False),
        ("Track verified additional service time in follow-up studies.", 12, CYAN, False)], panel=True)

    detail_filter = {"name": "SelectedDeviceCategory", "field": CATEGORY, "type": "Categorical",
                     "howCreated": "Drillthrough"}
    drill = Page(DRILL, "Category Drill-through", visibility="HiddenInViewMode",
                 pageBinding={"name": "CategoryProfileBinding", "type": "Drillthrough", "acceptsFilterContext": "Default",
                              "parameters": [{"name": "DeviceCategory", "boundFilter": detail_filter["name"], "fieldExpr": CATEGORY}]},
                 filterConfig={"filters": [detail_filter]})
    drill.text("title", (26, 24, 900, 70), [("Category Drill-through", 26, INK, True),
                                            ("Selected device category and source filters apply to all visuals.", 12, MUTED, False)])
    drill.visual("back", "actionButton", (1234, 32, 180, 50), style={
        "icon": [props({"shapeType": "blank"}, {"id": "default"})],
        "text": [props({"show": True, "text": "Back to report", "fontColor": CYAN, "fontSize": 13}, {"id": "default"})],
        "fill": [props({"show": True, "fillColor": PANEL, "transparency": 0}, {"id": "default"})]},
        container=objects({"visualLink": {"show": True, "type": "Back"}}))
    drill.card("attempts", (26, 112, 447, 90), "Attempts", "Attempts", BLUE)
    drill.card("success", (489, 112, 448, 90), "Repair success", "Success rate", CYAN)
    drill.card("barriers", (953, 112, 461, 90), "Logged barriers", "Logged barriers", ORANGE)
    drill.chart("brands", "barChart", (26, 222, 688, 340), "Top named brands · minimum 25 attempts", BRAND, ["Attempts"],
                filters=[TOP_BRANDS, exclude(BRAND, ["Unknown"])])
    drill.chart("barriers-by-reason", "barChart", (730, 222, 684, 340), "Documented barriers",
                BARRIER, ["Logged barriers"], ORANGE, filters=[RECORDED])
    drill.chart("profile-trend", "lineChart", (26, 578, 1388, 290), "Historical outcomes", DATES,
                ["Attempts", "Fixed"], drill=True)

    tooltip = Page(TOOLTIP, "Repair Context", width=350, height=253,
                   visibility="HiddenInViewMode", type="Tooltip")
    tooltip.text("heading", (12, 8, 326, 33), [("Repair context", 15, CYAN, True)])
    tooltip.card("cohort", (12, 48, 157, 73), "Attempts", "Attempts", BLUE)
    tooltip.card("rate", (181, 48, 157, 73), "Fixed / attempts", "Success rate", CYAN)
    tooltip.card("eol", (12, 133, 157, 73), "End of life", "End of life", ORANGE)
    tooltip.card("age-coverage", (181, 133, 157, 73), "Age coverage", "Age coverage", BLUE)
    tooltip.text("footnote", (12, 217, 326, 27), [("Counts reflect the current selection.", 9, MUTED, False)])
    overview.cross_filter("leading-categories", "volume-trend", "outcomes")
    device.cross_filter("category-success", "brand-volume", "category-brand")
    barriers.cross_filter("notes", "pareto", "unsuccessful")
    maintenance.cross_filter("geography", "period", "priority", "spare-parts-comparison")
    lifecycle.cross_filter("age-outcomes", "age-success", "age-categories")
    return [overview, device, barriers, maintenance, lifecycle, drill, tooltip]


def write_report():
    theme = {
        "name": THEME_NAME, "dataColors": [CYAN, BLUE, ORANGE, RED, "#B393FF", "#71D4A6", GRAY, "#FFD085"],
        "good": CYAN, "neutral": ORANGE, "bad": RED, "background": CANVAS, "foreground": INK,
        "tableAccent": CYAN, "firstLevelElements": INK, "secondLevelElements": MUTED,
        "thirdLevelElements": LINE, "fourthLevelElements": "#536E8B",
        "secondaryBackground": PANEL,
        "textClasses": {n: {"fontFace": FONT, "color": color, "fontSize": size} for n, color, size in
                        [("label", MUTED, 11), ("title", INK, 13), ("header", INK, 14), ("callout", CYAN, 27)]},
    }
    theme_file = "RepairIQ.theme.json"
    save_json(POWERBI / theme_file, theme)
    save_json(REPORT / "StaticResources" / "RegisteredResources" / theme_file, theme)
    save_json(POWERBI / "RepairIQ.pbip", {
        "$schema": MICROSOFT + "/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0", "artifacts": [{"report": {"path": "RepairIQ.Report"}}],
        "settings": {"enableAutoRecovery": True},
    })
    save_json(REPORT / "definition.pbir", {
        "$schema": MICROSOFT + "/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0", "datasetReference": {"byPath": {"path": "../RepairIQ.SemanticModel"}},
    })
    save_json(DEF / "version.json", {"$schema": schema("versionMetadata", "1.0.0"), "version": "2.0.0"})
    pages = create_pages()
    for page in pages:
        page.write()
    save_json(PAGES / "pages.json", {
        "$schema": schema("pagesMetadata", "1.0.0"), "activePageName": pages[0].key,
        "pageOrder": [page.key for page in pages],
    })
    resource_root = REPORT / "StaticResources"
    base_name = "CY21SU04"
    base_path = f"BaseThemes/{base_name}.json"
    assert (resource_root / "SharedResources" / base_path).is_file()
    base_versions = {"visual": "1.8.56", "report": "2.0.56", "page": "1.3.56"}
    theme_versions = {"visual": "1.8.58", "report": "2.0.58", "page": "1.3.58"}
    save_json(DEF / "report.json", {"$schema": schema("report", "3.0.0"),
        "themeCollection": {
            "baseTheme": {"name": base_name, "reportVersionAtImport": base_versions, "type": "SharedResources"},
            "customTheme": {"name": theme_file, "reportVersionAtImport": theme_versions, "type": "RegisteredResources"},
        },
        "resourcePackages": [
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": theme_file, "path": theme_file, "type": "Image"}]},
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": base_name, "path": base_path, "type": "BaseTheme"}]},
        ],
        "objects": objects({"outspacePane": {"expanded": False}}),
        "settings": {"useStylableVisualContainerHeader": True, "useEnhancedTooltips": True,
                     "defaultDrillFilterOtherVisuals": True, "exportDataMode": "AllowSummarized"},
    })
    print(f"Generated {len(pages)} pages and {sum(len(p.visuals) for p in pages)} visuals")


if __name__ == "__main__":
    write_report()
