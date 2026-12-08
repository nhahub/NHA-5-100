# Power BI Desktop acceptance

## Executed in the project workspace

| Check | Result |
| --- | --- |
| Publisher provenance | EEE and category CSV SHA-256 matched the pinned publisher objects |
| Source and cleaning | 416,282 raw and cleaned attempts; zero duplicate IDs; validated types, category IDs and dates |
| Model and EDA | 10 CSVs, unique dimension keys, complete fact key coverage and independent reconciliation of outcomes, barriers, note buckets and known ages |
| TMDL deserialization | Microsoft Analysis Services TOM 19.120.1 loaded 10 tables, 10 import partitions, 9 active many-to-one relationships, 2 hierarchies, 31 measures and the data-folder parameter |
| Embedded snapshot | Reconstructed every compressed CSV from the Power Query expression and matched it byte-for-byte to the prepared model file |
| Power Query M | Microsoft Power Query Parser lexed and parsed all ten import partitions and the parameter expression |
| PBIP / PBIR / theme | 109 JSON artifacts validated against Microsoft schemas. Five visible pages, two hidden pages and 94 visual definitions validated for wiring and canvas bounds |

## Complete on a Windows computer with Power BI Desktop

1. Open the PBIP and refresh all tables using the embedded snapshot. Leave `DataFolder` empty unless using your own model CSVs. Confirm that **Calendar** is marked as the date table with **Date** as its key. In Model view confirm that all nine relationships are active and single-direction.
2. Open **DAX query view**. Paste and run [Validation.dax](../powerbi/Validation.dax). The first result should report PASS for every comparison. The second checks category context. The third lists the end-of-life barrier counts, and the fourth checks the two parts reasons across the three pilot categories. Compare the six records with [barrier_pareto.csv](../analysis/barrier_pareto.csv).
3. Clear report filters. The executive cards should read 416,282 attempts, 226,733 fixed, 54.5% success and 104,321 end of life. Review counts on the barrier and lifecycle pages against [kpi_reference.json](../analysis/kpi_reference.json).
4. Check all five navigation targets using Ctrl+click in Desktop edit mode. Exercise slicers, year-to-quarter drill-down, category family-to-category drill-down and cross-filtering. Confirm the report tooltip appears on a category or country bar.
5. Right-click **Vacuum** on the executive category bar and choose **Drill through → Category Drill-through**. The detail page should show 34,840 attempts and 57.3% success when no additional filters carry through. Use Back to return.
6. Confirm the Pareto uses counts on the primary axis and cumulative share on the secondary axis, is ordered by count descending, and reaches 100%. Ensure the age band labels are chronological and that the age-only measures use known ages.
7. Check label legibility in Fit to Page, tooltips, the chart and table field bindings, and the registered theme. If needed, import [RepairIQ.theme.json](../powerbi/RepairIQ.theme.json) from **View → Themes → Browse for themes**.
8. Save the PBIP. For the standalone submission choose **File → Save as**, select the Power BI Desktop file format, and save as `RepairIQ.pbix`. Reopen the PBIX and verify its cached headline totals.

The Linux checks validate serialization, references and source-derived benchmarks. The live Power BI tabular engine, visual rendering, cross-interactions and PBIX export require the Windows acceptance run.

[Microsoft PBIP documentation](https://learn.microsoft.com/power-bi/developer/projects/projects-overview) · [PBIR report format](https://learn.microsoft.com/power-bi/developer/projects/projects-report) · [TMDL overview](https://learn.microsoft.com/analysis-services/tmdl/tmdl-overview).

On **Maintenance & Decisions**, Power tool shows 918 unavailable and 691 too expensive without filters. Select **Vacuum** in the category slicer and confirm 742 unavailable, 811 too expensive and about 44.1% barrier coverage in the hover details. Clear the slicer.
