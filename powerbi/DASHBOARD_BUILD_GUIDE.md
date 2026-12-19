# Power BI Dashboard: Build Guide (about 60-90 minutes)

You need **Power BI Desktop** (free, Windows only; use a college/lab PC if needed).
Everything else is ready in this folder: `churn_scored.csv`, `theme.json`, `measures.dax`.

## 1. Load and set up
1. Home > **Get data > Text/CSV** > `churn_scored.csv` > **Load**.
2. Check types in Data view: tenure, MonthlyCharges, TotalCharges, ChurnProbability = number; text columns = text.
3. View > Themes > **Browse for themes** > `theme.json`.
4. Page size: View > Page view > Fit; Format page > Canvas settings > 16:9.
5. Create a blank table named **Measures** (Home > Enter data > name it Measures > Load), then add every measure from `measures.dax` (Table tools > New measure). Format Churn Rate %, Retention Rate %, High Risk % as percentages and revenue measures as currency.
6. Create the two sort columns at the bottom of `measures.dax` and set Sort by column for TenureBand and RiskTier.

## 2. Page 1: Executive Overview
Slicers across the top (style: Tile or Dropdown): **Contract, InternetService, TenureBand, SeniorCitizen**. Turn on Format > Edit interactions so slicers sync (View > **Sync slicers** to use the same slicers on all pages).

| Row | Visual | Fields |
|---|---|---|
| KPI cards (5) | Card | Total Customers, Churn Rate %, Revenue Lost (Monthly), High Risk Active Customers, Revenue At Risk (Monthly) |
| Left | Clustered bar | Axis: Contract, Values: Churn Rate % (sort desc, data labels on) |
| Middle | Column chart | Axis: TenureBand, Values: Churn Rate % |
| Right | Donut | Legend: Churn, Values: Total Customers |
| Bottom-left | Stacked column | Axis: InternetService, Legend: Churn, 100% stacked |
| Bottom-right | Smart narrative or Card | Insight Text measure |

Conditional formatting: Churn Rate % card font colour > Format by **Field value** > Churn Colour.

## 3. Page 2: Drill-down Analysis
- **Decomposition tree:** Analyze = Churned Customers; Explain by = Contract, InternetService, PaymentMethod, TenureBand, TechSupport, OnlineSecurity.
- **Matrix:** Rows = Contract > InternetService (enable the drill hierarchy buttons), Values = Churn Rate % with background colour scale (Conditional formatting > Background > Gradient).
- **Scatter:** X = MonthlyCharges, Y = ChurnProbability, Legend = Churn, Size = tenure (shows why high-bill customers are risky).
- **Clustered bar:** Axis = PaymentMethod, Values = Churn Rate %.
- Add a **Key influencers** visual: Analyze = Churn, Explain by = Contract, TenureBand, InternetService, PaymentMethod, TechSupport, OnlineSecurity, MonthlyCharges.

## 4. Page 3: Retention Action List (drill-through)
1. Create a new page, name it **Customer Detail**; in Visualizations > Drill through, drag in **Contract** and **RiskTier**.
2. Add a **Table** with customerID, Contract, tenure, MonthlyCharges, ChurnProbability, RiskTier, PaymentMethod. Filter: Churn = No, RiskTier = High; sort by MonthlyCharges descending.
3. Format ChurnProbability with **Data bars**; RiskTier with colour rules (High red, Medium orange, Low green).
4. On Page 1, right-click any bar > **Drill through > Customer Detail**.
5. Add a **Tooltip page** (Format page > Page information > Allow use as tooltip) showing Churn Rate %, Avg Tenure and Avg Monthly Charges, then assign it to the bar charts.

## 5. Page 4: Model Performance (static)
Insert the images from `images/` (ROC curves, confusion matrix, feature importance, threshold). Add text boxes with ROC-AUC 0.80, recall 0.71 and precision 0.53.

## 6. Navigation and polish
- Insert > Buttons > **Page navigator** (top-right) for page tabs.
- Add **bookmarks**: "All customers", "High risk only" (slicer set to High) and use buttons to switch.
- Use a one-colour title bar (navy `#1F3A5F`) with white text; align with View > Gridlines and Snap to grid.
- Turn off visual borders and gridlines, keep fonts at Segoe UI 10-12.
- View > **Mobile layout** for a phone version.
- Add a "Key Insights" text box on Page 1 using the numbers from `reports/BUSINESS_INSIGHTS.md`.

## 7. Publish and present
- File > **Save as** `Churn_Dashboard.pbix`. Publish needs a work/school Microsoft account; personal Gmail accounts are not accepted.
- If you can't publish: take screenshots, record a 1-2 minute screen video, and put them with the `.pbix` in your GitHub `powerbi/` folder.
- Interview tip: be ready to explain each measure and why you used a separate Measures table.
