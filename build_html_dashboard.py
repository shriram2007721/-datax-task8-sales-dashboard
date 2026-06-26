"""
build_html_dashboard.py
------------------------
Reads Superstore_Sales_Clean.csv and injects the aggregated data as JSON
into a self-contained HTML file with Chart.js charts and working filter buttons.

The output (dashboard.html) opens in any browser — no server, no Power BI,
no Tableau needed. The filters actually update the charts on click.
"""
import pandas as pd
import json

df = pd.read_csv("Superstore_Sales_Clean.csv", parse_dates=["Order_Date"])

# ── Build the data payload ────────────────────────────────────────────────────
# All months sorted
months = sorted(df["Month_Year"].unique().tolist())
regions = sorted(df["Region"].unique().tolist())
cats = sorted(df["Category"].unique().tolist())

def monthly_by_region(region=None, cat=None):
    sub = df.copy()
    if region: sub = sub[sub["Region"] == region]
    if cat:    sub = sub[sub["Category"] == cat]
    g = sub.groupby("Month_Year")[["Sales","Profit"]].sum().reindex(months, fill_value=0)
    return {
        "labels": months,
        "sales":  [round(v/1e5,2) for v in g["Sales"].tolist()],
        "profit": [round(v/1e5,2) for v in g["Profit"].tolist()],
    }

def region_totals(cat=None):
    sub = df.copy()
    if cat: sub = sub[sub["Category"] == cat]
    g = sub.groupby("Region")[["Sales","Profit"]].sum().reset_index().sort_values("Sales",ascending=False)
    return {"labels": g["Region"].tolist(),
            "sales":  [round(v/1e5,2) for v in g["Sales"].tolist()],
            "profit": [round(v/1e5,2) for v in g["Profit"].tolist()]}

def cat_totals(region=None):
    sub = df.copy()
    if region: sub = sub[sub["Region"] == region]
    g = sub.groupby("Category")[["Sales","Profit"]].sum().reset_index().sort_values("Sales",ascending=False)
    return {"labels": g["Category"].tolist(),
            "sales":  [round(v/1e5,2) for v in g["Sales"].tolist()]}

def sub_totals(region=None, cat=None):
    sub = df.copy()
    if region: sub = sub[sub["Region"] == region]
    if cat:    sub = sub[sub["Category"] == cat]
    g = sub.groupby("Sub_Category")[["Sales","Profit"]].sum().sort_values("Sales",ascending=False).head(8).reset_index()
    return {"labels": g["Sub_Category"].tolist(),
            "sales":  [round(v/1e5,2) for v in g["Sales"].tolist()]}

def kpis(region=None, cat=None):
    sub = df.copy()
    if region: sub = sub[sub["Region"] == region]
    if cat:    sub = sub[sub["Category"] == cat]
    s = sub["Sales"].sum(); p = sub["Profit"].sum()
    return {
        "revenue": f"₹{s/1e7:.2f} Cr",
        "profit":  f"₹{p/1e5:.1f} L",
        "margin":  f"{p/s*100:.1f}%",
        "orders":  f"{sub['Order_ID'].nunique():,}",
    }

# Build full data dict for all combinations
all_data = {"all": {}}
all_data["all"]["kpis"]     = kpis()
all_data["all"]["monthly"]  = monthly_by_region()
all_data["all"]["region"]   = region_totals()
all_data["all"]["category"] = cat_totals()
all_data["all"]["sub"]      = sub_totals()

for r in regions:
    key = f"r_{r}"
    all_data[key] = {
        "kpis":     kpis(region=r),
        "monthly":  monthly_by_region(region=r),
        "region":   region_totals(),
        "category": cat_totals(region=r),
        "sub":      sub_totals(region=r),
    }

for c in cats:
    key = f"c_{c.replace(' ','_')}"
    all_data[key] = {
        "kpis":     kpis(cat=c),
        "monthly":  monthly_by_region(cat=c),
        "region":   region_totals(cat=c),
        "category": cat_totals(),
        "sub":      sub_totals(cat=c),
    }

data_json = json.dumps(all_data)

# ── HTML template ──────────────────────────────────────────────────────────────
HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Superstore Sales Dashboard — Task 8</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{background:#0f0e17;color:#fff;font-family:'Segoe UI',sans-serif;min-height:100vh}}
  .header{{background:#1a1a2e;padding:18px 28px;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #333355}}
  .header h1{{font-size:1.5rem;font-weight:700}}
  .header span{{color:#aaaacc;font-size:.9rem}}
  .filters{{padding:14px 28px;background:#13122a;display:flex;gap:10px;flex-wrap:wrap;align-items:center;border-bottom:1px solid #222244}}
  .filters label{{color:#aaaacc;font-size:.88rem;margin-right:4px}}
  .btn{{padding:6px 14px;border-radius:20px;border:1.5px solid #444466;background:transparent;color:#aaaacc;cursor:pointer;font-size:.82rem;transition:.2s}}
  .btn:hover{{border-color:#6c63ff;color:#fff}}
  .btn.active{{background:#6c63ff;border-color:#6c63ff;color:#fff;font-weight:600}}
  .sep{{width:1px;height:24px;background:#333355;margin:0 6px}}
  .kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;padding:20px 28px}}
  .kpi{{background:#1a1a2e;border-radius:12px;padding:20px;text-align:center;border:1.5px solid #333355}}
  .kpi .val{{font-size:1.8rem;font-weight:700;margin-bottom:6px}}
  .kpi .lbl{{font-size:.82rem;color:#aaaacc}}
  .kpi:nth-child(1) .val{{color:#6c63ff}}
  .kpi:nth-child(2) .val{{color:#3aaf85}}
  .kpi:nth-child(3) .val{{color:#f0a500}}
  .kpi:nth-child(4) .val{{color:#e05c5c}}
  .charts{{display:grid;grid-template-columns:3fr 1.2fr;gap:16px;padding:0 28px 20px}}
  .charts2{{display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:0 28px 28px}}
  .card{{background:#1a1a2e;border-radius:12px;padding:18px;border:1px solid #222244}}
  .card h3{{font-size:.95rem;color:#ccc;margin-bottom:14px;font-weight:600}}
  canvas{{max-height:280px}}
  .footer{{text-align:center;padding:14px;color:#555577;font-size:.8rem;border-top:1px solid #222244}}
</style>
</head>
<body>

<div class="header">
  <h1>📊 Superstore Sales Dashboard</h1>
  <span>Jan 2023 – Dec 2024 &nbsp;|&nbsp; Task 8 — DataX Labs Internship</span>
</div>

<div class="filters">
  <label>REGION:</label>
  <button class="btn active" onclick="setFilter('region','all')">All</button>
  <button class="btn" onclick="setFilter('region','West')">West</button>
  <button class="btn" onclick="setFilter('region','East')">East</button>
  <button class="btn" onclick="setFilter('region','Central')">Central</button>
  <button class="btn" onclick="setFilter('region','South')">South</button>
  <div class="sep"></div>
  <label>CATEGORY:</label>
  <button class="btn active" onclick="setFilter('cat','all')">All</button>
  <button class="btn" onclick="setFilter('cat','Technology')">Technology</button>
  <button class="btn" onclick="setFilter('cat','Furniture')">Furniture</button>
  <button class="btn" onclick="setFilter('cat','Office Supplies')">Office Supplies</button>
</div>

<div class="kpis">
  <div class="kpi"><div class="val" id="kpi-revenue">—</div><div class="lbl">💰 Total Revenue</div></div>
  <div class="kpi"><div class="val" id="kpi-profit">—</div><div class="lbl">📈 Total Profit</div></div>
  <div class="kpi"><div class="val" id="kpi-margin">—</div><div class="lbl">🎯 Profit Margin</div></div>
  <div class="kpi"><div class="val" id="kpi-orders">—</div><div class="lbl">📦 Total Orders</div></div>
</div>

<div class="charts">
  <div class="card"><h3>📈 Monthly Sales & Profit Trend</h3><canvas id="lineChart"></canvas></div>
  <div class="card"><h3>🍩 Sales by Category</h3><canvas id="donutChart"></canvas></div>
</div>
<div class="charts2">
  <div class="card"><h3>🗺️ Sales by Region</h3><canvas id="barChart"></canvas></div>
  <div class="card"><h3>📦 Top Sub-Categories by Sales</h3><canvas id="hbarChart"></canvas></div>
</div>

<div class="footer">Built with Python + Chart.js &nbsp;|&nbsp; DataX Labs Data Analyst Internship — Task 8</div>

<script>
const ALL_DATA = {data_json};
let activeRegion = 'all', activeCat = 'all';

const COLORS = ['#6c63ff','#3aaf85','#f0a500','#e05c5c','#aaaacc'];

let lineChart, donutChart, barChart, hbarChart;

function getKey() {{
  if (activeRegion !== 'all') return 'r_' + activeRegion;
  if (activeCat !== 'all')    return 'c_' + activeCat.replace(/ /g,'_');
  return 'all';
}}

function setFilter(type, val) {{
  if (type === 'region') {{
    activeRegion = val;
    activeCat = 'all';
    document.querySelectorAll('.filters .btn').forEach(b => b.classList.remove('active'));
    event.target.classList.add('active');
    // reset cat buttons
    document.querySelectorAll('.filters .btn')[6].classList.add('active');
  }} else {{
    activeCat = val;
    activeRegion = 'all';
    document.querySelectorAll('.filters .btn').forEach(b => b.classList.remove('active'));
    event.target.classList.add('active');
    document.querySelectorAll('.filters .btn')[0].classList.add('active');
  }}
  render();
}}

function render() {{
  const key = getKey();
  const d = ALL_DATA[key] || ALL_DATA['all'];
  
  // KPIs
  document.getElementById('kpi-revenue').textContent = d.kpis.revenue;
  document.getElementById('kpi-profit').textContent  = d.kpis.profit;
  document.getElementById('kpi-margin').textContent  = d.kpis.margin;
  document.getElementById('kpi-orders').textContent  = d.kpis.orders;

  // Line chart
  if (lineChart) lineChart.destroy();
  lineChart = new Chart(document.getElementById('lineChart'), {{
    type: 'line',
    data: {{
      labels: d.monthly.labels,
      datasets: [
        {{ label:'Sales (₹ Lakh)', data: d.monthly.sales, borderColor:'#6c63ff',
           backgroundColor:'rgba(108,99,255,0.08)', fill:true,
           borderWidth:2.5, pointRadius:3, tension:0.35 }},
        {{ label:'Profit (₹ Lakh)', data: d.monthly.profit, borderColor:'#3aaf85',
           backgroundColor:'transparent', borderWidth:2, borderDash:[5,4],
           pointRadius:3, tension:0.35 }}
      ]
    }},
    options: {{
      responsive:true, maintainAspectRatio:true,
      plugins:{{ legend:{{ labels:{{ color:'#ccc', font:{{ size:11 }} }} }} }},
      scales:{{
        x:{{ ticks:{{ color:'#888', maxRotation:35, font:{{size:9}} }},
              grid:{{ color:'#222244' }} }},
        y:{{ ticks:{{ color:'#888', callback:v=>'₹'+v+'L' }},
              grid:{{ color:'#222244' }} }}
      }}
    }}
  }});

  // Donut
  if (donutChart) donutChart.destroy();
  donutChart = new Chart(document.getElementById('donutChart'), {{
    type: 'doughnut',
    data: {{
      labels: d.category.labels,
      datasets: [{{ data: d.category.sales,
                    backgroundColor: COLORS,
                    borderColor: '#0f0e17', borderWidth:3, hoverOffset:6 }}]
    }},
    options: {{
      responsive:true, cutout:'58%',
      plugins:{{
        legend:{{ labels:{{ color:'#ccc', font:{{size:11}} }} }},
        tooltip:{{ callbacks:{{ label: ctx => ' ₹'+ctx.parsed+'L' }} }}
      }}
    }}
  }});

  // Bar - region
  if (barChart) barChart.destroy();
  barChart = new Chart(document.getElementById('barChart'), {{
    type: 'bar',
    data: {{
      labels: d.region.labels,
      datasets: [{{ label:'Sales (₹ Lakh)', data: d.region.sales,
                    backgroundColor: COLORS, borderRadius:6, borderSkipped:false }}]
    }},
    options: {{
      responsive:true, indexAxis:'x',
      plugins:{{ legend:{{ display:false }} }},
      scales:{{
        x:{{ ticks:{{ color:'#ccc', font:{{size:11}} }}, grid:{{ color:'#222244' }} }},
        y:{{ ticks:{{ color:'#888', callback:v=>'₹'+v+'L' }}, grid:{{ color:'#222244' }} }}
      }}
    }}
  }});

  // H-bar - sub-cat
  if (hbarChart) hbarChart.destroy();
  hbarChart = new Chart(document.getElementById('hbarChart'), {{
    type: 'bar',
    data: {{
      labels: d.sub.labels,
      datasets: [{{ label:'Sales (₹ Lakh)', data: d.sub.sales,
                    backgroundColor:'#3aaf85', borderRadius:4 }}]
    }},
    options: {{
      responsive:true, indexAxis:'y',
      plugins:{{ legend:{{ display:false }} }},
      scales:{{
        x:{{ ticks:{{ color:'#888', callback:v=>'₹'+v+'L' }}, grid:{{ color:'#222244' }} }},
        y:{{ ticks:{{ color:'#ccc', font:{{size:10}} }}, grid:{{ color:'#1a1a2e' }} }}
      }}
    }}
  }});
}}

render();
</script>
</body>
</html>"""

with open("dashboard.html", "w", encoding="utf-8") as f:
    f.write(HTML)
print("✓ Saved dashboard.html")
print("  Open it in any browser — filters are fully interactive!")
