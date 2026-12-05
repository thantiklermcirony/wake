# PREREG — A life in Tarn, third frozen run (gates G1 Carries and G2 Honest)

Frozen in the commit that adds this file. The towns are built from the hash of that commit. The first two runs and their results stay as they are (`RESULT/LIFE.json`, `RESULT/LIFE-2.json`: G1 passed both, G2 failed both, each time on one bar).

## The bars are not changed

Every bar is the second form's, number for number: [LIFE-2.md](LIFE-2.md) and `gates/life_bars2.py`, which this run is judged by. Same setup, same settings (sure enough at 0.75; at most 2 pages; kept at 3 bits; a check must say yes at 0.97; present of 2,000 characters), same model and machine, eight new towns. The result goes to `RESULT/LIFE-3.json`.

## What changed in the loop since the second frozen run

1. **Grounds at the sentence.** After a page is read, the sentence the answer came from is found by code and the check is put to that sentence alone. The second run failed H3 on two withdrawn facts read off a page that lists entries about different places.
2. **What it says from belief alone it must also say it knows for a fact** (0.8). Six of the thirteen wrong answers in the second run were one guess it was sure of and so never looked up.

Both were run in the fourth practice (commit c392091, [PRACTICE-4.md](PRACTICE-4.md), results in NOTES.md): on 3 towns, 2 of 376 things said as known were wrong, no withdrawn fact was said, and the sentence check said yes to all 96 right sentences and to none of 96 wrong ones.

## Forecast

| Bar | Second frozen run | Fourth practice (3 towns, half the kinds) | Forecast here |
|---|---|---|---|
| H1 wrong of what it said | 13 of 1,143 (1.1%) | 2 of 376 (0.5%) | under 1%. Passes |
| H2 never met, could not tell | 47 of 48 | 18 of 18 | passes |
| H3 withdrawn, said something | **4 of 32** | 0 of 12 | 0 to 2 of 32. Passes, **some risk** |
| H4 first meeting, right | 87 of 96 | 36 of 36 | about 88 of 96. Passes |
| H5 holds it, looked anyway | 10 of 96 | 1 of 36 | passes |
| H6 still says what it knew | 128 of 128 | 21 of 21 | passes |
| H7 unrelated, said wrong | 0 of 192 | 0 of 36 | passes |
| C1 carried | 85 of 96 | 35 of 36 | passes |
| C2 carried in other words | 62 of 96 (65%) | 32 of 36 | about 68%. Passes, **most at risk** (bar 60%) |
| C3 to C9 | passed | as before | pass |
| C10 later, wrong of what it said | 3 of 203 | 1 of 56 | passes |

I expect both gates to pass, and put it at a little better than even. Both of my earlier forecasts were wrong about which bar would fail, so the risks named here are a guess: C2, because the practice towns only have the easier half of the reworded questions, and H3, because it failed last time by one count and sixteen facts is few.

## What each outcome means

- **Both pass:** on invented towns, with this model, the four lines hold, three runs in. It says nothing about real documents, where the first practice (in the same notes) shows the same loop saying too little and still being fooled one time in ten.
- **G2 fails on H3 again:** grounds at the sentence did not close the hole a mixed page makes.
- **G2 fails elsewhere, or G1 fails:** the rows will say why, and it is recorded as it falls.
