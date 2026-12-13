# CompTIA A+ study guide

A single-page study site covering the official CompTIA A+ V15 objectives: Core 1 (220-1201) and Core 2 (220-1202).

Open `index.html` in a browser. Everything is in that one file.

## Features

- Every objective explained in plain English, with a diagram, tables and exam traps
- Hardware photos to help you recognize components, connectors and tools
- Exam blueprint drawn at true domain weights, with progress tracking (saved in your browser)
- Search across all objectives
- Ports drill and the full acronym list
- Practice questions per domain and mixed practice sets

## Contents

- All 63 objectives: Core 1 domains 1.0–5.0 (27 objectives) and Core 2 domains 1.0–4.0 (36 objectives)
- 182 practice questions with explanations, one set per domain
- Ports drill and 200 acronyms

## Editing

Content lives in `src/` (one HTML file per domain), practice questions in `quiz/` (one JSON file per domain), and the page shell in `template.html`. Rebuild `index.html` after any change:

```
python3 build.py
```

Question format: `[{"q": "question", "o": ["option", "option", ...], "a": index_of_correct_option, "e": "explanation"}]`


Study diagrams live in [src/visuals.json](src/visuals.json). To change one, edit its title, layout or labeled nodes and run the same build. Photos in [assets/visuals/](assets/visuals/) are optimized for offline use. [Photo credits](assets/visuals/photos.json) link to the originals and licenses. The diagram icon sprite uses [Lucide](https://lucide.dev/) ([license](assets/visuals/LUCIDE-LICENSE.txt)).
