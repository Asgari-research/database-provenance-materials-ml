# Analysis guardrails

These rules define the scientific freeze for the final analysis.

## Frozen external validation

The OQMD and AFLOW external predictions are frozen tests. They are not refit, recalibrated, relabelled, or selectively removed after their outcomes are inspected. Later destination-label and AFLOW data-utilization analyses are sensitivity/adaptation studies only.

The frozen provenance-risk model therefore remains interpretable as a genuinely external test even when its calibration is weak or reversed.

## Distinct deployment outcomes

The analysis keeps four outcomes separate:

- numerical prediction error/calibration;
- global ranking;
- elite-candidate selection;
- identity integrity.

Improvement on one axis is not described as recovery on another. In particular, lower RMSE is not evidence of recovered rank, and improved Spearman correlation is not evidence of recovered elite selection.

## Statistical unit

A model family or repeated random seed is not treated as an independent scientific deployment. Model families are averaged within repeat where appropriate, and uncertainty across repeated adaptation samples is reported as repeat-level uncertainty.

Frozen external risk correlations contain only a small number of deployment episodes and are reported descriptively rather than interpreted as precise population parameters.

## AFLOW labelled-data sensitivity

The label-enriched AFLOW reservoir is used to ask whether weak local learnability is merely a consequence of the smaller frozen reservoir. It uses the same frozen CFID feature-index registry. It does not replace the frozen AFLOW provenance test.

## Local-label adaptation

Destination-label budgets are fixed in advance at 0, 25, 50, 100, 250, 500, and 1000 labels. Samples are nested within repeat. The strategies are:

- source only;
- output calibration;
- source + destination retraining;
- destination-only local learning.

The publication target-only comparator is destination-only ExtraTrees. The final gate requires every expected local-only fit to be present and numerically valid; the main adaptation figure uses matched ExtraTrees comparisons across all four strategies.

## Human identity audit

The identity-integrity check is a single structured 30-case human audit. The evidence hierarchy and allowed final categories are fixed before interpretation. Ambiguous or insufficient-evidence cases remain unresolved rather than being forced into matches. The audit supports a bounded statement about identity integrity; it is not presented as an inter-rater reproducibility experiment.

## Scope freeze

After the numerical-stability repair, figure integration fixes, structured identity audit, and final QA pass, no additional database, target, model family, or post-hoc tuning should be added unless a genuine correctness error is discovered.


## Local-only comparator

The publication target-only baseline is the established ExtraTrees learner fitted only to the destination labels available at each budget. Repeated full-data QA showed that small-label linear local fits were numerically and extrapolatively inadmissible in the high-dimensional AFLOW regime; they are therefore excluded rather than stabilized post hoc or allowed to contaminate model averages.

For fair interpretation, the main adaptation figure uses an ExtraTrees-matched comparison for source-only, output calibration, source+target retraining, and target-only learning. The broader Ridge+ExtraTrees source-based summaries remain available as robustness analyses. The held-out destination outcomes are never used to choose the local comparator, and predictions are not clipped.
