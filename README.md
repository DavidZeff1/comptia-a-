# CompTIA A+ study guide

A single-page study site covering the official CompTIA A+ V15 objectives: Core 1 (220-1201) and Core 2 (220-1202).

Open `index.html` in a browser. Everything is in that one file.

## Features

- Every objective explained in plain English, with a diagram, tables and exam traps
- Reference photos next to the lessons on connectors, laptop and desktop parts, networking, printers and physical security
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


Study diagrams live in [src/visuals.json](src/visuals.json). To change one, edit its title, layout or labeled nodes and run the same build. Place a photo next to a topic with `<!--PHOTOS:photo-key,another-key-->`. The [photo catalog](assets/visuals/photos.json) lists image keys, originals, authors and licenses. The build embeds each resized WebP once for offline use. The diagram icon sprite uses [Lucide](https://lucide.dev/) ([license](assets/visuals/LUCIDE-LICENSE.txt)).
