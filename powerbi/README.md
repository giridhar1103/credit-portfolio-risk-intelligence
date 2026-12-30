# Using the data in Power BI

The CSV files in `data/powerbi/` load directly into Power BI. There is no `.pbix` file in this
repo. The published dashboard is the [web version](https://giriworks.com/credit_risk).

| File | One row per |
| --- | --- |
| `executive_summary` | whole portfolio |
| `credit_economics_summary` | whole portfolio |
| `open_book_summary` | whole portfolio |
| `vintage_performance` | group and issue year |
| `term_vintage` | loan term and issue year |
| `maturity_decomposition` | loan term |
| `segment_performance` | segment type and value |
| `segment_economics` | grade, term or purpose |
| `open_book_segments` | grade, status, term, purpose or state |
| `expected_loss_summary` | scenario |
| `expected_loss_scenarios` | scenario, issue year, grade and status |
| `expected_loss_term_check` | loan term |
| `data_quality_summary` | check |
| `reconciliation_checks` | check |

The files are at different levels of detail, so keep them as separate tables and do not join them.
