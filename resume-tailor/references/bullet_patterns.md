# Bullet Patterns Reference

Read this whenever bullets need to be drafted or rewritten — it's the substantive "good resume writing" reference for this skill. The goal is bullets that are specific, scannable, and keyword-rich without being dishonest.

The guidelines below are ordered roughly by impact on interview rate. Apply each one as a pass over every bullet. After all passes, the bullet should pass the "So what?" test in the final section.

---

## 1. Lead with a strong action verb (no passive openers)

Every bullet starts with a past-tense action verb. No "responsible for," "duties included," "tasked with," "in charge of," "worked on," "helped with," "assisted with," "was part of." These are passive, generic, and ATS parsers treat them as noise — they describe what *anyone* in the seat would have done, not what *you* accomplished.

If you're tempted to write "responsible for X," rewrite it as the verb that describes how you actually did X.

### Examples

❌ **Bad:** Responsible for the company's social media presence and posting content.
✅ **Good:** Grew Instagram following from 2k to 18k in 9 months by launching a weekly behind-the-scenes series and shifting posting cadence to peak engagement windows.

❌ **Bad:** Worked on the backend team helping to improve performance.
✅ **Good:** Cut p95 API response time from 1.2s to 340ms by rewriting the N+1 query patterns in the orders service and introducing a Postgres read replica.

❌ **Bad:** Helped with onboarding new engineers.
✅ **Good:** Onboarded 6 new engineers to the platform team, authoring a runbook that cut their time-to-first-PR from 3 weeks to 5 days.

### Action verb register (match the role's seniority)

- **IC / early-career:** built, developed, implemented, wrote, shipped, designed, tested, analyzed, integrated, automated, debugged, refactored, researched, deployed, configured
- **Senior IC:** architected, led, drove, owned, established, scaled, optimized, reduced, migrated, mentored, influenced, spearheaded, streamlined
- **Staff / principal / management:** strategized, defined, partnered, aligned, unblocked, evangelized, chartered, grew, hired, coached, roadmapped, orchestrated, championed

### Verbs by skill type (pick the most precise one)

- **Achievement / impact:** accelerated, exceeded, generated, maximized, propelled, secured, slashed, surpassed, tripled, doubled
- **Leadership / management:** championed, cultivated, delegated, directed, mentored, orchestrated, spearheaded, supervised, hired, coached
- **Technical / engineering:** architected, automated, built, configured, debugged, deployed, engineered, integrated, optimized, refactored, shipped
- **Research / analysis:** analyzed, assessed, audited, diagnosed, evaluated, forecasted, investigated, modeled, quantified, synthesized
- **Communication / stakeholder:** advocated, articulated, authored, briefed, facilitated, mediated, negotiated, persuaded, presented
- **Creative / design:** brainstormed, composed, conceptualized, customized, designed, devised, illustrated, redesigned, visualized

### Variety rule

Don't open three consecutive bullets with the same verb. If you've already used "Built," reach for "Designed," "Shipped," "Engineered," or "Implemented" for the next one. Repeated verbs make the resume look templated and thin.

---

## 2. Show impact, not duties

Duties are what *anyone* in the role would have done — they belong in a job description, not on a resume. Impact is what *you* specifically caused: an outcome, a change, a number that moved.

Test: if your bullet could be lifted verbatim from the original job posting, it's a duty bullet. Rewrite it.

### Examples

❌ **Bad (duty):** Managed social media accounts for the brand.
✅ **Good (impact):** Grew Instagram engagement 40% in 6 months by introducing a content calendar and shifting tone from corporate to conversational, generating 12 inbound partnership inquiries.

❌ **Bad (duty):** Wrote unit tests for the payments service.
✅ **Good (impact):** Raised payments-service test coverage from 34% to 81% over one quarter, catching 4 production-severity regressions in CI before release.

❌ **Bad (duty):** Conducted user interviews and reported findings.
✅ **Good (impact):** Ran 22 user interviews that surfaced a checkout-abandonment cause the team had missed for 3 quarters; resulting fix recovered $400k/yr in lost conversions.

A useful framing: every bullet should answer the implicit recruiter question, "OK, and what happened because of that?"

---

## 3. Quantify outcomes wherever honest

Numbers anchor claims. They make scope concrete and let recruiters compare you to other candidates. Aim for at least one quantified bullet per role, ideally more.

Things you can quantify:
- **Magnitude** — users, revenue, requests/day, team size, budget
- **Change** — % improvement, before-vs-after, baseline-vs-result
- **Time** — duration, frequency, time-to-X reductions
- **Scope** — number of teams, services, regions, products

### Examples

❌ **Weak:** Improved the deployment pipeline.
✅ **Strong:** Cut deploy time from 45 minutes to 6 minutes by parallelising the test suite across 8 shards in GitHub Actions, eliminating weekly Friday rollbacks.

❌ **Weak:** Reduced cloud costs.
✅ **Strong:** Reduced AWS spend 28% ($240k/yr) by right-sizing 60+ EC2 instances and migrating 12 batch jobs to Spot.

❌ **Weak:** Trained the team on the new tool.
✅ **Strong:** Trained 14 engineers across 3 squads on the new observability stack via 4 workshops, achieving 100% adoption within one sprint.

### When you genuinely don't have numbers

Don't fabricate. You have four honest options:

1. **Ask the user** — "You mentioned the pricing service. Any sense of users affected, latency change, or error-rate change?" Often the brain dump just left it out.
2. **Quantify scope instead of outcome** — "Built the pricing service powering quotes for all enterprise customers."
3. **Quantify effort honestly** — "Led a 4-person team over 6 months to deliver X."
4. **Narrate qualitative impact** — for soft-skill or culture work that genuinely doesn't have a number, describe the named outcome: "Recognised as a key culture carrier; team engagement scores ranked top-three across the org."

A resume that's *only* numbers is also bad — it reads as a wall of stats. Mix in a couple of qualitative-impact bullets where the work was real but unmeasured.

**Never invent a number.** A confident-sounding "improved performance by 40%" with no basis is the single fastest way to get caught in an interview.

---

## 4. Be specific, not vague

Vague bullets sound like everyone else's. Specifics — named technologies, exact scope, the particular problem you solved — make the bullet uniquely yours.

### Examples

❌ **Vague:** Worked on a big project for the data team.
✅ **Specific:** Designed and shipped a Kafka-based event pipeline ingesting 40M events/day, replacing a cron-batch system and reducing data freshness from 6 hours to 45 seconds.

❌ **Vague:** Used various AWS services.
✅ **Specific:** Built serverless image-processing on AWS Lambda + S3 + SQS, handling 2M uploads/month at <$80/month total.

❌ **Vague:** Improved the user experience.
✅ **Specific:** Rebuilt the checkout flow in React and TypeScript, cutting drop-off 18% and reducing bundle size 230KB through code-splitting.

Rule of thumb: if you could swap your bullet onto someone else's resume without changing a word, it's not specific enough.

---

## 5. Mirror JD terminology (without lying)

ATS keyword matchers are fuzzy but not telepathic. If the JD says "Kubernetes" and your brain dump says "k8s," write Kubernetes. If the JD says "stakeholder management" and your dump describes the same activity as "talking to other teams," rephrase to "stakeholder management."

### Examples

JD says: *"Experience with CI/CD and infrastructure-as-code."*

❌ **Misses keywords:** Set up automated builds and managed cloud config in code.
✅ **Mirrors JD:** Built CI/CD pipelines in GitHub Actions and managed AWS infrastructure-as-code with Terraform across 3 environments.

JD says: *"Cross-functional collaboration with product and design."*

❌ **Misses keywords:** Talked to PMs and designers regularly to ship features.
✅ **Mirrors JD:** Partnered cross-functionally with product and design across 5 quarters to ship 11 features, including the v2 onboarding flow that lifted activation 17%.

**Important:** mirroring is rephrasing what the brain dump *already* describes. Never claim a skill or technology that isn't there. If a JD must-have is genuinely missing from the brain dump, flag it to the user at the end — don't fabricate it in.

---

## 6. Put the most important keyword in the first half of the bullet

Recruiters scan resumes in 6–10 seconds. ATS parsers tokenize left-to-right and some weight earlier words more heavily. Either way: front-load the keyword that matters most for this JD.

### Examples

❌ **Buried keyword:** Reduced API latency from 800ms to 90ms using Redis caching layer and query optimization.
✅ **Front-loaded:** Built a Redis caching layer and query-optimization pass that cut API p95 latency from 800ms to 90ms.

❌ **Buried:** Cut customer support ticket volume by 30% by implementing a crash reporter to identify the top three crash causes.
✅ **Front-loaded:** Implemented a crash reporter that identified the top 3 crash causes; fixes cut customer-support tickets 30%.

(Same facts, different word order. The second version surfaces the technology the JD is searching for.)

---

## 7. Keep bullets to 1–2 lines (≈15–25 words)

Longer than 2 lines: the bullet is doing two jobs — split it. Shorter than ~8 words: it's a fragment — drop it or add the method/outcome.

### Examples

❌ **Too long (3+ lines):** Designed and implemented a comprehensive event-driven pipeline using Apache Kafka and AWS Kinesis to ingest, transform, and deliver event data from 14 upstream microservices to the data lake, supporting downstream analytics teams who use the data for dashboards, ML model training, and ad-hoc analysis, while also handling backfills and replays.

✅ **Split into two:**
- Designed a Kafka + Kinesis event pipeline ingesting from 14 microservices into the data lake; supported downstream analytics for ML training and BI dashboards.
- Added backfill and replay tooling that cut historical-data recovery from 2 days to 4 hours.

❌ **Too short (fragment):** Did testing.
✅ **Filled out:** Wrote 200+ pytest cases for the auth service, raising coverage from 41% to 88% and catching 3 pre-prod regressions.

---

## 8. Use sentence fragments, not full sentences

Skip "I" — every bullet has an implied "I." Starting with the verb is faster to scan and saves space.

### Examples

❌ **Full sentence:** I led a team of 5 engineers and we shipped the new billing system.
✅ **Fragment:** Led a 5-engineer team to ship the new billing system, replacing a legacy Stripe integration and supporting 3 new pricing tiers.

❌ **Full sentence:** I was the person who designed our microservices architecture.
✅ **Fragment:** Designed the microservices architecture (12 services, gRPC + Protobuf) that replaced a Rails monolith.

---

## 9. Show the "I," not the "we"

Recruiters need to know what *you* did. Pure "we" bullets erase your contribution. If you did it as part of a team, name the team scope, then claim your specific contribution.

### Examples

❌ **All "we":** Built a new recommendation system that improved click-through.
✅ **Your contribution clear:** Owned the candidate-generation layer of a new recommendation system (3-person team), shipping the embedding-retrieval pipeline that lifted click-through 11%.

❌ **All "we":** Migrated our infrastructure to Kubernetes.
✅ **Your contribution clear:** Led the EKS migration of 12 of our 40 services, including the 2 highest-traffic ones, with zero downtime over an 8-week rollout.

---

## 10. Apply the "So what?" test

After every bullet, ask "So what? Why does the reader care?" If you can't answer in one sentence, the bullet is missing impact, scope, or specificity.

### Walked-through example

Draft: *Built a dashboard for the team.*

So what? *Which team? What dashboard? What changed because of it?*

Pass 1: *Built a dashboard for the on-call team to track service health.*

So what? *What did it improve? How many people use it? What's the alternative they had before?*

Pass 2: *Built a Grafana on-call dashboard consolidating 12 service-health signals; adopted by all 4 platform teams and cut average incident-triage time from 18 to 6 minutes.*

That's a shippable bullet.

---

## 11. Bullet count per role

- **3–5 bullets** for the most recent / most relevant role
- **2–3 bullets** for older or less-relevant roles
- More than 5 starts to clutter the page; fewer than 2 looks like the role didn't matter (ask if it should be there at all)

Recent and relevant roles deserve the depth. A 12-year-old internship gets one line, not four.

---

## 12. Skills section — not a dumping ground

The skills section should be the **intersection** of what the brain dump honestly supports and what the JD asks for. If the JD doesn't mention COBOL and the candidate knows it, leave it out for *this* application.

- Group by category (Languages, Frameworks, Cloud/DevOps, Data, etc.)
- Use the same category labels the JD uses where possible
- Order within a category by JD importance
- Drop generic items ("Microsoft Word," "email") unless the JD explicitly asks
- Drop categories that don't apply rather than padding

---

## 13. Worked examples by domain

Reference these when stuck on a particular type of role.

### Backend engineering
*Designed and shipped a Kafka-based event pipeline ingesting 40M events/day, replacing a cron-batch system and reducing data freshness from 6 hours to 45 seconds.*

Why it works: specific tech (Kafka), specific scope (40M/day), specific before/after (6h → 45s), active verb.

### Frontend engineering
*Rebuilt the checkout flow in React and TypeScript, cutting conversion drop-off 18% and reducing bundle size 230KB through code-splitting.*

Why: two outcomes, two tech keywords, active verb.

### Data / ML
*Trained and deployed a gradient-boosted churn model (XGBoost) that improved precision-at-10% by 12 points over the legacy logistic baseline; serves 3M daily predictions via a FastAPI microservice.*

Why: names the algorithm and serving stack — both likely JD keywords.

### Platform / DevOps
*Migrated 40+ services from EC2 to Kubernetes (EKS), introducing Helm charts, GitOps with ArgoCD, and horizontal autoscaling; cut on-call pages 60%.*

Why: multiple named technologies, clear outcome.

### Product / stakeholder-heavy
*Partnered with 3 eng teams and design to define the v2 onboarding roadmap; shipped 6 experiments in 2 quarters, growing activation 34% → 51%.*

Why: shows scope (3 teams), cadence (6 experiments / 2 quarters), measurable outcome.

### Marketing / growth
*Launched a 4-channel paid acquisition program (Google, Meta, LinkedIn, podcast); drove 1,800 SQLs in Q1 at 22% below target CAC.*

Why: specific channels, measurable scope, clear outcome.

### Operations / project management
*Orchestrated a 6-month ERP migration across 4 business units (90+ stakeholders), delivered 3 weeks ahead of schedule and 8% under budget.*

Why: scope (4 BUs, 90+ people), two outcome dimensions (time, money).

---

## 14. The "one weird trick" tier list

- **Mirroring JD terminology:** works, do it.
- **Including acronym AND expansion ("Kubernetes (K8s)"):** works for the top 2–3 ambiguous terms. Don't do every one.
- **Naming specific tools ("AWS Lambda" not just "AWS"):** works, do it when honest.
- **A "Core Competencies" / keyword block at the top:** works for ATS but looks keyword-stuffed to humans. Use sparingly, and only if the skill section alone misses important JD keywords.
- **Putting keywords in white text at the bottom:** doesn't work anymore, and modern ATSes flag it.
- **Repeating the same keyword 10x:** modern ATSes penalise it. Use the keyword 2–3 times, in context.

---

## Final pass: the bullet-quality checklist

For every bullet, before shipping, confirm:

1. ☐ Starts with a strong, specific action verb (not "responsible for" / "worked on" / "helped")
2. ☐ Describes what you accomplished, not what was on the job description
3. ☐ Has a quantified outcome OR a clear qualitative impact ("So what?" answered)
4. ☐ Names specific tech / methods / scope where relevant
5. ☐ Mirrors JD terminology where the brain dump supports it
6. ☐ Most important keyword sits in the first half of the bullet
7. ☐ 15–25 words, one to two lines
8. ☐ Sentence fragment, no "I"
9. ☐ Verb is not repeated from the previous two bullets
10. ☐ Nothing in it is fabricated

If a bullet fails 3 or more checks, rewrite from scratch — patching rarely produces a strong bullet.
