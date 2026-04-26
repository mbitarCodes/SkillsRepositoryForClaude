---
name: resume-tailor
description: Tailor a LaTeX resume to a specific job description using the Jake's Resume template, then validate it against ATS (applicant tracking system) parsers before output. Use this skill whenever the user wants to generate, customize, or tailor a resume/CV for a job application, especially when they provide a personal "brain dump" of experience plus a job description, or mention applying to many jobs, customizing a resume per role, Jake's Resume / Jake Gutierrez template, LaTeX resume, ATS-friendly resume, ATS score, or beating resume screeners. Also trigger when the user asks to improve an existing resume's ATS compatibility or keyword match against a JD. Output is a compiled PDF plus an ATS validation report.
license: MIT
---

# Resume Tailor

Tailors a LaTeX resume (Jake's Resume template) to a specific job description and validates it against ATS parsers.

## Inputs the user provides

1. **Brain dump** — freeform notes about their experience, projects, education, skills. Usually a `.md`, `.txt`, `.docx`, or pasted text. Messy is fine; that's the point.
2. **Job description** — pasted text, a `.txt`/`.md` file, or a URL. If a URL, fetch it with `web_fetch`.
3. *(Optional)* Any hard constraints: target length (1 page vs 2), country (US vs UK vs EU — affects photo/DOB conventions), role emphasis.

If any of these are missing, ask for them before proceeding. Do not invent experience, employers, dates, or metrics that aren't in the brain dump.

## Workflow

Follow these steps **in order**. Do not skip ahead.

### Step 1 — Parse the job description

Run the JD extractor to pull structured requirements out of the JD:

```bash
python scripts/extract_jd.py <path-to-jd-file-or-inline-text>
```

This emits JSON to stdout with: `role_title`, `must_have_skills`, `nice_to_have_skills`, `keywords` (ranked by frequency/importance), `seniority`, `domain`, and `action_verbs_expected`. Capture this JSON — you'll use it in Steps 2 and 5.

If the JD is a URL, fetch it with `web_fetch` first, save to `jd.txt`, then run the extractor on the file.

### Step 2 — Select and rewrite experiences

**Before drafting any bullets, read `references/bullet_patterns.md` in full.** It contains the resume best-practice guidelines this skill applies (action verbs, impact-not-duties, quantification, specificity, JD mirroring, keyword placement, length, fragment style, "I" vs "we," the "So what?" test) plus before/after examples for each. The bullets you write here MUST clear the final checklist at the bottom of that file.

Then, using the JD JSON from Step 1:

1. **Pick** the 3–5 most relevant roles/projects. Prefer recency + relevance. Drop experience that has no bearing on the target role.
2. **Rewrite** each experience as 2–4 bullet points. Apply every guideline in `bullet_patterns.md`. Default formula: `strong action verb + what you did + technology/method + quantified outcome`. Prefer action verbs from the JD's `action_verbs_expected` list when they honestly apply, and don't repeat the same opening verb across consecutive bullets.
3. **Mirror terminology** from the JD where the brain dump supports it. If the JD says "Kubernetes" and the brain dump says "k8s," use "Kubernetes." If the JD says "stakeholder management" and the brain dump describes the same activity differently, rephrase to "stakeholder management." **Never invent skills that aren't in the brain dump.** If a must-have skill is genuinely missing, flag it to the user at the end rather than fabricating it.
4. **Build the skills section** as the intersection of the brain dump's skills and the JD's must-have/nice-to-have lists, ordered by JD importance. See guideline 12 in `bullet_patterns.md`.
5. **Summary line** (optional, only if the JD or user asks for one) — one sentence, first-person implied (no "I"), naming the target role and top 2 relevant strengths.
6. **Self-review every bullet against the final checklist** in `bullet_patterns.md`. Any bullet failing 3+ items: rewrite from scratch before moving on. Common failures to look for: bullets that read like job descriptions (duty, not impact); openers like "responsible for" / "helped with" / "worked on"; verbs repeated three times in a row; vague claims with no scope or outcome.

### Step 3 — Fill the template

Open `templates/jake_resume.tex`. It has clearly marked placeholders (e.g. `%% NAME %%`, `%% EMAIL %%`, `%% EXPERIENCE_ITEMS %%`). Do not change the preamble, the custom commands (`\resumeItem`, `\resumeSubheading`, etc.), or the section ordering — ATS parsers expect a predictable structure.

Generate the filled `.tex` at `/tmp/resume.tex` (or `/home/claude/resume.tex` locally). Rules:

- Use the template's custom commands for every entry. Do **not** invent new formatting macros.
- Escape LaTeX special chars in user content: `& % $ # _ { } ~ ^ \`. The helper `scripts/latex_escape.py` has a function you can import, or use it as a filter: `python scripts/latex_escape.py < input > output`.
- Use plain ASCII hyphens `-` for bullet separators, not Unicode en/em dashes. ATS parsers mangle them.
- Dates: `Month YYYY -- Month YYYY` or `Month YYYY -- Present`. Consistent format across all entries.
- Phone: `+country-area-number` with ASCII hyphens.
- No tables, no columns (beyond the template's default), no text inside images, no headers/footers with content that matters.

### Step 4 — Compile

```bash
python scripts/compile.py /tmp/resume.tex /tmp/resume.pdf
```

This uses Tectonic (self-contained LaTeX engine). The script installs Tectonic on first run if missing. If compilation fails, read the log it prints, fix the `.tex`, and retry. Common failures: unescaped special chars, missing `\end{...}`, Unicode that slipped through.

### Step 5 — Validate against ATS

```bash
python scripts/ats_check.py /tmp/resume.pdf --jd <path-to-jd-file-or-jd-json>
```

This runs a full local ATS simulation and prints a JSON report plus a human-readable summary. It checks:

- **Text extractability** — does the PDF yield clean text? (failing this = auto-rejection at many ATSes)
- **Section detection** — are Experience / Education / Skills / Projects headers parseable?
- **Date parsing** — are dates in each experience block recognizable?
- **Contact info survival** — email, phone, LinkedIn extractable?
- **Unicode / glyph hygiene** — no ligatures, smart quotes, or private-use characters that break parsing
- **Keyword coverage** — what % of the JD's must-haves and nice-to-haves appear in the resume (stemmed match, not exact)
- **Formatting hazards** — multi-column layout, text in images, non-standard fonts
- **Weighted score** out of 100

**Interpret the score:**
- **85+** — ship it
- **70–84** — fix the top 2–3 flagged issues, recompile, re-check
- **<70** — substantial rework needed; re-read the brain dump for missed keywords, check for hallucinated content, tighten bullet-JD alignment

If score is <85, iterate: apply the top fixes from the report, regenerate `.tex`, recompile, re-check. Stop after 3 iterations and present what you have plus remaining gaps.

### Step 6 — Deliver

Present three files to the user with `present_files`:
1. `resume.pdf` — the compiled resume
2. `resume.tex` — the LaTeX source (so they can edit in Overleaf if they want)
3. `ats_report.txt` — the human-readable validation summary

Also tell the user, in a few sentences:
- The final ATS score
- Any must-have skills from the JD that were missing from their brain dump (so they know what gaps to address for future applications)
- One or two concrete improvements they could make to the brain dump that would help future tailorings

## Important rules

- **Never fabricate experience, employers, dates, titles, degrees, or metrics.** If the brain dump is vague ("worked on a big project"), either ask the user for specifics or write it vaguely — do not invent numbers like "improved performance by 40%."
- **Never use columns, tables, text boxes, or headers/footers for content.** Jake's template is already single-column — keep it that way.
- **Mirror JD terminology, don't fabricate skills.** Rephrasing what the brain dump already describes is fine; claiming skills that aren't there is not.
- **One page is the default.** Only go to two pages if the user has 10+ years of experience or explicitly asks. If content overflows, cut the oldest/least-relevant items first.
- **Stop and ask** if the brain dump contradicts itself (e.g. two different start dates for the same role) or if the JD is for a field the brain dump shows no relevant experience in.

## References

For deeper guidance on specific sub-tasks, read these files as needed:

- `references/ats_rules.md` — Detailed breakdown of what common ATSes (Workday, Greenhouse, Lever, Taleo, iCIMS) actually parse and how to avoid failures. Read this if the ATS score is below 70 and you're not sure why.
- `references/bullet_patterns.md` — **Required reading for Step 2.** The resume best-practice guidelines applied by this skill: action verbs, impact-not-duties, quantification, specificity, JD mirroring, keyword placement, bullet length and structure, the "So what?" test, and a final per-bullet checklist. Includes before/after examples for every guideline.
- `references/template_guide.md` — Anatomy of the Jake's Resume template and which placeholders map to which sections. Read this before your first template fill if you're unfamiliar with the template.
