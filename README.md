# AI Document Summarizer — Project 2

Built for the **MS Clinical Research — AI Development Associate** role (Bangalore).

## What the job posting asks for (and what this project proves)

| Posting requirement | This project |
|---|---|
| Document processing | Reads a clinical study report and pulls out the key points |
| API keys / API development | Calls the OpenAI API with an API key when one is set |
| Exposure to AI/ML or LLM-based tools | AI summary mode via a large language model |
| Reporting assistance | Saves the summary as `summary.json` |
| Clinical research domain knowledge | Built around a real report structure: objective, methods, results, adverse events, conclusion |

## How to run

```bash
cd ai-document-summarizer
python3 summarize.py                 # uses the sample report
python3 summarize.py my_report.txt   # uses your own file
```

No installs needed — only Python's built-in modules.

## Two modes

- **Offline mode (default):** no key needed. Picks the most important sentences
  by clinical keywords and returns them in order. Works anywhere, costs nothing.
- **AI mode:** set your key once in the terminal, then run again:
  ```bash
  export OPENAI_API_KEY="sk-..."
  python3 summarize.py
  ```
  The script calls the OpenAI API for a 5-bullet summary. If the call fails,
  it falls back to offline mode automatically.

## Sample data

`sample_report.txt` is a **fictional** 4-week tolerability study of a
moisturizing cream (30 volunteers) — written for practice only, not a real trial.
The summarizer finds 5 key points from it, including the 32% hydration
improvement and the 2 mild adverse events.
