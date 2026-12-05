import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import os
import seaborn as sns
from scipy import stats

OUTPUT_DIR = r'C:\Users\vanda\Desktop\Licenta\Cod'
# ── date ──────────────────────────────────────────────────────────────────────
df = pd.read_excel('C:/Users/vanda/Desktop/Licenta/Cod/dataset.xlsx', sheet_name='1')
df.columns = df.columns.str.strip()

companies   = ['Electronic Arts', 'Nintendo', 'Take-Two Interactive', 'Ubisoft']
colors      = ['#2196F3', '#E53935', '#43A047', '#FB8C00']
color_map   = dict(zip(companies, colors))
years       = sorted(df['An'].unique())

# ── stil global ───────────────────────────────────────────────────────────────
plt.rcParams.update({
    'font.family':      'Times New Roman',
    'font.size':        12,
    'axes.titlesize':   12,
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
    path = os.path.join(OUTPUT_DIR, f'{name}.png')
    fig.savefig(path, bbox_inches='tight', dpi=150)
    plt.close(fig)
    print(f'Salvat: {name}.png')

def pct_fmt(x, _):
    return f'{x*100:.0f}%'

# VENITURI (miliarde USD) (line chart)
fig, ax = plt.subplots(figsize=(10, 5))
for c in companies:
    d = df[df['Companie'] == c].sort_values('An')
    ax.plot(d['An'], d['Venit']/1000, marker='o', markersize=4,
            label=c, color=color_map[c], linewidth=2)
ax.set_ylabel('Miliarde USD')
ax.set_xlabel('')
ax.set_xticks(years)
ax.set_xticklabels(years, rotation=45, ha='right')
ax.legend(loc='upper left')
fig.tight_layout()
save(fig, '1_venituri')

#  MARJĂ PROFIT OPERAȚIONAL (line chart)
fig, ax = plt.subplots(figsize=(10, 5))
ax.axhline(0, color='black', linewidth=0.8, linestyle='-')
for c in companies:
    d = df[df['Companie'] == c].sort_values('An')
    ax.plot(d['An'], d['MarjaProfitOperational'], marker='o', markersize=4,
            label=c, color=color_map[c], linewidth=2)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(pct_fmt))
ax.set_ylabel('% din venituri')
ax.set_xticks(years)
ax.set_xticklabels(years, rotation=45, ha='right')
ax.legend(loc='upper left')
fig.tight_layout()
save(fig, '2_marja_operationala')

# 3. MARJĂ PROFIT NET — line chart
fig, ax = plt.subplots(figsize=(10, 5))
ax.axhline(0, color='black', linewidth=0.8, linestyle='-')
for c in companies:
    d = df[df['Companie'] == c].sort_values('An')
    ax.plot(d['An'], d['MarjaProfitNet'], marker='o', markersize=4,
            label=c, color=color_map[c], linewidth=2)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(pct_fmt))
ax.set_ylabel('% din venituri')
ax.set_xticks(years)
ax.set_xticklabels(years, rotation=45, ha='right')
ax.legend(loc='upper left')
fig.tight_layout()
save(fig, '3_marja_neta')

# RATA DE CREȘTERE (bar chart) (grouped, sarind primul an)
df_rc = df.dropna(subset=['RataCrestere'])
years_rc = sorted(df_rc['An'].unique())
x = np.arange(len(years_rc))
width = 0.2

fig, axes = plt.subplots(2, 2, figsize=(14, 8), sharey=True)
axes = axes.flatten()

for i, c in enumerate(companies):
    d = df[df['Companie'] == c].dropna(subset=['RataCrestere']).sort_values('An')
    axes[i].bar(d['An'], d['RataCrestere'], color=color_map[c], alpha=0.85, width=0.6)
    axes[i].axhline(0, color='black', linewidth=0.8)
    axes[i].yaxis.set_major_formatter(mticker.FuncFormatter(pct_fmt))
    axes[i].set_title(c, fontweight='bold')
    axes[i].set_xticks(d['An'])
    axes[i].set_xticklabels(d['An'], rotation=45, ha='right', fontsize=8)

fig.tight_layout()
save(fig, '4_rata_crestere')

# VENIT PER ANGAJAT (line chart)
fig, ax = plt.subplots(figsize=(10, 5))
for c in companies:
    d = df[df['Companie'] == c].sort_values('An')
    ax.plot(d['An'], d['VenitPerAngajat']*1000, marker='o', markersize=4,
            label=c, color=color_map[c], linewidth=2)
ax.set_ylabel('Mii USD / angajat')
ax.set_xticks(years)
ax.set_xticklabels(years, rotation=45, ha='right')
ax.legend(loc='upper left')
fig.tight_layout()
save(fig, '5_venit_per_angajat')

# INTENSITATE R&D (line chart)
fig, ax = plt.subplots(figsize=(10, 5))
for c in companies:
    d = df[df['Companie'] == c].sort_values('An')
    ax.plot(d['An'], d['IntensitateR&D'], marker='o', markersize=4,
            label=c, color=color_map[c], linewidth=2)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(pct_fmt))
ax.set_ylabel('R&D / Venituri')
ax.set_xticks(years)
ax.set_xticklabels(years, rotation=45, ha='right')
ax.legend(loc='upper left')
fig.tight_layout()
save(fig, '6_intensitate_rd')

# INTENSITATE SG&A  (line chart)
fig, ax = plt.subplots(figsize=(10, 5))
for c in companies:
    d = df[df['Companie'] == c].sort_values('An')
    ax.plot(d['An'], d['IntensitateSG&A'], marker='o', markersize=4,
            label=c, color=color_map[c], linewidth=2)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(pct_fmt))
ax.set_ylabel('SG&A / Venituri')
ax.set_xticks(years)
ax.set_xticklabels(years, rotation=45, ha='right')
ax.legend(loc='upper left')
fig.tight_layout()
save(fig, '7_intensitate_sga')

# GRAFIC COMPARATIV MEDII (bar chart orizontal)
indicators = {
    'Marjă operațională': 'MarjaProfitOperational',
    'Marjă netă':         'MarjaProfitNet',
    'Intensitate R&D':    'IntensitateR&D',
    'Intensitate SG&A':   'IntensitateSG&A',
}

means = df.groupby('Companie')[list(indicators.values())].mean()
fig, axes = plt.subplots(2, 2, figsize=(10, 7))
axes = axes.flatten()

for ax, (label, col) in zip(axes, indicators.items()):
    vals  = [means.loc[c, col] for c in companies]
    clrs  = [color_map[c] for c in companies]
    bars  = ax.barh(companies, vals, color=clrs, alpha=0.85)
    ax.axvline(0, color='black', linewidth=0.8)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(pct_fmt))
    ax.set_title(label, fontsize=10)
    ax.set_yticks(range(len(companies)))
    ax.set_yticklabels([c.replace(' ', '\n') for c in companies], fontsize=8)
    xmin, xmax = ax.get_xlim()
    ax.set_xlim(xmin * 1.25, xmax * 1.15)
    for bar, v in zip(bars, vals):
        ax.text(v + (0.003 if v >= 0 else -0.003),
                bar.get_y() + bar.get_height()/2,
                f'{v*100:.1f}%', va='center',
                ha='left' if v >= 0 else 'right', fontsize=7)

fig.tight_layout()
save(fig, '8_medii_comparative')

# REVENUE INDEX (100 = 2011)
fig, ax = plt.subplots(figsize=(10, 5))
ax.axhline(100, color='black', linewidth=0.8, linestyle='--', alpha=0.5)

for c in companies:
    d = df[df['Companie'] == c].sort_values('An')
    base = d[d['An'] == 2011]['Venit'].values[0]
    index = d['Venit'] / base * 100
    ax.plot(d['An'], index, marker='o', markersize=4,
            label=c, color=color_map[c], linewidth=2)

ax.set_ylabel('Index (2011 = 100)')
ax.set_xticks(years)
ax.set_xticklabels(years, rotation=45, ha='right')
ax.legend(loc='upper left')
fig.tight_layout()
save(fig, '9_revenue_index')

print('\nToate graficele au fost generate cu succes.')


#  ──  Statistici descriptive per companie ───────────────────────────────────────
for company in companies:
    print(f'\n{"="*60}')
    print(f'  {company}')
    print('='*60)
    subset = df[df['Companie'] == company][[
        'Venit', 'ProfitOperational', 'ProfitNet', 
        'R&D', 'SG&A', 'Angajati',
        'MarjaProfitOperational', 'MarjaProfitNet',
        'RataCrestere', 'VenitPerAngajat', 
        'IntensitateR&D', 'IntensitateSG&A'
    ]]
    desc = subset.describe()
    desc.loc['CV'] = (desc.loc['std'] / desc.loc['mean']).abs()
    print(desc.round(4).to_string())

# MATRICEA DE CORELAȚIE
cols_corr = {
    'Venituri':           'Venit',
    'Profit op.':         'ProfitOperational',
    'Profit net':         'ProfitNet',
    'R&D':                'R&D',
    'SG&A':               'SG&A',
    'Nr. angajați':       'Angajati',
    'Marjă op.':          'MarjaProfitOperational',
    'Marjă netă':         'MarjaProfitNet',
    'Venit/angajat':      'VenitPerAngajat',
    'Intensitate R&D':    'IntensitateR&D',
    'Intensitate SG&A':   'IntensitateSG&A',
}

corr_df = df[list(cols_corr.values())].copy()
corr_df.columns = list(cols_corr.keys())
corr_matrix = corr_df.corr()

cols = list(cols_corr.values())
n = len(df[cols].dropna())
corr_matrix = corr_df.corr()

# matrice p-values
pval_matrix = pd.DataFrame(np.ones((len(cols_corr), len(cols_corr))),
                            columns=corr_df.columns,
                            index=corr_df.columns)
for i in corr_df.columns:
    for j in corr_df.columns:
        if i != j:
            pair = corr_df[[i, j]].dropna()
            _, p = stats.pearsonr(pair[i], pair[j])
            pval_matrix.loc[i, j] = p

annot_matrix = pd.DataFrame('', index=corr_df.columns, columns=corr_df.columns)
for i in corr_df.columns:
    for j in corr_df.columns:
        coef = corr_matrix.loc[i, j]
        p = pval_matrix.loc[i, j]
        if i == j:
            annot_matrix.loc[i, j] = '1.00'
        else:
            stars = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
            annot_matrix.loc[i, j] = f'{coef:.2f}{stars}'

fig, ax = plt.subplots(figsize=(12, 9))
sns.heatmap(
    corr_matrix,
    annot=annot_matrix, fmt='',
    cmap='RdYlGn',
    center=0, vmin=-1, vmax=1,
    linewidths=0,
    ax=ax,
    annot_kws={'size': 8}
)
ax.grid(False)
plt.xticks(rotation=45, ha='right', fontsize=9)
plt.yticks(rotation=0, fontsize=9)
fig.tight_layout()
save(fig, '10_matrice_corelatie')

# GRAFIC COMPARATIV Număr angajați (toate companiile)

fig, ax = plt.subplots(figsize=(10, 5))
for c in companies:
    d = df[df['Companie'] == c].sort_values('An')
    ax.plot(d['An'], d['Angajati'], marker='o', markersize=4,
            label=c, color=color_map[c], linewidth=2)
 
ax.set_ylabel('Număr angajați')
ax.set_xticks(years)
ax.set_xticklabels(years, rotation=45, ha='right')
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{int(x):,}'))
ax.legend(loc='upper left')
fig.tight_layout()
save(fig, 'comparativ_angajati')
 
# GRAFICE INDIVIDUALE (Venit + Angajați per companie)
for c in companies:
    d = df[df['Companie'] == c].sort_values('An')
    color = color_map[c]
    fname = c.lower().replace(' ', '_').replace('-', '_')
 # Grafic 1: Venituri (bare)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(d['An'], d['Venit'] / 1000, color=color, alpha=0.7, width=0.6)
    ax.set_ylabel('Miliarde USD')
    ax.set_xticks(years)
    ax.set_xticklabels(years, rotation=45, ha='right', fontsize=8)
    fig.tight_layout()
    save(fig, f'{fname}_venituri')
 
    # Grafic 2: Angajati (linie)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(d['An'], d['Angajati'], marker='s', markersize=5,
            linewidth=2, color=color)
    ax.set_ylabel('Număr angajați')
    ax.set_xticks(years)
    ax.set_xticklabels(years, rotation=45, ha='right', fontsize=8)
    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f'{int(x):,}'))
    fig.tight_layout()
    save(fig, f'{fname}_angajati')