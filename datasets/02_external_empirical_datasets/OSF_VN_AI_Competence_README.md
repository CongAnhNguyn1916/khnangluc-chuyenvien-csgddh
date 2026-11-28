# Data and code for: Architectural borrowing, axiological localisation — a bilingual corpus-assisted discourse analysis of Vietnam's AI competence framework for teachers against UNESCO and DigCompEdu

Author(s): [to be completed after peer review]  ·  Version 1.0 (November 2026)

This package contains every corpus file, coding scheme, coded datum and script needed to reproduce Tables 1–4, Figure 1 and all figures reported in the text of the article.

## 1. Contents

```
01_corpus/   five sub-corpora + structured table extractions
02_coding/   concept dictionary, verb categories, structural crosswalk, coded descriptors
03_results/  frequency tables, verb distributions, Figure 1, summary.json
04_scripts/  analysis, export, figure and OCR scripts
```

### 01_corpus

| File | Sub-corpus (article Table 1) | Language | Tokens |
|---|---|---|---|
| `TT18_full.txt` | TT18-full: whole Circular 18/2026 incl. three descriptor tables (OCR) | vi | 14,164 syllables |
| `TT18_AI_domain.txt` | TT18-AI: Domain 6 definition + 73 AI descriptors | vi | 1,956 syllables |
| `UNESCO_AICFT_full.txt` | UNESCO-full: AI CFT Chapters 1–5 | en | 21,085 words |
| `UNESCO_AICFT_spec.txt` | UNESCO-spec: 15 competency statements + 60 learning objectives | en | 2,850 words |
| `DigCompEdu_descriptors.txt` | DigCompEdu: 22 competence titles and descriptors | en | 827 words |
| `TT18_descriptor_table_rows.json` | Cell-level extraction of Circular 18's three descriptor tables (section, component, level, text) | vi | — |
| `TT18_AI_descriptors_raw.json` | AI descriptors split into individual statements | vi | — |
| `UNESCO_specification_table_rows.json`, `UNESCO_learning_objectives_raw.json` | Rows and learning objectives (LO codes) from the AI CFT specification tables | en | — |

Token counts: Vietnamese = `\w+` sequences (syllables); English = alphabetic word forms.

### 02_coding

- `concept_dictionary.csv` — 27 concepts, English regular expression, Vietnamese translation equivalents (article Appendix A).
- `verb_categories.csv` — head-verb lists for the five descriptor-verb categories, both languages.
- `structural_crosswalk.csv` — mapping of the 20 Circular 18 components to DigCompEdu/UNESCO, with correspondence type (article Table 2).
- `TT18_AI_descriptors_coded.csv/.json`, `UNESCO_learning_objectives_coded.csv/.json` — every descriptor with its verb category (article Table 4).

### 03_results

- `concept_counts.csv` — count, per-10,000-token rate and share of concept hits for each concept × sub-corpus (Figure 1, Table 3).
- `subcorpus_sizes.csv` — tokens and total concept hits per sub-corpus (Table 1).
- `descriptor_verbs_by_level.csv` — verb categories by progression level (Table 4).
- `fig1_concept_profiles.png` — Figure 1.
- `summary.json` — all results in one file.

## 2. Reproducing the results

Requires Python ≥ 3.9 (analysis uses the standard library only; the figure needs matplotlib).

```bash
cd 04_scripts
python3 concept_and_verb_analysis.py   # writes 02_coding/*_coded.json and 03_results/summary.json
python3 export_tables.py               # writes all CSV files
python3 make_figure.py                 # writes 03_results/fig1_concept_profiles.png
```

Running the scripts on the files provided reproduces `summary.json` exactly.

### Step 0 (optional): rebuilding the corpus from the original sources

1. Download Circular 18/2026 (scanned PDF): https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/4/18-bgddt.pdf
2. Rasterise at 300 dpi (`pdftoppm -r 300 -gray -png 18-bgddt.pdf p`) and OCR prose pages with Tesseract (`tesseract p-NN.png out -l vie --psm 6`).
3. OCR descriptor tables cell by cell: `python3 ocr_table_cells.py <png_dir> cells.json` (rule lines detected by pixel projection; thresholds can be set with environment variables `VF`/`HF`; pages 28 and 45 required `VF=0.18 HF=0.25` and `VF=0.15 HF=0.2`).
4. Assemble rows: `python3 build_tt18_from_ocr.py` (expects `tt18_cells.json` and the re-segmented page files in the working directory).
5. UNESCO AI CFT: download the PDF (link above), extract specification tables with `pdfplumber` (pages 27–52) and Chapters 1–5 with `pdftotext`.
6. DigCompEdu: competence descriptors from the JRC web page (link above).

## 3. Notes on data quality

- Circular 18 is available only as a scanned image. OCR errors remain, chiefly in tone marks on â/ê/ô/ă; matching of Vietnamese terms therefore folds these marks (function `F` in `concept_and_verb_analysis.py`). All descriptors quoted in the article were checked against the page images.
- Of the 73 Vietnamese AI descriptors, 59 (teacher tables) enter the verb analysis. The 11 school-manager descriptors (component 4.5) are analysed qualitatively only, and 3 fragments split across page breaks or table cells are excluded (`included_in_verb_analysis = no`).
- All 11 occurrences of *bền vững* ("sustainable") in Circular 18 refer to institutional sustainability and are excluded from the "Environmental sustainability" concept.

## 4. Sources

- Ministry of Education and Training, Viet Nam (2026). *Circular No. 18/2026/TT-BGDĐT* (27 March 2026).
- Miao, F., & Cukurova, M. (2024). *AI competency framework for teachers*. UNESCO. https://doi.org/10.54675/ZJTE2084
- Redecker, C. (2017). *European framework for the digital competence of educators: DigCompEdu*. Publications Office of the EU. https://doi.org/10.2760/159770

See `LICENSES.md` for reuse conditions.
