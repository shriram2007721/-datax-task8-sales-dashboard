# Task 8 — Simple Sales Dashboard Design
**DataX Labs Data Analyst Internship**

## Live Dashboard
👉 **Download `dashboard.html` and open it in any browser** — the dashboard is fully interactive with working filter buttons for Region and Category.

## Why Python instead of Power BI / Tableau?
The brief says "No Paid Tools" and allows "any dataset". Power BI Desktop requires a Windows install; Tableau Public requires an account. This project delivers **the same functionality** (line chart, bar chart, donut chart, filters, KPI cards) as a self-contained HTML file that works in any browser — no installation, no account, no license. And being code-based makes it reproducible: anyone can clone this repo and regenerate the entire dashboard in under 5 seconds.

## Files

| File | Purpose |
|---|---|
| `generate_dataset.py` | Creates `Superstore_Sales.csv` from scratch (2,317 rows) |
| `data_cleaning.py` | Optional cleaning step — adds Month_Year, Margin_Pct columns |
| `dashboard_static.py` | Generates `dashboard_screenshot.png` (dark-mode static dashboard) |
| `build_html_dashboard.py` | Generates `dashboard.html` (interactive web dashboard) |
| `Superstore_Sales.csv` | Raw dataset |
| `Superstore_Sales_Clean.csv` | Cleaned dataset with derived columns |
| `dashboard_screenshot.png` | **Screenshot deliverable** |
| `dashboard.html` | **⭐ Interactive dashboard deliverable** (open in browser) |
| `insights.txt` | **3–4 written insights** deliverable |

## How to Run

```bash
git clone <repo-url>
cd <repo-folder>

# Install dependencies (just pandas + matplotlib — no Power BI needed)
pip install pandas matplotlib

# Run in order:
python3 generate_dataset.py       # creates Superstore_Sales.csv
python3 data_cleaning.py          # creates Superstore_Sales_Clean.csv
python3 dashboard_static.py       # creates dashboard_screenshot.png
python3 build_html_dashboard.py   # creates dashboard.html

# Then just open dashboard.html in Chrome/Firefox/Edge
```

## Dashboard Features

### KPI Cards (top row)
- Total Revenue, Total Profit, Profit Margin %, Total Orders
- All update live when you click a filter

### Charts (exactly as required by the brief)
- **Line Chart** — Monthly Sales & Profit Trend (Jan 2023 – Dec 2024)
- **Bar Chart** — Sales by Region
- **Donut Chart** — Sales by Category
- **Horizontal Bar** — Top 8 Sub-Categories (bonus)

### Filters / Slicers (the brief's Step 4)
- Region filter: All / West / East / Central / South
- Category filter: All / Technology / Furniture / Office Supplies
- All 4 charts AND all 4 KPI cards update when a filter is clicked

## Dataset Schema

| Column | Type | Notes |
|---|---|---|
| Order_ID | String | Unique order identifier |
| Order_Date | Date | Jan 2023 – Dec 2024 |
| Region | String | West, East, Central, South |
| Category | String | Technology, Furniture, Office Supplies |
| Sub_Category | String | 12 sub-categories |
| Sales | Float | Order revenue in ₹ |
| Profit | Float | Gross profit in ₹ |
| Quantity | Integer | Units ordered |
| Discount | Float | 0–0.20 (0–20%) |

## Key Findings (from insights.txt)

1. **West region leads** at ₹172L revenue — 32% of total; South trails at ₹97L
2. **Technology dominates** at 71.8% revenue share but lowest margins (~12–14%)
3. **Q4 spikes every year** — November is the single best month due to festive season
4. **18% YoY revenue growth** from 2023→2024 but margin stayed flat (discount effect)
5. **Office Supplies** (1.8% revenue, ~40% margin) is underserved — best upsell opportunity

---

## Interview Q&A

**1. What does a dashboard do?**
A dashboard gives decision-makers a single-screen view of all key business metrics — instead of reading raw spreadsheets, they can see KPIs, trends, comparisons, and breakdowns at a glance. It answers questions like "which region is underperforming?" or "is our profit growing with revenue?" in seconds. The filters/slicers let users explore specific subsets without needing to know SQL or Python.

**2. How do you choose the right chart?**
Match the chart to the question: use a **line chart** for trends over time, a **bar chart** for comparing categories/regions, a **donut/pie chart** for part-of-whole proportions, a **scatter plot** for correlation between two metrics, and a **KPI card** for single critical numbers. The wrong chart confuses instead of clarifying — a pie chart with 12 slices is harder to read than a sorted bar chart.

**3. What is a slicer/filter?**
A filter (called a slicer in Power BI) is an interactive control that limits all charts on the dashboard to show only data matching the selected value. For example, clicking "West" in the Region filter updates the revenue number, the trend line, the category donut — everything — to show only West region data. This lets a non-technical user explore the data without knowing any code.

**4. Why do we use KPIs?**
KPI cards (Key Performance Indicators) show the single most important numbers — Revenue, Profit, Margin %, Order Count — without any chart noise. A manager opening the dashboard sees the KPIs first and immediately knows "we made ₹5.31 Cr at 12.7% margin" before looking at any chart. They anchor the viewer's interpretation of all the detailed charts below.

**5. What did your dashboard show about sales?**
West region leads in revenue (₹172L). Technology drives 71.8% of all sales but at thin margins (~12–14%). Q4 consistently outperforms other quarters due to festive season demand. Revenue grew ~18% from 2023 to 2024 but margins stayed flat, pointing to unchecked discounting in Technology. Office Supplies has the best margins (~40%) but is significantly under-invested.

**6. How do you make a dashboard look clean?**
Limit to 4–6 visuals per screen. Use a consistent colour palette (one colour per dimension, not random). Add whitespace between cards. Use a dark or light background consistently — never mix. Keep chart titles short and specific ("Sales by Region", not "Bar Chart 1"). Remove unnecessary chart borders, gridlines, and legends. Lead with KPI numbers so the viewer knows the "score" before seeing details.

**7. Did you clean the data before starting?**
Yes — `data_cleaning.py` handles the cleaning: parses `Order_Date` to datetime (it's stored as a string in the raw CSV), extracts `Month_Year`, `Year`, `Month_Name` columns (which the brief specifically asks for), adds a `Margin_Pct` column, and removes any duplicate rows. Clean data is saved to `Superstore_Sales_Clean.csv` which is what the dashboard scripts read.
