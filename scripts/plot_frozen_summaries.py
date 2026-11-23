#!/usr/bin/env python3
"""Draw independent summary plots directly from the published tables."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / 'results/source_tables'
OUT = ROOT / 'results_generated/frozen_summaries'

def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=180, bbox_inches='tight')
    plt.close(fig)

def main():
    cp = pd.read_csv(TABLES / 'Table_S59_Cp_harmonization_rescue_v26.csv')
    x = cp.groupby('transfer_mode').transfer_penalty.mean().sort_values()
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.barh(x.index.str.replace('_', ' '), x.values)
    ax.set_xlabel('Mean cross-database Spearman transfer penalty')
    ax.set_title('Heat-capacity harmonization (six paired cases)')
    save(fig, 'mof_transfer_penalty.png')

    risk = pd.read_csv(TABLES / 'Table_S63_grouped_risk_validation_model_averaged_and_conditional.csv')
    q = risk[(risk.outcome_axis == 'prediction_loss') & (risk.analysis_type == 'database_imprint_model_averaged')]
    q = q.dropna(subset=['spearman']).drop_duplicates(['model', 'validation_scheme'])
    fig, ax = plt.subplots(figsize=(8, 4.3))
    for model, grp in q.groupby('model'):
        labels = grp.validation_scheme.str.replace('leave_one_', '').str.replace('_', ' ')
        ax.scatter(grp.spearman, labels, label=model, s=35)
    ax.axvline(0, linewidth=.8)
    ax.set_xlabel('Out-of-fold Spearman association with observed loss')
    ax.set_title('Risk association depends on the held-out grouping')
    ax.legend(fontsize=7)
    save(fig, 'held_out_risk_associations.png')

    ad = pd.read_csv(TABLES / 'Table_S88H_destination_label_budget_ExtraTrees_matched_summary.csv')
    ad = ad[(ad.source_database == 'JARVIS-DFT') & (ad.target_database == 'OQMD')]
    if not ad.empty:
        fig, ax = plt.subplots(figsize=(8, 4.4))
        for strategy, grp in ad.groupby('strategy'):
            grp = grp.sort_values('budget')
            ax.plot(grp.budget, grp.mean_metric_spearman, marker='o', markersize=3, label=strategy)
        ax.set_xlabel('Destination labels')
        ax.set_ylabel('Mean destination Spearman correlation')
        ax.set_title('Adaptation of JARVIS-DFT to OQMD')
        ax.legend(fontsize=7)
        save(fig, 'jarvis_oqmd_label_budget.png')
    print('Saved independent frozen-data plots to', OUT)

if __name__ == '__main__':
    main()
