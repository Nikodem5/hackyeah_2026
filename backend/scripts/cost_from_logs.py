"""Koszt przebiegu z logów backendu (linie „LLM turn”).

Ceny za 1 mln tokenów podajesz z cennika dostawcy (konsola Kimi / DeepSeek), np.:
    docker compose logs backend --no-log-prefix | python scripts/cost_from_logs.py \
        --miss 3.00 --hit 0.30 --write 3.00 --out 15.00

Tokeny wejścia dzielimy jak w dokumentacji Kimi: bez cache = in - cached - cache_write.
U DeepSeek pola cache_write brak (0), więc wzór działa dla obu dostawców.
"""

from __future__ import annotations

import argparse
import re
import sys

TURN = re.compile(
    r"LLM turn: status=(?P<status>\w+) in=(?P<inp>\d+) cached=(?P<cached>\d+)"
    r"(?: cache_write=(?P<write>\d+))? out=(?P<out>\d+)(?: reasoning=(?P<reasoning>\d+))?"
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    add = parser.add_argument
    add("--miss", type=float, required=True, help="USD / 1M tokenów wejścia bez cache")
    add("--hit", type=float, required=True, help="USD / 1M tokenów z cache")
    add("--write", type=float, default=None, help="USD / 1M zapisu do cache (domyślnie = miss)")
    add("--out", type=float, required=True, help="USD / 1M tokenów wyjścia")
    add("--cases", type=int, default=None, help="liczba zgłoszeń (koszt na zgłoszenie)")
    args = parser.parse_args()
    write_price = args.miss if args.write is None else args.write

    calls = inp = cached = write = out = reasoning = 0
    for line in sys.stdin:
        m = TURN.search(line)
        if not m:
            continue
        calls += 1
        inp += int(m["inp"])
        cached += int(m["cached"])
        write += int(m["write"] or 0)
        out += int(m["out"])
        reasoning += int(m["reasoning"] or 0)

    if not calls:
        sys.exit("Brak linii „LLM turn” na wejściu.")
    miss = inp - cached - write
    cost = (miss * args.miss + cached * args.hit + write * write_price + out * args.out) / 1e6
    print(f"Wywołania modelu:   {calls}")
    print(
        f"Wejście:            {inp:,} (cache {cached:,} = {cached / inp:.0%}, "
        f"zapis {write:,}, bez cache {miss:,})"
    )
    print(f"Wyjście:            {out:,} (rozumowanie {reasoning:,})")
    print(f"Koszt:              {cost:.4f} USD")
    if args.cases:
        print(f"Na zgłoszenie:      {cost / args.cases:.4f} USD")


if __name__ == "__main__":
    main()
