# ATS Rules Reference

Read this when the ATS score is below 70 and you need to understand what's actually failing. Most "ATS-safe resume" advice on the internet is folklore; this file sticks to what the major parsers actually do.

## The parsers you're up against

Modern ATSes use one of a handful of PDF text extraction backends, most of them derived from `pdfminer` or Apache PDFBox. They then run heuristic parsers on top to classify text into sections, roles, dates, and skills.

| ATS | Vendor | Parser backend | Known quirks |
|---|---|---|---|
| Workday | Workday | In-house (PDFBox-based) | Strict about section headers; dislikes non-standard fonts |
| Greenhouse | Greenhouse | Third-party (Sovren/DaXtra) | Good parser, but still fails on columns |
| Lever | Lever | In-house | Keyword search weighted heavily |
| Taleo | Oracle | Oracle's parser (legacy) | Notorious for failures on anything non-boring |
| iCIMS | iCIMS | Sovren | Decent, similar to Greenhouse |
| SuccessFactors | SAP | SAP's own | Strict on section names |
| BambooHR | BambooHR | Lightweight | Very keyword-driven |

The common denominator: **the extracted plain text is what gets parsed and stored.** If your PDF doesn't produce clean text, you don't exist.

## Failure modes, ranked by how often they sink candidates

### 1. Text extraction fails (catastrophic)

Symptoms: the ATS shows your resume as a blank profile, or fills in only your name.

Causes:
- Resume is a scanned image (no text layer)
- Font lacks a Unicode `ToUnicode` map — extractor returns garbage
- Text is rendered as paths/outlines (some Canva templates do this)

Fix: compile with a standard LaTeX engine (Tectonic, pdflatex, xelatex) using a mainstream font (Computer Modern, Latin Modern, Lato, Helvetica, Times). The Jake's template already does this correctly.

### 2. Multi-column layout (very common)

Symptoms: your skills appear interleaved with your job titles in the ATS preview.

Cause: column-based layouts. Parsers read top-to-bottom, not column-by-column. "Sidebar" templates from Canva/Novoresume routinely fail here.

Fix: single column. The Jake's template is single-column by default.

### 3. Non-standard section headers

Symptoms: your work history is stored as "Other" with no role breakdown.

Causes:
- Header says "Where I've Worked" or "What I've Done" instead of "Experience"
- Header is graphical (inside an image)
- Header font size is the same as body text (parser can't tell it's a header)

Fix: use canonical headers — Experience, Education, Skills, Projects. Size them larger than body text (the template handles this).

### 4. Date parsing failure

Symptoms: roles have no start/end dates in the parsed profile.

Causes:
- Unicode en-dash or em-dash between dates (some parsers miss these)
- Non-standard date formats ("Spring 2020," "Q3 '21")
- Dates embedded in a run-on sentence rather than on their own

Fix: `Month YYYY -- Month YYYY` or `Month YYYY -- Present` format. ASCII hyphens on input; LaTeX will render them as en-dash but the underlying text is still parseable.

### 5. Contact info hidden

Symptoms: the ATS asks the candidate to manually re-type email/phone.

Causes:
- Contact block is inside an image/logo
- Phone uses exotic separators ("•", "|") instead of hyphens
- Email is behind a mailto icon only, not as plain text

Fix: contact block as plain text, email spelled out, phone with `+country-area-number` and ASCII hyphens. The template does this.

### 6. Keyword miss

Symptoms: you don't match the JD's filter criteria, resume never gets to a human.

Cause: JD says "Kubernetes," resume says "K8s." JD says "CI/CD," resume says "continuous integration."

Fix: mirror JD terminology where the brain dump supports it. Use both forms when reasonable ("Kubernetes (K8s)"). Don't invent skills you don't have.

### 7. Tables for layout

Symptoms: scrambled output with fields in wrong order.

Cause: a table used to align dates with titles. Parsers read table rows left-to-right, so "Senior Engineer | Jan 2020 - Dec 2022" becomes "Senior Engineer Jan 2020 - Dec 2022 [COMPANY] [LOCATION]" — which may or may not parse.

Fix: Jake's template uses `tabular*` for the top line of each role, which parses reasonably. Don't add more tables.

### 8. Ligatures and smart quotes

Symptoms: searching for "efficient" doesn't find "eﬃcient" (fi ligature).

Cause: LaTeX's `fi` ligature becomes U+FB01. Some parsers don't normalize.

Fix: the template has `\input{glyphtounicode}` and `\pdfgentounicode=1` which sets up Unicode mapping correctly. Verified by `ats_check.py`.

## What the parsers DON'T actually care about (folklore to ignore)

- **"Don't use bold"** — false. Parsers ignore bold. Use it for titles.
- **"Don't use colors"** — false. Parsers ignore colors. (Recruiters may have opinions.)
- **"Must be .docx not .pdf"** — false for modern ATS. Every major ATS parses PDF fine. Older Taleo installations sometimes prefer .docx; if you know the target is Taleo, offer both.
- **"Put keywords in white text at the bottom"** — this used to work in 2015. Modern ATSes strip hidden text, and many flag it as an attempted exploit.
- **"No special characters anywhere"** — false. En-dashes, bullets (•), and standard punctuation are fine.

## When to worry about font

Mostly you don't. Computer Modern / Latin Modern (LaTeX default), Latin Modern Sans, Lato, Source Sans, Helvetica, Arial, Calibri, Times, Garamond — all fine.

Fonts that can fail extraction:
- Bitmap-only fonts
- Fonts without ToUnicode maps (rare in modern LaTeX, common in some design tools)
- Icon fonts (FontAwesome etc.) — always render icons as actual images or skip them

## Verifying after compile

The `ats_check.py` script catches most of the above automatically. If its score is below 70, look at the specific failing checks — each maps to one of the failure modes above.
