# CompTIA A+ study guide

Illustrated lessons for the CompTIA A+ V15 exams, Core 1 (220-1201) and Core 2 (220-1202).

Open `index.html` from the repository folder or use the [live study guide](https://comptia-a-woad.vercel.app/). Keep the `learn/` and `assets/` folders with the HTML files when using the guide offline.

## Features

- 63 individual lesson pages with diagrams, reference photos, full-size software screenshots, exam traps, and an end-of-lesson quiz
- Nine domain overviews with full domain quizzes, plus mixed practice sets
- 218 practice questions with answer explanations
- Collapsible contents on desktop and mobile, search across every lesson, and browser-saved progress
- Exam blueprint, ports drill, and 200 acronyms

## Editing

Lesson content lives in `src/`, question banks in `quiz/`, and the page shell in `template.html`. Rebuild the HTML pages and search index after edits.

```sh
python3 build.py
```

Each question has a prompt (`q`), choices (`o`), a zero-based answer index (`a`), an explanation (`e`), and a lesson ID (`topic`).

Study diagrams live in [src/visuals.json](src/visuals.json). Place photos next to a topic with `<!--PHOTOS:photo-key,another-key-->`. The [photo catalog](assets/visuals/photos.json) records the original images, authors, and licenses. Diagram icons are from [Lucide](https://lucide.dev/) ([license](assets/visuals/LUCIDE-LICENSE.txt)).
