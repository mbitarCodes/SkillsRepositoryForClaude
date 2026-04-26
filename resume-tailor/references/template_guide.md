# Jake's Resume Template Guide

The template lives at `templates/jake_resume.tex`. Every placeholder is marked with `%% NAME %%` style tokens. This file shows you exactly what to put in each one.

## Header placeholders

- `%% NAME %%` — Full name as a single string. No LaTeX commands. Example: `Jane A. Doe`
- `%% PHONE %%` — Phone with ASCII hyphens. Example: `+1-555-123-4567`
- `%% EMAIL %%` — Plain email. Appears twice (href target and display). Example: `jane@example.com`
- `%% LINKEDIN_URL %%` — Full URL starting with `https://`. Example: `https://linkedin.com/in/janedoe`
- `%% LINKEDIN_DISPLAY %%` — Display text. Example: `linkedin.com/in/janedoe`
- `%% WEBSITE_URL %%` — Full URL or a GitHub profile URL. Example: `https://github.com/janedoe`
- `%% WEBSITE_DISPLAY %%` — Display text. Example: `github.com/janedoe`

If the user doesn't have a website or LinkedIn, replace the entire `$|$ \href{...}{\underline{...}}` segment with nothing — don't leave dangling pipes.

## Summary block

`%% SUMMARY_BLOCK %%` — Optional. If the user wants a one-line summary, replace with:

```latex
\vspace{-10pt}
\small{\textit{One-sentence summary naming the target role and top strengths.}}
\vspace{2pt}
```

If no summary, replace with an empty string (just delete the placeholder line).

## Education items

`%% EDUCATION_ITEMS %%` — Replace with one or more `\resumeSubheading` blocks:

```latex
    \resumeSubheading
      {University Name}{City, Country}
      {Degree, Field of Study}{Aug. 2018 -- May 2022}
```

- Arg 1: institution name
- Arg 2: location
- Arg 3: degree + field (italic in rendered output, don't add `\textit{}`)
- Arg 4: date range

For multiple degrees, stack multiple `\resumeSubheading` blocks. Keep them in reverse-chronological order.

## Experience items

`%% EXPERIENCE_ITEMS %%` — For each role, use this structure:

```latex
    \resumeSubheading
      {Job Title}{Month YYYY -- Month YYYY}
      {Company Name}{City, Country}
      \resumeItemListStart
        \resumeItem{Action verb + what you did + tech/method + quantified outcome.}
        \resumeItem{Another bullet.}
        \resumeItem{Another bullet.}
      \resumeItemListEnd
```

Rules:
- Title on the left of the top row, dates on the right.
- Company on the left of the second row, location on the right.
- 2–4 bullets per role. More than 4 clutters the page.
- Each bullet ends in a period.
- No nested bullets.
- Use `--` (two hyphens) for date ranges. LaTeX renders as en-dash.

## Project items

`%% PROJECT_ITEMS %%` — For each project:

```latex
    \resumeProjectHeading
      {\textbf{Project Name} $|$ \emph{Tech1, Tech2, Tech3}}{Month YYYY -- Month YYYY}
      \resumeItemListStart
        \resumeItem{What it does and what you built.}
        \resumeItem{Key outcome or learning.}
      \resumeItemListEnd
```

The tech list after the pipe should match skills the JD cares about, ordered by JD importance (when honestly applicable to the project).

## Skills items

`%% SKILLS_ITEMS %%` — A grouped list. The pattern is:

```latex
     \textbf{Languages}{: Python, JavaScript, TypeScript, SQL, Go} \\
     \textbf{Frameworks}{: React, Next.js, Django, FastAPI, Express} \\
     \textbf{Developer Tools}{: Git, Docker, Kubernetes, AWS, CI/CD} \\
     \textbf{Libraries}{: pandas, NumPy, PyTorch, scikit-learn}
```

Rules:
- Use the same category labels the JD uses where possible (`Cloud` vs `Developer Tools`, `Methodologies` vs `Soft Skills`, etc.).
- Within each category, order items by JD importance.
- No trailing `\\` on the last line.
- Categories that don't apply to the role — omit them entirely rather than padding.

## Section order

The default order is: Education → Experience → Projects → Technical Skills.

- **For new grads**: keep this order.
- **For 3+ years of experience**: swap so Experience comes before Education.
- **For roles where skills matter more than history** (e.g. senior IC with a long tail): put Technical Skills right after the header, before Education.

To reorder, just move the whole `%-----SECTION-----` block (header + `\resumeSubHeadingListStart` ... `\resumeSubHeadingListEnd`) up or down. Don't split them.

## What not to do

- Don't add new sections ("Hobbies," "References," "Awards") unless the user explicitly asks. Non-standard sections confuse ATS parsers.
- Don't use `\textcolor{}` anywhere in the body — it doesn't affect ATS parsing but most companies expect black-and-white.
- Don't add photos, icons, or QR codes. All of these are invisible to ATS parsers and some flag them as suspicious.
- Don't use `\\` inside a bullet to force a line break. Let LaTeX wrap.
