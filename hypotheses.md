# Pre-registered hypotheses (written 2026-12-11, before the tests were run)

**Company:** CarGoRuqsat — the electronic queue (booking system) for trucks at Kazakhstan's road border crossings (cgr.qoldau.kz).
**Checkpoint:** Nur Zholy – Khorgos (Kazakhstan–China).
**Bottleneck:** the electronic queue — a truck books an hour slot, gets a pass and must cross in time; passes that are annulled or expire mean lost slots and idle trucks.

**Unit:** one booking in the public registry, slot dates 2026-10-30 … 2026-12-10 (42 days).
**Analysis base:** all bookings with a final status (in-progress statuses «В очереди…» and «Въехал на пункт пропуска» are dropped).
**Target:** `is_failed` = 1 if status is «Пропуск аннулирован» or «Пропуск просрочен» (the pass was issued but not used), else 0.
**Night:** slot hour 00–05; **day:** 06–23 (local time of the registry).
**Busy day:** total bookings on that date above the median of the 42 days.
**Kazakh plate:** plate pattern 999AAA99 or 999AA99; everything else = foreign.

| | H0 | H1 | Test |
|---|---|---|---|
| H0-1 | share of failed passes is the same for night and day slots | it differs | χ² test of independence |
| H0-2 | share of failed passes is the same on busy and other days | it differs | χ² |
| H0-3 | share of failed passes is the same for Kazakh and foreign trucks | it differs | χ² |

α = 0.05, two-sided. Everything else (carrier withdrawals «Пропуск отозван», failed payment/check, weekday, weather) is exploratory.

*Honesty note:* during the collection check I saw one crude number: annulled+overdue was 3.0% at night vs 2.4% in the day
(all rows, before cleaning). The hypotheses were not changed after that.
