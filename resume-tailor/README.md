# resume-tailor

A Claude Skill that takes (1) a brain dump of your experience and (2) a job description, and produces an ATS-optimized PDF resume using the Jake's Resume LaTeX template.

## What it does

1. Parses the job description into structured requirements (must-have skills, nice-to-have skills, keywords, action verbs, seniority).
2. Maps your brain dump onto those requirements — picks the most relevant roles, rewrites bullets to mirror JD terminology (without fabricating), builds a targeted skills section.
3. Fills the Jake's Resume LaTeX template.
4. Compiles to PDF using Tectonic (auto-installs on first use).
5. Runs local ATS simulation checking text extractability, section detection, date parsing, contact info survival, keyword coverage, column layout, bullet hygiene, and more. Reports a weighted score out of 100 and the top fixes.
6. Iterates up to 3 times if the score is below 85.

## How to use it

Invoke Claude with the skill installed and say something like:

> Here's my experience brain dump [paste or attach] and here's the JD I'm applying to [paste or attach]. Tailor a resume.

Claude will walk through the workflow automatically, producing:

- `resume.pdf` — the compiled resume
- `resume.tex` — LaTeX source (drop into Overleaf if you want to edit)
- `ats_report.txt` — the validation report with your score and any flagged issues

## Brain dump tips

The better your brain dump, the better the output. Things that help a lot:

- For each role: title, company, dates, 5–10 bullet points of what you actually did
- Numbers and scope (team size, users affected, perf before/after, $ impact)
- Technologies you actually used (not just heard of)
- Projects beyond paid work — OSS contributions, side projects, coursework
- Education + any relevant coursework/awards
- Certifications (with dates)

The skill will never fabricate experience. If your brain dump is vague, the bullets will be vague. If a must-have from the JD isn't in your brain dump, the report will flag it honestly.

## Requirements

- Python 3.10+
- Internet access on first compile (to download Tectonic, ~15MB) — after that it's offline
- Alternatively: any local LaTeX install (`pdflatex` on PATH) as a fallback
- Alternatively: paste the generated `.tex` into Overleaf.com (free, browser-only)

## Files

```
resume-tailor/
├── SKILL.md                      # Instructions for Claude
├── README.md                     # You are here
├── templates/
│   └── jake_resume.tex           # Jake Gutierrez's template, parameterized
├── scripts/
│   ├── extract_jd.py             # JD → structured JSON
│   ├── latex_escape.py           # Safe LaTeX escaping
│   ├── compile.py                # .tex → .pdf via Tectonic/pdflatex
│   └── ats_check.py              # ATS simulation + scoring
└── references/
    ├── template_guide.md         # Placeholder → section mapping
    ├── ats_rules.md              # What major ATSes actually parse
    └── bullet_patterns.md        # Writing strong resume bullets
```

## Credits

- Template: [Jake's Resume](https://github.com/jakegut/resume) by Jake Gutierrez (MIT)
- LaTeX engine: [Tectonic](https://tectonic-typesetting.github.io/)
- PDF parsing: [pdfplumber](https://github.com/jsvine/pdfplumber)

## License

MIT
