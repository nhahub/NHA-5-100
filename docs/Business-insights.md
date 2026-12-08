# RepairIQ business insights

The October 2026 Open Repair Alliance release covers electrical and electronic devices brought to community repair activities from 12 June 2012 through 31 July 2026. The unit is one recorded attempt. The data contain no sales denominator, exposure time, unit-level service history or post-repair longevity.

Success means the attempt was recorded as Fixed. The denominator includes all reported attempts, including Unknown outcomes. Repairable means additional work or professional help was identified. End of life records the decision made at the event.

## Executive overview

### 1. Just over half of attempts were fixed at the event

226,733 of 416,282 attempts were Fixed (54.5%). 104,321 ended as End of life (25.1%); 12,724 had an Unknown outcome.

**Implication.** The proportion fixed is a practical baseline for the participating repair network.

**Action.** Use the baseline to compare the same provider, category and reporting window before and after a service change.

**Limit.** Same-event success is self-reported and durability after the fix is unavailable. [overall](../analysis/overall.csv), [by outcome](../analysis/by_outcome.csv)

### 2. Repairable records form a material follow-up queue

72,504 attempts (17.4%) were recorded as Repairable. Together with End of life, these statuses account for 176,825 attempts.

**Implication.** A share of unfinished repairs had an identified route forward.

**Action.** Offer an escalation path with a parts quote, professional referral or second event appointment. Track subsequent outcomes with consent.

**Limit.** The release does not record whether repairs were completed after the event. [overall](../analysis/overall.csv)

### 3. Reported workload grew from 2024 to 2025

Attempt volume increased from 88,586 to 100,262 (13.2%). Success moved from 54.8% to 56.0%.

**Implication.** The participating network handled a higher reported workload alongside a modest increase in recorded success.

**Action.** Use event counts and reporting groups to plan staffing and inventory, then separate new sites from repeat contributors.

**Limit.** Changes in participation, retrospective uploads and device mix affect year-to-year comparisons. [by year](../analysis/by_year.csv)

### 4. The matched 2026 window shows lower volume and a slightly higher fixed share

January–July reports fell from 59,282 in 2025 to 55,934 in 2026 (5.6% fewer). Success moved from 55.8% to 56.7%.

**Implication.** The current release shows a different workload and outcome mix over the same months.

**Action.** Repeat the comparison at the next release and check which provider and country series explain the movement.

**Limit.** Matching months limits calendar bias. Late reporting and contributor mix can still drive changes. [matched jan to jul](../analysis/matched_jan_to_jul.csv), [by year](../analysis/by_year.csv)

## Devices and brands

### 5. Vacuums, lamps and power tools are the largest service cohorts

Vacuum (34,840), Lamp (29,158) and Power tool (28,291) together account for 22.2% of all attempts.

**Implication.** These three categories are practical targets for servicing capacity and reusable diagnostics.

**Action.** Standardize intake checks and set aside common service tools for these device categories.

**Limit.** Volume reflects what people bring and the category definitions, with no installed-base denominator. [by category](../analysis/by_category.csv)

### 6. Lamps and coffee makers had different repair outcomes

Lamps were fixed in 20,501 of 29,158 attempts (70.3%). Coffee makers were fixed in 11,984 of 24,651 (48.6%), a gap of 21.7 percentage points.

**Implication.** Coffee maker work may require a different triage process and inventory from lamp work.

**Action.** Review coffee maker barrier reasons and trial model-specific troubleshooting and access to pumps, seals and compatible parts.

**Limit.** Product complexity, age, technician skills and what arrives for repair differ across categories. [by category](../analysis/by_category.csv), [category barrier](../analysis/category_barrier.csv)

### 7. Missing brand limits comparisons across manufacturers

158,341 attempts (38.0%) have an Unknown normalized brand. Philips leads named brands with 18,104 attempts after label normalization.

**Implication.** A named-brand comparison covers a selected subset of the network.

**Action.** Capture brand and model as separate intake fields and compare brands within a device category, time window and location.

**Limit.** Some reported labels may be incomplete, misspelled or refer to sub-brands. Brand volume gives no market share estimate. [by brand](../analysis/by_brand.csv)

### 8. Vacuum outcomes differ even within the same device category

Miele vacuums had 2,318 fixed in 3,606 attempts (64.3%). Dyson had 2,218 fixed in 4,637 attempts (47.8%). Repairable accounted for 31.9% of Dyson vs 11.8% of Miele attempts.

**Implication.** Follow-up availability is a testable explanation for some of the difference in same-event outcomes.

**Action.** Compare model families and age bands, then trial a second-visit pathway for cases labeled Repairable.

**Limit.** Brand, model, condition, provider and age mixes are uncontrolled. Factory build quality cannot be inferred. [category brand](../analysis/category_brand.csv)

## Fault notes and repair barriers

### 9. Most end-of-life records lack a documented reason

44,182 of 104,321 end-of-life attempts have a barrier (42.4%); 60,139 have none.

**Implication.** Observed barriers can guide a targeted pilot, with incomplete capture constraining prioritization.

**Action.** Prompt for a reason in the intake application on End of life and retain an explicit ‘unknown reason’ choice for incomplete assessments.

**Limit.** Missing reasons vary by contributor, and the standard collects a primary reported reason. [overall](../analysis/overall.csv), [by barrier](../analysis/by_barrier.csv)

### 10. Parts availability and price account for over two-fifths of logged barriers

12,681 attempts cited unavailable parts and 6,423 cited high part prices. Combined, 19,104 accounts for 43.2% of logged reasons.

**Implication.** Supply continuity and part price both affect the ability to proceed.

**Action.** Track stockouts and quotes separately. Pilot pooled inventory and publish supplier cross-references and list prices.

**Limit.** The denominator is the subset with a logged barrier. Demand, margins and availability by SKU are absent. [by barrier](../analysis/by_barrier.csv), [overall](../analysis/overall.csv)

### 11. Three documented reasons account for almost two-thirds of the barrier Pareto

The top three are unavailable parts, worn-out products and missing repair information. They account for 29,058 of 44,182 known reasons (65.8%). Adding ‘No way to open product’ reaches 81.5%.

**Implication.** Inventory is one lever. Design for access and service documentation also address documented barriers.

**Action.** Run separate workstreams for stocking, worn consumables, service manuals and fastener accessibility.

**Limit.** The Pareto ranks counts in the recorded subset. It does not estimate recoverable repairs. [barrier pareto](../analysis/barrier_pareto.csv)

### 12. Cable, control and battery language dominates classified notes

115,079 of 316,435 non-empty notes matched a rule (36.4%). Cable / connector (21,998), Switch / controls (21,699) and Battery / charging (19,618) are the three most frequent assigned signals.

**Implication.** These topics are candidates for intake tagging and technician training.

**Action.** Introduce structured component fields and test the taxonomy against a multilingual, manually annotated sample.

**Limit.** Keyword matches are single-label and sensitive to language and priority. The notes can describe solutions as well as faults. [by fault](../analysis/by_fault.csv), [overall](../analysis/overall.csv)

### 13. Motor and drive mentions stand out for unsuccessful cases

Motor / drive had 5,977 end-of-life and 2,859 repairable attempts out of 13,772. Its end-of-life share (43.4%) was higher than Cable / connector (9.4%).

**Implication.** Drive assemblies warrant targeted diagnostics and a parts audit.

**Action.** Audit a sample of motor-related notes by device and logged barrier before trialing belt, brush and gear kits.

**Limit.** The contrast uses note-assigned groups, with category mix and keyword overlap affecting the results. [by fault](../analysis/by_fault.csv), [category fault](../analysis/category_fault.csv)

### 14. Parts interventions can be tailored by category

Food processors had 921 end-of-life records citing unavailable parts. Vacuums had 811 citing high parts prices.

**Implication.** The examples call for distinct availability and affordability investigations.

**Action.** Compare eligible SKUs and model mix. Pilot supplier coverage for food processors and refurbished or compatible spares for vacuums.

**Limit.** A device category may have multiple barriers. Counts depend on logging and cohort volume. [category barrier](../analysis/category_barrier.csv)

## Maintenance decision support

### 15. Two countries account for nearly half of the recorded workload

The United Kingdom logged 113,695 attempts and the Netherlands 76,206. Together they account for 45.6% of this release.

**Implication.** A high-volume pilot there should be easier to measure within contributing networks.

**Action.** Pair a high-volume pilot site with a smaller replication site and report outcomes by provider.

**Limit.** Reporting is concentrated in participating groups. Counts do not describe national population rates. [by country](../analysis/by_country.csv), [country provider](../analysis/country_provider.csv)

### 16. Vacuum, power tool and coffee maker lead the end-of-life workload

Among categories with at least 500 attempts, the highest end-of-life counts are Vacuum (7,778), Power tool (7,389) and Coffee maker (7,350). They account for 21.6% of all end-of-life outcomes.

**Implication.** Volume highlights categories where a service change could reach many cases.

**Action.** Review end-of-life counts alongside rates and logged reasons, then set a pilot target for recoverable cases.

**Limit.** End-of-life records include worn-out or otherwise impractical repairs. A high count does not establish preventability. [maintenance priority](../analysis/maintenance_priority.csv), [category barrier](../analysis/category_barrier.csv)

### 17. Barrier capture differs sharply between contributors

Repair Café Denmark recorded a barrier for 10,790 of 12,478 end-of-life attempts (86.5%). Repair Café International recorded 11,857 of 44,080 (26.9%).

**Implication.** Reporting practice can change which barriers appear most common.

**Action.** Compare standardized reasons in high-coverage cohorts and review how each intake tool requests the field.

**Limit.** The comparison measures completeness, not staff quality. Coverage can reflect workflow and local context. [by provider](../analysis/by_provider.csv)

## Lifecycle and repairability

### 18. Age is available for about one in three attempts

139,163 of 416,282 attempts have an accepted age estimate (33.4%). The median is 8 years. Repair Café Denmark reports no ages across 43,804 attempts.

**Implication.** Age findings describe a selected subset and can be skewed by contributors.

**Action.** Publish age coverage by contributor and device group. Allow an approximate age band at intake when exact ages are unavailable.

**Limit.** Reported age can reflect ownership duration. The release is missing retirement and post-repair data. [overall](../analysis/overall.csv), [by provider](../analysis/by_provider.csv), [by age band](../analysis/by_age_band.csv)

### 19. The oldest observed band had a higher fixed share

For known ages above 20, 13,179 of 22,211 attempts were fixed (59.3%). For ages 0–2, 9,567 of 18,411 were fixed (52.0%). The difference is 7.4 percentage points.

**Implication.** Older devices can remain reasonable candidates for evaluation.

**Action.** Use device condition and parts access in triage. Compare age bands within device and provider before changing age-related criteria.

**Limit.** Selection and survivor bias are likely. Older devices in the sample may differ sharply from devices already discarded. [by age band](../analysis/by_age_band.csv), [category age](../analysis/category_age.csv)

### 20. Repair success varies among devices of similar reported age

For devices over 20 years old, lamps had 1,755 of 2,383 attempts fixed (73.6%). Hi-Fi separates had 1,464 of 2,978 (49.2%).

**Implication.** Technician support and design changes should account for device-specific serviceability.

**Action.** Compare access to fasteners, wiring, components and service diagrams in matched model groups. Measure repair follow-up in service-time units.

**Limit.** A same-event fix does not measure extra lifetime or avoided emissions. Quantifying either requires follow-up and activity data. [category age](../analysis/category_age.csv)

### 21. Fixed and end-of-life cohorts overlap in device age

Among known-age records, the median age was 8 years across 74,707 fixed attempts and 7 years across 34,074 end-of-life attempts.

**Implication.** A single age cutoff would miss differences in the device, condition and available repair pathway.

**Action.** Pilot a condition-based checklist and record eventual return to use for prospective repairability and sustainability measurement.

**Limit.** Group medians describe the selected records. They cannot establish service life or causal effects of age. [age by outcome](../analysis/age_by_outcome.csv)
