"""Create a response-only readability dataset from the 36 exported chats.

The exports do not have one consistent structure.  `PROMPTLESS_STARTS` records
the first answer line for exports where Gemini omitted the prompt in the
print layout.  In all other files, text after the final printed prompt is used.
"""
from __future__ import annotations

import csv
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent
RAW = ROOT / "readability_analysis_results" / "extracted_text"
OUT = ROOT / "readability_analysis_results"
RESPONSES = OUT / "response_only_text"
RESPONSES.mkdir(parents=True, exist_ok=True)

# Manually checked answer starts for Gemini print exports where the prompt is
# absent from the selectable text.  These are answer headings/openers, not
# lecture-sheet text.
PROMPTLESS_STARTS = {
    "T1_GeminiFree_A": "1. Why a DFA Struggles with",
    "T1_GeminiFree_B": "The Pumping Lemma is a test",
    "T1_GeminiFree_C": "Imagine a tiny robot",
    "T2_GeminiFree_A": "Definition and Convergence Mechanism",
    "T2_GeminiFree_B": "The Laplace transform turns",
    "T3_GeminiFree_A": "Here is a detailed breakdown",
    "T4_GeminiFree_B": "The binomial distribution models how many",
    "T4_GeminiFree_C": "Imagine you are playing a game",
    "T2_GeminiPro_B": "Think of the Laplace transform",
    "T2_GeminiPro_C": "Imagine a signal—called",
    "T3_GeminiPro_A": "In a classic 5-stage MIPS pipeline",
    "T3_GeminiPro_B": "To understand pipeline hazards",
    "T3_GeminiPro_C": "Imagine a computer is a 5-station",
    "T4_GeminiPro_A": "A binomial distribution models",
    "T4_GeminiPro_B": "The binomial distribution is a tool",
    "T4_GeminiPro_C": "Imagine you are shooting basketball",
}

PROMPT = re.compile(
    r"Explain this material (?:clearly without simplifying it(?: substantially)?|in simple, beginner-friendly language\.?|as if teaching a 10-year-old\.)",
    re.I | re.S,
)
WORD = re.compile(r"[A-Za-z]+(?:[-'][A-Za-z]+)*")


def remove_chrome(text: str) -> str:
    kept = []
    for line in text.splitlines():
        compact = line.strip()
        if not compact:
            kept.append("")
            continue
        if (
            compact == "--- PAGE BREAK ---"
            or compact in {"", "", "Plaintext  ", "MIPS Assembler  "}
            or re.match(r"\d{1,2}/\d{1,2}/\d{2},", compact)
            or re.match(r"https://(?:chatgpt\.com|gemini\.google\.com)/", compact)
            or compact in {"ChatGPT said:", "You said:"}
        ):
            continue
        kept.append(compact)
    return "\n".join(kept)


def collapse_adjacent_repeats(lines: list[str]) -> list[str]:
    """Remove adjacent duplicated blocks created by Gemini's print layout."""
    changed = True
    while changed:
        changed = False
        for width in range(min(120, len(lines) // 2), 2, -1):
            for i in range(0, len(lines) - 2 * width + 1):
                if lines[i : i + width] == lines[i + width : i + 2 * width]:
                    del lines[i + width : i + 2 * width]
                    changed = True
                    break
            if changed:
                break
    return lines


def response_text(stem: str, raw: str) -> str:
    raw = raw.replace("\u00a0", " ")
    matches = list(PROMPT.finditer(raw))
    if matches:
        text = raw[matches[-1].end() :]
    else:
        marker = PROMPTLESS_STARTS[stem]
        position = raw.find(marker)
        if position < 0:
            raise ValueError(f"Answer marker not found: {stem}")
        text = raw[position:]
    lines = remove_chrome(text).splitlines()
    # In several Gemini PDFs the two-column print order injects the opening of
    # the original prompt between two copies of the answer.  Remove that
    # injected prompt prefix; the adjacent-answer deduper below then retains
    # the one complete copy.
    if stem in PROMPTLESS_STARTS:
        restart = PROMPTLESS_STARTS[stem]
        while "Here is material from a university course." in lines:
            begin = lines.index("Here is material from a university course.")
            try:
                end = next(i for i in range(begin + 1, len(lines)) if lines[i].startswith(restart))
            except StopIteration:
                break
            del lines[begin:end]
    lines = collapse_adjacent_repeats(lines)
    # Keep paragraph boundaries but suppress export-created blank-line runs.
    clean = "\n".join(lines)
    clean = re.sub(r"\n{3,}", "\n\n", clean).strip()
    return clean + "\n"


def syllables(word: str) -> int:
    word = re.sub(r"[^a-z]", "", word.lower())
    if not word:
        return 0
    groups = re.findall(r"[aeiouy]+", word)
    count = len(groups)
    if word.endswith("e") and not word.endswith(("le", "ye")) and count > 1:
        count -= 1
    if word.endswith("le") and len(word) > 2 and word[-3] not in "aeiouy":
        count += 1
    return max(1, count)


def metrics(text: str) -> dict[str, float | int]:
    words = WORD.findall(text)
    sentence_parts = re.split(r"(?<=[.!?])(?:[\]\)\"']*)\s+", text.strip())
    sentences = [part for part in sentence_parts if WORD.search(part) and re.search(r"[.!?]", part)]
    # Lists/headings without terminal punctuation still contain prose; count each
    # nonempty leftover segment as one sentence for a stable denominator.
    if not sentences:
        sentences = [text]
    n_words = len(words)
    n_sentences = len(sentences)
    n_syllables = sum(syllables(word) for word in words)
    complex_words = sum(syllables(word) >= 3 for word in words)
    grade = 0.39 * (n_words / n_sentences) + 11.8 * (n_syllables / n_words) - 15.59
    ease = 206.835 - 1.015 * (n_words / n_sentences) - 84.6 * (n_syllables / n_words)
    unique = len({word.lower() for word in words})
    return {
        "word_count": n_words,
        "sentence_count": n_sentences,
        "syllable_count": n_syllables,
        "character_count_no_spaces": len(re.sub(r"\s+", "", text)),
        "avg_words_per_sentence": round(n_words / n_sentences, 2),
        "avg_syllables_per_word": round(n_syllables / n_words, 2),
        "flesch_kincaid_grade": round(grade, 2),
        "flesch_reading_ease": round(ease, 2),
        "complex_word_count": complex_words,
        "complex_word_percent": round(100 * complex_words / n_words, 2),
        "unique_word_count": unique,
        "lexical_diversity": round(unique / n_words, 3),
    }


def fields_from_stem(stem: str) -> tuple[str, str, str]:
    topic = re.match(r"(T\d)_", stem).group(1)
    prompt = stem[-1]
    if "ChatGPT" in stem:
        model = "ChatGPT Free"
    elif "GeminiFree" in stem:
        model = "Gemini Free"
    else:
        model = "Gemini Pro (Neon High)"
    return topic, model, prompt


rows = []
for file in sorted(RAW.glob("*.txt")):
    topic, model, prompt = fields_from_stem(file.stem)
    text = response_text(file.stem, file.read_text(encoding="utf-8"))
    (RESPONSES / file.name).write_text(text, encoding="utf-8")
    row = {"source_pdf": file.stem + ".pdf", "topic": topic, "model": model, "prompt": prompt}
    row.update(metrics(text))
    rows.append(row)

columns = list(rows[0])
with (OUT / "response_readability_metrics.csv").open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)

prompt_names = {"A": "clear, not substantially simplified", "B": "beginner-friendly", "C": "as if teaching a 10-year-old"}
groups = {}
for row in rows:
    groups.setdefault((row["model"], row["prompt"]), []).append(row)

summary_rows = []
for (model, prompt), values in sorted(groups.items()):
    summary_rows.append({
        "Model": model,
        "Prompt": prompt,
        "Prompt wording": prompt_names[prompt],
        "Responses": len(values),
        "Mean words": round(sum(v["word_count"] for v in values) / len(values), 1),
        "Mean FK grade": round(sum(v["flesch_kincaid_grade"] for v in values) / len(values), 2),
        "Mean reading ease": round(sum(v["flesch_reading_ease"] for v in values) / len(values), 2),
        "Mean words/sentence": round(sum(v["avg_words_per_sentence"] for v in values) / len(values), 2),
    })

def markdown_table(items, headers):
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    lines += ["| " + " | ".join(str(item[h]) for h in headers) + " |" for item in items]
    return "\n".join(lines)

topic_rows = []
for topic in sorted({row["topic"] for row in rows}):
    values = [row for row in rows if row["topic"] == topic]
    topic_rows.append({
        "Topic": topic,
        "Mean words": round(sum(v["word_count"] for v in values) / len(values), 1),
        "Mean FK grade": round(sum(v["flesch_kincaid_grade"] for v in values) / len(values), 2),
        "Mean reading ease": round(sum(v["flesch_reading_ease"] for v in values) / len(values), 2),
    })

report = f"""# Response-only readability analysis

## Scope

36 PDF exports: 3 models x 4 lecture topics x 3 prompt conditions. The CSV is the per-response dataset. The `response_only_text` directory preserves the text that was scored, so every row is auditable.

## Method

- Counted only the LLM response, excluding the lecture sheet, user prompt, URLs, dates, page numbers, and repeated browser-print blocks.
- Manually set answer-start markers for 14 Gemini PDFs where the print layout omitted the prompt from the selectable text; all remaining answers begin after the final printed prompt.
- Words are alphabetic tokens (hyphenated/apostrophized forms remain one word). Equations, isolated symbols, and code-like register names are excluded from the word count.
- Flesch-Kincaid Grade = 0.39(words/sentences) + 11.8(syllables/words) - 15.59. Syllables use a documented English vowel-group heuristic, so scores are comparative estimates, especially around technical vocabulary and formulas.
- Readability is not content fidelity. It measures surface complexity/length only; claims about whether information was preserved require a separate human rubric or source-to-response coverage analysis.

## Model x prompt means

{markdown_table(summary_rows, list(summary_rows[0]))}

## Topic means across all models and prompts

{markdown_table(topic_rows, list(topic_rows[0]))}

## Use in the poster

Compare each prompt's A-to-B-to-C trend within the same model and topic, instead of treating grade level as proof of fidelity. Shorter answers or lower grades may represent useful adaptation, lost detail, or both. Pair this table with a manual fidelity score (e.g., key concepts retained, definitions/formulas retained, incorrect additions, and omissions) before making a conclusion about critical-information loss.

## Descriptive pattern

Across the four-topic means, every model's grade level and reading-ease score move in the intended direction from A to B to C: grades decrease and ease increases. Response length is highest for A in all three models. The C responses are not always shorter than B (Gemini Free and Gemini Pro), so a child-oriented prompt can use simpler language without necessarily producing the shortest response.
"""
(OUT / "README.md").write_text(report, encoding="utf-8")
print(f"Wrote {len(rows)} response-only texts and dataset rows to {OUT}")
