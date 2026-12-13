# CompTIA A+ study guide

A single-page study site covering the official CompTIA A+ V15 objectives: Core 1 (220-1201) and Core 2 (220-1202).

Open `index.html` in a browser. Everything is in that one file.

## Features

- Every objective explained in plain English, with tables and exam traps
- Exam blueprint drawn at true domain weights, with progress tracking (saved in your browser)
- Search across all objectives
- Ports drill and the full acronym list
- Practice questions per domain and mixed practice sets

## Status

| Part | Status |
|---|---|
| Core 1, domains 1.0–5.0 | Written |
| Core 2, domains 1.0–3.0 | Written |
| Core 2, domain 4.0 Operational procedures | Not written yet |
| Practice questions (`quiz/*.json`) | Not written yet |

## Editing

Content lives in `src/` (one HTML file per domain), practice questions in `quiz/` (one JSON file per domain), and the page shell in `template.html`. Rebuild `index.html` after any change:

```
python3 build.py
```

Question format: `[{"q": "question", "o": ["option", "option", ...], "a": index_of_correct_option, "e": "explanation"}]`
