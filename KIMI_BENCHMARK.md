# Kimi K3.1 Pro vs DeepSeek on a real Polish-language matchmaking task

*Accuracy, cache hits and cost from one same-day run per model (29 November 2026). Project overview: [README.en.md](README.en.md).*

## The task

[Splot](README.en.md) matches a social problem, described in plain Polish by a resident, a social worker or a municipality, to the best of 115 proven solutions in the ROPS Kraków Social Innovation Library. The team built it at HackYeah 2026, where it took 2nd place in its category.

The model works through tools: it can ask questions, update a structured problem summary, look up innovation cards, and finally call `show_results` with up to five innovation slugs and a reason for each. The system prompt holds the task description and a compact catalogue of all 115 innovations. It never changes between calls, so the provider can serve it from cache.

The test set ([docs/zestaw-testowy.md](docs/zestaw-testowy.md), written by the team) has **36 realistic requests in Polish**:

- 35 have an expected best match, approved by two team members.
- 1 has no fitting innovation (someone looking for a business idea for agricultural drones); the right answer is "nothing fits".
- 3 are marked ambiguous: the expected match also counts as top 1 when ranked second.
- Some requests are deliberately colloquial, written without punctuation or Polish diacritics, the way people type on a phone.

The eval script, also by the team, sends each request with the user's role already known and asks for results straight away, without question rounds.

## What changed in the code

One provider profile and better logging (commit `141123f` on this branch):

- **`kimi` profile** in the Responses API adapter (`backend/app/services/llm.py`). Kimi's Responses API keeps no server-side state (`store` is always false, `encrypted_content` is always null), so the reasoning items are sent back in the conversation history, as with DeepSeek. Its Chat Completions endpoint takes `max_completion_tokens`.
- **Per-call log line** now includes `cache_write` and `reasoning` tokens, next to input, cached and output tokens.
- **`backend/scripts/cost_from_logs.py`** prices a run from those log lines: uncached = input − cached − cache writes, the split Kimi bills by.

Switching the whole app to Kimi is four lines of `.env`:

```env
LLM_PROVIDER=kimi
LLM_BASE_URL=https://api.moonshot.ai/v1
LLM_MODEL=kimi-k3.1-pro
LLM_REASONING_EFFORT=low
```

## Setup

- **Run:** one run per model on the same machine, same code and same day: Kimi 19:58–20:35 and DeepSeek 20:38–21:04 (CET), with `--pause 30` between cases.
- **Models:** `kimi-k3.1-pro` and `deepseek-flash` (DeepSeek-V4.1-Flash), both at `reasoning_effort=low`.
- **Prices**, in USD per 1M tokens, from the providers' pricing pages on the same day:

| | Cache miss | Cache hit | Cache write | Output |
|---|---|---|---|---|
| kimi-k3.1-pro | 2.00 | 0.20 | 2.00 (5-min TTL) | 10.00 |
| deepseek-flash, peak | 0.30 | 0.006 | not billed | 1.20 |
| deepseek-flash, off-peak | 0.15 | 0.003 | not billed | 0.60 |

DeepSeek's peak hours are 01:00–04:00 and 06:00–10:00 UTC on weekdays. The run was on a Sunday, so it was billed off-peak; peak figures are shown for comparison.

## Results: 36-case evaluation

| | Kimi K3.1 Pro | DeepSeek Flash |
|---|---|---|
| Expected match ranked 1st | **31/35** | **31/35** |
| Expected match in top 3 | 34/35 | 35/35 |
| Expected match in top 5 | 34/35 | 35/35 |
| "Nothing fits" case handled | 1/1 | 1/1 |
| Errors | 0 | 0 |
| Results shown per case (average) | 2.5 | 4.3 |
| Cases with a single result | 10 | 0 |
| Model calls (per case) | 82 (2.3) | 94 (2.6) |
| Input tokens | 4.79 M | 4.65 M |
| Served from cache | 97% | 95% |
| Output tokens (of which reasoning) | 40.8 k (14.0 k) | 65.3 k (16.1 k) |
| **Cost per case** | **$0.044** | **$0.0024** off-peak, $0.0047 peak |
| Cost of the whole run | $1.60 | $0.085 off-peak, $0.17 peak |
| Model time per case (pauses removed, approx.) | ~33 s | ~15 s |

The DeepSeek numbers match the team's earlier baseline from 2026-10-04: top 1 31/35, top 3 35/35, about $0.004 per case at peak.

### Where the models differed

| Case | Expected | Kimi rank (results shown) | DeepSeek rank (results shown) |
|---|---|---|---|
| #1 mother with early dementia | QR codes for seniors | not shown (4) | 3 (5) |
| #4 village mayor, lonely seniors | mobile help centre for seniors | 3 (4) | 3 (5) |
| #29 same need as #1, colloquial, no punctuation | QR codes for seniors | 3 (4) | 3 (5) |
| #35 blind person wants a talking navigation app, colloquial | voice navigation | 2 (3) | 2 (5) |
| #10 refugees, communication (ambiguous) | intercultural dialogue | 2, counts as 1st (4) | 1 (5) |

All other cases count as first for both models (ambiguous cases #23 and #26 included, under the same rule). The four top-1 misses are the **same four cases** for both models, which points at the test set (several close candidates for those needs) as much as at the models.

## Results: one full conversation in the UI

This is the same scripted conversation per model: scenario 1, the mother with dementia, always clicking the first suggested answer and confirming the summary.

| | Kimi K3.1 Pro | DeepSeek Flash |
|---|---|---|
| Questions before the summary | 1 | 4 |
| Model calls | 6 | 9 |
| Input tokens (cached) | 349 k (82%) | 432 k (98%) |
| Cache writes | 63.5 k (56.8 k on the first call) | not reported |
| Output (reasoning) | 2.2 k (0.7 k) | 4.8 k (1.7 k) |
| Cost | $0.207 (≈ $0.105 with a warm cache) | $0.0056 off-peak, $0.0113 peak |
| Main result | smart pill organiser | QR codes for seniors (the reference answer) |

These two conversations are **not like-for-like**:

- **Different paths.** Kimi asked one question (does she use a smartphone?), and "first option" answered yes, which steered it to the app-connected pill organiser. DeepSeek asked about wandering, which leads to the reference answer.
- **Different cache state.** Kimi's first call hit a cold cache (fresh container, 5-minute TTL), while DeepSeek's prefix was still cached from its eval run. The warm-cache figure prices that one cache write as a hit.

## What broke, and the fixes

1. **Cache writes were logged as 0.** The patch read `usage.cache_write_tokens`. A direct call to Kimi's Responses API showed the field is `usage.input_tokens_details.cache_write_tokens`. Fixed, the test was updated to the real response shape, and the fix was verified live: the next conversation logged `cache_write=56832` on its cold first call. Totals in the eval are unaffected, because 5-minute cache writes cost the same as cache misses. Only the write/miss split of the eval run is missing.
2. **The prompt is about 20% larger on Kimi.** The same system prompt is about 57k input tokens with Kimi's tokenizer against about 47k with DeepSeek's. That adds to the cost gap and is worth knowing for any Polish-heavy prompt.
3. **No other errors.** There were no 400s on reasoning sent back in history, no 429s at `--pause 30`, and 0 eval errors for both models.
4. **One DeepSeek quirk seen in the UI.** One assistant message contained a literal `[Panel bez zmian]` ("panel unchanged"), an internal note that leaked into the reply. It was not seen with Kimi in the single conversation run.

## What the numbers mean for someone choosing a model

- **On this task, accuracy is a tie at the top.** Both models put the expected solution first in 31 of 35 cases, and they miss on the same cases.
- **Kimi is more selective.** It shows fewer results (2.5 against 4.3 per case, often just one) and flags "no good match" more readily (5 cases against 1). For a user who wants one confident answer that is a plus. A top-3/top-5 metric doesn't reward it, and it cost Kimi case #1, where it left out the expected solution. This eval doesn't measure precision of the shortlist, so it can't settle which behaviour is better.
- **Kimi asks fewer questions** in the one conversation measured (1 against 4). The conversation was shorter, but it also had less information to go on.
- **DeepSeek Flash is much cheaper here**: about 10–20× per case, depending on DeepSeek's time-of-day pricing. It is also faster (~15 s against ~33 s of model time per case). Part of the gap is the tokenizer (about 20% more tokens on Kimi). The rest is that K3.1 Pro is a frontier reasoning model priced against a budget flash model.
- **Caching works on both, and it is essential.** About 95–97% of input tokens were cache hits on both providers. Without caching, Kimi's eval would have cost about $10 instead of $1.60.
- **For Splot specifically**, a public-sector tool expecting a few thousand conversations a month, DeepSeek Flash remains the better default on cost. Kimi K3.1 Pro is a credible drop-in where the more selective answers or the provider matter more than the price. Testing `kimi-k3.1-pro-highspeed`, and Kimi with more question rounds, is the obvious next step.

## Limitations

- One run per model; LLM outputs vary between runs, so differences of one or two cases are within noise.
- 36 cases, in one language and one domain.
- The eval skips the question rounds; the one full conversation per model is an anecdote, not a measurement.
- `reasoning_effort=low` only. Higher effort may change both accuracy and cost.
- Wall-clock times include network latency from Poland and are approximate.

## Reproduce

From the `kimi-k3` branch, with the `.env` above and Docker running:

```bash
docker compose up --build -d
docker compose logs backend --no-log-prefix > before.log
cd backend && python scripts/eval_matchmaking.py --note "kimi-k3.1-pro, reasoning low" --pause 30 && cd ..
docker compose logs backend --no-log-prefix | tail -n +$(( $(wc -l < before.log) + 1 )) \
  | python backend/scripts/cost_from_logs.py --miss 2.00 --hit 0.20 --write 2.00 --out 10.00 --cases 36
```

Results are appended to the "Wyniki" (results) section of [docs/zestaw-testowy.md](docs/zestaw-testowy.md).

## Credits

The test set, the eval script, the LLM adapter and the chat service are the Splot team's work ([prbartosh/hackyeah_2026](https://github.com/prbartosh/hackyeah_2026)). In this fork, Nikodem Marcinkiewicz added the Kimi provider profile and cost logging, and ran and wrote up the comparison.
