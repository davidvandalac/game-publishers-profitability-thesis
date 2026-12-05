import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import statsmodels.api as sm
import statsmodels.stats.api as sms
from statsmodels.stats.stattools import durbin_watson
from statsmodels.stats.outliers_influence import variance_inflation_factor
from scipy import stats
from linearmodels.panel import PanelOLS, RandomEffects
import warnings
warnings.filterwarnings('ignore')

OUTPUT_DIR = 'C:/Users/vanda/Desktop/Licenta/Cod'

df = pd.read_excel('C:/Users/vanda/Desktop/Licenta/Cod/dataset.xlsx', sheet_name='1')
df.columns = df.columns.str.strip()

companies = ['Electronic Arts', 'Nintendo', 'Take-Two Interactive', 'Ubisoft']
colors    = ['#2196F3', '#E53935', '#43A047', '#FB8C00']
color_map = dict(zip(companies, colors))

plt.rcParams.update({
    'font.family':      'Times New Roman',
    'font.size':        11,
    'axes.titlesize':   13,
    'axes.titleweight': 'bold',
    'axes.spines.top':  False,
    'axes.spines.right':False,
    'axes.grid':        True,
    'grid.alpha':       0.3,
    'grid.linestyle':   '--',
    'legend.frameon':   False,
    'figure.dpi':       150,
})

def save(fig, name):
    fig.savefig(f'{OUTPUT_DIR}/{name}.png', bbox_inches='tight', dpi=150)
    plt.close(fig)
    print(f'Salvat: {name}.png')

df_panel = df.copy().sort_values(['Companie', 'An'])
df_panel['log_Venit']    = np.log(df_panel['Venit'])
df_panel['log_Angajati'] = np.log(df_panel['Angajati'])
df_panel['Marja_op_lag1'] = df_panel.groupby('Companie')['MarjaProfitOperational'].shift(1)
df_panel['Venit_delta'] = df_panel.groupby('Companie')['Venit'].diff()
df_panel['RD_delta']    = df_panel.groupby('Companie')['R&D'].diff()
df_panel['Companie'] = pd.Categorical(df_panel['Companie'])
df_panel = df_panel.set_index(['Companie', 'An'])

def section(title):
    print('\n' + '=' * 70)
    print(f'  {title}')
    print('=' * 70)

def diagnostics(res_fe, X_vars, y_var, model_name, df_source):
    resid = res_fe.resids.values

    stat_sw, p_sw = stats.shapiro(resid)
    print(f'\nShapiro-Wilk: W = {stat_sw:.4f}, p = {p_sw:.4f}')

    dw = durbin_watson(resid)
    print(f'Durbin-Watson: DW = {dw:.4f}')

    try:
        df_ols = df_source[X_vars + [y_var]].dropna().reset_index()
        dummies = pd.get_dummies(df_ols['Companie'], drop_first=True, dtype=float)
        X_bp = sm.add_constant(pd.concat([df_ols[X_vars], dummies], axis=1))
        y_bp = df_ols[y_var]
        ols_res = sm.OLS(y_bp, X_bp).fit()
        bp = sms.het_breuschpagan(ols_res.resid, ols_res.model.exog)
        print(f'Breusch-Pagan: LM = {bp[0]:.4f}, p = {bp[1]:.4f}')
    except Exception as e:
        print(f'Breusch-Pagan indisponibil: {e}')

    if len(X_vars) > 1:
        df_vif = df_source[X_vars].dropna().reset_index(drop=True)
        X_vif = sm.add_constant(df_vif)
        vif_data = pd.DataFrame({
            'Variabilă': X_vars,
            'VIF': [variance_inflation_factor(X_vif.values, i + 1)
                    for i in range(len(X_vars))]
        })
        print('\nVIF:')
        print(vif_data.to_string(index=False))

def hausman(y, X, model_name):
    print(f'\nTestul Hausman ({model_name})')
    try:
        fe = PanelOLS(y, X, entity_effects=True).fit()
        re = RandomEffects(y, X).fit()
    except (ZeroDivisionError, np.linalg.LinAlgError):
        print(f'  RE neestimabil (N=4, k={X.shape[1]}).')
        return None

    b_fe = fe.params
    b_re = re.params
    common = b_fe.index.intersection(b_re.index)
    diff = b_fe[common] - b_re[common]
    cov_diff = fe.cov - re.cov
    cov_diff = cov_diff.loc[common, common]

    try:
        chi2 = float(diff.values @ np.linalg.inv(cov_diff.values) @ diff.values)
        df_h = len(common)
        p_val = 1 - stats.chi2.cdf(abs(chi2), df_h)
        print(f'  χ² = {chi2:.4f}, df = {df_h}, p = {p_val:.4f}')
        return p_val
    except np.linalg.LinAlgError:
        print('  Matrice singulară.')
        return None


# ── Model 1: Marja netă ~ Marja operațională ─────────────────────────────────
section('Model 1: Marja netă ~ Marja operațională')

X1_vars = ['MarjaProfitOperational']
X1 = sm.add_constant(df_panel[X1_vars])
res1 = PanelOLS(df_panel['MarjaProfitNet'], X1, entity_effects=True).fit(cov_type='kernel')
print(res1.summary)
diagnostics(res1, X1_vars, 'MarjaProfitNet', 'Model 1', df_panel)

print('\nEfecte fixe:')
fe_effects = res1.estimated_effects
for c in companies:
    try:
        val = fe_effects.xs(c, level='Companie').iloc[0, 0]
        sign = '+' if val >= 0 else ''
        print(f'  {c:25s}: {sign}{val:.4f}')
    except KeyError:
        pass

fig, ax = plt.subplots(figsize=(10, 6))
for c in companies:
    d = df[df['Companie'] == c]
    ax.scatter(d['MarjaProfitOperational'] * 100,
               d['MarjaProfitNet'] * 100,
               color=color_map[c], label=c, alpha=0.7, s=40)
lims = [-85, 40]
ax.plot(lims, lims, 'k--', linewidth=1, alpha=0.4, label='Linia 45° (transfer perfect)')
x_line = np.linspace(lims[0]/100, lims[1]/100, 100)
y_line = res1.params['const'] + res1.params['MarjaProfitOperational'] * x_line
ax.plot(x_line * 100, y_line * 100, color='black', linewidth=1.5,
        alpha=0.7, label='Trend pe panel (FE)')
ax.axhline(0, color='gray', linewidth=0.5)
ax.axvline(0, color='gray', linewidth=0.5)
ax.set_xlabel('Marjă profit operațional (%)')
ax.set_ylabel('Marjă profit net (%)')
ax.set_xlim(lims)
ax.set_ylim(lims)
ax.legend(fontsize=9)
fig.tight_layout()
save(fig, '11_model1_scatter')

# ── Model 2: Marja op ~ log(Venit) + log(Angajati) ───────────────────────────
section('Model 2: Marja op ~ log(Venit) + log(Angajati)')

X2_vars = ['log_Venit', 'log_Angajati']
X2 = sm.add_constant(df_panel[X2_vars])
res2 = PanelOLS(df_panel['MarjaProfitOperational'], X2, entity_effects=True).fit(cov_type='kernel')
print(res2.summary)
diagnostics(res2, X2_vars, 'MarjaProfitOperational', 'Model 2', df_panel)

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for c in companies:
    d = df[df['Companie'] == c]
    axes[0].scatter(np.log(d['Venit']),
                    d['MarjaProfitOperational'] * 100,
                    color=color_map[c], label=c, alpha=0.7, s=40)
    axes[1].scatter(np.log(d['Angajati']),
                    d['MarjaProfitOperational'] * 100,
                    color=color_map[c], label=c, alpha=0.7, s=40)
axes[0].set_xlabel('log(Venit)')
axes[0].set_ylabel('Marjă profit operațional (%)')
axes[0].set_title('Marja op ~ log(Venit)')
axes[0].legend(fontsize=8)
axes[0].axhline(0, color='black', linewidth=0.5, alpha=0.5)
axes[1].set_xlabel('log(Angajați)')
axes[1].set_ylabel('Marjă profit operațional (%)')
axes[1].set_title('Marja op ~ log(Angajați)')
axes[1].legend(fontsize=8)
axes[1].axhline(0, color='black', linewidth=0.5, alpha=0.5)
fig.tight_layout()
save(fig, '12_model2_scatter')

# ── Model 3: Marja op ~ Marja op_{t-1} + Intensitate R&D ────────────────────
section('Model 3: Marja op ~ Marja op_{t-1} + Intensitate R&D')

df_m3 = df_panel.dropna(subset=['Marja_op_lag1', 'MarjaProfitOperational', 'IntensitateR&D'])
X3_vars = ['Marja_op_lag1', 'IntensitateR&D']
X3 = sm.add_constant(df_m3[X3_vars])
res3 = PanelOLS(df_m3['MarjaProfitOperational'], X3, entity_effects=True).fit(cov_type='kernel')
print(res3.summary)
diagnostics(res3, X3_vars, 'MarjaProfitOperational', 'Model 3', df_m3)

fig, ax = plt.subplots(figsize=(10, 6))
for c in companies:
    d = df[df['Companie'] == c]
    ax.scatter(d['IntensitateR&D'] * 100,
               d['MarjaProfitOperational'] * 100,
               color=color_map[c], label=c, alpha=0.7, s=40)
x_all = df['IntensitateR&D'].values * 100
y_all = df['MarjaProfitOperational'].values * 100
mask = ~np.isnan(x_all) & ~np.isnan(y_all)
z = np.polyfit(x_all[mask], y_all[mask], 1)
p = np.poly1d(z)
x_line = np.linspace(x_all[mask].min(), x_all[mask].max(), 100)
ax.plot(x_line, p(x_line), 'k--', linewidth=1.5, alpha=0.6, label='Trend global')
ax.axhline(0, color='black', linewidth=0.8)
ax.set_xlabel('Intensitate R&D (%)')
ax.set_ylabel('Marjă profit operațional (%)')
ax.legend()
fig.tight_layout()
save(fig, '13_model3_scatter')

# ── Modele de robustețe care exclud TWO 2023-2025 ───────────────────────────────
section('Modele de robustețe care exclud Take-Two 2023-2025')

mask_robust = ~(
    (df_panel.index.get_level_values('Companie') == 'Take-Two Interactive') &
    (df_panel.index.get_level_values('An').isin([2023, 2024, 2025]))
)
df_panel_r = df_panel[mask_robust]
print(f'Panel complet:  {len(df_panel)} observații')
print(f'Panel restrâns: {len(df_panel_r)} observații (excluse: TWO 2023, 2024, 2025)')

# Model 2bis
section('Model 2bis: Marja op ~ log(Venit) + log(Angajati) — fără TWO 2023-2025')
X2r = sm.add_constant(df_panel_r[X2_vars])
res2r = PanelOLS(df_panel_r['MarjaProfitOperational'], X2r, entity_effects=True).fit(cov_type='kernel')
print(res2r.summary)
diagnostics(res2r, X2_vars, 'MarjaProfitOperational', 'Model 2bis', df_panel_r)

# Model 3bis
section('Model 3bis: Marja op ~ Marja op_{t-1} + Intensitate R&D — fără TWO 2023-2025')
df_m3_r = df_panel_r.dropna(subset=['Marja_op_lag1', 'MarjaProfitOperational', 'IntensitateR&D'])
X3r = sm.add_constant(df_m3_r[X3_vars])
res3r = PanelOLS(df_m3_r['MarjaProfitOperational'], X3r, entity_effects=True).fit(cov_type='kernel')
print(res3r.summary)
diagnostics(res3r, X3_vars, 'MarjaProfitOperational', 'Model 3bis', df_m3_r)

# Tabel comparativ
section('Comparație: specificație principală vs. robustețe')

def fmt_coef(res, var):
    if var not in res.params.index:
        return '—'
    b = res.params[var]
    p = res.pvalues[var]
    stars = '***' if p < 0.01 else ('**' if p < 0.05 else ('*' if p < 0.1 else ''))
    return f'{b:+.4f}{stars} (p={p:.4f})'

print('\nModel 2 — Marja op ~ log(Venit) + log(Angajati)')
print('-' * 80)
print(f'{"Variabilă":<18} {"Principal":<28} {"Robustețe":<28}')
print(f'{"log_Venit":<18} {fmt_coef(res2, "log_Venit"):<28} {fmt_coef(res2r, "log_Venit"):<28}')
print(f'{"log_Angajati":<18} {fmt_coef(res2, "log_Angajati"):<28} {fmt_coef(res2r, "log_Angajati"):<28}')
print(f'{"R² within":<18} {res2.rsquared_within:<28.4f} {res2r.rsquared_within:<28.4f}')
print(f'{"Observații":<18} {int(res2.nobs):<28} {int(res2r.nobs):<28}')

print('\nModel 3 — Marja op ~ Marja op_lag + Intensitate R&D')
print('-' * 80)
print(f'{"Variabilă":<18} {"Principal":<28} {"Robustețe":<28}')
print(f'{"Marja_op_lag1":<18} {fmt_coef(res3, "Marja_op_lag1"):<28} {fmt_coef(res3r, "Marja_op_lag1"):<28}')
print(f'{"IntensitateR&D":<18} {fmt_coef(res3, "IntensitateR&D"):<28} {fmt_coef(res3r, "IntensitateR&D"):<28}')
print(f'{"R² within":<18} {res3.rsquared_within:<28.4f} {res3r.rsquared_within:<28.4f}')
print(f'{"Observații":<18} {int(res3.nobs):<28} {int(res3r.nobs):<28}')

print('\n*** p<0.01, ** p<0.05, * p<0.10')

section('Testul Hausman: Efecte fixe vs. efecte aleatoare')

hausman(
    df_panel['MarjaProfitNet'],
    sm.add_constant(df_panel[['MarjaProfitOperational']]),
    'Model 1'
)

hausman(
    df_panel_r['MarjaProfitOperational'],
    sm.add_constant(df_panel_r[['log_Venit', 'log_Angajati']]),
    'Model 2bis'
)

df_m3_r_clean = df_panel_r.dropna(subset=['Marja_op_lag1', 'MarjaProfitOperational', 'IntensitateR&D'])
hausman(
    df_m3_r_clean['MarjaProfitOperational'],
    sm.add_constant(df_m3_r_clean[['Marja_op_lag1', 'IntensitateR&D']]),
    'Model 3bis'
)
