# Skills Repository for Claude

A personal collection of [Claude Skills](https://www.anthropic.com/news/skills) — folders containing instructions, references, and scripts that extend Claude with specialised, repeatable capabilities.

## What is a Claude Skill?

A skill is a folder Claude can read on demand. Each one has a `SKILL.md` at the root with a description in its frontmatter; Claude reads that description, decides whether the skill is relevant to your request, and follows its instructions when it is. Skills can also include reference docs, templates, and runnable scripts.

The advantage over plain prompting: the instructions live with the skill, get version-controlled like code, and only load into Claude's context when actually needed.

## Skills in this repository

### [`resume-tailor/`](./resume-tailor)

Tailors a LaTeX resume to a specific job description, then validates it against a local ATS (Applicant Tracking System) simulation before output. Give Claude (1) a brain dump of your experience and (2) a job description; it produces:

- `resume.pdf` — compiled, ATS-optimised resume using the Jake's Resume template
- `resume.tex` — LaTeX source (drop into Overleaf to edit further)
- `ats_report.txt` — weighted ATS score out of 100, plus any flagged issues

The skill applies current resume best practices to every bullet (action-verb openers, impact over duties, JD-keyword mirroring, the "So what?" test, and more — see [`resume-tailor/references/bullet_patterns.md`](./resume-tailor/references/bullet_patterns.md)). It will not fabricate experience: if a JD must-have isn't in the brain dump, the report flags it honestly.

Full details, brain-dump tips, and file structure: [`resume-tailor/README.md`](./resume-tailor/README.md).

## Installing a skill

Claude supports skills in three places, with slightly different install steps for each. Find the path that matches how you use Claude.

### Option 1 — Claude.ai (web / desktop / mobile apps)

Skills can be uploaded to your account and made available across web, desktop, and mobile.

1. Clone or download this repository:
   ```bash
   git clone https://github.com/mbitarCodes/SkillsRepositoryForClaude.git
   ```
2. Zip the skill folder (the folder containing `SKILL.md`):
   ```bash
   cd SkillsRepositoryForClaude
   zip -r resume-tailor.zip resume-tailor/
   ```
3. In Claude.ai, go to **Settings → Capabilities → Skills** and upload the zip.
4. Start a new conversation. Claude will load the skill automatically when your request matches its description (e.g. "tailor my resume to this JD").

> Skills require a Pro, Max, Team, or Enterprise plan. Availability and the exact settings path can change — if you don't see "Skills," check Anthropic's current docs at <https://docs.claude.com>.

### Option 2 — Claude Code (CLI)

Claude Code reads skills from a local directory.

1. Clone the repo into your skills directory:
   ```bash
   mkdir -p ~/.claude/skills
   cd ~/.claude/skills
   git clone https://github.com/mbitarCodes/SkillsRepositoryForClaude.git
   ```
2. Either move the individual skill folder up one level, or point Claude Code at the repo's nested skill folder:
   ```bash
   mv SkillsRepositoryForClaude/resume-tailor ~/.claude/skills/
   ```
3. Run `claude` from your project directory. The skill will trigger automatically on relevant prompts.

### Option 3 — Claude API

Use a skill with the API by including its files in your project and referencing them, or by uploading them via Anthropic's File API. See <https://docs.claude.com> for the current API patterns — they are evolving.

## Using `resume-tailor`

Once the skill is installed, just ask Claude in plain language. Example:

> Here's a brain dump of my experience [paste or attach a `.md` / `.txt` / `.docx` file]. Here's the JD I'm applying to [paste, attach, or share a URL]. Please tailor a resume — single page, UK conventions.

Claude will work through the skill's six-step workflow (parse JD → select & rewrite experiences → fill template → compile to PDF → run ATS check → deliver), iterating up to three times if the ATS score is below 85.

The skill is non-invasive about your data: it runs locally and never sends your brain dump anywhere beyond Claude's normal conversation.

## Updating a skill

When this repo gets new versions of a skill:

```bash
cd ~/.claude/skills/SkillsRepositoryForClaude  # or wherever you cloned it
git pull
```

Then re-zip and re-upload (Claude.ai), or just keep the local folder updated (Claude Code).

## Contributing / forking

These skills are MIT-licensed — fork freely. If you adapt one and find improvements (better bullet patterns, additional ATS checks, a new template), pull requests are welcome.

For building your own skills from scratch, the official `skill-creator` skill from Anthropic is the best starting point: <https://github.com/anthropics/skills>.

## License

MIT — see [`LICENSE`](./LICENSE).

Individual skills may credit upstream projects (e.g. `resume-tailor` uses the Jake's Resume LaTeX template by Jake Gutierrez, also MIT). See each skill's own README for credits.
