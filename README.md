# Coursework — data science at NMBU

Mandatory assignments from my data science degree, kept here so the work is visible rather than
described. The largest item is a full dashboard application; the rest are written assignments.

## Energy dashboard (IND320)

An interactive dashboard over Norwegian electricity data, built with the
[Writer Framework](https://dev.writer.com/framework) and Plotly.

- Consumption per municipality on a **map**, with the data pivoted by area and period
- **Import and export** broken down as pie charts
- **Correlation analysis** between gas and wind, to see how the two move against each other
- Municipality-level breakdowns selectable from the interface

```bash
cd "oblig4_IND320_Dashboard_app"
poetry install
writer run .
```

| Folder | Contents |
|---|---|
| `components-oblig4/` | data loading, map plotting, chart builders |
| `handlers-oblig4/` | event handlers and preprocessing |
| `main.py` | wires the components into the app |

## Written assignments

| File | Course | Topic |
|---|---|---|
| `Assignment_4_DAT320.pdf` | DAT320 | sequential data and time series |
| `CA1_dense_template_Cornelius.pdf` | DAT300 | dense neural networks |
| `CA4_Cornelius_Lekman.pdf` | DAT300 | deep learning |
| `CA5_cornelius_Lekman.pdf` | DAT300 | deep learning |

## Note

This is coursework, submitted under the deadlines and constraints of each course. For work that
reflects how I build things when the design is mine, see my forecasting and trading repositories.
