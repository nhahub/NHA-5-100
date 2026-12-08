"""Publish the report with numbers read from the independently computed EDA."""

import pandas as pd

from clean import ANALYSIS, ROOT


def n(value):
    return f"{int(value):,}"


def pct(value):
    return f"{value:.1%}"


def pp(a, b):
    return f"{abs(a - b) * 100:.1f} percentage points"


def table(name, keys=0):
    return pd.read_csv(ANALYSIS / f"{name}.csv", index_col=keys)


def main():
    total = table("overall").iloc[0]
    counts = total.attempts
    cat, brand, place = [table(f"by_{k}") for k in ("category", "brand", "country")]
    fault, barrier, provider = [table(f"by_{k}") for k in ("fault", "barrier", "provider")]
    age, time, aligned = [table(k) for k in ("by_age_band", "by_year", "matched_jan_to_jul")]
    priority = table("maintenance_priority")
    category_brand = table("category_brand", [0, 1])
    category_age = table("category_age", [0, 1])
    by_status_age = table("age_by_outcome")
    category_barrier = table("category_barrier", [0, 1])
    pareto = table("barrier_pareto")
    output = [
        "# RepairIQ business insights",
        "",
        "The October 2026 Open Repair Alliance release covers electrical and electronic devices brought to community repair activities from 12 June 2012 through 31 July 2026. "
        "The unit is one recorded attempt. The data contain no sales denominator, exposure time, unit-level service history or post-repair longevity.",
        "",
        "Success means the attempt was recorded as Fixed. The denominator includes all reported attempts, including Unknown outcomes. "
        "Repairable means additional work or professional help was identified. End of life records the decision made at the event.",
        "",
    ]
    index = 0

    def group(title):
        output.extend([f"## {title}", ""])

    def add(title, evidence, implication, action, limit, *sources):
        nonlocal index
        index += 1
        links = ", ".join(f"[{name.replace('_', ' ')}](../analysis/{name}.csv)" for name in sources)
        output.extend([f"### {index}. {title}", "", evidence, "",
                       f"**Implication.** {implication}", "",
                       f"**Action.** {action}", "",
                       f"**Limit.** {limit} {links}", ""])

    group("Executive overview")
    add("Just over half of attempts were fixed at the event",
        f"{n(total.fixed)} of {n(counts)} attempts were Fixed ({pct(total.success_rate)}). "
        f"{n(total.end_of_life)} ended as End of life ({pct(total.end_of_life_rate)}); {n(total.outcome_unknown)} had an Unknown outcome.",
        "The proportion fixed is a practical baseline for the participating repair network.",
        "Use the baseline to compare the same provider, category and reporting window before and after a service change.",
        "Same-event success is self-reported and durability after the fix is unavailable.", "overall", "by_outcome")
    add("Repairable records form a material follow-up queue",
        f"{n(total.repairable)} attempts ({pct(total.repairable / counts)}) were recorded as Repairable. "
        f"Together with End of life, these statuses account for {n(total.repairable + total.end_of_life)} attempts.",
        "A share of unfinished repairs had an identified route forward.",
        "Offer an escalation path with a parts quote, professional referral or second event appointment. Track subsequent outcomes with consent.",
        "The release does not record whether repairs were completed after the event.", "overall")
    y24, y25 = time.loc[2024], time.loc[2025]
    add("Reported workload grew from 2024 to 2025",
        f"Attempt volume increased from {n(y24.attempts)} to {n(y25.attempts)} ({pct(y25.attempts / y24.attempts - 1)}). "
        f"Success moved from {pct(y24.success_rate)} to {pct(y25.success_rate)}.",
        "The participating network handled a higher reported workload alongside a modest increase in recorded success.",
        "Use event counts and reporting groups to plan staffing and inventory, then separate new sites from repeat contributors.",
        "Changes in participation, retrospective uploads and device mix affect year-to-year comparisons.", "by_year")
    a25, a26 = aligned.loc[2025], aligned.loc[2026]
    add("The matched 2026 window shows lower volume and a slightly higher fixed share",
        f"January–July reports fell from {n(a25.attempts)} in 2025 to {n(a26.attempts)} in 2026 "
        f"({pct((a25.attempts - a26.attempts) / a25.attempts)} fewer). Success moved from "
        f"{pct(a25.success_rate)} to {pct(a26.success_rate)}.",
        "The current release shows a different workload and outcome mix over the same months.",
        "Repeat the comparison at the next release and check which provider and country series explain the movement.",
        "Matching months limits calendar bias. Late reporting and contributor mix can still drive changes.", "matched_jan_to_jul", "by_year")

    group("Devices and brands")
    leaders = cat.head(3)
    add("Vacuums, lamps and power tools are the largest service cohorts",
        f"Vacuum ({n(leaders.iloc[0].attempts)}), Lamp ({n(leaders.iloc[1].attempts)}) and Power tool "
        f"({n(leaders.iloc[2].attempts)}) together account for {pct(leaders.attempts.sum() / counts)} of all attempts.",
        "These three categories are practical targets for servicing capacity and reusable diagnostics.",
        "Standardize intake checks and set aside common service tools for these device categories.",
        "Volume reflects what people bring and the category definitions, with no installed-base denominator.", "by_category")
    lamp, coffee = cat.loc["Lamp"], cat.loc["Coffee maker"]
    add("Lamps and coffee makers had different repair outcomes",
        f"Lamps were fixed in {n(lamp.fixed)} of {n(lamp.attempts)} attempts ({pct(lamp.success_rate)}). "
        f"Coffee makers were fixed in {n(coffee.fixed)} of {n(coffee.attempts)} ({pct(coffee.success_rate)}), "
        f"a gap of {pp(lamp.success_rate, coffee.success_rate)}.",
        "Coffee maker work may require a different triage process and inventory from lamp work.",
        "Review coffee maker barrier reasons and trial model-specific troubleshooting and access to pumps, seals and compatible parts.",
        "Product complexity, age, technician skills and what arrives for repair differ across categories.", "by_category", "category_barrier")
    unknown, philips = brand.loc["Unknown"], brand.loc["Philips"]
    add("Missing brand limits comparisons across manufacturers",
        f"{n(unknown.attempts)} attempts ({pct(unknown.attempts / counts)}) have an Unknown normalized brand. "
        f"Philips leads named brands with {n(philips.attempts)} attempts after label normalization.",
        "A named-brand comparison covers a selected subset of the network.",
        "Capture brand and model as separate intake fields and compare brands within a device category, time window and location.",
        "Some reported labels may be incomplete, misspelled or refer to sub-brands. Brand volume gives no market share estimate.", "by_brand")
    miele, dyson = category_brand.loc[("Vacuum", "Miele")], category_brand.loc[("Vacuum", "Dyson")]
    add("Vacuum outcomes differ even within the same device category",
        f"Miele vacuums had {n(miele.fixed)} fixed in {n(miele.attempts)} attempts ({pct(miele.success_rate)}). "
        f"Dyson had {n(dyson.fixed)} fixed in {n(dyson.attempts)} attempts ({pct(dyson.success_rate)}). "
        f"Repairable accounted for {pct(dyson.repairable / dyson.attempts)} of Dyson vs "
        f"{pct(miele.repairable / miele.attempts)} of Miele attempts.",
        "Follow-up availability is a testable explanation for some of the difference in same-event outcomes.",
        "Compare model families and age bands, then trial a second-visit pathway for cases labeled Repairable.",
        "Brand, model, condition, provider and age mixes are uncontrolled. Factory build quality cannot be inferred.", "category_brand")

    group("Fault notes and repair barriers")
    missing = barrier.loc["Not recorded"]
    add("Most end-of-life records lack a documented reason",
        f"{n(total.barrier_logged)} of {n(total.end_of_life)} end-of-life attempts have a barrier "
        f"({pct(total.barrier_coverage)}); {n(missing.attempts)} have none.",
        "Observed barriers can guide a targeted pilot, with incomplete capture constraining prioritization.",
        "Prompt for a reason in the intake application on End of life and retain an explicit ‘unknown reason’ choice for incomplete assessments.",
        "Missing reasons vary by contributor, and the standard collects a primary reported reason.", "overall", "by_barrier")
    none = barrier.loc["Spare parts not available"]
    expensive = barrier.loc["Spare parts too expensive"]
    add("Parts availability and price account for over two-fifths of logged barriers",
        f"{n(none.attempts)} attempts cited unavailable parts and {n(expensive.attempts)} cited high part prices. "
        f"Combined, {n(total.parts_barrier)} accounts for {pct(total.parts_share_of_logged)} of logged reasons.",
        "Supply continuity and part price both affect the ability to proceed.",
        "Track stockouts and quotes separately. Pilot pooled inventory and publish supplier cross-references and list prices.",
        "The denominator is the subset with a logged barrier. Demand, margins and availability by SKU are absent.", "by_barrier", "overall")
    first4 = pareto.iloc[:4]
    add("Three documented reasons account for almost two-thirds of the barrier Pareto",
        f"The top three are unavailable parts, worn-out products and missing repair information. "
        f"They account for {n(first4.attempts.iloc[:3].sum())} of {n(total.barrier_logged)} known reasons "
        f"({pct(first4.cumulative_share.iloc[2])}). Adding ‘No way to open product’ reaches "
        f"{pct(first4.cumulative_share.iloc[3])}.",
        "Inventory is one lever. Design for access and service documentation also address documented barriers.",
        "Run separate workstreams for stocking, worn consumables, service manuals and fastener accessibility.",
        "The Pareto ranks counts in the recorded subset. It does not estimate recoverable repairs.", "barrier_pareto")
    cables, switches, batteries = [fault.loc[k] for k in ("Cable / connector", "Switch / controls", "Battery / charging")]
    add("Cable, control and battery language dominates classified notes",
        f"{n(total.classified_notes)} of {n(total.notes)} non-empty notes matched a rule ({pct(total.note_classification_coverage)}). "
        f"Cable / connector ({n(cables.attempts)}), Switch / controls ({n(switches.attempts)}) and Battery / charging "
        f"({n(batteries.attempts)}) are the three most frequent assigned signals.",
        "These topics are candidates for intake tagging and technician training.",
        "Introduce structured component fields and test the taxonomy against a multilingual, manually annotated sample.",
        "Keyword matches are single-label and sensitive to language and priority. The notes can describe solutions as well as faults.", "by_fault", "overall")
    motor = fault.loc["Motor / drive"]
    add("Motor and drive mentions stand out for unsuccessful cases",
        f"Motor / drive had {n(motor.end_of_life)} end-of-life and {n(motor.repairable)} repairable attempts out of "
        f"{n(motor.attempts)}. Its end-of-life share ({pct(motor.end_of_life_rate)}) was higher than Cable / connector "
        f"({pct(cables.end_of_life_rate)}).",
        "Drive assemblies warrant targeted diagnostics and a parts audit.",
        "Audit a sample of motor-related notes by device and logged barrier before trialing belt, brush and gear kits.",
        "The contrast uses note-assigned groups, with category mix and keyword overlap affecting the results.", "by_fault", "category_fault")
    food = category_barrier.loc[("Food processor", "Spare parts not available")]
    vacuum_cost = category_barrier.loc[("Vacuum", "Spare parts too expensive")]
    add("Parts interventions can be tailored by category",
        f"Food processors had {n(food.attempts)} end-of-life records citing unavailable parts. "
        f"Vacuums had {n(vacuum_cost.attempts)} citing high parts prices.",
        "The examples call for distinct availability and affordability investigations.",
        "Compare eligible SKUs and model mix. Pilot supplier coverage for food processors and refurbished or compatible spares for vacuums.",
        "A device category may have multiple barriers. Counts depend on logging and cohort volume.", "category_barrier")

    group("Maintenance decision support")
    uk, nl = place.loc["United Kingdom"], place.loc["Netherlands"]
    add("Two countries account for nearly half of the recorded workload",
        f"The United Kingdom logged {n(uk.attempts)} attempts and the Netherlands {n(nl.attempts)}. "
        f"Together they account for {pct((uk.attempts + nl.attempts) / counts)} of this release.",
        "A high-volume pilot there should be easier to measure within contributing networks.",
        "Pair a high-volume pilot site with a smaller replication site and report outcomes by provider.",
        "Reporting is concentrated in participating groups. Counts do not describe national population rates.", "by_country", "country_provider")
    top = priority.head(3)
    add("Vacuum, power tool and coffee maker lead the end-of-life workload",
        f"Among categories with at least 500 attempts, the highest end-of-life counts are Vacuum "
        f"({n(top.iloc[0].end_of_life)}), Power tool ({n(top.iloc[1].end_of_life)}) and Coffee maker "
        f"({n(top.iloc[2].end_of_life)}). They account for {pct(top.end_of_life.sum() / total.end_of_life)} of all end-of-life outcomes.",
        "Volume highlights categories where a service change could reach many cases.",
        "Review end-of-life counts alongside rates and logged reasons, then set a pilot target for recoverable cases.",
        "End-of-life records include worn-out or otherwise impractical repairs. A high count does not establish preventability.", "maintenance_priority", "category_barrier")
    dk, intl = provider.loc["Repair Café Denmark"], provider.loc["Repair Café International"]
    add("Barrier capture differs sharply between contributors",
        f"Repair Café Denmark recorded a barrier for {n(dk.barrier_logged)} of {n(dk.end_of_life)} end-of-life "
        f"attempts ({pct(dk.barrier_coverage)}). Repair Café International recorded {n(intl.barrier_logged)} of "
        f"{n(intl.end_of_life)} ({pct(intl.barrier_coverage)}).",
        "Reporting practice can change which barriers appear most common.",
        "Compare standardized reasons in high-coverage cohorts and review how each intake tool requests the field.",
        "The comparison measures completeness, not staff quality. Coverage can reflect workflow and local context.", "by_provider")

    group("Lifecycle and repairability")
    add("Age is available for about one in three attempts",
        f"{n(total.known_age)} of {n(counts)} attempts have an accepted age estimate ({pct(total.age_coverage)}). "
        f"The median is {total.median_age:g} years. Repair Café Denmark reports no ages across {n(dk.attempts)} attempts.",
        "Age findings describe a selected subset and can be skewed by contributors.",
        "Publish age coverage by contributor and device group. Allow an approximate age band at intake when exact ages are unavailable.",
        "Reported age can reflect ownership duration. The release is missing retirement and post-repair data.", "overall", "by_provider", "by_age_band")
    older, newer = age.loc[">20"], age.loc["0–2"]
    add("The oldest observed band had a higher fixed share",
        f"For known ages above 20, {n(older.fixed)} of {n(older.attempts)} attempts were fixed ({pct(older.success_rate)}). "
        f"For ages 0–2, {n(newer.fixed)} of {n(newer.attempts)} were fixed ({pct(newer.success_rate)}). "
        f"The difference is {pp(older.success_rate, newer.success_rate)}.",
        "Older devices can remain reasonable candidates for evaluation.",
        "Use device condition and parts access in triage. Compare age bands within device and provider before changing age-related criteria.",
        "Selection and survivor bias are likely. Older devices in the sample may differ sharply from devices already discarded.", "by_age_band", "category_age")
    vintage_lamp = category_age.loc[("Lamp", ">20")]
    vintage_hifi = category_age.loc[("Hi-Fi separates", ">20")]
    add("Repair success varies among devices of similar reported age",
        f"For devices over 20 years old, lamps had {n(vintage_lamp.fixed)} of {n(vintage_lamp.attempts)} attempts fixed "
        f"({pct(vintage_lamp.success_rate)}). Hi-Fi separates had {n(vintage_hifi.fixed)} of {n(vintage_hifi.attempts)} "
        f"({pct(vintage_hifi.success_rate)}).",
        "Technician support and design changes should account for device-specific serviceability.",
        "Compare access to fasteners, wiring, components and service diagrams in matched model groups. Measure repair follow-up in service-time units.",
        "A same-event fix does not measure extra lifetime or avoided emissions. Quantifying either requires follow-up and activity data.", "category_age")
    fixed_age, eol_age = by_status_age.loc["Fixed"], by_status_age.loc["End of life"]
    add("Fixed and end-of-life cohorts overlap in device age",
        f"Among known-age records, the median age was {fixed_age.median_age:g} years across {n(fixed_age.attempts)} "
        f"fixed attempts and {eol_age.median_age:g} years across {n(eol_age.attempts)} end-of-life attempts.",
        "A single age cutoff would miss differences in the device, condition and available repair pathway.",
        "Pilot a condition-based checklist and record eventual return to use for prospective repairability and sustainability measurement.",
        "Group medians describe the selected records. They cannot establish service life or causal effects of age.", "age_by_outcome")

    assert index >= 15
    (ROOT / "docs" / "Business-insights.md").write_text("\n".join(output), encoding="utf-8")
    print(f"Wrote {index} findings with linked evidence tables")


if __name__ == "__main__":
    main()
