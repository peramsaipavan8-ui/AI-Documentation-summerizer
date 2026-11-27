"""AI Document Summarizer — Project 2 for MS Clinical Research.

What it does (matches the job posting):
  - Document processing: reads a clinical study report and pulls out the key points
  - API keys / LLM tools: if an OPENAI_API_KEY is set, it calls the OpenAI API
    for a real AI summary; otherwise it uses the built-in offline summarizer
    (no key, no internet, no cost) so the tool always works.

How to run:
    python3 summarize.py                 (uses sample_report.txt)
    python3 summarize.py my_report.txt   (uses your own file)

To use the AI mode, set your key once in the terminal first:
    export OPENAI_API_KEY="sk-..."

No installs needed — uses only Python's built-in modules.
"""
import json
import os
import re
import sys
import urllib.request

# Words that usually mark an important sentence in a clinical report.
KEYWORDS = [
    "adverse event", "efficacy", "safety", "tolerability", "dosage",
    "patient", "volunteer", "result", "conclusion", "significant",
    "improvement", "irritation", "rash", "redness", "study", "treatment",
]


def split_sentences(text):
    """Split text into sentences. Section headers (e.g. 'Results:') and the
    title line are skipped so they don't get glued onto real sentences."""
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.endswith(":") and len(line.split()) <= 3:
            continue  # section header, not a sentence
        if not line.endswith((".", "!", "?", '"')):
            continue  # fragment or title line, not a sentence
        lines.append(line)
    joined = " ".join(lines)
    parts = re.split(r"(?<=[.!?])\s+", joined)
    return [p.strip() for p in parts if len(p.strip()) > 20]


def score_sentence(sentence):
    """Score a sentence: more clinical keywords = more important.
    The first sentences of a document also get a small bonus."""
    low = sentence.lower()
    score = sum(1 for word in KEYWORDS if word in low)
    return score


def extractive_summary(text, n=5):
    """Offline summarizer: pick the n highest-scoring sentences,
    then put them back in their original order so the summary reads well."""
    sentences = split_sentences(text)
    ranked = sorted(range(len(sentences)),
                    key=lambda i: score_sentence(sentences[i]),
                    reverse=True)
    top = sorted(ranked[:n])
    return [sentences[i] for i in top]


def find_sections(text):
    """Find section headings (lines ending with ':' or in Title Case on own line)."""
    sections = []
    for line in text.splitlines():
        line = line.strip()
        if line.endswith(":") and len(line) < 40 and len(line.split()) <= 3:
            sections.append(line[:-1])
    return sections


def ai_summary(text, api_key):
    """Ask the OpenAI API for a summary. Returns the summary text,
    or None if the call fails (so we can fall back to offline mode)."""
    payload = json.dumps({
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system",
             "content": "You are a clinical research assistant. Summarize the "
                        "document in 5 short bullet points: objective, methods, "
                        "key results, adverse events, conclusion."},
            {"role": "user", "content": text},
        ],
    }).encode("utf-8")
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {api_key}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)
        return data["choices"][0]["message"]["content"].strip()
    except Exception as error:
        print(f"AI API call failed ({error}); using offline summary instead.\n")
        return None


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "sample_report.txt"
    with open(path, encoding="utf-8") as f:
        text = f.read()

    api_key = os.environ.get("OPENAI_API_KEY")
    if api_key:
        summary = ai_summary(text, api_key)
        mode = "AI API (OpenAI)"
        if summary is None:
            summary = extractive_summary(text)
            mode = "offline (AI API failed, fell back)"
    else:
        summary = extractive_summary(text)
        mode = "offline (no API key found — set OPENAI_API_KEY for AI mode)"

    sections = find_sections(text)
    word_count = len(text.split())

    print(f"Document: {path} ({word_count} words)")
    print(f"Mode: {mode}")
    if sections:
        print(f"Sections found: {', '.join(sections)}")
    print("\nSummary:")
    if isinstance(summary, list):
        for point in summary:
            print(f"  - {point}")
    else:
        print(summary)

    output = {"document": path, "mode": mode,
              "sections": sections, "summary": summary}
    with open("summary.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
    print("\nFull summary saved to summary.json")


if __name__ == "__main__":
    main()
