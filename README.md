# RepairIQ

### Where should repair teams invest in spare parts first?

RepairIQ analyzes community electronics repairs to find where parts are unavailable or too expensive. A five-page Power BI report and a reproducible Python analysis show which device categories to prioritize and how a repair center could measure a pilot.

[Power BI](#open-the-power-bi-report) · [Python notebook](notebooks/RepairIQ-Data-Analysis.ipynb) · [Presentation](submission/presentation/RepairIQ-Presentation.pdf) · [Infographic](submission/infographic/RepairIQ-Infographic.pdf) · [Project files](submission/README.md)

| Repair attempts | Fixed at the event | Places represented |
| :---: | :---: | :---: |
| **416,282** | **226,733 (54.5%)** | **34 countries and territories** |

![Device & Brand report preview showing vacuum repair outcomes and top named brands](docs/images/device-and-brand.png)

## From repair records to decisions

```mermaid
flowchart LR
    A[Open repair records] --> B[Clean and model with Python]
    B --> C[Explore in Power BI]
    C --> D[Prioritize spare-parts actions]
```

The pipeline standardizes the repair records, prepares ten model tables, and embeds them in the Power BI project. The [executed notebook](notebooks/RepairIQ-Data-Analysis.ipynb) shows sample rows, checks data quality, and reproduces five charts and the headline counts.

## The spare-parts decision

**19,104** recorded end-of-life attempts cited unavailable or expensive parts. Power tools, vacuums and coffee makers accounted for **4,423** of those cases, or **23.2%**. The mix of barriers suggests a different first action for each category.

![Reported unavailable versus expensive parts cases across power tools, vacuums, and coffee makers](docs/images/spare-parts-barriers.png)

| Device category | Parts unavailable | Parts too expensive | Proposed first action |
| --- | ---: | ---: | --- |
| Power tools | 918 | 691 | Stock commonly needed parts for the pilot. |
| Vacuums | 742 | 811 | Compare supplier prices for compatible parts. |
| Coffee makers | 626 | 635 | Test both stock availability and supplier prices. |

Evaluate the proposed pilot by comparing similar baseline and intervention periods. Track **fixes within 30 days**, **parts barriers per 100 eligible attempts**, and **follow-up coverage**. The charts use historical repair records. The pilot has yet to run.

## Explore the five report pages

| Power BI page | Question it answers |
| --- | --- |
| Executive Overview | How many repairs were attempted, and how often were devices fixed? |
| Device & Brand | How do repair volumes and outcomes vary by device category and brand? |
| Failure & Repair Barriers | Which problems and barriers occur most often in unsuccessful repairs? |
| Maintenance & Decisions | Which device categories should a repair team target first? |
| Lifecycle & Repairability | How do repair outcomes differ across reported device ages? |

## Open the Power BI report

1. Download or clone the entire repository. On Windows, open [RepairIQ.pbip](powerbi/RepairIQ.pbip) in Power BI Desktop with PBIP, PBIR and TMDL support.
2. Select **Home → Refresh**. Keep `DataFolder` empty to use the embedded data snapshot.
3. Open **Executive Overview** with filters cleared. Check for **416,282 attempts**, **226,733 fixed**, and a **54.5% fixed share**. Use **File → Save as** if you need a standalone `.pbix`.

Use the [Windows validation guide](docs/Windows-validation.md) if refresh needs troubleshooting. To refresh from a local CSV folder, use `py scripts/configure.py`. Clear `DataFolder` to switch back to the embedded data.

## Submission files

| Deliverable | Open |
| --- | --- |
| Presentation | [PowerPoint](submission/presentation/RepairIQ-Presentation.pptx) · [PDF](submission/presentation/RepairIQ-Presentation.pdf) |
| Infographic | [PNG](submission/infographic/RepairIQ-Infographic.png) · [PDF](submission/infographic/RepairIQ-Infographic.pdf) |
| Documentation | [Project documentation](submission/documentation/RepairIQ-Project-Documentation.pdf) · [Data dictionary](docs/Data-dictionary.md) · [DAX measures](docs/DAX-measures.md) |
| Proposal | [Word](submission/documentation/RepairIQ-Project-Proposal.docx) · [PDF](submission/documentation/RepairIQ-Project-Proposal.pdf) |
| Analysis | [Python notebook](notebooks/RepairIQ-Data-Analysis.ipynb) · [Business findings](docs/Business-insights.md) · [Analysis outputs](analysis/) |

## Data and reproducibility

The project uses electronics repair records through **31 July 2026** published by the **Open Repair Alliance and its contributing organizations**. The [original dataset](https://openrepair.org/open-data/downloads/) and the project's cleaned and modeled adaptations are licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Repair events describe devices brought in and logged by participating organizations. The dataset provides no sales or installed-base denominators for estimating device-wide failure rates.

To rebuild the analysis and the model snapshot, run the following in the repository root with Python 3.11 or later.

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

The Power BI base theme comes from the [public PBIR sample](https://github.com/FabricTools/pbir-samples/tree/main/powerbi-desktop-samples/Regional%20Sales%20Sample.Report). See its [license](powerbi/Base-theme-license.txt).
