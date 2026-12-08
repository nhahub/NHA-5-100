# RepairIQ DAX measures

All measures live on the Repair fact table. Filters on the nine dimensions flow into this table.
Counts and shares refer to community repair attempts. For an empty cohort, rates return blank.
See the [KPI reference](../analysis/kpi_reference.json) for unfiltered validation values.

## Measures

### Attempts

One row per unique community repair attempt in the current filters.

Format #,0. Display folder Repairs.

```dax
Attempts = COUNTROWS('Repair')
```

### Fixed

Attempts reported as Fixed. Zero when the cohort exists but has none.

Format #,0. Display folder Repairs.

```dax
Fixed = VAR Matching = CALCULATE([Attempts], KEEPFILTERS('Outcome'[Outcome] = "Fixed"))
RETURN IF(NOT ISBLANK([Attempts]), COALESCE(Matching, 0))
```

### Repairable

Attempts reported as Repairable. Zero when the cohort exists but has none.

Format #,0. Display folder Repairs.

```dax
Repairable = VAR Matching = CALCULATE([Attempts], KEEPFILTERS('Outcome'[Outcome] = "Repairable"))
RETURN IF(NOT ISBLANK([Attempts]), COALESCE(Matching, 0))
```

### End of life

Attempts reported as End of life. Zero when the cohort exists but has none.

Format #,0. Display folder Repairs.

```dax
End of life = VAR Matching = CALCULATE([Attempts], KEEPFILTERS('Outcome'[Outcome] = "End of life"))
RETURN IF(NOT ISBLANK([Attempts]), COALESCE(Matching, 0))
```

### Unknown outcome

Attempts reported as Unknown. Zero when the cohort exists but has none.

Format #,0. Display folder Repairs.

```dax
Unknown outcome = VAR Matching = CALCULATE([Attempts], KEEPFILTERS('Outcome'[Outcome] = "Unknown"))
RETURN IF(NOT ISBLANK([Attempts]), COALESCE(Matching, 0))
```

### Success rate

Fixed divided by all attempts, including unknown outcomes.

Format 0.0%. Display folder Repairs.

```dax
Success rate = DIVIDE([Fixed], [Attempts])
```

### End-of-life rate

End of life divided by all attempts.

Format 0.0%. Display folder Repairs.

```dax
End-of-life rate = DIVIDE([End of life], [Attempts])
```

### Unsuccessful

Combined Repairable and End of life. Unknown outcomes are excluded from the numerator.

Format #,0. Display folder Repairs.

```dax
Unsuccessful = [Repairable] + [End of life]
```

### Locations

Distinct country or territory keys represented by the selected attempts.

Format #,0. Display folder Repairs.

```dax
Locations = DISTINCTCOUNT('Repair'[CountryKey])
```

### Brand coverage

Attempts with a named normalized brand divided by all attempts.

Format 0.0%. Display folder Repairs.

```dax
Brand coverage = VAR Known = CALCULATE([Attempts], KEEPFILTERS('Brand'[Brand] <> "Unknown"))
RETURN DIVIDE(COALESCE(Known, 0), [Attempts])
```

### Category attempts rank (hidden helper)

Ranks category values by attempts within the external selection.

Format #,0. Display folder Display filters.

```dax
Category attempts rank = IF(NOT ISBLANK([Attempts]), RANKX(ALLSELECTED('Category'[Category]), [Attempts], , DESC, DENSE))
```

### Country attempts rank (hidden helper)

Ranks country values by attempts within the external selection.

Format #,0. Display folder Display filters.

```dax
Country attempts rank = IF(NOT ISBLANK([Attempts]), RANKX(ALLSELECTED('Country'[Country]), [Attempts], , DESC, DENSE))
```

### Known brand attempts (hidden helper)

Attempt counts for named brands. Unknown brand is excluded.

Format #,0. Display folder Display filters.

```dax
Known brand attempts = CALCULATE([Attempts], KEEPFILTERS('Brand'[Brand] <> "Unknown"))
```

### Brand attempts rank (hidden helper)

Ranks named brands with at least 25 attempts by attempt count within the external selection.

Format #,0. Display folder Display filters.

```dax
Brand attempts rank = VAR CurrentAttempts = [Known brand attempts]
RETURN
    IF(
        CurrentAttempts >= 25,
        RANKX(
            FILTER(ALLSELECTED('Brand'[Brand]), [Known brand attempts] >= 25),
            [Known brand attempts], CurrentAttempts, DESC, DENSE
        )
    )
```

### Eligible success rate

Success rate displayed for segments with at least 500 attempts.

Format 0.0%. Display folder Decisions.

```dax
Eligible success rate = IF([Attempts] >= 500, [Success rate])
```

### Priority end-of-life rank

Ranks categories with at least 500 attempts and some end-of-life outcomes by their end-of-life count.

Format #,0. Display folder Decisions.

```dax
Priority end-of-life rank = VAR CurrentEOL = [End of life]
RETURN
    IF(
        [Attempts] >= 500 && CurrentEOL > 0,
        RANKX(
            FILTER(ALLSELECTED('Category'[Category]), [Attempts] >= 500 && [End of life] > 0),
            [End of life], CurrentEOL, DESC, DENSE
        )
    )
```

### Share of selected end-of-life

Category end-of-life count divided by end-of-life attempts across externally selected categories.

Format 0.0%. Display folder Decisions.

```dax
Share of selected end-of-life = DIVIDE([End of life], CALCULATE([End of life], ALLSELECTED('Category'[Category])))
```

### Logged barriers

End-of-life attempts with one of the six documented ORDS barrier reasons.

Format #,0. Display folder Barriers.

```dax
Logged barriers = CALCULATE(
    [Attempts],
    KEEPFILTERS('Outcome'[Outcome] = "End of life"),
    KEEPFILTERS(NOT ('Barrier'[Barrier] IN {"Not recorded", "Not applicable"}))
)
```

### Barrier coverage

Logged barriers divided by all end-of-life attempts in the current filters.

Format 0.0%. Display folder Barriers.

```dax
Barrier coverage = DIVIDE(COALESCE([Logged barriers], 0), [End of life])
```

### Parts barriers

End-of-life attempts citing unavailable or expensive spare parts.

Format #,0. Display folder Barriers.

```dax
Parts barriers = CALCULATE(
    [Attempts],
    KEEPFILTERS('Outcome'[Outcome] = "End of life"),
    KEEPFILTERS('Barrier'[Barrier] IN {"Spare parts not available", "Spare parts too expensive"})
)
```

### Parts unavailable

End-of-life attempts with the documented reason: Spare parts not available.

Format #,0. Display folder Barriers.

```dax
Parts unavailable = CALCULATE([Parts barriers], KEEPFILTERS('Barrier'[Barrier] = "Spare parts not available"))
```

### Parts too expensive

End-of-life attempts with the documented reason: Spare parts too expensive.

Format #,0. Display folder Barriers.

```dax
Parts too expensive = CALCULATE([Parts barriers], KEEPFILTERS('Barrier'[Barrier] = "Spare parts too expensive"))
```

### Parts barrier category rank (hidden helper)

Ranks categories with recorded parts barriers by their count within the external selection.

Format #,0. Display folder Display filters.

```dax
Parts barrier category rank = IF(
    [Parts barriers] > 0,
    RANKX(ALLSELECTED('Category'[Category]), [Parts barriers], , DESC, DENSE)
)
```

### Parts share of logged barriers

Parts barriers divided by end-of-life attempts with known barrier.

Format 0.0%. Display folder Barriers.

```dax
Parts share of logged barriers = DIVIDE(COALESCE([Parts barriers], 0), [Logged barriers])
```

### Cumulative barrier share

Share of selected logged barriers at or above the current reason's count. Tied counts share the same cumulative value.

Format 0.0%. Display folder Barriers.

```dax
Cumulative barrier share = VAR ThisCount = [Logged barriers]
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
```

### Attempts with notes

Attempts supplying any nonempty free-text repair note.

Format #,0. Display folder Notes.

```dax
Attempts with notes = CALCULATE([Attempts], KEEPFILTERS('Fault'[Fault Signal] <> "No note"))
```

### Classified notes

Attempts whose notes matched a keyword rule. Each attempt is assigned at most one signal.

Format #,0. Display folder Notes.

```dax
Classified notes = CALCULATE([Attempts], KEEPFILTERS(NOT ('Fault'[Fault Signal] IN {"No note", "Unclassified note"})))
```

### Note classification coverage

Classified notes divided by all nonempty repair notes.

Format 0.0%. Display folder Notes.

```dax
Note classification coverage = DIVIDE(COALESCE([Classified notes], 0), [Attempts with notes])
```

### Known age

Attempts with a valid, reported age estimate.

Format #,0. Display folder Lifecycle.

```dax
Known age = COUNT('Repair'[Device Age])
```

### Age coverage

Known-age attempts divided by all selected attempts.

Format 0.0%. Display folder Lifecycle.

```dax
Age coverage = DIVIDE(COALESCE([Known age], 0), [Attempts])
```

### Median age

Median age in years at the repair event, using known age only.

Format 0.0. Display folder Lifecycle.

```dax
Median age = MEDIAN('Repair'[Device Age])
```
