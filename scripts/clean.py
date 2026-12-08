"""Standardize ORDS EEE attempt records, audit quality and export a star schema."""
import json
import re
import unicodedata

import pandas as pd

from source import FILES, RAW, ROOT, digest

CLEAN = ROOT / "data" / "clean"
ANALYSIS = ROOT / "analysis"
MODEL = CLEAN / "model"
ATTEMPTS, CATEGORIES = tuple(FILES)[:2]
UNKNOWN = "Unknown"
OUTCOMES = {"Fixed", "End of life", "Repairable", UNKNOWN}
ALIASES = {
    "phillips": "philips", "black & decker": "black+decker",
    "black and decker": "black+decker", "black &amp; decker": "black+decker",
    "hewlett packard": "hp", "hewlett-packard": "hp",
}
BRAND_LABELS = {"philips": "Philips", "black+decker": "Black+Decker", "hp": "HP"}
COUNTRIES = {
    "ARG": "Argentina", "AUS": "Australia", "AUT": "Austria", "BEL": "Belgium",
    "BEN": "Benin", "CAN": "Canada", "CHE": "Switzerland", "DEU": "Germany",
    "DNK": "Denmark", "ESP": "Spain", "FIN": "Finland", "FRA": "France",
    "GBR": "United Kingdom", "GUF": "French Guiana", "HKG": "Hong Kong",
    "IRL": "Ireland", "ISL": "Iceland", "ISR": "Israel", "ITA": "Italy",
    "JEY": "Jersey", "KOR": "South Korea", "LIE": "Liechtenstein", "LUX": "Luxembourg",
    "MYS": "Malaysia", "NLD": "Netherlands", "NOR": "Norway", "NZL": "New Zealand",
    "PRT": "Portugal", "SWE": "Sweden", "TUN": "Tunisia", "TWN": "Taiwan",
    "UGA": "Uganda", "USA": "United States", "ZAF": "South Africa",
}
# Priority runs top to bottom. Tokens flag language-specific mentions in the full note.
FAULT_RULES = [
    ("Battery / charging", r"\b(?:batter(?:y|ies|ie|ijen|ia|ías?|ieen|ien)|akku\w*|accu\w*|pile[s]?|charging|charge port|charging port|ladebuchse|lädt nicht|laadt niet|ne charge pas|bater[ií]a[s]?)\b"),
    ("Cable / connector", r"\b(?:cables?|cord[s]?|kabel\w*|snoer\w*|stecker\w*|wackelkontakt|faux contact|connectors?|connecteurs?|enchufe[s]?|power plug|netzkabel|netsnoer|câbles?)\b"),
    ("Switch / controls", r"\b(?:switch(?:es)?|schalter\w*|schakelaar\w*|interrupteur[s]?|interruptor(?:es)?|taster\w*|buttons?|bouton[s]?|knop(?:pen)?|potentiometer\w*)\b"),
    ("Motor / drive", r"\b(?:motors?|motoren|moteurs?|engine|drive belt|courroie[s]?|riemen|keilriemen|antriebsriemen|tandriem|drive gear|gearbox|zahnr[aä]d\w*|tandwiel\w*|engranaje[s]?)\b"),
    ("Screen / display", r"\b(?:screens?|display[s]?|lcd|oled|bildschirm\w*|écran[s]?|ecran[s]?|scherm\w*|pantalla[s]?)\b"),
    ("Leak / seal", r"\b(?:leak(?:s|ing|age)?|leckt|undicht\w*|fuite[s]?|lekt|lekkage|gaskets?|dichtung\w*|junta[s]? de estanqueidad|fuga[s]? de agua)\b"),
    ("Heat / thermal", r"\b(?:overheat\w*|überhitz\w*|surchauff\w*|oververhit\w*|thermostat\w*|heizelement\w*|heating element\w*|verwarmingselement\w*|élément chauffant|does not heat|doesn.t heat)\b"),
    ("Clog / obstruction", r"\b(?:clog\w*|bouch[ée]\w*|verstopf\w*|verstopt\w*|obstru\w*|blockage[s]?|bourrage|paper jam|papierstau|papier vast)\b"),
    ("Circuit / component", r"\b(?:pcb|circuit board|mainboard|motherboard|platine\w*|leiterplatte\w*|printplaat\w*|carte électronique|capacitor[s]?|kondensator\w*|condensateur[s]?|condensator\w*|sicherung\w*|fuse[s]?|zekering\w*)\b"),
    ("Software / startup", r"\b(?:firmware|software|bios|windows update|boot loop|won.t boot|ne démarre pas|startet nicht|start niet|démarrage|neuinstallation)\b"),
    ("Mechanical damage / wear", r"\b(?:crack(?:ed|s)?|hinge[s]?|scharnier\w*|charnière[s]?|gebrochen|afgebroken|broken housing|plastic cassé|wear|worn|us[ée]e?s?|verschleiß|versleten)\b"),
    ("Power / no power", r"\b(?:no power|no electrical power|won.t power on|doesn.t turn on|kein strom|geht nicht an|geen stroom|ne s.allume pas|sans alimentation|power supply|netzteil\w*|voeding\w*|fuente de alimentaci[oó]n)\b"),
]
TEXT_LABELS = ["Unclassified note", "No note"]


def normalize_brand(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def text_values(series):
    return series.str.normalize("NFC").str.strip()


def keyed(frame, name, key, attributes, dims):
    values = frame[attributes].drop_duplicates().sort_values(attributes).reset_index(drop=True)
    values.insert(0, key, values.index + 1)
    dims[name] = values
    lookup = values.set_index(attributes)[key]
    index = frame[attributes[0]] if len(attributes) == 1 else pd.MultiIndex.from_frame(frame[attributes])
    return lookup.reindex(index).to_numpy()


def main():
    CLEAN.mkdir(parents=True, exist_ok=True)
    MODEL.mkdir(parents=True, exist_ok=True)
    ANALYSIS.mkdir(parents=True, exist_ok=True)
    assert digest(RAW / ATTEMPTS) == FILES[ATTEMPTS]
    raw = pd.read_csv(RAW / ATTEMPTS, dtype="string", keep_default_na=False)
    schema = json.loads((RAW / "tableschema.json").read_text(encoding="utf-8"))
    assert list(raw) == [entry["name"] for entry in schema["resources"][0]["schema"]["fields"]]
    assert len(raw) == 416282
    work = raw.apply(text_values)
    audit = {
        "source_rows": len(raw), "raw_exact_duplicates": int(raw.duplicated().sum()),
        "trimmed_exact_duplicates": int(work.duplicated().sum()),
        "source_blank_counts": work.eq("").sum().astype(int).to_dict(),
        "source_distinct_nonblank": {col: int(work[col].replace("", pd.NA).nunique()) for col in work},
    }
    d = work.drop_duplicates().copy()
    assert d.id.ne("").all() and d.id.is_unique, "Conflicting attempt identities"
    categories = pd.read_csv(RAW / CATEGORIES).set_index("product_category_id")["product_category"]
    d["product_category_id"] = d.product_category_id.astype(int)
    assert d.product_category_id.isin(categories.index).all()
    official = d.product_category_id.map(categories)
    audit["category_label_corrections"] = int(d.product_category.ne(official).sum())
    d["product_category"] = official
    d["country"] = d.country.str.upper()
    assert d.country.isin(COUNTRIES).all()
    assert set(d.repair_status) == OUTCOMES
    d["event_date"] = pd.to_datetime(d.event_date, format="%Y-%m-%d")
    assert d.event_date.notna().all()

    keys = d.brand.map(normalize_brand)
    keys = keys.mask(keys.isin(["", "unknown", "unbekannt", "onbekend", "inconnu", "n/a", "no brand", "sans marque", "keine marke", "-"]), "unknown")
    original_keys = keys.copy()
    keys = keys.replace(ALIASES)
    most_common = (pd.DataFrame({"key": keys, "label": d.brand})
                   .value_counts().rename("n").reset_index()
                   .sort_values(["key", "n", "label"], ascending=[True, False, True])
                   .drop_duplicates("key").set_index("key").label.to_dict())
    most_common.update(BRAND_LABELS | {"unknown": UNKNOWN})
    d["brand"] = keys.map(most_common)
    audit["brand_alias_merges"] = int(keys.ne(original_keys).sum())
    audit["brand_label_changes"] = int(d.brand.ne(work.loc[d.index, "brand"]).sum())

    year = pd.to_numeric(d.year_of_manufacture, errors="coerce")
    age = pd.to_numeric(d.product_age, errors="coerce")
    max_year = d.event_date.dt.year
    valid_year = year.between(1850, max_year) & year.mod(1).eq(0)
    valid_age = age.between(0, 150)
    disagreement = valid_year & valid_age & (max_year - year - age).abs().gt(1)
    d["year_of_manufacture"] = year.where(valid_year).astype("Int64")
    d["product_age"] = age.where(valid_age & ~disagreement)
    d["age_band"] = (pd.cut(d.product_age, [-1, 2, 5, 10, 20, 150],
                           labels=["0–2", ">2–5", ">5–10", ">10–20", ">20"])
                     .astype("string").fillna(UNKNOWN))
    audit.update({
        "invalid_year_values_cleared": int((work.loc[d.index, "year_of_manufacture"].ne("") & ~valid_year).sum()),
        "invalid_age_values_cleared": int((work.loc[d.index, "product_age"].ne("") & ~valid_age).sum()),
        "age_year_disagreements_over_one_year": int(disagreement.sum()),
        "fractional_age_values_retained": int(d.product_age.dropna().mod(1).ne(0).sum()),
        "missing_clean_age": int(d.product_age.isna().sum()),
    })

    barrier = d.repair_barrier_if_end_of_life
    eol = d.repair_status.eq("End of life")
    assert barrier[~eol].eq("").all()
    d["barrier"] = barrier.mask(~eol, "Not applicable").mask(eol & barrier.eq(""), "Not recorded")
    d["country_name"] = d.country.map(COUNTRIES)
    note = d.problem.str.casefold()
    d["fault_signal"] = "Unclassified note"
    hit_count = pd.Series(0, index=d.index, dtype="int16")
    for name, pattern in FAULT_RULES:
        match = note.str.contains(pattern, flags=re.UNICODE, regex=True, na=False)
        d.loc[match & hit_count.eq(0), "fault_signal"] = name
        hit_count += match.astype("int16")
    d.loc[note.eq(""), "fault_signal"] = "No note"
    audit["notes_matching_multiple_rules"] = int(hit_count.gt(1).sum())
    audit["note_signal_counts"] = d.fault_signal.value_counts().to_dict()

    dims = {}
    keys_map = {
        "Country": ("CountryKey", ["country", "country_name"]),
        "Brand": ("BrandKey", ["brand"]),
        "Provider": ("ProviderKey", ["data_provider"]),
        "Outcome": ("OutcomeKey", ["repair_status"]),
        "Barrier": ("BarrierKey", ["barrier"]),
        "Fault": ("FaultKey", ["fault_signal"]),
    }
    fact = pd.DataFrame({
        "Attempt ID": d.id, "CategoryKey": d.product_category_id, "Event Date": d.event_date,
        "Device Age": d.product_age,
    })
    for name, (key, attributes) in keys_map.items():
        fact[key] = keyed(d, name, key, attributes, dims)
    titles = {
        "country": "ISO Alpha-3", "country_name": "Country", "brand": "Brand",
        "data_provider": "Provider", "repair_status": "Outcome", "barrier": "Barrier",
        "fault_signal": "Fault Signal",
    }
    for name in dims:
        dims[name] = dims[name].rename(columns=titles)
    # Category families below use official labels, independent of numeric ID order.
    family_keywords = {
        "Computing & communications": {"Desktop computer", "Laptop", "Mobile", "Tablet", "Printer/scanner",
                                        "PC accessory", "Paper shredder"},
        "Audio, video & entertainment": {"Digital compact camera", "DSLR/video camera", "Flat screen",
                                         "Handheld entertainment device", "Headphones", "Hi-Fi separates",
                                         "Portable radio", "Projector", "Musical instrument", "Hi-Fi integrated",
                                         "Games console", "TV and gaming-related accessories"},
        "Tools, lighting & power": {"Battery/charger/adapter", "Decorative or safety lights", "Lamp",
                                    "Power tool"},
        "Home & kitchen": {"Aircon/dehumidifier", "Fan", "Large home electrical", "Small home electrical",
                           "Sewing machine", "Small kitchen item", "Vacuum", "Coffee maker", "Food processor",
                           "Iron", "Kettle", "Toaster"},
    }
    families = {label: family for family, labels in family_keywords.items() for label in labels}
    dims["Category"] = categories.rename("Category").reset_index().rename(columns={"product_category_id": "CategoryKey"})
    dims["Category"]["Category Family"] = dims["Category"].Category.map(families).fillna("Personal & other")
    age_order = {"0–2": 1, ">2–5": 2, ">5–10": 3, ">10–20": 4, ">20": 5, UNKNOWN: 6}
    dims["Age"] = pd.DataFrame({"AgeKey": age_order.values(), "Age Band": age_order.keys()})
    fact["AgeKey"] = d.age_band.map(age_order)
    dates = pd.date_range(f"{d.event_date.min().year}-01-01", f"{d.event_date.max().year}-12-31")
    dims["Calendar"] = pd.DataFrame({
        "Date": dates, "Year": dates.year, "Quarter": "Q" + dates.quarter.astype(str),
        "Month": dates.month_name(), "Month Number": dates.month,
        "Year Month": dates.strftime("%Y-%m"), "Year Month Key": dates.year * 100 + dates.month,
    })
    assert fact["Attempt ID"].is_unique and len(fact) == len(d)
    assert fact["Event Date"].isin(dims["Calendar"]["Date"]).all()
    for name, table in dims.items():
        key = table.columns[0]
        assert table[key].is_unique and table.notna().all().all()
        if name != "Calendar":
            assert fact[key].notna().all() and fact[key].isin(table[key]).all()
        table.to_csv(MODEL / f"{name}.csv", index=False, date_format="%Y-%m-%d")
    fact.to_csv(MODEL / "Repair.csv", index=False, date_format="%Y-%m-%d")
    d.to_csv(CLEAN / "repair_attempts.csv", index=False, date_format="%Y-%m-%d")
    audit.update({"clean_rows": len(d), "dimension_rows": {name: len(table) for name, table in dims.items()},
                  "min_date": str(d.event_date.min().date()), "max_date": str(d.event_date.max().date())})
    (ANALYSIS / "quality.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Validated {len(d):,} attempts, {len(dims)} dimensions, unique keys and full fact coverage")


if __name__ == "__main__":
    main()
