# The AI Shelf Playbook
### Earning a slot in ChatGPT, Perplexity & Gemini answers for your online store

A 5-stage manual workflow. When a shopper asks an AI assistant what to buy, the answer holds three to five products — a shelf with five slots. This playbook measures how often your products make that shelf (your **Shelf Score**) and works the levers that get you on it.

**You need:** a Claude account, free access to ChatGPT / Perplexity / Gemini, a spreadsheet, your store URL.
**Time:** roughly 6–7 hours for the first pass (Stages 1–3), spread over a week; then about an hour weekly.
**How to use the prompts:** gray code blocks are copy-paste. `[Brackets]` are yours to fill.

---

## The one idea everything rests on

An AI assistant doesn't maintain rankings. For each question it pulls from sources it trusts, synthesizes, and names a handful of products. For any question, you land in one of three states:

- **Win** — recommended by name, often with a link. This is what converts.
- **Cameo** — name-dropped in passing ("other options include…"). Flattering, near-worthless.
- **Miss** — you don't appear. The shopper never learns you exist.

Every stage below exists to turn Misses into Cameos and Cameos into Wins — and to tell you which lever did it.

---

## Stage 1 — Map the demand
*Output: your Question Set — 100 realistic shopper questions. This is your measurement instrument; a sloppy one makes every later stage lie to you.*

Paste into Claude:

```
Act as a shopper-behavior researcher for an online store. Predict the
exact messages real customers send to AI assistants like ChatGPT when
shopping for products like mine — before they know my brand exists.

ABOUT THE STORE
- Store: [URL + one-line description]
- Hero products (up to 10 — best-sellers or highest margin):
  [name, price, one thing that sets each apart]
- Typical customer: [who, why they buy, usual budget]
- Main markets: [countries/currencies]

WHAT I NEED
100 shopper questions, spread evenly across my products (if I listed
fewer than 10, distribute to reach 100), covering four flavors:
1. BROWSING — category-level, brand-free ("comfortable shoes for
   standing all day under $120")
2. HEAD-TO-HEAD — brand vs brand, or "what's a cheaper alternative
   to [well-known competitor]"
3. TRUST CHECK — "is [product type/brand] worth the money",
   "does X fall apart after a year"
4. SITUATION — a specific person, moment, or constraint ("gift for a
   father-in-law who fishes", "carry-on bag for a 6'4" traveler")

GROUND RULES
- Write the way people talk to a chatbot: conversational, with budgets,
  sizes, locations, and frustrations mixed in.
- No SEO keyword strings. My brand may appear only in TRUST CHECK items.
- Vary length: some five words, some full sentences with backstory.
- Output a table: # | Product | Flavor | Question
- Then pick the 20 questions with the strongest buying intent and label
  them the "Hot 20" — those get re-checked weekly.
- Finally, repeat the full set as CSV so it pastes cleanly into a
  spreadsheet.
```

**Sanity pass (don't skip):** read all 100. Anything no human would type, send back: `"Questions #12, #40, #77 feel fake because [reason] — replace them."`

---

## Stage 2 — Audit the shelf
*Output: your baseline Shelf Score per platform.*

**Clean-data setup:**
- ChatGPT: stay logged in, but open a **Temporary Chat** for every question (kills memory and custom instructions, which contaminate results). Web search ON. Fresh Temporary Chat each time.
- Perplexity and Gemini: fresh session, one question per thread.
- Gemini often shows few or no citations — leave that cell blank rather than digging; ChatGPT and Perplexity carry Stage 3.

**Protocol:** all 100 questions on ChatGPT, plus the Hot 20 on Perplexity and Gemini. That's 140 runs, about 5–6 hours — split it across two or three evenings. All 100 on every platform is extra credit for later. Also worth it: run the Hot 20 twice on ChatGPT; answers wobble between runs, and knowing your wobble keeps Stage 5 honest.

**Speed trick that nearly halves the work:** paste each AI answer into Claude and have it assign the score and pull the top sources for you, instead of eyeballing every answer yourself.

**Log each run in your spreadsheet:**

| Column | Contents |
|---|---|
| Question # / text | from Stage 1 |
| Flavor | Browsing / Head-to-head / Trust check / Situation |
| Platform | ChatGPT / Perplexity / Gemini |
| Result | **2** = Win (recommended by name) · **1** = Cameo (passing mention) · **0** = Miss |
| Winners | brands that took a slot |
| Sources | top 3 sources the answer leaned on — link text is enough |

**Edge-case rulings** (decide once, apply always — inconsistent scoring rots the dataset):
- Your product recommended but linked through Amazon or another retailer → still a **Win (2)**.
- Your product *category* suggested without your brand → **Miss (0)**.
- A retailer roundup that happens to include you → **Cameo (1)** unless you're singled out.

**Shelf Score** = your points ÷ (2 × questions run), per platform.
Example: 100 ChatGPT questions, 4 Wins and 7 Cameos → (8 + 7) ÷ 200 = **7.5%**.

A near-zero start is normal and is actually good news: the questions are winnable and nobody in your niche has bothered yet.

---

## Stage 3 — Trace the losses
*Output: the supply lines feeding your category's answers, and the single biggest reason you're off the shelf.*

### 3a — Follow the supply lines

Paste into Claude with your audit data:

```
Below is an audit of 100 shopper questions run through ChatGPT,
Perplexity, and Gemini for my product category, with the winning brands
and cited sources logged per question.

[paste the Winners + Sources columns, or the whole sheet]

DO THIS
1. Group every cited source by kind: "best X" listicles, Reddit/forums,
   review platforms, YouTube, buying-guide blogs, marketplace pages,
   brand-owned pages, other.
2. Rank the kinds by how often they sat behind a WIN (not a cameo).
3. List the 10 individual sources that showed up most. These are the
   kingmakers in my category.
4. For each kingmaker, tell me exactly how to check by hand whether I
   appear on it (e.g., "open the article, Ctrl+F my brand"), and what a
   realistic route onto it looks like.
5. Flag any pattern differences between the three platforms.
```

**Then spend 15 minutes doing those manual checks on the top 10.** Your notes become an input for 3b. Chatbots borrow opinions from these sources — if you're absent there, on-site polish alone won't seat you on the shelf.

### 3b — Name the real problem

```
Diagnose why an online store keeps missing the shelf in AI assistant
answers. Be blunt and specific — no generic checklists.

EVIDENCE
- Store: [URL, category, price positioning]
- Shelf Score: [% per platform + which question flavors scored worst]
- Supply-line summary: [paste 3a output]
- Presence notes: [your manual checks: on the kingmakers or not?
  active anywhere? product content thin or rich?]
- Fix plays I have ready: Play 1 = product page rebuild, Play 2 =
  buying-guide content, Play 3 = off-site reputation, Play 4 =
  technical plumbing

DO THIS
1. Name my PRIMARY blocker — the single biggest reason I Miss or stall
   at Cameo. Choose one (or argue for another):
   a. Thin, interchangeable product content on my own site
   b. Absent from the third-party sources assistants lean on here
   c. One or two rivals own the head-to-head content for my best questions
   d. Technical: assistant crawlers can't reach or parse my site
   e. The products lack any difference an assistant could cite
2. Point to the evidence above that convicts this blocker.
3. Name the runner-up, and tell me explicitly what to IGNORE for 30 days.
4. Give a 30-day plan: max 5 actions, ordered by expected impact, each
   with an effort estimate and the Play that executes it.
```

If the verdict is (e) — nothing citable sets the product apart — that's a product problem, not a visibility problem, and it's cheaper to learn it now.

---

## Stage 4 — Earn the slot
*Four plays. Run what the diagnosis prescribes — not all four in week one.*

### Play 1 — Product page rebuild

```
Rebuild my product page for how AI assistants read and quote content.
Assistants recommend what they can make a confident, specific claim
about; vague copy is invisible copy.

INPUTS
- Current page copy: [paste]
- Questions from my Question Set this product should win: [paste 5–10]
- True specifics I can claim: [materials, measurements, test results,
  warranty, certifications, origin — verifiable facts only]

RULES
- Open with 2–3 sentences that directly answer the strongest-intent
  question, as if replying to the shopper.
- Include a spec table with real numbers — assistants quote numbers.
- Add a "Right for / wrong for" section; honest exclusions create the
  credibility machines echo.
- Add a short Q&A answering 4–5 of my Question Set questions naturally.
- Every claim specific and checkable. Swap "premium quality" for the
  fact that makes it premium. Invent nothing.
- Keep the brand voice: [describe or paste a sample]
```

Where it goes: straight into the product description field in your store admin — plain text with headings works; no dedicated Q&A app needed for a machine to read it.

### Play 2 — Buying-guide content

```
I keep losing these questions to rivals: [paste questions + who wins].

Write an honest buying guide / comparison piece for my store's blog
covering [the question cluster]. Rules:
- Compare for real, including where a rival is the better pick for some
  shoppers — one-sided comparisons never get cited.
- Use a comparison table with concrete attributes and numbers.
- Say plainly which shopper each option suits; my product wins its
  natural segment on merit.
- Direct answer at the top, detail below — written to be quotable by a
  machine assembling an answer.
```

### Play 3 — Off-site reputation

```
Using my kingmaker list [paste from 3a], build a 90-day off-site plan:
1. Review platforms and directories worth joining in my category, each
   with its concrete first step.
2. Reddit/forum communities where my Question Set questions get asked —
   and what a genuinely useful contribution looks like in each. Assume
   anything promotional gets deleted and burns the brand; I won't spam.
3. Blogs, publications, and YouTube channels producing "best [category]"
   pieces: draft short, non-generic pitch emails offering a review
   sample, for the top 5.
4. Order everything by (odds of success × weight of that source in my
   audit).
```

### Play 4 — Technical plumbing

One pass; most items are minute-long checks.

- [ ] **robots.txt** admits `OAI-SearchBot` (feeds ChatGPT's live search) and `PerplexityBot`. `GPTBot` is a separate question (model training) — blocking it doesn't change ChatGPT search results, but know which is which. *Shopify:* the auto-generated robots.txt blocks none of these by default; you only act if a custom `robots.txt.liquid` was added. Check at `yourstore.com/robots.txt`.
- [ ] **Structured product data** (schema.org `Product`): price, availability, ratings, GTIN where you have it. Most store themes emit the basics — verify with Google's Rich Results Test rather than assuming.
- [ ] **Descriptions that exist nowhere else** — manufacturer copy pasted across forty retailers gives a machine zero reason to cite *you*.
- [ ] **Shipping, returns, pricing in crawlable text**, not only images or popups — assistants increasingly answer "does X deliver to Germany."
- [ ] **An About page a machine can believe**: who you are, where, since when. Legitimacy signals count.
- [ ] Product pages within ~2 clicks of home; nothing critical rendered only after user interaction.

---

## Stage 5 — Keep score
*Output: proof it's working — in orders, not appearances.*

**Rhythm:** Hot 20 on ChatGPT plus one other platform every Monday (~60–90 min). Full 100-question audit monthly.

**Follow the money.** Shopify: Analytics → Reports → Sessions by referrer — look for `chatgpt.com` and `perplexity.ai`. GA4: Reports → Acquisition → Traffic acquisition, search the source column. Watch sessions and conversion rate. Volumes start small, and Gemini leaves little identifiable referral trail — read it as a trend line, not a dashboard.

Weekly review prompt:

```
Here are my shelf-tracking results for the past two weeks, plus the
plan actions I shipped:

[paste: this week's results vs last, actions completed, and AI-referred
sessions/orders from analytics]

DO THIS
1. What moved, what didn't? Separate signal from wobble — single-question
   flips mean little; look for shifts across question clusters.
2. Which shipped actions most plausibly explain any movement?
3. Am I converting Cameos into Wins anywhere? What separates questions
   where I Win from those where I only get a Cameo?
4. Set next week's plan: max 3 actions.
5. Say it plainly if 4+ weeks of work shows nothing — that means the
   Stage 3 diagnosis was wrong and I should re-run it with fresh data.
```

---

## What to expect, honestly

- The first two weeks are measurement, not growth. The baseline usually stings.
- On-site work (Plays 1 and 4) can register in 2–6 weeks. Off-site reputation (Play 3) runs slower — one to three months — but it's what produces Wins, because it's what the assistants actually lean on.
- Answers wobble between runs. Judge trends across the Hot 20, never single questions.
- This channel is young. Nobody has it solved — which is exactly why the store that measures holds an edge over the majority that never will.

*If something here works — or breaks — say so. Playbooks improve on reps, not theory.*
