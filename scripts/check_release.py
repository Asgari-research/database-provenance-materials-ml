#!/usr/bin/env python3
"""Check archived files, figure sources and key frozen results."""
from pathlib import Path
import csv
import hashlib
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'results'

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

TEXT_SUFFIXES = {'.py', '.md', '.csv', '.txt', '.json', '.yml', '.yaml', '.cff', '.svg', '.ps1', '.sh', '.bat', ''}

def matches(path, size, sha):
    """True if the file matches the manifest entry byte for byte or, for text files, apart from
    CRLF/LF line endings (git normalises these on checkout, so both forms are legitimate)."""
    if path.stat().st_size == size and digest(path) == sha:
        return True
    if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in {'LICENSE', 'VERSION'}:
        return False
    lf = path.read_bytes().replace(b'\r\n', b'\n')
    return sha in {hashlib.sha256(lf).hexdigest(), hashlib.sha256(lf.replace(b'\n', b'\r\n')).hexdigest()}

def check(condition, message):
    if not condition:
        raise AssertionError(message)

def main():
    lines = list(csv.DictReader((ROOT / 'FILE_MANIFEST.csv').open(encoding='utf-8', newline='')))
    check(len(lines) >= 50, 'Manifest unexpectedly small')
    for r in lines:
        path = ROOT / r['path']
        check(path.is_file(), f'Missing: {r["path"]}')
        check(matches(path, int(r['size_bytes']), r['sha256']), f'Checksum differs: {r["path"]}')

    # PDF structure can be checked without needing the TeX sources.
    try:
        import fitz
    except ImportError:
        print('PDF structural check skipped (optional: python -m pip install pymupdf)')
    else:
        for rel in [*(f'figures/main/Figure_{i}.pdf' for i in range(1, 6)),
                    *(f'figures/si/Figure_S{i}.pdf' for i in range(1, 9))]:
            p = RESULTS / rel
            check(p.is_file(), f'Figure missing: {rel}')
            with fitz.open(p) as doc:
                check(len(doc) > 0 and all(page.rect.width > 0 for page in doc), f'Invalid figure: {rel}')

    sheets = {}
    for i in range(1, 6):
        path = RESULTS / f'source_data/publication/Figure_{i}_SourceData.xlsx'
        x = pd.ExcelFile(path)
        check(bool(x.sheet_names), f'No sheets in source workbook {i}')
        sheets[i] = set(x.sheet_names)
        for name in x.sheet_names:
            check(not pd.read_excel(path, sheet_name=name).empty, f'Empty data sheet: Figure {i}/{name}')
    check({'cp_rescue', 'qmof_scope', 'crosswalk_summary'} <= sheets[2], 'Figure 2 sheets missing')
    check({'risk_summary', 'oqmd_frozen', 'aflow_frozen'} <= sheets[4], 'Frozen-risk sheets missing')
    check({'label_budget', 'local_matched_summary'} <= sheets[5], 'Adaptation sheets missing')

    crosswalk = pd.read_csv(RESULTS / 'source_tables/Table_S79_crosswalk_final_human_audit.csv')
    check(len(crosswalk) == 30, 'Identity audit must contain 30 cases')
    counts = crosswalk.manual_match_status_normalized.value_counts()
    check((counts.get('matched', 0), counts.get('unmatched', 0), counts.get('insufficient_evidence', 0)) == (2, 26, 2), 'Identity audit classification changed')
    scope = pd.read_csv(RESULTS / 'source_data/publication/Figure_2d_qmof_scope_final.csv')
    scope = scope[scope.target_canonical.eq('bandgap')].groupby('ablation').spearman.mean()
    check(scope['full_features'] > 0.999, 'QMOF full-feature rank changed')
    check(0.19 < scope['remove_same_functional_outputs'] < 0.23, 'QMOF filtered rank changed')
    check(0.09 < scope['geometry_only'] < 0.14, 'QMOF geometry-only rank changed')
    cp = pd.read_csv(RESULTS / 'source_tables/Table_S59_Cp_harmonization_rescue_v26.csv')
    strict = cp[cp.transfer_mode.eq('strict_shared_geometry')].transfer_penalty.mean()
    harm = cp[cp.transfer_mode.eq('expanded_geometry_harmonized')].transfer_penalty.mean()
    check(len(cp) == 18 and len(cp[cp.transfer_mode.eq('strict_shared_geometry')]) == 6, 'Cp pair coverage changed')
    check(85 < 100 * (1 - harm / strict) < 88, 'Cp transfer rescue differs from frozen claim')
    oq = pd.read_csv(RESULTS / 'source_tables/Table_S64_OQMD_frozen_external_validation.csv')
    af = pd.read_csv(RESULTS / 'source_tables/Table_S82_AFLOW2_frozen_external_validation.csv')
    check(int(oq.iloc[0].n_external_episodes) == 4, 'OQMD episode count differs')
    check(int(af.iloc[0].n_external_episodes) == 4, 'AFLOW episode count differs')
    check(abs(float(oq.iloc[0].spearman) - 0.4) < 1e-9, 'Frozen OQMD rank differs')
    check(abs(float(af.iloc[0].spearman) + 0.8) < 1e-9, 'Frozen AFLOW rank differs')
    check(float(oq.iloc[0].rmse) > float(oq.iloc[0].null_rmse), 'OQMD external calibration comparison differs')
    check(float(af.iloc[0].rmse) > float(af.iloc[0].null_rmse), 'AFLOW external calibration comparison differs')
    risk = pd.read_csv(RESULTS / 'source_tables/Table_S63_grouped_risk_validation_model_averaged_and_conditional.csv')
    rr = risk[(risk.model.eq('full_imprint')) & (risk.outcome_axis.eq('prediction_loss')) & (risk.analysis_type.eq('database_imprint_model_averaged'))]
    rs = rr.groupby('validation_scheme').spearman.max()
    check(0.39 < rs['leave_one_task_family_out'] < 0.40, 'Grouped task-held-out validation differs')
    check(-0.24 < rs['leave_one_database_pair_out'] < -0.20, 'Grouped pair-held-out validation differs')
    check(-0.24 < rs['leave_one_domain_family_out'] < -0.20, 'Grouped domain-held-out validation differs')
    adapted = pd.read_csv(RESULTS / 'source_tables/Table_S88H_destination_label_budget_ExtraTrees_matched_summary.csv')
    check({0, 25, 50, 100, 250, 500, 1000} <= set(adapted.budget.astype(int)), 'Adaptation budgets incomplete')
    print(f'PASS: {len(lines)} tracked files, 13 figure PDFs, 5 source-data workbooks, 30 audited identities, and frozen headline checks')

if __name__ == '__main__':
    try:
        main()
    except (AssertionError, OSError, ValueError) as exc:
        print('FAIL:', exc, file=sys.stderr)
        raise SystemExit(1)
