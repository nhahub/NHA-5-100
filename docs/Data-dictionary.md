# Data dictionary and cleaning rules

RepairIQ uses Open Repair Data Standard (ORDS) v0.3. One row represents one attempt to repair an electrical or electronic device at a community repair activity. The unique identifier belongs to the attempt. A device may return for further work without an identifier that links those attempts.

## Official source fields

| Field | Type after cleaning | Meaning and transformation |
| --- | --- | --- |
| id | Text | Provider-generated repair attempt identifier. Trimmed and checked for unique, nonempty values. |
| data_provider | Text | Contributing organization. Official spelling retained after Unicode and whitespace cleanup. |
| country | Text | Event country or territory represented as ISO 3166-1 alpha-3. Trimmed, uppercased and checked against the release's 34 codes. |
| partner_product_category | Text | Contributor-defined category. Kept for audit and exploration. |
| product_category | Text | Official device category, populated from the ORA category lookup by ID. |
| product_category_id | Integer | Official category ID. Required and validated against the original lookup. |
| brand | Text | Normalized brand for comparison. See rules below. |
| year_of_manufacture | Nullable integer | Estimated manufacture year. Retains whole years from 1850 through the event year. |
| product_age | Nullable decimal | Estimated age at the event, in years. Valid interval is 0–150 inclusive. Decimal values are valid under ORDS. |
| repair_status | Text | One of Fixed, Repairable, End of life or Unknown. Original statuses retained. |
| repair_barrier_if_end_of_life | Text, optional | Original ORDS barrier reason. Expected only on End of life records. |
| group_identifier | Text | Organizer name or ID. Use with provider when counting local groups. |
| event_date | Date | Date of the repair event. Strict ISO parsing and validation. |
| problem | Text, optional | Free-text note about the fault, repair or both. Kept in the cleaned extract and excluded from the Power BI model. |

## Added fields in the cleaned CSV

| Field | Type | Derivation |
| --- | --- | --- |
| age_band | Text | 0–2 is inclusive. Subsequent closed upper bands are >2–5, >5–10 and >10–20. Age above 20 falls in >20. Missing or invalid age maps to Unknown. |
| barrier | Text | One documented ORDS reason, Not recorded for an End of life attempt with no reason, or Not applicable for all other outcomes. |
| country_name | Text | English display label for the recorded ISO code. |
| fault_signal | Text | First matching fault or repair mention in the ordered list in `scripts/clean.py`. Blank notes map to No note. Unmatched nonblank notes map to Unclassified note. |

## Model CSVs

| Table | Grain and key | Visible attributes |
| --- | --- | --- |
| Repair | One attempt per unique Attempt ID | Attempt ID and report measures. Device Age is the hidden numeric measurement. Six generic dimension keys, CategoryKey, AgeKey and Event Date link the fact to the nine dimensions. |
| Calendar | One calendar day per Date | Date, Year, Quarter, Month, Year Month. Month Number and Year Month Key control sorting. Marked as a time table in TMDL. |
| Category | One official category per CategoryKey | Category, analytical Category Family. The latter groups the 40 ORA classes by application and is a project-specific grouping. |
| Country | One country or territory per CountryKey | Country and ISO Alpha-3. |
| Provider | One contributor per ProviderKey | Provider. |
| Brand | One normalized label per BrandKey | Brand, including Unknown. |
| Outcome | One ORDS status per OutcomeKey | Outcome. |
| Barrier | One reason or missingness bucket per BarrierKey | Barrier. |
| Fault | One keyword label or coverage bucket per FaultKey | Fault Signal. |
| Age | One ordered age bin per AgeKey | Age Band. |

All nine active relationships filter from one dimension to many Repair attempts. The date range covers full calendar years from 2012 to 2026. Dates without attempt records produce blank attempt measures. Internal keys are built from sorted distinct labels and may change if the pipeline is adapted to another release. Refresh all model tables together.

## Transformation log

1. Read the pinned EEE CSV as UTF-8 strings. Preserve the byte-for-byte source and schema. Check source SHA-256, official column order and published count. Non-EEE data are outside scope.
2. Normalize Unicode to NFC and trim each text field. Compare exact duplicates before and after. Drop exact duplicate rows if present and fail if conflicting attempt IDs remain. This release had zero exact duplicates and zero repeated IDs.
3. Join official product category labels by numeric category ID. All 40 IDs matched and zero display labels required correction. Keep the original contributor category separately.
4. Normalize brand comparison keys with Unicode NFKC, case folding and internal whitespace folding. Use the most common source display label per key, breaking frequency ties alphabetically. Map explicit missing/generic tokens to Unknown. The only spelling aliases are Phillips → Philips, Black & Decker variants → Black+Decker, and Hewlett Packard variants → HP. There are 5,528 alias joins and 23,404 display-label changes including case and spelling. The Phillips rule is a project assumption and may merge a minority of unrelated labels.
5. Validate the date, country and status. The release has no missing or invalid value in these required fields. Keep country/territory as event geography. Map ISO codes to English display names using the checked-in mapping.
6. Parse age and year as numbers. Clear invalid values, retain valid decimals, and exclude a reported age if it disagrees with a valid estimated year by more than one calendar year. Clear 44 manufacture years and 5 ages outside the chosen bounds. There were zero age/year contradictions above the tolerance and 2,519 fractional ages were retained. The cleaned age column has 277,119 missing values. No ages are imputed. The upper age limit is a project quality rule about estimates for electronic and electrical devices.
7. Keep barrier reasons separate from two missingness states. The source has 372,100 blank barriers across all attempts, including 60,139 missing on applicable End of life attempts. The other blank reasons belong to outcomes where a barrier is not applicable.
8. Apply the ordered keyword rules in `scripts/clean.py` to the case-folded note. Patterns cover terms in English, German, Dutch, French and Spanish with uneven coverage. The first rule wins when more than one matches. There are 13,146 multi-matches, 201,356 unclassified notes and 99,847 missing notes. No annotated validation set is available, so classification accuracy is unmeasured.
9. Export the cleaned CSV, the minimal analytical star schema and quality metrics. Keep group IDs, manufacture year, contributor categories and free-text notes in the cleaned file for inspection. They are not needed for the report import.
10. Aggregate attempts, outcomes, rates, completeness and medians in pandas. Reconcile outcomes, known ages, barriers and note buckets against the model exports.

## Caveats

- The nine contributors differ by geography, event size, device mix and field completeness. Logged attempts cannot supply population failure rates, manufacturer defect rates, market shares or incidence per device-year.
- The participant and repair helper decide status at the event. Repairable does not establish a completed repair. Unknown is included in the success denominator.
- Reported age can be an estimate of ownership length. Age at repair, actual useful life and follow-up service time are distinct quantities.
- The primary barrier is recorded for a subset of End of life attempts. Cases can have multiple obstacles even where the ORDS field allows one reason.
- The dataset has no unit sales, repair costs, component quantities, avoided replacements or environmental impact factors.

See the [quality audit](../analysis/quality.json), [original release schema](../data/raw/tableschema.json) and [ORDS documentation](https://standard.openrepair.org/standard.html).
