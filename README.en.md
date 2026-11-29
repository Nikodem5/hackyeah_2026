# Splot (English overview)

*Polish version: [README.md](README.md). The app and the in-repo docs are in Polish, because its users are; this page explains the project for English-speaking readers.*

**Splot** ("weave" in Polish) helps people in southern Poland find a **proven social innovation** for a problem they describe in their own words. A daughter caring for a mother with dementia, a social worker in a village welfare office, or a mayor of a small municipality types the situation in plain Polish. An AI assistant asks a few short questions and then shows up to five solutions that already work in the region, each with a reason why it fits and free materials to copy it.

It was built by a team of six at **HackYeah 2026** (Kraków, October 2026), where it won **2nd place in its category**, for **ROPS Kraków**, the regional social policy centre of Małopolska. Video demo: [youtu.be/W2gabERpP3E](https://youtu.be/W2gabERpP3E).

## The need behind it

ROPS Kraków runs a **Social Innovation Library**: 115 solutions that were developed and tested in the region and published so others can reuse them. Examples:

- QR-code patches on clothing, so that a stranger can help an older person with dementia who got lost;
- portable modular bathrooms for people living in flats without one;
- voice navigation for blind people;
- a rural programme that helps people out of homelessness.

Most come with a downloadable toolkit under CC BY 4.0.

The problem is the last mile. The library is organised the way the institution sees it (categories such as "For seniors"). The people who could use it think in problems instead: "Mum keeps forgetting whether she took her pills, and she won't move to a care home." They are a worried family member, a busy social worker, or a small municipality. Browsing 115 entries by category is a lot to ask of them, and keyword search fails when the words in their story aren't the words in the description. So proven solutions risk being reused less than they could be.

Splot's premise: **let people describe the problem, not pick a category**, and do the matching for them. Then connect them to the people behind the solution and to ROPS.

## What a session looks like

> *"Mama ma początki demencji. Dzwoni do mnie po 10 razy dziennie, bo nie pamięta, czy brała leki, gdzie są klucze i kiedy będzie obiad…"*
> ("Mum has early dementia. She calls me ten times a day because she can't remember whether she took her pills, where her keys are, when lunch is…")

The assistant asks, for example, whether she lives alone and what worries the user most besides memory, offering clickable answers. It then summarises the problem for confirmation and shows the results. Here those were *QR codes to help seniors* as the main match, plus a smart pill organiser and a memory-training board. Each result comes with an explanation written for this user, the toolkit, the source page, and a way to contact ROPS.

## What's in the app

| Module | What it does |
|---|---|
| Innovation finder (`/`) | The AI chat above. It recognises the user's role (resident, social worker, partner such as a municipality or NGO), asks short questions, and shows up to 5 innovations with reasons and local statistics. |
| Knowledge base (`/zasobnik`) | All 115 innovations plus ROPS reports and publications, searchable by keyword and by meaning (semantic search over document contents). |
| Idea creator (`/kreator`) | Turns a new idea into a structured one-pager with AI help, and shows similar existing innovations and open funding calls. |
| Innovation tester | Feedback from institutions that are piloting an innovation, and the strength of evidence. |
| Contact with ROPS (`/wspolpraca`) | Report a need without an account (a private link to the conversation), mentors, a partnership exchange. |
| ROPS staff panel (`/admin`) | An inbox of requests with AI-drafted replies that a staff member approves; it also includes a needs radar and moderation. |
| Implementation card | A step-by-step adoption plan (steps, costs, risks) tailored to the type of institution, printable. |

Accessibility is built in: high-contrast theme, larger text, read-aloud, "say it more simply" rewriting, voice input, and full keyboard use. An automated axe audit found 0 violations on every page.

## How the AI part works

- **Tool-driven chat.** The model drives the conversation through tools: `set_role`, `update_problem`, `ask_question` (with answer options), `propose_summary`, `search`, `show_results` and `gmina_stats` (municipal statistics). The UI renders each tool call (a question with buttons, a summary to confirm, result cards), so the model never has to produce layout.
- **Grounded results.** A compact catalogue of all 115 innovations is in the system prompt. The model picks candidates and loads their full cards with `search`. `show_results` only accepts slugs that exist in the library, so it cannot invent a solution.
- **Built for the prompt cache.** The task description and catalogue (~47k tokens on DeepSeek, ~57k on Kimi) form a fixed prefix that never changes between calls. About 95–97% of input tokens are served from the provider's cache, which makes a full conversation cost about one cent on DeepSeek. A test keeps the prefix stable.
- **Provider-agnostic.** All model access goes through one adapter (`backend/app/services/llm.py`) on the OpenAI Responses API with per-provider profiles. Switching between DeepSeek, OpenAI and Kimi is configuration only.
- **Measured, not assumed.** A 36-case test set of realistic requests in Polish (35 with an expected best match, 1 where the right answer is "nothing fits") is run against the live model. The script reports top-1/3/5 accuracy; the backend logs report tokens and cache usage per call.
- **Human in the loop where it matters.** In the staff panel the AI only drafts. Replies and publications are sent by a person.
- **Privacy.** Chat conversations are not stored, and users are told the text goes to an external model provider. Only anonymous needs are saved (role and which innovations were shown).

## This fork: Kimi K3.1 Pro support and a same-day comparison

Branch [`kimi-k3`](https://github.com/Nikodem5/hackyeah_2026/tree/kimi-k3) adds:

- a `kimi` provider profile;
- cache-write and reasoning tokens in the per-call log;
- `backend/scripts/cost_from_logs.py`, which prices a run from the backend logs.

Switching Splot to Kimi takes four lines in `.env`:

```env
LLM_PROVIDER=kimi
LLM_BASE_URL=https://api.moonshot.ai/v1
LLM_MODEL=kimi-k3.1-pro
LLM_REASONING_EFFORT=low
```

Results from one run per model, the same day (29 Nov 2026), on the same 36 cases:

| | Kimi K3.1 Pro | DeepSeek Flash |
|---|---|---|
| Best match ranked 1st | 31/35 | 31/35 |
| Best match in top 3 | 34/35 | 35/35 |
| "Nothing fits" case handled | 1/1 | 1/1 |
| Errors | 0 | 0 |
| Results shown per case (avg) | 2.5 | 4.3 |
| Input served from cache | 97% | 95% |
| Cost per case | $0.044 | $0.0024 off-peak / $0.0047 peak |

Both models missed the top spot on the same four cases. Kimi returns shorter shortlists, which the top-3 metric doesn't reward. It is also clearly more expensive per case, partly because the same Polish prompt comes to about 20% more tokens with its tokenizer. One run on 36 cases is a small sample, so these are numbers, not a verdict. The full write-up, with per-case differences, a full UI conversation per model, what broke and how to reproduce it, is in **[KIMI_BENCHMARK.md](KIMI_BENCHMARK.md)**.

## Running it

Requires Docker.

```bash
cp .env.example .env    # set POSTGRES_PASSWORD, ADMIN_TOKEN and LLM_API_KEY (+ provider lines above for Kimi)
docker compose up --build
```

The app is at http://localhost:8080 and the ROPS panel at http://localhost:8080/admin. The first start downloads the local semantic-search model (~220 MB). Without an API key everything except the chat works. Optional demo data and more details are in [README.md](README.md) under "Uruchomienie u siebie". Run the evaluation from `backend/` with `python scripts/eval_matchmaking.py`.

## Team and credits

Splot is a team project; the original repository is [prbartosh/hackyeah_2026](https://github.com/prbartosh/hackyeah_2026). The LLM adapter, the chat service, semantic search and the evaluation script were written by teammates, and the test set was written by the team.

My part (Nikodem Marcinkiewicz):

- services for the partnership exchange, mentors and two-way request threads, with async tests;
- questions to ROPS and the open-data export;
- the staff panel UI and the guided demo tour;
- the nginx configuration;
- measuring the LLM cost and prompt-cache hit rate, and running the evaluation;
- the pitch at the hackathon.

In this fork I added the Kimi provider and the cost tooling, and ran the comparison above.

## Data and licences

- **Innovations:** the 115 innovations come from the [ROPS Kraków Social Innovation Library](https://rops.krakow.pl/innowacje-spoleczne/biblioteka-innowacji-spolecznych/kategorie) (CC BY 4.0, with source and licence shown on every card).
- **Other material:** reports, publications and indicators come from ROPS Kraków and its Social Statistics Observatory. Their licences are listed in [README.md](README.md#dane-i-licencje).
- **Snapshot date:** the data was downloaded on 2026-10-03.

## A few Polish terms

| Term | Meaning |
|---|---|
| ROPS | *Regionalny Ośrodek Polityki Społecznej*, the regional social policy centre (here: Kraków, Małopolska region) |
| OPS / CUS | municipal social welfare centre / municipal social services centre: the front line of social work |
| gmina, wójt | municipality; the elected head of a rural municipality |
| DPS | residential care home |
| Innowacja | in Splot, always one of the 115 library solutions |
