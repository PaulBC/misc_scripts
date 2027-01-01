# Approximate automata for 6 and 7 rows

**An automaton with 1,861,169 states that settles nearly every random seed, of any length.** If it says yes, the seed can be stabilized in 6 rows. It says yes to 99.9999% of random 40-column seeds, and 99.999% at 200 columns. The terms are defined in the [parent README](../README.md).

The exact automaton for 4 rows already has 21,367,148 states, and for 6 rows it would be far too big. The ones here are **one-sided**:

- **Yes** means the seed can be stabilized in that many rows.
- **No** means the seed is not settled. It may be hard, or it may be a false alarm.

A yes should never be wrong, because the automata only ever leave out ways to finish a seed. They have been tested, but not verified state by state (see [below](#how-sure-is-a-yes)).

## Coverage

Share of random seeds accepted. The seeds have blank columns on both sides, no contradiction one row above or below, and none within 6 rows below. There were 3.8 million at 10 to 40 columns, and at least 0.9 million at the wider sizes.

| Automaton | States | 10 columns | 20 | 40 | 60 | 100 | 200 |
|---|---|---|---|---|---|---|---|
| 4 rows, exact | 21,367,148 | 99.85% | 99.52% | 98.80% | 98.12% | 96.69% | 93.27% |
| **6 rows, learned** | **1,861,169** | 100% | 100% | **99.9999%** | 99.9997% | **99.9993%** | 99.9986% |
| 6 rows, learned from random seeds only | 1,124,169 | 100% | 99.9999% | 99.999% | 99.998% | 99.996% | 99.99% |
| 6 rows, 500 slices | 58,862 | 96.09% | 89.37% | 76.74% | 65.89% | 48.57% | 22.63% |
| 6 rows, 800 slices | 264,776 | 99.41% | 97.91% | 94.76% | 91.75% | 85.90% | 72.95% |
| 6 rows, 1,200 slices | 955,469 | 99.88% | 99.53% | 98.78% | 98.04% | 96.58% | 93.02% |
| 6 rows, 2,000 slices | 5,863,136 | 99.995% | 99.96% | 99.88% | 99.79% | 99.62% | 99.19% |
| 7 rows, 2,000 slices | 3,637,968 | 99.96% | 99.77% | 99.35% | 98.93% | 98.08% | 96.02% |

**One automaton is now enough.** It used to take three in turn to reach 99.999% at 40 columns. This one does better alone, and never needs a seventh row.

The 7-row one looks weak because its slices were chosen for hard seeds. It is there to rescue what the others refuse.

**Random seeds are nearly all easy.** The automata do much worse near the limit: the learned one accepts more than 99% of seeds that need exactly 6 rows (490 of 493), and the 7-row one about 84% of seeds that need exactly 7.

## Two ways to make one

In the exact automaton, a state is the set of slices the seed so far can reach. There are too many such sets, so something has to go.

**Learn the states that matter** (`learn.cpp`). Random seeds meet the same states over and over, so most of the exact automaton is hardly ever visited.

1. Run random seeds through a [lazy automaton](../solver/README.md), which makes exact states as they are needed. The one here read 32.6 million seeds in 5 minutes.
2. Keep the 850,000 states that were used most, and throw out the rest.
3. If a step leads to a state that wasn't kept, go to a weaker kept one: one whose slices are all covered by the real ones. Some ways to finish may be forgotten, but none is invented.
4. Test new random seeds. When one is refused by mistake, add the states it needed. Repeat.
5. Merge states that behave alike.

Steps 1 to 5 gave an automaton with 1,124,169 states, after 3.7 billion random seeds and about two hours. By then only 1 seed in 50,000 showed a mistake, so nearly all the time went into finding them.

**Then it learned from its own refusals** (`improve.sh`). Run in reverse, an automaton gives an even sample of the seeds it refuses, and nearly all of those are mistakes at first. Nine rounds of 100,000 new states cut the number of refused seeds of 40 columns from 4.4 x 10^17 to 6.0 x 10^16. About 1.05 x 10^16 of them really need more than 6 rows, and always will be refused. So 8 of every 9 mistakes are gone. Each round took about 10 minutes and removed 15% to 25% of the refused seeds.

**What didn't work:** giving each new state the arrows of the weaker state it replaces, in place of searching for the best ones. It is quicker, but then a new state helps only the seed it was made for. 300,000 of them removed 8% of the refused seeds, where 100,000 with the full search removed 26%.

**Keep the useful slices** (`choose_slices.cpp`). Most slices are hardly ever needed. With 2,000 of the 33,181 for 6 rows, 99.9% of random 40-column seeds can still be finished. The complete automaton for a small set of slices can be built directly, in seconds. It accepts exactly the seeds that can be finished with those slices, so it is easy to describe and to rebuild. It needs more states for the same coverage.

## Hard seeds

**Every seed that needs more than 6 rows is among the ones the 6-row automaton refuses.** `generate_hard.cpp` runs it in reverse, to draw refused seeds with equal chances, and checks each one exactly. About 1 in 6 needs more than 6 rows, compared with 1 in 4 million ordinary seeds. On 2 cores it finds about 5,000 a minute.

An hour with an earlier version gave 47,042 hard seeds of 40 columns. Of those, 368 need more than 7 rows and 4 need more than 8. All 368 have a crystal, in the seed or in the rows it forces.

## Try it

```
../finish_dfa/run.sh 4        once: the 4-row and contradiction automata, about 25 minutes
./run.sh                      a few minutes

echo "......o..o.o.o.... ooo...o...ooo..ooo" | ./build/chain 4:../finish_dfa/build/finish4.bin 6:build/six_rows.bin 7:build/seven_rows.bin

D=../finish_dfa/build
./build/coverage $D/contra1.txt $D/contra6.txt 30 $D/finish4.bin build/six_rows.bin build/seven_rows.bin
./build/generate_hard6 build/six_rows.bin $D/contra6.txt $D/contra1.txt $D/finish4.bin 40 60 build/hard.txt
./build/learn6 build/mine.bin $D/contra1.txt $D/contra6.txt
./improve.sh build/mine.bin 8
./build/build_dfa7 build/seven_1000.bin 27 slices_7.txt 1000
```

`learn6` with its default settings takes about 2½ hours on 2 cores and 6 GB of memory. It writes a usable automaton after every round. It also keeps a restart file of 1 to 2 GB next to it, so if it is stopped, the same command carries on. For a quick look, add `60 300000 1`: that takes 7 minutes and accepts 99.4% of 40-column seeds. It learns from random seeds, so it gives a different automaton each time.

## How sure is a yes?

- None of 47,042 seeds known to need more than 6 rows is accepted by any of the 6-row automata, and none of the 368 known to need more than 7 by the 7-row one.
- The learned one was also tried on 300,000 seeds near the limit. It accepted 99,563, and the exact lazy automaton agreed on every one.
- A separate search found a way to finish each of 5,026 seeds the 7-row automaton accepted, in 7 rows or fewer.
- The stable-row rules come from the same code throughout (`../finish_dfa/slices.hpp`). It has agreed with a separate SAT solver wherever the two were compared.
- States are told apart by 64-bit or 96-bit fingerprints, so a mix-up is possible in principle, with negligible probability.

A standalone checker that goes through every state hasn't been written.

## Files

| File | What it is |
|---|---|
| `six_rows.bin.xz` | The learned 6-row automaton with 1,861,169 states. The format is described in `../finish_dfa/build_dfa.cpp`. |
| `slices_6.txt`, `slices_7.txt` | The most used slices for 6 and 7 rows, most used first. The ones for 7 rows were chosen from seeds that need more than 6. |
| `learn.cpp`, `sets.hpp` | Builds the learned automaton from random seeds. |
| `draw_refused.cpp`, `improve.sh` | Draws seeds that it refuses, and improves it with them. |
| `choose_slices.cpp` | Finds the most used slices. |
| `chain.cpp` | Asks several automata about a seed, in turn. |
| `coverage.cpp` | Measures the coverage. |
| `generate_hard.cpp` | Draws hard seeds. |
| `run.sh` | Sets everything up. |

The ideas of keeping only the most frequent states, of loading a lazy automaton with random seeds and evicting what is seldom used, of leaving out slices that aren't needed, and of aiming for one automaton in place of a chain are Paul Callahan's.

*Made by Claude.*
