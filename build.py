import json, os, re

from visuals import add_visuals
root = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(root, "template.html"), encoding="utf-8").read()
order = ["c1d1", "c1d2", "c1d3", "c1d4", "c1d5", "c2d1", "c2d2", "c2d3", "c2d4"]
content = ""
for d in order:
    p = os.path.join(root, "src", d + ".html")
    if os.path.exists(p):
        content += open(p, encoding="utf-8").read() + "\n"
quiz = {}
for d in order:
    p = os.path.join(root, "quiz", d + ".json")
    if os.path.exists(p):
        qs = json.load(open(p, encoding="utf-8"))
        for q in qs:
            assert set(q) == {"q", "o", "a", "e"}, q
            assert 0 <= q["a"] < len(q["o"]), q
        quiz[d] = qs
acr = []
for line in open(os.path.join(root, "acronyms.txt"), encoding="utf-8"):
    line = line.strip()
    if "|" in line:
        a, b = line.split("|", 1)
        acr.append([a.strip(), b.strip()])
t, content = add_visuals(t, content)
t = t.replace("<!--CONTENT-->", content).replace("/*QUIZ*/", json.dumps(quiz, ensure_ascii=False)).replace("/*ACR*/", json.dumps(acr, ensure_ascii=False))
open(os.path.join(root, "index.html"), "w", encoding="utf-8").write(t)
ids = re.findall(r'<section class="obj" id="([^"]+)"', content)
print("objectives:", len(ids), "quiz questions:", sum(len(v) for v in quiz.values()), {k: len(v) for k, v in quiz.items()}, "acronyms:", len(acr), "bytes:", len(t))
