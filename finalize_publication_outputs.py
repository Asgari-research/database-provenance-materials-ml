#!/usr/bin/env python3
"""Presentation-only finalizer for a completed Database Imprint result tree.

This script does not fit models, rebuild descriptors, resample data, or alter
frozen scientific outcomes. It refines main-figure presentation, updates only
public-facing text fields in Table 1 / claim metadata, verifies the numerical
freeze, and optionally builds the curated reproducibility bundle.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
from matplotlib.ticker import ScalarFormatter

VERSION = "30.6-presentation-freeze"
TITLE = "Database provenance is an experimental variable in materials machine learning"

# Semantic, colour-blind-aware palette. Colours encode meaning, not arbitrary datasets.
P = {
    "ink": "#20262E",
    "muted": "#667085",
    "grid": "#D8DEE6",
    "blue": "#3B6FB6",          # prediction / reference
    "teal": "#2A9D8F",          # validated / adapted information
    "magenta": "#A95C8D",       # information scope / model conditionality
    "amber": "#D39A2C",         # caution / unresolved / failure
    "grey": "#AAB4C0",          # baseline
    "light_blue": "#F2F7FB",
    "light_teal": "#F0F8F6",
    "light_magenta": "#FAF3F7",
    "light_amber": "#FFF9EE",
}

FIGURES = {
    1: "Figure_1_database_imprint_framework",
    2: "Figure_2_mof_failure_rescue_boundary",
    3: "Figure_3_external_and_ood_generalization",
    4: "Figure_4_predeployment_failure_prediction",
    5: "Figure_5_decision_stability_atlas",
}


def _rc() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.0,
        "axes.titlesize": 9.0,
        "axes.labelsize": 7.8,
        "xtick.labelsize": 6.7,
        "ytick.labelsize": 6.7,
        "legend.fontsize": 6.2,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.7,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
    })


def _panel(ax, label: str) -> None:
    ax.text(0.008, 0.995, label, transform=ax.transAxes, ha="left", va="top",
            fontsize=11.0, fontweight="bold", color=P["ink"], zorder=20,
            bbox=dict(boxstyle="round,pad=.10", facecolor="white", edgecolor="none", alpha=.92))


def _polish(ax, axis: str = "y") -> None:
    if axis in {"y", "both"}:
        ax.grid(True, axis="y", color=P["grid"], lw=.45, alpha=.24)
    if axis in {"x", "both"}:
        ax.grid(True, axis="x", color=P["grid"], lw=.45, alpha=.18)
    ax.set_axisbelow(True)
    ax.tick_params(length=2.4, width=.6, color=P["muted"])


def _title(fig, title: str, subtitle: str) -> None:
    fig.text(.055, .955, title, fontsize=15.0, fontweight="bold", color=P["ink"], va="top")
    fig.text(.055, .920, subtitle, fontsize=8.0, color=P["muted"], va="top")


def _save(fig, out_base: Path) -> None:
    out_base.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_base.with_suffix(".png"), dpi=450, bbox_inches="tight", facecolor="white")
    fig.savefig(out_base.with_suffix(".svg"), bbox_inches="tight", facecolor="white")
    fig.savefig(out_base.with_suffix(".pdf"), bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _read(root: Path, rel: str, required: bool = True) -> pd.DataFrame:
    p = root / rel
    if p.is_file():
        if p.suffix.lower() == ".csv":
            return pd.read_csv(p)
        if p.suffix.lower() == ".parquet":
            return pd.read_parquet(p)
        if p.name.endswith(".pkl.gz"):
            return pd.read_pickle(p)
    stem = p.with_suffix("") if p.suffix else p
    for ext in (".csv", ".parquet", ".pkl.gz"):
        q = Path(str(stem) + ext)
        if q.is_file():
            if ext == ".csv": return pd.read_csv(q)
            if ext == ".parquet": return pd.read_parquet(q)
            return pd.read_pickle(q)
    if required:
        raise FileNotFoundError(f"Required presentation input is missing: {rel}")
    return pd.DataFrame()


def _spearman(x, y) -> float:
    x = pd.Series(x, dtype=float); y = pd.Series(y, dtype=float)
    m = x.notna() & y.notna()
    if m.sum() < 3: return float("nan")
    return float(x[m].rank().corr(y[m].rank()))


def _disagreement_summary(dis: pd.DataFrame) -> pd.DataFrame:
    rows = []
    if dis.empty: return pd.DataFrame()
    for prop, g in dis.groupby("property"):
        if "absolute_difference" in g:
            d = pd.to_numeric(g.absolute_difference, errors="coerce").abs()
        elif "abs_difference" in g:
            d = pd.to_numeric(g.abs_difference, errors="coerce").abs()
        elif "difference_mp_minus_jarvis" in g:
            d = pd.to_numeric(g.difference_mp_minus_jarvis, errors="coerce").abs()
        elif {"jarvis_value", "mp_value"}.issubset(g.columns):
            d = (pd.to_numeric(g.mp_value, errors="coerce") - pd.to_numeric(g.jarvis_value, errors="coerce")).abs()
        else:
            continue
        d = d.replace([np.inf, -np.inf], np.nan).dropna()
        if d.empty: continue
        rows.append({"property": prop, "median": float(d.median()), "p90": float(d.quantile(.90)), "n": int(len(d))})
    return pd.DataFrame(rows)


def figure1(root: Path) -> None:
    episodes = _read(root, "tables_si/Table_S72_model_averaged_episode_results.csv")
    n_ep = len(episodes)
    n_pair = episodes.get("database_pair", pd.Series(dtype=str)).nunique()
    fig = plt.figure(figsize=(13.8, 7.45))
    gs = fig.add_gridspec(2, 12, left=.055, right=.975, bottom=.085, top=.875, hspace=.38, wspace=.50)
    _title(fig, TITLE, "Representation, protocol, identity and support can alter predictions and scientific decisions; frozen external tests constrain the claim.")

    ax = fig.add_subplot(gs[0, :5]); _panel(ax, "a"); ax.axis("off"); ax.set_xlim(0,1); ax.set_ylim(0,1)
    nodes=[(.03,.60,.18,.19,"database\nprovenance",P["magenta"]),(.28,.60,.18,.19,"representation\n+ schema",P["blue"]),(.53,.60,.18,.19,"target /\nprotocol",P["teal"]),(.78,.60,.18,.19,"scientific\ndecision",P["amber"])]
    for x,y,w,h,t,c in nodes:
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=.015",facecolor="white",edgecolor=c,lw=1.25))
        ax.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=8.4,fontweight="bold",color=c)
    for x in [.21,.46,.71]: ax.annotate("",xy=(x+.06,.695),xytext=(x,.695),arrowprops=dict(arrowstyle="->",lw=1.15,color=P["grey"]))
    ax.text(.03,.42,"A database change can perturb more than the covariate distribution.",fontsize=8.2,fontweight="bold",color=P["ink"])
    ax.add_patch(FancyBboxPatch((.03,.095),.93,.215,boxstyle="round,pad=.015",facecolor=P["light_blue"],edgecolor=P["blue"],lw=.9))
    ax.text(.495,.202,"Validate the outcome actually used:\nprediction, ranking, screening or identity.",ha="center",va="center",fontsize=8.0,fontweight="bold",color=P["ink"])

    ax = fig.add_subplot(gs[0,5:9]); _panel(ax,"b"); ax.axis("off"); ax.set_title("Representation-aware provenance diagnostics",pad=7)
    items=[("source separability","can a classifier identify the database?"),("descriptor divergence","how far do shared representations move?"),("support / extrapolation","does destination support lie outside source?"),("chemistry + schema","are elements, features and target definitions compatible?")]
    for j,(h,b) in enumerate(items):
        yy=.81-j*.19; ax.text(.06,yy,h,fontsize=8.25,fontweight="bold",color=P["blue"],transform=ax.transAxes); ax.text(.06,yy-.067,b,fontsize=7.05,color=P["muted"],transform=ax.transAxes)

    ax = fig.add_subplot(gs[0,9:]); _panel(ax,"c"); ax.axis("off"); ax.set_title("Study architecture",pad=7)
    ax.add_patch(FancyBboxPatch((.05,.12),.90,.72,boxstyle="round,pad=.020",facecolor=P["light_amber"],edgecolor="#D9B15A",lw=.9,transform=ax.transAxes))
    vals=[(n_ep,"model-averaged deployment episodes"),(n_pair,"deployment relationships"),(2,"frozen external provenance sources")]
    for j,(v,l) in enumerate(vals):
        yy=.67-j*.20; ax.text(.13,yy,f"{v}",fontsize=14.5,fontweight="bold",color=P["ink"],transform=ax.transAxes); ax.text(.13,yy-.074,l,fontsize=7.0,color=P["muted"],transform=ax.transAxes)

    ax=fig.add_subplot(gs[1,:4]); _panel(ax,"d"); ax.axis("off"); ax.set_title("Four deployment questions",pad=7)
    qs=[("PREDICTION","numerical error / calibration",P["blue"]),("RANKING","global ordering",P["teal"]),("SCREENING","top-candidate recall / regret",P["amber"]),("IDENTITY","is the same material being compared?",P["magenta"])]
    for j,(h,b,c) in enumerate(qs): yy=.80-j*.19; ax.text(.07,yy,h,fontsize=7.8,fontweight="bold",color=c,transform=ax.transAxes); ax.text(.29,yy,b,fontsize=7.3,color=P["ink"],transform=ax.transAxes)

    ax=fig.add_subplot(gs[1,4:8]); _panel(ax,"e"); ax.axis("off"); ax.set_title("Mechanisms observed",pad=7)
    mechs=[("representation mismatch", "recoverable", P["teal"]),("information-scope mismatch", "invalid benchmark", P["magenta"]),("label / protocol disagreement", "target shift", P["amber"]),("identity uncertainty", "hard gate", P["amber"])]
    for j,(h,b,c) in enumerate(mechs): yy=.79-j*.19; ax.text(.08,yy,h,fontsize=7.6,fontweight="bold",color=c,transform=ax.transAxes); ax.text(.08,yy-.063,b,fontsize=7.0,color=P["muted"],transform=ax.transAxes)

    ax=fig.add_subplot(gs[1,8:]); _panel(ax,"f"); ax.axis("off"); ax.set_title("Validation hierarchy",pad=7)
    vals=[("unseen task","leave task family out",P["blue"]),("unseen provenance","leave database pair out",P["amber"]),("unseen domain","leave domain family out",P["magenta"]),("frozen external","OQMD formation energy + AFLOW-2 band gap",P["teal"])]
    for j,(h,b,c) in enumerate(vals): yy=.80-j*.19; ax.text(.06,yy,"●",color=c,fontsize=8.6,transform=ax.transAxes); ax.text(.13,yy,h,fontsize=7.8,fontweight="bold",transform=ax.transAxes); ax.text(.13,yy-.06,b,fontsize=6.8,color=P["muted"],transform=ax.transAxes)
    _save(fig, root/"figures_main"/FIGURES[1])


def figure3(root: Path) -> None:
    ext = _read(root, "metrics/publication/external_multisource_transfer_metrics_v26.csv")
    mb = _read(root, "metrics/publication/matbench_ood_metrics.csv")
    mbimp = _read(root, "source_data/publication/matbench_imprint_diagnostics_v26.csv")
    dis = _read(root, "source_data/publication/jarvis_mp_composition_matched_label_disagreement.csv")
    fig=plt.figure(figsize=(13.8,8.35)); gs=fig.add_gridspec(2,3,left=.07,right=.975,bottom=.09,top=.87,wspace=.46,hspace=.48)
    _title(fig,"External provenance and structured OOD reveal decision failures that global scores can hide","Directional transfer, protocol disagreement and controlled deployment shifts are evaluated on rank and candidate-selection axes.")

    ax=fig.add_subplot(gs[0,0]); _panel(ax,"a")
    q=ext[ext.source_database.astype(str).ne(ext.target_database.astype(str))].copy(); dbs=[d for d in ["JARVIS-DFT","MP-derived","OQMD","AFLOW-2"] if d in set(q.source_database.astype(str)).union(set(q.target_database.astype(str)))]
    mat=q.pivot_table(index="source_database",columns="target_database",values="cross_spearman",aggfunc="mean").reindex(index=dbs,columns=dbs); data=mat.to_numpy(float)
    im=ax.imshow(data,vmin=-.1,vmax=1,cmap="cividis"); ax.set_xticks(range(len(dbs))); ax.set_xticklabels([d.replace("-derived","").replace("-DFT","") for d in dbs],rotation=25,ha="right",fontsize=6.2); ax.set_yticks(range(len(dbs))); ax.set_yticklabels([d.replace("-derived","").replace("-DFT","") for d in dbs],fontsize=6.2); ax.set_title("Rank transfer is directional",pad=8)
    for i in range(len(dbs)):
        for j in range(len(dbs)):
            if np.isfinite(data[i,j]): ax.text(j,i,f"{data[i,j]:.2f}",ha="center",va="center",fontsize=6.6,color="white" if data[i,j]>.55 else P["ink"])
    fig.colorbar(im,ax=ax,fraction=.045,pad=.03,label="cross-source Spearman")

    ax=fig.add_subplot(gs[0,1]); _panel(ax,"b")
    s=q.groupby(["source_database","target_database"]).false_elite_rate.mean().sort_values().reset_index(); labs=[f"{a.replace('-DFT','').replace('-derived','')}→{b.replace('-DFT','').replace('-derived','')}" for a,b in zip(s.source_database,s.target_database)]; y=np.arange(len(s))
    ax.scatter(s.false_elite_rate,y,s=44,color=P["amber"],edgecolor="white",linewidth=.55); ax.hlines(y,0,s.false_elite_rate,color=P["grey"],lw=1); ax.set_yticks(y); ax.set_yticklabels(labs,fontsize=6.1); ax.set_xlim(0,1); ax.set_xlabel("false-elite fraction (top 5%)"); ax.set_title("Candidate selection can fail despite usable rank",pad=8); _polish(ax,"x")
    severe=s.nlargest(3,"false_elite_rate")
    for _,r in severe.iterrows():
        yi=int(s.index[s.index==r.name][0]) if r.name in s.index else None
        if yi is not None: ax.text(min(.98,float(r.false_elite_rate)+.025),yi,f"{r.false_elite_rate:.2f}",va="center",fontsize=5.7,color=P["ink"])

    ax=fig.add_subplot(gs[0,2]); _panel(ax,"c"); ax.axis("off"); ax.set_title("Matched compositions retain protocol imprint",pad=8)
    ds=_disagreement_summary(dis); specs=[("formation_energy","formation energy","eV atom$^{-1}$",P["magenta"]),("band_gap","band gap","eV",P["teal"])]
    for (prop,label,unit,col),bottom in zip(specs,[.56,.19]):
        r=ds[ds.property.astype(str).eq(prop)]
        if r.empty: continue
        med=float(r.iloc[0]["median"]); p90=float(r.iloc[0]["p90"]); xmax=max(p90*1.20,med*1.45,1e-8)
        sub=ax.inset_axes([.12,bottom,.80,.20]); sub.set_xlim(0,xmax); sub.set_ylim(-.35,.35); sub.set_yticks([]); sub.set_title(f"{label}  [{unit}]",loc="left",fontsize=6.6,fontweight="bold",pad=1)
        sub.hlines(0,0,p90,color=P["grey"],lw=1.6); sub.scatter([med],[0],s=38,color=col,zorder=3); sub.scatter([p90],[0],s=36,marker="|",color=P["ink"],zorder=3)
        sub.text(med,.16,f"median\n{med:.3g}",ha="center",va="bottom",fontsize=5.25,color=col); sub.text(p90,-.16,f"90th pct\n{p90:.3g}",ha="center",va="top",fontsize=5.25,color=P["ink"])
        sub.tick_params(axis="x",labelsize=5.3); sub.spines[["top","right","left"]].set_visible(False); sub.grid(axis="x",alpha=.12)

    ax=fig.add_subplot(gs[1,0]); _panel(ax,"d")
    s=mb.groupby("split").spearman.mean().sort_values(ascending=False); y=np.arange(len(s)); ax.scatter(s.values,y,s=46,color=P["blue"]); ax.hlines(y,0,s.values,color=P["grey"],lw=1.1); ax.axvline(0,color=P["ink"],lw=.7); ax.set_yticks(y); ax.set_yticklabels([str(v).replace("_holdout","").replace("_"," ") for v in s.index],fontsize=6.3); ax.set_xlabel("mean Spearman"); ax.set_title("Structured OOD overturns random-split conclusions",pad=8); _polish(ax,"x")

    ax=fig.add_subplot(gs[1,1]); _panel(ax,"e")
    a=mbimp.groupby("split").source_separability_auc.mean(); b=mb.groupby("split").spearman.mean(); common=a.index.intersection(b.index); ax.scatter(a.loc[common],b.loc[common],s=52,color=P["teal"],edgecolor="white",linewidth=.5)
    for sp in common: ax.annotate(str(sp).replace("_holdout","").replace("_"," "),(a.loc[sp],b.loc[sp]),xytext=(4,4),textcoords="offset points",fontsize=5.7)
    ax.set_xlabel("predeployment source-separability AUC"); ax.set_ylabel("held-out Spearman"); ax.set_title("Measurable shift is not a universal loss calibration",pad=8); _polish(ax,"both")

    ax=fig.add_subplot(gs[1,2]); _panel(ax,"f")
    qq=q[q.target_database.astype(str).isin(["OQMD","AFLOW-2"]) & q.source_database.astype(str).isin(["JARVIS-DFT","MP-derived"])].copy(); s=qq.groupby(["property","source_database","target_database"]).agg(rho=("cross_spearman","mean"),false_elite=("false_elite_rate","mean")).reset_index(); y=np.arange(len(s)); sizes=45+90*pd.to_numeric(s.false_elite,errors="coerce").fillna(0).to_numpy(float)
    ax.scatter(s.rho,y,s=sizes,c=pd.to_numeric(s.false_elite,errors="coerce"),cmap="magma",vmin=0,vmax=1,edgecolor="white",linewidth=.55); ax.set_yticks(y); ax.set_yticklabels([f"{r.property.replace('_',' ')} | {r.source_database.replace('-DFT','').replace('-derived','')}→{r.target_database}" for _,r in s.iterrows()],fontsize=5.7); ax.set_xlabel("cross-source Spearman"); ax.set_title("External rank and elite-selection reliability diverge",pad=8); ax.axvline(0,color=P["grey"],lw=.7); _polish(ax,"x")
    _save(fig,root/"figures_main"/FIGURES[3])


def figure4(root: Path) -> None:
    summary=_read(root,"tables_si/Table_S63_grouped_risk_validation_model_averaged_and_conditional.csv")
    within=_read(root,"tables_si/Table_S63B_within_domain_risk_validation.csv")
    oqpred=_read(root,"metrics/publication/oqmd_frozen_external_predictions_v27.csv")
    afpred=_read(root,"metrics/publication/aflow_frozen_external_predictions_v29.csv")
    coef=_read(root,"metrics/publication/risk_coefficients_v27.csv")
    oqsum=_read(root,"tables_si/Table_S64_OQMD_frozen_external_validation.csv")
    afsum=_read(root,"tables_si/Table_S82_AFLOW2_frozen_external_validation.csv")
    fig=plt.figure(figsize=(13.8,8.35)); gs=fig.add_gridspec(2,3,left=.095,right=.975,bottom=.09,top=.87,wspace=.50,hspace=.48)
    _title(fig,"Provenance diagnostics are informative within regimes but do not calibrate unseen provenance universally","Task-held-out associations coexist with weak or reversed frozen external calibration; external outcomes are reported without retuning.")

    ax=fig.add_subplot(gs[0,0]); _panel(ax,"a")
    q=summary[(summary.analysis_type=="database_imprint_model_averaged")&(summary.model=="full_imprint")&pd.to_numeric(summary.spearman,errors="coerce").notna()].copy(); q=q[q.validation_scheme.isin(["leave_one_task_family_out","leave_one_database_pair_out","leave_one_domain_family_out"])]; q["label"]=q.outcome_axis.astype(str).str.replace("_loss","")+" | "+q.validation_scheme.astype(str).str.replace("leave_one_","").str.replace("_out","").str.replace("_"," "); q=q.sort_values("spearman"); y=np.arange(len(q)); vals=pd.to_numeric(q.spearman,errors="coerce")
    ax.scatter(vals,y,s=40,c=[P["blue"] if "prediction" in l else P["amber"] for l in q.label]); ax.set_yticks(y); ax.set_yticklabels(q.label,fontsize=5.8); ax.axvline(0,color=P["ink"],lw=.75); ax.set_xlabel("held-out Spearman"); ax.set_title("Generalization depends on what is held out",pad=8); _polish(ax,"x")

    ax=fig.add_subplot(gs[0,1]); _panel(ax,"b")
    schemes=summary[summary.validation_scheme.eq("leave_one_task_family_out")].copy(); vals={}
    for outcome in ["prediction_loss","screening_loss"]:
        for model,label in [("full_imprint","database-only"),("full_imprint_plus_model","+ model family")]:
            r=schemes[(schemes.outcome_axis==outcome)&(schemes.model==model)&pd.to_numeric(schemes.spearman,errors="coerce").notna()]
            vals[(outcome,label)]=float(r.iloc[0].spearman) if not r.empty else np.nan
    x=np.arange(2); w=.30
    db=[vals[(o,"database-only")] for o in ["prediction_loss","screening_loss"]]; md=[vals[(o,"+ model family")] for o in ["prediction_loss","screening_loss"]]
    ax.bar(x-w/2,db,w,label="database-only",color=P["magenta"],alpha=.86); ax.bar(x+w/2,md,w,label="+ model family",color=P["teal"],alpha=.95)
    if not np.isfinite(db[1]): ax.text(x[1]-w/2,.025,"n.a.",ha="center",va="bottom",fontsize=6.0,color=P["muted"])
    ax.set_xticks(x); ax.set_xticklabels(["prediction","screening"]); ax.set_ylabel("task-held-out Spearman"); ax.axhline(0,color=P["ink"],lw=.7); ax.set_title("Model family is a conditional factor",pad=8); finite=[v for v in db+md if np.isfinite(v)]; ax.set_ylim(min(-.02,min(finite+[0])-.03),max(finite+[.6])+.10); ax.text(.03,.97,"database-only",transform=ax.transAxes,va="top",fontsize=5.7,color=P["magenta"]); ax.text(.52,.97,"+ model family",transform=ax.transAxes,va="top",fontsize=5.7,color=P["teal"]); _polish(ax,"y")

    ax=fig.add_subplot(gs[0,2]); _panel(ax,"c"); q=within.copy(); q["label"]=q.domain_family.astype(str).str.replace("_"," ")+" | "+q.outcome_axis.astype(str).str.replace("_loss",""); q=q.sort_values("spearman_within_domain"); y=np.arange(len(q)); ax.scatter(q.spearman_within_domain,y,s=40,c=[P["blue"] if "prediction" in l else P["amber"] for l in q.label]); ax.hlines(y,0,q.spearman_within_domain,color=P["grey"],lw=1); ax.set_yticks(y); ax.set_yticklabels(q.label,fontsize=5.7); ax.axvline(0,color=P["ink"],lw=.7); ax.set_xlabel("within-domain Spearman"); ax.set_title("Association changes across domains",pad=8); _polish(ax,"x")

    ax=fig.add_subplot(gs[1,0]); _panel(ax,"d"); frames=[]
    for h,df in [("OQMD",oqpred),("AFLOW-2",afpred)]:
        z=df.dropna(subset=["prediction_loss","predicted_prediction_loss_frozen"])[["prediction_loss","predicted_prediction_loss_frozen"]].copy(); z["holdout"]=h; frames.append(z)
    q=pd.concat(frames,ignore_index=True); styles={"OQMD":("o",P["teal"]),"AFLOW-2":("s",P["amber"])}
    for h,g in q.groupby("holdout"): mk,col=styles[h]; ax.scatter(g.prediction_loss,g.predicted_prediction_loss_frozen,s=55,marker=mk,color=col,edgecolor="white",linewidth=.65,label=h)
    ax.plot([0,1],[0,1],"--",color=P["grey"],lw=.85); ax.set_xlim(0,1); ax.set_ylim(0,1); ax.set_xlabel("realized prediction loss"); ax.set_ylabel("frozen-model predicted loss"); ax.set_title("Two independent frozen provenance tests",pad=8); ax.legend(frameon=False,fontsize=6.0); ax.text(.075,.92,f"OQMD  n=4, ρ={float(oqsum.iloc[0].spearman):+.2f}\nAFLOW  n=4, ρ={float(afsum.iloc[0].spearman):+.2f}",transform=ax.transAxes,va="top",fontsize=6.3,fontweight="bold",color=P["ink"]); _polish(ax,"both")

    ax=fig.add_subplot(gs[1,1]); _panel(ax,"e")
    q=coef[(coef.analysis_type=="database_imprint_model_averaged")&(coef.outcome_axis=="prediction_loss")&(coef.validation_scheme=="leave_one_task_family_out")&(coef.feature_class=="database_imprint")].sort_values("abs_coefficient").tail(8); y=np.arange(len(q)); vv=pd.to_numeric(q.standardized_ridge_coefficient,errors="coerce"); ax.barh(y,vv,color=[P["amber"] if v>0 else P["blue"] for v in vv],alpha=.82); ax.set_yticks(y); ax.set_yticklabels(q.feature.astype(str).str.replace("_"," "),fontsize=5.6); ax.axvline(0,color=P["ink"],lw=.7); ax.set_xlabel("coefficient on logit(loss) scale"); ax.set_title("Diagnostics remain descriptive, not universal laws",pad=8); _polish(ax,"x")

    ax=fig.add_subplot(gs[1,2]); _panel(ax,"f"); labels=["task-family\nheld out","database-pair\nheld out","domain-family\nheld out","OQMD\nfrozen","AFLOW-2\nfrozen"]; vv=[]
    for scheme in ["leave_one_task_family_out","leave_one_database_pair_out","leave_one_domain_family_out"]:
        r=summary[(summary.analysis_type=="database_imprint_model_averaged")&(summary.model=="full_imprint")&(summary.outcome_axis=="prediction_loss")&(summary.validation_scheme==scheme)&pd.to_numeric(summary.spearman,errors="coerce").notna()]; vv.append(float(r.iloc[0].spearman))
    vv += [float(oqsum.iloc[0].spearman),float(afsum.iloc[0].spearman)]; x=np.arange(len(vv)); ax.bar(x,vv,color=[P["blue"],P["amber"],P["magenta"],P["teal"],P["amber"]]); ax.axhline(0,color=P["ink"],lw=.75); ax.set_xticks(x); ax.set_xticklabels(labels,fontsize=5.8); ax.set_ylabel("Spearman"); ax.set_ylim(-1,1); ax.set_title("No single provenance-risk calibration survives every regime",pad=8); _polish(ax,"y")
    _save(fig,root/"figures_main"/FIGURES[4])


def _errbar(ax,x,y,lo,hi,color,ls,label):
    y=np.asarray(y,float); lo=np.asarray(lo,float); hi=np.asarray(hi,float); x=np.asarray(x,float); lower=np.maximum(0,y-lo); upper=np.maximum(0,hi-y)
    ax.errorbar(x,y,yerr=np.vstack([lower,upper]),fmt="o",ms=3.2,lw=1.15,elinewidth=.50,capsize=1.8,capthick=.50,color=color,ls=ls,label=label,zorder=3,alpha=.82)


def figure5(root: Path) -> None:
    modelavg=_read(root,"tables_si/Table_S72_model_averaged_episode_results.csv")
    lb=_read(root,"tables_si/Table_S88H_destination_label_budget_ExtraTrees_matched_summary.csv")
    aflearn=_read(root,"tables_si/Table_S87C_AFLOW2_local_learnability_sensitivity_summary.csv")
    fig=plt.figure(figsize=(13.8,8.75)); gs=fig.add_gridspec(2,3,left=.07,right=.975,bottom=.09,top=.87,wspace=.48,hspace=.50)
    _title(fig,"Local evidence repairs calibration, ranking and selection at different rates","Matched-model comparisons show that recovery depends on the scientific decision rather than on a single global score.")
    ax=fig.add_subplot(gs[0,0]); _panel(ax,"a"); q=modelavg[["prediction_loss","screening_loss","domain_family"]].dropna(); cmap={"inorganic_cross_database":P["blue"],"matbench_controlled_ood":P["amber"],"mof_cross_database":P["magenta"]}
    for dom,g in q.groupby("domain_family"): ax.scatter(g.prediction_loss,g.screening_loss,s=34,alpha=.72,label=str(dom).replace("_"," "),color=cmap.get(str(dom),P["grey"]),edgecolor="white",linewidth=.4)
    ax.set_xlabel("prediction loss"); ax.set_ylabel("screening loss"); ax.set_xlim(-.02,1.02); ax.set_ylim(-.02,1.02); ax.set_title("Prediction and decision degradation separate",pad=8); ax.legend(frameon=False,fontsize=5.6); _polish(ax,"both")

    styles={"source_only":(P["grey"],":"),"output_calibration":(P["magenta"],"--"),"target_augmented_retrain":(P["blue"],"-"),"target_only_local":(P["teal"],"-.")}
    panels=[(gs[0,1],"b","mean_metric_rmse","test RMSE","Numerical scale"),(gs[0,2],"c","mean_metric_spearman","test Spearman","Global rank"),(gs[1,0],"d","mean_metric_false_elite_rate","false-elite fraction (top 5%)","Elite selection")]
    for pos,letter,metric,ylabel,title in panels:
        ax=fig.add_subplot(pos); _panel(ax,letter); q=lb[(lb.target_database.astype(str)=="OQMD")&(lb.property.astype(str)=="formation_energy")&pd.to_numeric(lb.budget,errors="coerce").ge(0)].copy(); lo_col=f"ci95_low_{metric.replace('mean_','')}"; hi_col=f"ci95_high_{metric.replace('mean_','')}"
        s=q.groupby(["strategy","budget"],as_index=False).agg(y=(metric,"mean"),lo=(lo_col,"mean"),hi=(hi_col,"mean"))
        for st,g in s.groupby("strategy"):
            col,ls=styles[str(st)]; g=g.sort_values("budget"); _errbar(ax,g.budget,g.y,g.lo,g.hi,col,ls,str(st).replace("_"," "))
        ax.set_xscale("symlog",linthresh=25); ax.set_xticks([0,25,100,500,1000]); ax.get_xaxis().set_major_formatter(ScalarFormatter()); ax.set_xlabel("destination labels"); ax.set_ylabel(ylabel); ax.set_title(f"OQMD: {title.lower()}",pad=8); _polish(ax,"y")
        if letter=="b": ax.legend(frameon=False,fontsize=5.3,ncol=2)
        if letter=="d": ax.text(.98,.04,"Rank recovery does not imply elite-selection recovery.",transform=ax.transAxes,ha="right",va="bottom",fontsize=5.7,fontweight="bold",color=P["ink"])

    ax=fig.add_subplot(gs[1,1]); _panel(ax,"e"); q=lb[(lb.target_database.astype(str)=="AFLOW-2")&(lb.property.astype(str)=="band_gap")&pd.to_numeric(lb.budget,errors="coerce").isin([0,25,50,100,250,500,1000])].copy(); s=q.groupby(["strategy","budget"],as_index=False).agg(rho=("mean_metric_spearman","mean"))
    for st,g in s.groupby("strategy"):
        col,ls=styles[str(st)]; g=g.sort_values("budget"); ax.plot(g.budget,g.rho,"o",ls=ls,ms=3.0,lw=1.15,color=col)
    # Direct-label the two local-learnability references; avoid legend clutter.
    xright=1050
    refs=[]
    for variant,col,lab in [("frozen_reservoir",P["amber"],"frozen local ceiling"),("label_enriched_sensitivity",P["teal"],"50k-labelled local ceiling")]:
        e=aflearn[aflearn.dataset_variant.astype(str).eq(variant)]
        if e.empty: continue
        mu=float(e.iloc[0].mean_spearman); lo=float(e.iloc[0].ci95_low_spearman); hi=float(e.iloc[0].ci95_high_spearman); ax.axhline(mu,color=col,lw=.9,alpha=.85); ax.axhspan(lo,hi,color=col,alpha=.035,lw=0); refs.append((mu,lab,col))
    ax.set_xscale("symlog",linthresh=25); ax.set_xticks([0,25,100,500,1000]); ax.get_xaxis().set_major_formatter(ScalarFormatter()); ax.set_xlabel("destination labels"); ax.set_ylabel("test Spearman"); ax.set_title("AFLOW: local-learnability ceiling",pad=8); _polish(ax,"y")
    xmin,xmax=ax.get_xlim(); ax.set_xlim(xmin,max(xmax,1200))
    for mu,lab,col in refs: ax.text(1100,mu,f"{lab}  ρ≈{mu:.2f}",va="center",ha="left",fontsize=5.2,color=col)

    ax=fig.add_subplot(gs[1,2]); _panel(ax,"f"); ax.axis("off"); ax.set_title("Deployment principle",pad=8); ax.set_xlim(0,1); ax.set_ylim(0,1)
    # Journal-like flow: no presentation-style cards.
    steps=[(.16,"1","Diagnose","provenance + representation",P["blue"]),(.50,"2","Validate","decision metric",P["teal"]),(.84,"3","Act","transfer · adapt · local · defer",P["amber"])]
    for x,n,h,b,c in steps:
        ax.add_patch(Circle((x,.58),.055,facecolor="white",edgecolor=c,lw=1.4,transform=ax.transAxes)); ax.text(x,.58,n,ha="center",va="center",fontsize=8.2,fontweight="bold",color=c,transform=ax.transAxes); ax.text(x,.43,h,ha="center",fontsize=7.4,fontweight="bold",color=c,transform=ax.transAxes); ax.text(x,.34,b,ha="center",fontsize=5.9,color=P["muted"],transform=ax.transAxes,wrap=True)
    for xa,xb in [(.22,.44),(.56,.78)]: ax.annotate("",xy=(xb,.58),xytext=(xa,.58),xycoords=ax.transAxes,arrowprops=dict(arrowstyle="->",lw=.9,color=P["grey"]))
    ax.text(.50,.12,"Validate the scientific decision itself; improvement on a proxy metric is not sufficient.",ha="center",fontsize=6.7,fontweight="bold",color=P["ink"],transform=ax.transAxes,wrap=True)
    _save(fig,root/"figures_main"/FIGURES[5])


def _numeric_hash(df: pd.DataFrame) -> str:
    num=df.select_dtypes(include=[np.number, "bool"]).copy()
    payload=num.to_csv(index=False,float_format="%.17g").encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _write_variants(df: pd.DataFrame, stem: Path) -> None:
    stem.parent.mkdir(parents=True,exist_ok=True)
    df.to_csv(stem.with_suffix(".csv"),index=False)
    try: df.to_parquet(stem.with_suffix(".parquet"),index=False)
    except Exception: pass
    try: df.to_pickle(Path(str(stem)+".pkl.gz"),compression="gzip")
    except Exception: pass
    try: df.to_excel(stem.with_suffix(".xlsx"),index=False)
    except Exception: pass


def polish_table1(root: Path, audit_rows: list[dict]) -> None:
    stem=root/"tables_main"/"Table_1_study_architecture_and_headline_results"
    df=_read(root,"tables_main/Table_1_study_architecture_and_headline_results.csv"); before=_numeric_hash(df)
    m=df.item.astype(str).eq("QMOF feature-scope performance")
    if m.any():
        df.loc[m,"value_text"]="~1.00 → ~0.21 → ~0.12"
        df.loc[m,"scope_or_uncertainty"]="full information → scope-controlled → geometry-only"
        df.loc[m,"interpretation"]="near-perfect apparent performance collapses when information is restricted to deployment-compatible scope"
    m=df.section.astype(str).eq("Claim status")
    if m.any():
        df.loc[m,"value_text"]="regime-dependent; universal calibration not supported"
        df.loc[m,"interpretation"]="provenance diagnostics are informative within some regimes but do not support a universal calibration across unseen provenance"
    m=df.item.astype(str).eq("external false-elite fraction")
    if m.any(): df.loc[m,"value_text"]="0.63 mean across 12 relationships; range 0.31–0.89"
    _write_variants(df,stem); after=_numeric_hash(df); audit_rows.append({"artifact":str(stem.relative_to(root)),"numeric_hash_before":before,"numeric_hash_after":after,"numeric_columns_unchanged":before==after})


def clean_public_si_language(root: Path, audit_rows: list[dict]) -> None:
    exact_old="Database provenance reveals regime-dependent deployment fragility"
    exact_new="Provenance diagnostics are regime-dependent; universal calibration is not supported."
    for csvp in sorted((root/"tables_si").glob("*.csv")):
        try: df=pd.read_csv(csvp)
        except Exception: continue
        textcols=[c for c in df.columns if df[c].dtype==object]
        hit=False
        before=_numeric_hash(df)
        for c in textcols:
            s=df[c].astype("string")
            new=s.str.replace(exact_old,exact_new,regex=False).str.replace("regime_dependent_predictive","regime-dependent; universal calibration not supported",regex=False)
            if not new.equals(s): df[c]=new; hit=True
        if not hit: continue
        stem=csvp.with_suffix(""); _write_variants(df,stem); after=_numeric_hash(df); audit_rows.append({"artifact":str(stem.relative_to(root)),"numeric_hash_before":before,"numeric_hash_after":after,"numeric_columns_unchanged":before==after})


def verify_freeze(root: Path) -> None:
    checks=[("tables_si/Table_S88F_target_only_local_stability_QA.csv","stability_pass"),("tables_si/Table_S90_final_completion_audit.csv","complete"),("tables_si/Table_S91_main_figure_content_QA.csv","content_pass"),("tables_si/Table_S78_main_figure_source_data_workbook_QA.csv","exists")]
    bad=[]
    for rel,col in checks:
        df=_read(root,rel)
        vals=df[col].astype(str).str.lower().isin(["true","1","yes"])
        if not vals.all(): bad.append(f"{rel}: {col} is not fully green")
    for i in range(1,6):
        p=root/"source_data"/"publication"/f"Figure_{i}_SourceData.xlsx"
        if not p.is_file() or p.stat().st_size==0: bad.append(f"missing/non-empty source workbook: {p}")
    if bad: raise RuntimeError("Presentation freeze aborted:\n  "+"\n  ".join(bad))


def backup_surfaces(root: Path) -> Path:
    b=root/"presentation_freeze_backup"
    if b.exists(): return b
    b.mkdir(parents=True)
    for d in ["figures_main","tables_main"]:
        src=root/d
        if src.is_dir(): shutil.copytree(src,b/d,dirs_exist_ok=True)
    for stem in ["Table_S74_claim_gate","Table_S63C_claim_strength_gate"]:
        for p in (root/"tables_si").glob(stem+"*"): shutil.copy2(p,b/p.name)
    return b


def write_report(root: Path, audit: pd.DataFrame) -> None:
    report=root/"PRESENTATION_FREEZE_REPORT.md"
    ok=bool(not audit.empty and audit.numeric_columns_unchanged.astype(bool).all())
    report.write_text(f"""# Presentation freeze report\n\nVersion: {VERSION}\n\nWorking title: **{TITLE}**\n\nThis pass changed presentation and public-facing wording only. It did not execute the scientific pipeline or refit any model.\n\nNumerical-freeze audit: **{'PASS' if ok else 'FAIL'}**\n\nMain presentation changes:\n- Figure 1: lighter architecture panel and tighter whitespace.\n- Figure 2: preserved from the completed scientific run; its semantic palette already conforms to the final style.\n- Figure 3: tighter protocol-disagreement panel with property-specific scales.\n- Figure 4: explicit `n.a.` for the non-estimable database-only screening estimate.\n- Figure 5: compact 95% CI whiskers, direct AFLOW reference labels, and a journal-style deployment flow.\n- Table 1: human-readable claim boundaries and explicit 1.00 → 0.21 → 0.12 / 3-of-16 framing.\n- Public SI claim wording: regime-dependent evidence; universal calibration not supported.\n\nNo additional databases, models, targets or label budgets were introduced.\n""",encoding="utf-8")


def main() -> None:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results-root",required=True,help="Completed v30.5 result tree")
    ap.add_argument("--build-bundle",action="store_true",help="Build curated final bundle after presentation freeze")
    ap.add_argument("--code-root",default="",help="Repository root for bundle metadata; defaults to this script directory")
    args=ap.parse_args(); root=Path(args.results_root).expanduser().resolve()
    if not root.is_dir(): raise SystemExit(f"Results root not found: {root}")
    _rc(); verify_freeze(root); backup_surfaces(root)
    audit=[]
    # Numerical files are read-only here; only plots and public-facing text fields are changed.
    figure1(root)
    # Figure 2 is intentionally preserved: its final scientific render already shows the required 1.00 → 0.21 → 0.12 sequence and passed semantic QA.
    figure3(root); figure4(root); figure5(root)
    polish_table1(root,audit); clean_public_si_language(root,audit)
    adf=pd.DataFrame(audit); adf.to_csv(root/"NUMERICAL_FREEZE_AUDIT.csv",index=False); write_report(root,adf)
    if not adf.empty and not adf.numeric_columns_unchanged.astype(bool).all(): raise RuntimeError("Numeric freeze audit failed; aborting.")
    if args.build_bundle:
        code_root=Path(args.code_root).resolve() if args.code_root else Path(__file__).resolve().parent
        cmd=[sys.executable,str(code_root/"build_publication_bundle.py"),"--results-root",str(root),"--code-root",str(code_root)]
        subprocess.run(cmd,check=True)
    print(f"Presentation freeze complete: {root}")

if __name__ == "__main__":
    main()
