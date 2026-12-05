# game-publishers-profitability-thesis
Profitability in AAA video game publishers: a panel data study (2011–2025)

Bachelor's thesis in Economic Cybernetics, Bucharest University of Economic Studies (ASE), 2026. Python: pandas, statsmodels, linearmodels, matplotlib, seaborn.

I compared Electronic Arts, Nintendo, Take-Two Interactive and Ubisoft over 15 fiscal years, using figures I collected by hand from their annual reports. Together they bring in about 27% of global gaming revenue outside mobile, and their profitability is very different. Nintendo makes roughly 10 times more revenue per employee than Ubisoft. Ubisoft spends 43% of its revenue on R&D and averages a 3% operating margin. The thesis looks at where those gaps come from.

## Main results

1. Companies that spend a bigger share of revenue on R&D have lower operating margins. After controlling for the previous year's margin, one extra percentage point of R&D intensity goes with about 1.07 pp less operating margin. Nintendo runs at 8% R&D intensity and earns high margins from long-running franchises like Mario, Zelda and Pokémon. Ubisoft sits at the other end of the chart below.
2. Revenue size helps margins and headcount doesn't. A 1% increase in revenue is associated with about 0.30 pp higher operating margin, while the number of employees has no significant effect.
3. About 39% of a company's operating margin carries over into the next year, which reflects its business model and franchise portfolio.
4. Net margin tracks operating margin almost one-to-one (coefficient 0.94, within R² = 0.90), even though the four companies pay taxes in the US, Japan and France.

![R&D intensity vs. operating margin](images/13_model3_scatter.png)
*Each dot is one company in one year. Nintendo is in the top-left corner, Ubisoft in the bottom-right.*

## Data

60 company-year observations (4 companies × 15 fiscal years), taken from EA's and Take-Two's 10-K filings, Ubisoft's Universal Registration Document and Nintendo's Annual Reports. Euro and yen figures are converted to USD at annual average rates from the ECB and FRED. The raw variables are revenue, operating profit, net profit, R&D, SG&A and headcount. From these I calculated margins, R&D and SG&A intensity, revenue per employee and revenue growth.

## Methods

| Step | What I did |
|---|---|
| Descriptive analysis | Trends, revenue indexed to 2011, period averages, coefficients of variation, Pearson correlations with significance levels |
| Choosing the model | Hausman test (fixed vs. random effects) and F-test for poolability |
| Estimation | Panel regressions with entity fixed effects (`linearmodels.PanelOLS`) |
| Standard errors | Driscoll–Kraay, to deal with heteroskedasticity and autocorrelation |
| Diagnostics | Shapiro–Wilk, Breusch–Pagan, Durbin–Watson, VIF |
| Robustness | Models 2 and 3 estimated with and without Take-Two's 2023–2025 results, which include a $3.55B goodwill impairment on the Zynga acquisition |

## Model results

| Model | Dependent variable | Coefficients | Within R² |
|---|---|---|---|
| 1. Pass-through | Net margin | Operating margin: 0.936** | 0.90 |
| 2. Scale | Operating margin | ln(Revenue): 0.300**, ln(Employees): −0.108 (not significant) | 0.45 |
| 3. R&D and persistence | Operating margin | Previous year's margin: 0.393**, R&D intensity: −1.066** | 0.44 |

\*\* p < 0.05. All three models use entity fixed effects and Driscoll–Kraay standard errors.

## More charts

| Average margins and cost intensities | Revenue growth (2011 = 100) |
|---|---|
| ![Averages](images/08_medii_comparative.png) | ![Indexed revenue](images/09_revenue_index.png) |

![Operating margin by year](images/02_marja_operationala.png)
*Operating margin by year. Ubisoft's 2023 drop came from delayed and underperforming releases. Take-Two's losses from 2023 on are mostly the Zynga impairment.*

## Files

```
analiza_descriptiva.py   # descriptive statistics and trend charts
modele_regresie.py       # panel models, diagnostics, robustness checks, Hausman test
dataset.xlsx             # the panel dataset (sheet "1")
images/                  # charts used in this README
```

## Running the code

```bash
pip install pandas numpy matplotlib seaborn scipy statsmodels linearmodels openpyxl
```

Set `OUTPUT_DIR` and the `read_excel` path at the top of each script to your own folder, then run `python analiza_descriptiva.py` and `python modele_regresie.py`. Charts are saved as PNG files and the model output prints to the console.

## Limitations

Four companies is a small panel, so the results describe these firms and shouldn't be read as industry-wide. Tencent, Sony and Microsoft Gaming don't publish separate gaming financials, so I couldn't include them. The R&D result shows an association and doesn't prove causation. R&D intensity is a ratio, so it rises automatically whenever revenue falls.

The full thesis (in Romanian) also covers piracy and regional pricing, and includes a SWOT analysis for each company.

Author: David Vandalac
