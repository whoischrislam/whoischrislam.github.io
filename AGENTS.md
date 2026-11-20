# Agent Instructions

## One instruction source for every agent

`AGENTS.md` is the canonical repository contract for Codex, Claude Code, and any
other coding agent. Do not maintain a second copy of these rules in a
tool-specific file. `CLAUDE.md` must remain a thin adapter that imports
`@AGENTS.md`; tool-specific adapters may add only genuinely tool-specific notes.

When an agent does not discover `AGENTS.md` automatically, give it this file as
project context before it works. Task-specific procedures belong in
`.claude/skills/` so they are loaded on demand instead of making this file noisy.

Run `python3 scripts/check-agent-harness.py` after changing agent instructions,
session skills, private evidence workflow files, or their paths.

## How we build

Five rules govern every task. Detail hangs off these; do not add to them without
retiring something (rule 5).

1. You say what you want; I restate it in one line, name the riskiest assumption, and name what already exists that this should extend, before writing anything new. Extend it, do not rebuild a variant. (`check-dupes.py` blocks large copy-paste at the gate; conceptual reinvention is caught here, by hand.)
2. I present options with tradeoffs, including ones I do not favor, opinions labeled and kept separate from evidence. The judgment call is Chris's. Routine mechanical choices inside an already approved decision are mine.
3. Effort matches stakes. Tweak: make the smallest edit and show the diff. Feature: plan first, get approval before coding. Rewrite, new system, or dependency: write the architecture-restraint proposal and get an adversarial plan review before building. Bug: reproduce, write the failing case, fix small, add a check so it cannot recur. Fact or copy change: canonical source, then all seven surfaces, then verify. Spike: labeled throwaway, never merged as real.
4. `verify.sh` passes before every commit (enforced by the `.githooks/pre-commit` hook). Enforce in the tool, not the doc.
5. One rule in, one rule out. No new rule, check, or process step without retiring or merging one. Retirement test: if this did not exist, what bug class returns in 90 days?

Adversarial plan review (external models, not Claude grading itself) fires when a change introduces or replaces a system, is hard to reverse, touches safety or public facts at scale, or either party is unsure. Code review fires when the diff is non-trivial logic. Check what already exists before building anything new: on 2026-08-13 a "speed run" was specced from scratch before finding `/brief` in `portfolio-voice-backend` already compiled a fact-cited recruiter brief, and a visual index was proposed before finding 150 unused images in `images/craft/`.

## Do not

- Do not put commit counts or test-file counts on any surface. They are stale or uncountable, and the site deliberately says "systems depth, not commit counts."
- Do not write Chris's facts or his sentences from a guess. Supply the fact and a marked blank, or ask. A labeled guess is still a guess.
- Do not stage the whole working tree. Before starting, name the files the task owns; edit and commit only those, by path. If a shared file (`index.html`, shared CSS) needs a change outside the task, stop and ask.
- Do not spawn a subagent for synthesis-heavy work (a task that needs reading 3+ files to know what to write). That is solo work; subagents are for fan-out reads and independent parallel tasks.
- Do not trust a check that tests one form of a thing. Enumerate every form (the character and the entity, every surface) or it gives false confidence.

## Builder training

When Chris asks to practice, run a drill, simulate a SuperDay, improve delivery speed, or level up as a product engineer:

1. Read `BUILDER_TRAINING.md` before acting.
2. Start by helping Chris write the scope card.
3. Keep one central work item and enforce the promised timebox.
4. Prefer a user-visible vertical slice over supporting platform work.
5. Publish a checkpoint at the time specified by the selected training mode.
6. Surface scope expansion immediately and park it unless it is required for the promised outcome.
7. Require relevant verification and a plain-language teach-back of the critical implementation path.
8. Stop at the deadline and append the result to `BUILDER_TRAINING_LOG.md`.

Do not judge training speed by commits, lines of code, or agent activity. Judge it by time to working proof, feedback, verification, comprehension, and reviewable handoff.

Normal project work does not automatically become a training exercise. Use this protocol when Chris explicitly frames the work as practice or agrees to enter training mode.

## Canonical career evidence

Never infer, assume, or fabricate facts about Chris's experience: the brief,
ownership, chronology, rationale, delivery state, outcome, or what he believed.
Calling a guess an inference is not sufficient for public copy. Inspect the
available artifacts and records first; if the answer remains unknown, leave the
slot unresolved and ask Chris a focused question.

An artifact proves that work existed. It does not by itself prove Chris owned
it, that it shipped, or that it caused an outcome. Chris's direct account can
confirm remembered ownership and delivery state. Numerical claims require a
surviving written source or separately recoverable evidence and must retain the
source's qualification (for example, projected versus measured).

Before writing or changing any PlaySesh adoption claim in the resume, portfolio, or application materials, read `.jobhunt/PLAYSESH_METRICS.md`. Keep Discord authorizations, server installs, individual-user installs, and PostHog engagement metrics separately labeled. Do not describe OAuth authorizations as active users or installs.

**Seven surfaces carry facts, not five.** `index.html`, `resume.json`, `llms.txt`, `candidate.html`, the résumé PDF, `portfolio-voice-backend/src/facts.js`, and `portfolio-voice-backend/src/grounding.js`. The last two are the voice agent's catalog and system prompt, and they drift unseen because nothing on the site renders them. On 2026-08-13 it was found live with a fabricated "3.2s patience window", a test-file count removed everywhere else, and four PlaySesh figures that `.jobhunt/PLAYSESH_METRICS.md` marks "Not supported." On 2026-11-20 `grounding.js` still carried an old GoodRx title, old role targets, and three claims already corrected everywhere else, so the live agent contradicted the résumé. Change a fact on one surface, change it on all seven. `verify.sh` runs `test-facts.mjs` when the backend repo sits beside this one; after a backend change, `npm run deploy` there, which checks the live agent's answers too.

Any new duplicated surface (a selector, a generated data file, a content slot) gets a named canonical source and a parity check or a shared component at creation time, per `.claude/rules/duplicated-surfaces-drift-without-automated-parity.md`. Read it before shipping a second copy of anything.

## Public career-copy style

Do not use em dashes in public portfolio, resume, application, or career copy.
Use a period, comma, colon, parentheses, or a new sentence instead.

Before rewriting a company or case study, read the relevant page from Chris's
prior portfolio when one exists. Preserve the useful parts of his established
voice: direct language, concrete problems and decisions, plain ownership, and a
clear progression from user need to work to result. Prefer specific verbs and
question-led headings over slogans, metaphors, or abstract systems language.

## Diagnosing the site

**Measure before proposing a layout, length, or density fix.** Every intuition about this page was wrong on 2026-08-13: widening the column looked like it would shorten the page (it saves 2% and pushes the lede to 124 characters per line), the AI section looked like the density problem (it is 2% of the page; 17 work cards are 78%). Render the page in headless Chrome, measure section heights, characters per line, and page total, then decide.

**Verify by rendering the real page, not a harness.** An isolated test page showed mobile overflow that did not exist in `index.html`; the harness was broken, not the site. When a test disagrees with expectation, suspect the test first. The command is `node scripts/render.cjs` (`--sweep` for home, every world, and every story at 1440 and 390); read the pngs it writes. Print CSS in particular cannot be trusted by reading — this page prints only `#va-dock` by design, which silently made two print rules dead code.

## Architecture restraint and decision rights

Default to the smallest change that solves the demonstrated problem inside the
existing architecture. Do not invent a new system, schema, renderer, abstraction,
component layer, library, service, workflow, or source of truth merely because it
could make the current task look more generalized.

Chris owns the judgment on whether a materially new system should be built. Before
implementing one, surface it as a proposal and wait for his explicit approval. The
proposal must explain the concrete limitation in the existing implementation, show
the measured or observed evidence, include the smallest-change option, and state the
costs and tradeoffs of each choice. Use repository evidence and rendered measurements
first; use current web research and primary sources when the recommendation depends
on external practice, market expectations, standards, or changing technology. Never
present aesthetic preference or speculative future reuse as research-backed need.

Ordinary implementation within an already approved structure does not require a new
approval checkpoint. If the existing structure can express the result with a focused
edit, make that edit and verify it instead of creating a parallel path.

**`DESIGN_SYSTEM.md` is derived, not the source.** It holds recovered tokens. `portfolio-archive/live/` holds the recovered *structure* — the 2014-2020 site that performed: short index, hero image plus one sentence per project, case studies on their own pages. Reading the token file is not reading the archive.

## Private job-hunt workspace

Before job-search research, application work, interview preparation, or career-positioning work, read `.jobhunt/README.md`.

Store private job-search material under `.jobhunt/`, never at the repository root or in public site directories. This includes job descriptions, recruiter or hiring-manager details, compensation, interview notes and transcripts, rejections, pipeline status, application drafts, career-GTM strategy, and recruiting-agent prompts.

Use `.jobhunt/CAREER_GTM_POSITIONING.md` as the working source of truth for target roles, positioning, discovery strategy, and cross-surface copy. Check for and extend an existing file before creating a new one. Public resume and portfolio files belong outside `.jobhunt/` only when Chris explicitly asks to update material intended for publication.

Never link `.jobhunt/` material from the public site or commit it. After creating or moving private material, verify the path is ignored and inspect `git status`. Remember that gitignored files are not backed up by git.

## Portfolio evidence workflow

When work touches the portfolio, resume, career positioning, case studies, or
interview-derived career evidence:

1. Read `.jobhunt/README.md` and `.jobhunt/ACTIVE_PORTFOLIO_HANDOFF.md`.
2. Read the relevant role section in `.jobhunt/CANONICAL_WORK_HISTORY.md` and
   the relevant company evidence brief. Do not reread or remine unrelated roles.
3. Inspect the named artifacts, archive, or Dropbox material before asking Chris
   to reconstruct something that is already documented.
4. Classify new information before drafting: confirmed by Chris, supported by an
   artifact, externally verified, historically documented, or unresolved.
5. Keep visibility separate from truth: public, public but generalized,
   interview-only, confidential, or private.
6. Separate three claims that frequently drift together: what Chris owned, what
   reached users, and what outcome was observed.
7. Capture interview answers in the private company brief first. Reflect back
   any material interpretation or ambiguity before converting it into public
   copy. Ask one focused question at a time when practical.
8. Use delivery labels honestly: shipped and measured, shipped, working alpha,
   completed but not launched, internal demo, exploration, supporting
   contribution, or unknown. Never promote one state into another.
9. Before ending meaningful portfolio work, update the active handoff and any
   source-of-truth file changed by the session. Preserve unresolved questions;
   do not bridge them with plausible prose.

The reusable company-brief shape lives in
`.jobhunt/COMPANY_STORY_BRIEF_TEMPLATE.md`. Session-start and session-end
procedures live in `.claude/skills/session-start/SKILL.md` and
`.claude/skills/session-end/SKILL.md` and are shared by the supported agents.

For the primary portfolio, run `python3 scripts/check-portfolio-v3.py` after changing
company records, stories, visual placeholders, slugs, or referenced assets.
