# Bridging English-Language Books and Korean Readers

**A Cross-Cultural Recommendation Model Based on Textual Analysis and Reader Profiling** — DH2027 supplementary code and aggregate results.

## Scope

This package presents the reading-suitability scoring rules and pilot evaluation procedures described in the conference abstract (Tables 4–7). The code operates on derived numerical features and reader preference inputs supplied independently by the user. It is not a corpus-building or data-acquisition pipeline.

The aggregate results reported in the conference submission are provided in `reported_results.csv`. The demonstration inputs are entirely synthetic and are **not** sampled from the research participants, books, annotations, or original evaluation judgments. Running the demonstration checks the analysis procedures; it does not regenerate the reported empirical numbers. The study corpus, its reconstruction keys and participant-level data are not distributed. No claim of full empirical reproducibility is made for this package.

## Run

Requires Python 3.10 or later; only the Python standard library is used. From the directory containing these files:

```sh
python demo.py
python -m unittest -v
```

The first command prints synthetic demonstration results as JSON. The second checks the scoring rules, eligibility, deterministic ranking, evaluation and catalog extension. Neither command requires Internet access, external accounts, credentials or cloud storage.

## Contents

| File | Purpose | Abstract |
|---|---|---|
| `recommendation.py` | Fixed-bound linguistic normalization; five suitability scores; common candidate pool; Models A–D; temporary topic/form preferences | Table 4 |
| `experiments.py` | Pooled nDCG@10; baseline versus reader-directed ranking; fixed-normalization catalog extension | Tables 5–6 |
| `annotation_evaluation.py` | Paired exact agreement and MAE; aggregation of human evidence checks | Table 7 |
| `annotation_criteria.md` | Operational definitions of the five independently rated qualitative features | Tables 1–2, 7 |
| `reported_results.csv` | Aggregate values reported in the abstract (not demo outputs) | Tables 5–7 |
| `demo.py` | Deterministic, fully synthetic examples | Usage |
| `test_analysis.py` | Technical checks of the released functions | Usage |

## Recommendation inputs

`Book` and `Reader` in `recommendation.py` are the input schemas. Keys identify records within an independently supplied example dataset and need not correspond to any external catalogue. No study-specific book or reader identifiers are included.

- Book: normalized linguistic burden (0–1); eleven nonnegative, unit-sum NMF weights; survey-aligned genre tags; five independent form/tone ratings (1–5, or `None` for unavailable judgments); five knowledge requirements (1–5, or `None` when not established); cultural distance (1–5).
- Reader: CEFR self-assessment code (A1–C2 = 1–6), comprehension code (1–5), eight normalized topic interests (0–1), up to three ranked preferred genre tags, avoided genre tags, three form/tone preferences (1–5), five knowledge ratings (1–5), unfamiliar-context confidence (1–5).
- Knowledge axes, in order: history/politics, Christianity/Bible, Greek/Roman mythology, Anglophone social/class conventions, Western literature/classics.
- Form ratings, in order: event/action, psychological interiority, dialogue, narration/description, tone (dark to bright). Reader preferences: action to interiority, dialogue to narration/description, bright to dark tone.
- Topic weights are reduced to eight content interests through the mapping in the code. The two register/style topics are not used in the content score. Content signal below 0.10 is withheld. NMF weights are not probabilities of content occurrence or proportions of text length.
- `linguistic_burden` takes mean Zipf, rare-word ratio, OOV ratio and FKGL plus caller-supplied frozen lower/upper bounds (P05/P95). The demonstration uses arbitrary synthetic bounds, not the study's fitted values. Derived feature construction and model fitting on the restricted corpus are outside this release.

The language score combines a target-range score and an upper-limit-only score (30:70). Genre uses the best ranked matching tag (1, 0.75, 0.5, or 0); explicit avoid matches are excluded by default. Form averages three preference matches. Culture uses the maximum known knowledge shortfall and a coverage-dependent knowledge weight (at most 0.5), with a distance/confidence score for the remaining weight. Models A–D use active prefixes of the five weights 0.40, 0.25, 0.15, 0.10, 0.10, renormalized over included dimensions. Incomplete or genre-excluded candidates are withheld across all models. A stable hash-based tie-break is shared across models. The reader-directed function replaces only temporary topic and form preferences; avoiding genres is an optional filtering decision. All weights are operational rather than fitted or optimized coefficients.

## Pilot experiments

### Recommendation suitability — Table 5

`pooled_ndcg` takes ordered top-ten lists for each model and a single rater's 0–2 judgments for the union of those lists. IDCG is computed within the rated pool for each reader, with exponential gain `2**rel - 1` and logarithmic discount `log2(rank + 1)`. Incomplete pools, insufficient top-ten lists and zero-IDCG cases are excluded rather than imputed. The abstract reports four held-out profiles and 92 rated pairs. This evaluates ranking suitability within the assessed pool, not actual reading success.

### Model responsiveness and catalog extensibility — Tables 5–6

Both pilots use cultural-distance suitability in place of the knowledge-specific culture combination. `discovery` accepts explicitly specified requests and calculates mean top-k target-topic share or target narrative inclination for baseline and modified preferences. `catalog_extension` compares retained-book suitability scores and counts readers whose expanded top-k contains at least one reintroduced book; the input feature basis and normalization bounds must remain fixed. These routines implement the documented comparison design and scoring rules; the exact study request selection procedure, original candidate eligibility list, original data split and historical execution settings are not supplied or verified here. The synthetic exercise is therefore not a rerun of the original 270/172-profile or 192-book pilots. Extension of previously analyzed books does not demonstrate analysis of unseen works.

### LLM annotation — Table 7

`agreement` expects paired human, general LLM and protocol-guided LLM ordinal scores for each excerpt-feature combination. It reports exact agreement and MAE overall and by feature using complete paired observations. `evidence_traceability` aggregates human judgments of source location and contextual appropriateness; it does not replace contextual review with automatic quote matching. The evidence traceability evaluation examined 240 supporting quotations from 120 annotations across 24 books. Separately, the human–LLM agreement evaluation used six excerpts across five textual features (30 paired decisions). The package does not distribute the excerpts, prompts containing source text, human/LLM rating rows, or the source-location keys. The qualitative criteria are supplied separately without source-text examples. No independent repeatability or work-level validity claim follows from these pilots.

## Data access and limitations

Only abstract-level aggregate results and synthetic examples are included. Restricted corpus text, catalogue membership, source URLs or archive IDs, text fingerprints, token-level or document-level representations, fitted topic models, actual normalization thresholds, original annotations and quotations, participant responses, internal documents and account-specific integration code are excluded. The aggregate table preserves the reported values but is not an independent substitute for the underlying restricted observations. Individual records cannot be linked or recovered from the supplied example data.

No license for restricted materials is granted by this package. Any software redistribution license should be agreed by the research team separately.
