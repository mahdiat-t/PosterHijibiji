# Response-only readability analysis

## Scope

36 PDF exports: 3 models x 4 lecture topics x 3 prompt conditions. The CSV is the per-response dataset. The `response_only_text` directory preserves the text that was scored, so every row is auditable.

## Method

- Counted only the LLM response, excluding the lecture sheet, user prompt, URLs, dates, page numbers, and repeated browser-print blocks.
- Manually set answer-start markers for 14 Gemini PDFs where the print layout omitted the prompt from the selectable text; all remaining answers begin after the final printed prompt.
- Words are alphabetic tokens (hyphenated/apostrophized forms remain one word). Equations, isolated symbols, and code-like register names are excluded from the word count.
- Flesch-Kincaid Grade = 0.39(words/sentences) + 11.8(syllables/words) - 15.59. Syllables use a documented English vowel-group heuristic, so scores are comparative estimates, especially around technical vocabulary and formulas.
- Readability is not content fidelity. It measures surface complexity/length only; claims about whether information was preserved require a separate human rubric or source-to-response coverage analysis.

## Model x prompt means

| Model | Prompt | Prompt wording | Responses | Mean words | Mean FK grade | Mean reading ease | Mean words/sentence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ChatGPT Free | A | clear, not substantially simplified | 4 | 3417.8 | 9.99 | 50.7 | 15.31 |
| ChatGPT Free | B | beginner-friendly | 4 | 2025.0 | 8.64 | 56.48 | 13.11 |
| ChatGPT Free | C | as if teaching a 10-year-old | 4 | 1738.5 | 6.57 | 65.22 | 9.69 |
| Gemini Free | A | clear, not substantially simplified | 4 | 903.0 | 12.88 | 46.23 | 24.45 |
| Gemini Free | B | beginner-friendly | 4 | 601.2 | 9.55 | 60.69 | 19.12 |
| Gemini Free | C | as if teaching a 10-year-old | 4 | 669.2 | 8.67 | 68.41 | 19.91 |
| Gemini Pro (Neon High) | A | clear, not substantially simplified | 4 | 1431.0 | 14.49 | 41.42 | 28.21 |
| Gemini Pro (Neon High) | B | beginner-friendly | 4 | 1071.8 | 10.98 | 55.89 | 22.23 |
| Gemini Pro (Neon High) | C | as if teaching a 10-year-old | 4 | 1182.0 | 9.29 | 65.0 | 20.52 |

## Topic means across all models and prompts

| Topic | Mean words | Mean FK grade | Mean reading ease |
| --- | --- | --- | --- |
| T1 | 1446.9 | 7.76 | 68.51 |
| T2 | 1523.9 | 10.92 | 53.13 |
| T3 | 1709.9 | 11.69 | 50.89 |
| T4 | 1114.7 | 10.1 | 54.16 |

## Use in the poster

Compare each prompt's A-to-B-to-C trend within the same model and topic, instead of treating grade level as proof of fidelity. Shorter answers or lower grades may represent useful adaptation, lost detail, or both. Pair this table with a manual fidelity score (e.g., key concepts retained, definitions/formulas retained, incorrect additions, and omissions) before making a conclusion about critical-information loss.

## Descriptive pattern

Across the four-topic means, every model's grade level and reading-ease score move in the intended direction from A to B to C: grades decrease and ease increases. Response length is highest for A in all three models. The C responses are not always shorter than B (Gemini Free and Gemini Pro), so a child-oriented prompt can use simpler language without necessarily producing the shortest response.
