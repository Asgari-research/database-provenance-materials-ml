# Code structure

`database_imprint_pipeline.py` is intentionally distributed as a single executable analysis module so the validated checkpoint and cache layout remains compatible with the completed study.

The public entry point is `main()`. The workflow proceeds through:

1. dependency and external-data preflight;
2. data discovery and column profiling;
3. MOF harmonization and auxiliary registries;
4. descriptor-space and database-shift analysis;
5. within-database modelling and feature-scope audit;
6. cross-database transfer and interpretation;
7. external provenance, structured OOD, frozen reliability, and identity audit;
8. AFLOW labelled-data sensitivity;
9. destination-label adaptation;
10. final tables, figures, source-data workbooks, and QA.

The final release layer is defined near the end of the module and supplies the current destination-only ExtraTrees local comparator, final adaptation analysis, Figure 2 and Figure 5 renderers, completion QA, and results manifest. Some internal compatibility aliases retain older symbol names because existing validated checkpoints and intermediate tables use them. These aliases are not separate scientific versions and should not be called directly.

For normal use, call only the command-line interface documented in the repository README.
