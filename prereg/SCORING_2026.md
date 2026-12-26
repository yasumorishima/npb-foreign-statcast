# How the frozen 2026 predictions are scored (written 2026-12-26, before any final 2026 outcome was read)

The predictions, outcomes, cuts and tests are those of PREREG_pillar1.md §7, PREREG_layer2.md §6 and
PREREG_pillar1_S1v2.md §5. This file fixes only what they leave open for a held-out season, and says what is not done. One run of `src/final26.py`, reported
whatever it shows. No frozen file changes.

## What was already read
- The interim look of 2026-09-24 (npb.jp pages of 23 September, 134-136 games per team): MAE of C, A and B for each
  sample, in the README. The final numbers cover the same players plus about the last 5% of the season, so they will
  resemble it; this is not a fresh test of the interim direction.
- From the final pages (fetched 2026-12-26 00:39 UTC, sha256 in `results/final/sources.json`) only names and the number
  of games were read for the arrivals: all 12 teams at 143 games, all 31 predicted arrivals present, none on a second team's page
  (so nothing has to be summed over a trade).
- The code was tried on pages where the arrivals' names were put on other players' lines. That printed the league totals
  (ERA 3.313, OPS about .679), no arrival's line.

## Fixed here
1. `src/interim26.py` runs unchanged and gives the headline MAE. `src/final26.py` adds the rest and must reproduce it.
2. **Bootstrap.** §6 refits the cross-validation in every resample. Here the coefficients are frozen, so players are
   resampled and nothing is refitted (2,000 draws, seed 20260924, centred one-sided p, 95% percentile interval).
3. **Pillar 1, 2026 cohort.** H1 (batters) and H2 (pitchers), B against A, Holm, and the floor rule (B must also beat
   C at one-sided 0.05). "Supported" needs both; otherwise "not supported".
4. **Layer 2 (a), AAA-only entrants:** the test is run once a role reaches 10. At most 4 batters and 5 pitchers are
   possible in 2026, so this season is descriptive.
5. **Layer 2 (b), non-inferiority** for players who are entrants under both definitions: at most 6 batters
   (descriptive). For the 16 pitchers it is tested now if 10 or more reached 30 IP, as registered, once; at the interim
   look 7 had. Below 10 it is descriptive and waits for 2027 arrivals.
   The sensitivity of §6 (b), the MLB-only coefficients on the combined features, is shown next to it.
6. **S1** (reached the cut): as in PREREG_pillar1_S1v2 §5, the ordinary AUC of the frozen S1_A and S1_B with the number
   who reached and missed the cut, not tested, undefined if one group is empty.
7. The sign-flip permutation (20,000) is secondary, as registered. C against B over all Layer 2 entrants is printed but
   not registered. All p values except those of H1 and H2 are unadjusted.
8. The script checks the sha256 of every page and refuses a second run once `results/final/final26.json` exists.

## Not computed, and why
No predictions were frozen for the 2020+ window, the starter-share models and the sensitivity of Amendment 2 (it changes
the training sample), and their inputs are not in the repository. Fitting them now, after the season, would not be a
prediction. The weighted MAE is given without an interval. Arrivals who first appeared after 24 September are not in the
frozen list and are not added.

## What these numbers can show
Very little, in both directions.
- **Pitchers.** In the dry runs with other players' lines the 95% half-width of A - B was about 0.004 (K-BB%) for 9-16
  pitchers; the difference found in 2016-2025 was 0.0005. "Not supported" is the expected outcome whether or not B is
  better, and will be written as "cannot be told apart", not as "no difference".
- **Batters.** The half-width was about 0.024 for 6 batters, and the interim difference was already 0.02 in favour of B,
  so "supported" is possible. With so few players the registered bootstrap rejects too easily: under no difference at all
  p <= 0.025 comes up in about 6-8% of cases for n = 6, 5-6% for n = 9 and 4% for n = 16 (simulated). If H1 is met, it
  will be written as: "met the registered rule; with 6 batters that rule is met too easily, so this is not a
  confirmation", with the sign-flip p next to it (its smallest possible value for 6 players is 0.016).
- **Non-inferiority for pitchers**, if due: the half-width was 0.004-0.005 against a margin of 0.0005, so it can only be
  met if the combined model is clearly better. "Not shown" will not be read as "AAA hurts".

## Frozen
```
de913b8bebb301b9f11145b6110df89d  src/final26.py
6f4b1ed660c8edd632e7c154ee139019  src/interim26.py
89dfb2bf5fd8b545718616bc0bd4894e  results/pred26_bat.csv
d08d150e702b4bcd4aaa355c84b0ec5f  results/pred26_pit.csv
cffa8c8df49af2cb9ac11c252d84b761  results/pred26_coef.csv
2423a82bc9948bb32ca88ceebae16a32  results/final/sources.json
63936907a96361d336fcb8f6403efcd9  results/layer2/pred26L2_bat.csv
f568d209176a89921e16bc0fdf23f8e5  results/layer2/pred26L2_pit.csv
```
