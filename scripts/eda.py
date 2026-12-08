"""Reconcile Power BI metrics in pandas and publish reproducible evidence tables."""
import json

import pandas as pd

from clean import ANALYSIS, CLEAN, MODEL, TEXT_LABELS

OUTCOME = "repair_status"
SPARES = {"Spare parts not available", "Spare parts too expensive"}
UNRECORDED = {"Not applicable", "Not recorded"}


def rate(numerator, denominator):
    return (numerator / denominator.where(denominator.ne(0))).round(8)


def profile(frame, fields):
    stats = frame.groupby(fields, observed=True, dropna=False).agg(
        attempts=("id", "size"), fixed=("fixed", "sum"), end_of_life=("eol", "sum"),
        repairable=("repairable", "sum"), outcome_unknown=("outcome_unknown", "sum"),
        barrier_logged=("has_barrier", "sum"), parts_barrier=("parts_barrier", "sum"),
        notes=("has_note", "sum"), classified_notes=("classified_note", "sum"),
        known_age=("has_age", "sum"), median_age=("product_age", "median"),
    )
    stats["success_rate"] = rate(stats.fixed, stats.attempts)
    stats["end_of_life_rate"] = rate(stats.end_of_life, stats.attempts)
    stats["barrier_coverage"] = rate(stats.barrier_logged, stats.end_of_life)
    stats["parts_share_of_logged"] = rate(stats.parts_barrier, stats.barrier_logged)
    stats["age_coverage"] = rate(stats.known_age, stats.attempts)
    stats["note_classification_coverage"] = rate(stats.classified_notes, stats.notes)
    return stats.sort_values("attempts", ascending=False)


def main():
    frame = pd.read_csv(CLEAN / "repair_attempts.csv", dtype={"id": str, "brand": str, "group_identifier": str},
                        parse_dates=["event_date"], keep_default_na=False, na_values={"product_age": [""]})
    frame["release"] = "October 2026"
    frame["year"] = frame.event_date.dt.year
    frame["month"] = frame.event_date.dt.to_period("M").astype(str)
    frame["fixed"] = frame[OUTCOME].eq("Fixed")
    frame["eol"] = frame[OUTCOME].eq("End of life")
    frame["repairable"] = frame[OUTCOME].eq("Repairable")
    frame["outcome_unknown"] = frame[OUTCOME].eq("Unknown")
    frame["has_barrier"] = ~frame.barrier.isin(UNRECORDED)
    frame["parts_barrier"] = frame.barrier.isin(SPARES)
    frame["has_note"] = frame.fault_signal.ne("No note")
    frame["classified_note"] = ~frame.fault_signal.isin(TEXT_LABELS)
    frame["has_age"] = frame.product_age.notna()
    assert (frame[["fixed", "eol", "repairable", "outcome_unknown"]].sum(axis=1) == 1).all()
    assert (~frame.has_barrier | frame.eol).all()
    assert (~frame.parts_barrier | frame.has_barrier).all()
    profiles = {
        "overall": ["release"], "by_outcome": [OUTCOME], "by_category": ["product_category"],
        "by_brand": ["brand"], "by_provider": ["data_provider"], "by_country": ["country_name"],
        "by_year": ["year"], "by_month": ["month"], "by_age_band": ["age_band"],
        "by_fault": ["fault_signal"], "category_brand": ["product_category", "brand"],
        "category_age": ["product_category", "age_band"], "category_fault": ["product_category", "fault_signal"],
        "country_provider": ["country_name", "data_provider"],
    }
    profiles = {name: profile(frame, fields) for name, fields in profiles.items()}
    profiles["by_year"] = profiles["by_year"].sort_index()
    profiles["by_month"] = profiles["by_month"].sort_index()
    profiles["matched_jan_to_jul"] = profile(frame[frame.event_date.dt.month.le(7)], ["year"]).sort_index()
    profiles["by_barrier"] = profile(frame[frame.eol], ["barrier"])
    profiles["category_barrier"] = profile(frame[frame.has_barrier], ["product_category", "barrier"])
    profiles["age_by_outcome"] = profile(frame[frame.has_age], [OUTCOME])
    pareto = profiles["by_barrier"].drop(index="Not recorded")[["attempts"]].reset_index()
    pareto["rank"] = pareto.attempts.rank(method="dense", ascending=False).astype(int)
    pareto["share"] = pareto.attempts / pareto.attempts.sum()
    count_by_rank = pareto.groupby("rank").attempts.sum().cumsum()
    pareto["cumulative_share"] = pareto["rank"].map(count_by_rank) / pareto.attempts.sum()
    profiles["barrier_pareto"] = pareto.set_index("barrier")
    category_rank = profiles["by_category"].query("attempts >= 500").copy()
    category_rank["share_of_end_of_life"] = category_rank.end_of_life / frame.eol.sum()
    profiles["maintenance_priority"] = category_rank.sort_values("end_of_life", ascending=False)
    for name, table in profiles.items():
        table.to_csv(ANALYSIS / f"{name}.csv")

    quality = json.loads((ANALYSIS / "quality.json").read_text(encoding="utf-8"))
    fact = pd.read_csv(MODEL / "Repair.csv", usecols=["OutcomeKey", "BarrierKey", "FaultKey", "Device Age"])
    for field, dim, label in [
        ("OutcomeKey", "Outcome", OUTCOME), ("BarrierKey", "Barrier", "barrier"),
        ("FaultKey", "Fault", "fault_signal"),
    ]:
        labels = pd.read_csv(MODEL / f"{dim}.csv").set_index(field).iloc[:, 0]
        crosscheck = fact[field].map(labels).value_counts().sort_index()
        pd.testing.assert_series_equal(crosscheck, frame[label].value_counts().sort_index(),
                                       check_dtype=False, check_names=False)
    assert fact["Device Age"].count() == frame.has_age.sum()
    o = profiles["overall"].iloc[0]
    assert o.attempts == quality["clean_rows"] == len(fact)
    metrics = o.to_dict()
    for field in ["attempts", "fixed", "end_of_life", "repairable", "outcome_unknown",
                  "barrier_logged", "parts_barrier", "notes", "classified_notes", "known_age"]:
        metrics[field] = int(metrics[field])
    metrics |=  {"logged_barrier_types": len(pareto), "countries": frame.country.nunique(),
                             "categories": frame.product_category.nunique(), "providers": frame.data_provider.nunique(),
                             "distinct_known_brands": frame.loc[frame.brand.ne("Unknown"), "brand"].nunique(),
                             "local_groups": frame[["data_provider", "group_identifier"]].drop_duplicates().shape[0]}
    (ANALYSIS / "kpi_reference.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(f"Reconciled {len(fact):,} fact rows with outcomes, barrier buckets, note signals and age coverage.")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
