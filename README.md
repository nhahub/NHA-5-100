# RepairIQ · Electronics Failure & Repair Analytics

RepairIQ analyzes **416,282 community electronics repair attempts** from the Open Repair Alliance's October 2026 release. Across 34 countries and territories, **226,733 attempts were fixed at the event (54.5%)**. The project brings together a reproducible Python pipeline, a Power BI report and semantic model, and 21 decision-oriented findings.

## Start here

[دليل فتح الملفات والتسليم بالعربي](START-HERE-AR.md) · [Executed Python analysis notebook](notebooks/RepairIQ-Data-Analysis.ipynb)

## Open the report on Windows

1. Extract the whole ZIP into a new folder and use a current version of Power BI Desktop with PBIP, PBIR and TMDL support.
2. Open [powerbi/RepairIQ.pbip](powerbi/RepairIQ.pbip), select **Home → Refresh**, and wait for all ten import tables to load. The model contains the data it needs. Keep `DataFolder` empty to use that embedded snapshot.
3. Check the Executive Overview for **416,282 repair attempts**, **226,733 successful repairs** and **54.5%** success. Then save the project. Use **File → Save as** for a standalone `RepairIQ.pbix`.
4. If the report still shows blank results, check **Transform data → Repair** for a preview with device rows. Use the [Windows validation notes](docs/Windows-validation.md) and [DAX checks](powerbi/Validation.dax) to pinpoint the refresh or model error.

Run `py scripts/configure.py` only when you want the report to refresh from the CSVs on disk instead of the embedded snapshot. To switch back, clear `DataFolder` in **Transform data → Edit parameters** or use a fresh extraction.

The selected Cloud workspace ran Linux. The published schemas, Microsoft TMDL parser and pandas evidence have been used to validate the files and data. First refresh, Desktop rendering and DAX execution are Windows acceptance checks. A PBIX is pending those checks.

## DEPI presentation and documentation

See the [submission index](submission/README.md) for the presentation, Arabic speaker notes, infographic, proposal, technical documentation and Windows PBIX save guide.

## Report pages

| Page | What it answers |
| --- | --- |
| Executive Overview | How many attempts were recorded, how often were devices fixed, and how did the volume and outcome mix change? |
| Device & Brand | Which category and brand cohorts show higher or lower fixed shares, and which have enough attempts for comparison? |
| Failure & Repair Barriers | Which reasons are documented most often, which involve parts, and what note signals appear in unsuccessful cases? |
| Maintenance & Decisions | Where were attempts recorded, which categories drive the most end-of-life volume, and where should a pilot start? |
| Lifecycle & Repairability | How do the known-age distribution and reported outcomes differ across age bands and categories? |

The report includes filters on each page, a native page navigator, report-page tooltips, date and category hierarchies, and a hidden Category Drill-through page. Use the category bars on Executive Overview for category drill-through. Filters apply within the active page. The report uses a 500-attempt threshold for selected comparison and priority visuals, and shows brands in the top-volume chart once they have at least 25 attempts. The full underlying counts are retained.

## Dataset and reproducibility

The official [download listing](https://openrepair.org/open-data/downloads/) describes 416,282 electrical and electronic repair attempts through 31 July 2026. This project includes the exact EEE CSV from the [publisher's repository](https://github.com/openrepair/data/tree/d1b2ab5a7b05c96645f5d4afec7951fc912639e1), its category lookup, schema and source README. Data are attributed to the **Open Repair Alliance and its contributing organizations** under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The cleaned and modeled data are adaptations under the same license.

Run these commands in order with Python 3.11+ after installing the dependencies from `requirements.txt`. Rebuilding the model bundles a fresh copy of all ten model CSVs and defaults to the embedded snapshot.

```sh
python -m pip install -r requirements.txt
python scripts/source.py
python scripts/clean.py
python scripts/eda.py
python scripts/insights.py
python scripts/figure.py
python scripts/model.py
python scripts/report.py
python scripts/validate.py
```

| Location | Contents |
| --- | --- |
| [data/raw](data/raw/) | Unmodified official electronics CSV and supporting publisher files |
| [data/clean](data/clean/) | Cleaned attempt-level CSV and ten model CSVs |
| [notebooks](notebooks/) | Executed EDA notebook with data previews, five charts and KPI reconciliation |
| [analysis](analysis/) | Grouped EDA, [executive brief](analysis/Executive-brief.png), quality audit, barrier Pareto and reference KPIs |
| [powerbi](powerbi/) | PBIP, PBIR, TMDL, reusable theme and Desktop validation query |
| [docs/Data-dictionary.md](docs/Data-dictionary.md) | Field definitions, transformations, modeling decisions and limitations |
| [docs/DAX-measures.md](docs/DAX-measures.md) | Reusable measures, descriptions and expressions |
| [docs/Business-insights.md](docs/Business-insights.md) | 21 findings with numerical evidence, implications, actions and limitations |

Repair events reflect devices that participants brought in and providers logged. The data have no installed-base or sales denominator. Estimated age at repair, product lifespan and measured sustainability outcomes are different quantities.

The bundled Power BI base theme comes from the [public PBIR sample](https://github.com/FabricTools/pbir-samples/tree/main/powerbi-desktop-samples/Regional%20Sales%20Sample.Report) with its [license](powerbi/Base-theme-license.txt).
