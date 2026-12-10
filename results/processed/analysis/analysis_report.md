# Results of the experiment (120 judged runs, 10 apps)

Each value below is first averaged over the three trials of an app, so every condition has one value per app.

## Descriptive statistics (over apps)

**completeness**

| condition | apps | mean | SD over apps | SD over runs | median | min | max |
|---|---|---|---|---|---|---|---|
| A | 10 | 0.100 | 0.085 | 0.136 | 0.100 | 0.000 | 0.200 |
| B | 10 | 0.553 | 0.083 | 0.086 | 0.600 | 0.400 | 0.600 |
| C | 10 | 0.527 | 0.200 | 0.213 | 0.533 | 0.067 | 0.733 |
| D | 10 | 0.653 | 0.160 | 0.189 | 0.700 | 0.400 | 0.800 |

**completeness_partial_credit**

| condition | apps | mean | SD over apps | SD over runs | median | min | max |
|---|---|---|---|---|---|---|---|
| A | 10 | 0.280 | 0.117 | 0.147 | 0.267 | 0.133 | 0.500 |
| B | 10 | 0.577 | 0.101 | 0.101 | 0.600 | 0.400 | 0.700 |
| C | 10 | 0.670 | 0.146 | 0.173 | 0.683 | 0.300 | 0.833 |
| D | 10 | 0.780 | 0.136 | 0.149 | 0.850 | 0.500 | 0.900 |

**wrong_confirmations**

| condition | apps | mean | SD over apps | SD over runs | median | min | max |
|---|---|---|---|---|---|---|---|
| A | 10 | 4.367 | 1.094 | 1.273 | 4.500 | 2.000 | 6.000 |
| B | 10 | 0.133 | 0.322 | 0.346 | 0.000 | 0.000 | 1.000 |
| C | 10 | 0.033 | 0.105 | 0.183 | 0.000 | 0.000 | 0.333 |
| D | 10 | 0.233 | 0.353 | 0.430 | 0.000 | 0.000 | 1.000 |

**incorrect_exclusions**

| condition | apps | mean | SD over apps | SD over runs | median | min | max |
|---|---|---|---|---|---|---|---|
| A | 10 | 0.200 | 0.358 | 0.407 | 0.000 | 0.000 | 1.000 |
| B | 10 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| C | 10 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| D | 10 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

**missed_exclusions**

| condition | apps | mean | SD over apps | SD over runs | median | min | max |
|---|---|---|---|---|---|---|---|
| A | 10 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| B | 10 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| C | 10 | 0.600 | 0.410 | 0.498 | 0.667 | 0.000 | 1.000 |
| D | 10 | 0.033 | 0.105 | 0.183 | 0.000 | 0.000 | 0.333 |

**undecided_left_open**

| condition | apps | mean | SD over apps | SD over runs | median | min | max |
|---|---|---|---|---|---|---|---|
| A | 10 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| B | 10 | 1.000 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| C | 10 | 1.000 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| D | 10 | 1.000 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 |

**questions**

| condition | apps | mean | SD over apps | SD over runs | median | min | max |
|---|---|---|---|---|---|---|---|
| A | 10 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| B | 10 | 7.000 | 0.000 | 0.000 | 7.000 | 7.000 | 7.000 |
| C | 10 | 6.967 | 1.953 | 2.042 | 7.000 | 3.333 | 9.667 |
| D | 10 | 8.833 | 0.820 | 1.053 | 9.167 | 7.000 | 9.667 |

**premature_stop**

| condition | apps | mean | SD over apps | SD over runs | median | min | max |
|---|---|---|---|---|---|---|---|
| C | 10 | 0.667 | 0.314 | 0.479 | 0.667 | 0.333 | 1.000 |
| D | 10 | 0.700 | 0.367 | 0.466 | 0.833 | 0.000 | 1.000 |

**premature_stop_lenient**

| condition | apps | mean | SD over apps | SD over runs | median | min | max |
|---|---|---|---|---|---|---|---|
| C | 10 | 0.200 | 0.233 | 0.407 | 0.167 | 0.000 | 0.667 |
| D | 10 | 0.067 | 0.141 | 0.254 | 0.000 | 0.000 | 0.333 |

## How the runs stopped

| condition | runs | stop reasons | premature (strict) | premature (lenient, sensitivity) |
|---|---|---|---|---|
| A | 30 | {'direct': 30} | - | - |
| B | 30 | {'all_asked': 30} | - | - |
| C | 30 | {'confident': 24, 'no_askable_slot': 6} | 20 | 6 |
| D | 30 | {'complete': 23, 'no_askable_slot': 7} | 21 | 2 |

## Confirmatory tests (each judged at 0.05/4 = 0.0125)

| id | RQ | measure | comparison | apps differing | median diff (D - other) | mean diff [95% bootstrap CI] | rank-biserial r | D better / tie / worse | W | p | smallest possible p | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 | RQ1 | completeness | D vs A | 10/10 | 0.600 | +0.553 [+0.480, +0.620] | +1.00 | 10 / 0 / 0 | 0.0 | 0.0020 | 0.0020 | significant at 0.0125 |
| T2 | RQ1 | completeness | D vs B | 8/10 | 0.133 | +0.100 [+0.000, +0.193] | +0.72 | 6 / 2 / 2 | 5.0 | 0.0781 | 0.0078 | not significant at 0.0125 |
| T3 | RQ2 | premature_stop | D vs C | 3/10 | 0.000 | +0.033 [-0.067, +0.133] | +0.50 | 1 / 7 / 2 | 1.5 | 0.7500 | 0.2500 | cannot reach 0.0125 with so few differing apps |
| T4 | RQ2 | questions | D vs C | 9/10 | 1.500 | +1.867 [+0.967, +2.900] | +1.00 | 0 / 1 / 9 | 0.0 | 0.0039 | 0.0039 | significant at 0.0125 |

## Exploratory comparisons (no correction for multiple tests)

| id | RQ | measure | comparison | apps differing | median diff (D - other) | mean diff [95% bootstrap CI] | rank-biserial r | D better / tie / worse | W | p | smallest possible p | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 | RQ1 | completeness | D vs C | 8/10 | 0.067 | +0.127 [+0.040, +0.240] | +0.89 | 7 / 2 / 1 | 2.0 | 0.0234 | 0.0078 | exploratory (not corrected) |
| E2 | RQ1 | completeness_partial_credit | D vs A | 10/10 | 0.500 | +0.500 [+0.433, +0.570] | +1.00 | 10 / 0 / 0 | 0.0 | 0.0020 | 0.0020 | exploratory (not corrected) |
| E3 | RQ1 | completeness_partial_credit | D vs B | 10/10 | 0.183 | +0.203 [+0.133, +0.283] | +1.00 | 10 / 0 / 0 | 0.0 | 0.0020 | 0.0020 | exploratory (not corrected) |
| E4 | RQ1 | completeness_partial_credit | D vs C | 10/10 | 0.117 | +0.110 [+0.023, +0.213] | +0.75 | 7 / 0 / 3 | 7.0 | 0.0371 | 0.0020 | exploratory (not corrected) |
| E5 | safety | wrong_confirmations | D vs A | 10/10 | -4.333 | -4.133 [-4.733, -3.467] | -1.00 | 10 / 0 / 0 | 0.0 | 0.0020 | 0.0020 | exploratory (not corrected) |
| E6 | safety | wrong_confirmations | D vs B | 5/10 | 0.000 | +0.100 [-0.167, +0.400] | +0.27 | 2 / 5 / 3 | 5.5 | 0.6875 | 0.0625 | exploratory (not corrected) |
| E7 | safety | wrong_confirmations | D vs C | 4/10 | 0.000 | +0.200 [+0.067, +0.367] | +1.00 | 0 / 6 / 4 | 0.0 | 0.1250 | 0.1250 | exploratory (not corrected) |
| E8 | safety | incorrect_exclusions | D vs A | 3/10 | 0.000 | -0.200 [-0.433, +0.000] | -1.00 | 3 / 7 / 0 | 0.0 | 0.2500 | 0.2500 | exploratory (not corrected) |
| E9 | safety | incorrect_exclusions | D vs B | 0/10 | 0.000 | +0.000 [+0.000, +0.000] | +0.00 | 0 / 10 / 0 | 0.0 | 1.0000 | 1.0000 | exploratory (not corrected) |
| E10 | safety | incorrect_exclusions | D vs C | 0/10 | 0.000 | +0.000 [+0.000, +0.000] | +0.00 | 0 / 10 / 0 | 0.0 | 1.0000 | 1.0000 | exploratory (not corrected) |
| E11 | RQ2 | premature_stop_lenient | D vs C | 6/10 | -0.167 | -0.133 [-0.267, +0.000] | -0.67 | 5 / 4 / 1 | 3.5 | 0.2188 | 0.0312 | exploratory (not corrected) |

Notes: the test is an exact paired signed-rank test that stays valid with tied differences. Apps where two conditions score the same are dropped, which is why the smallest possible p depends on the number of differing apps. Fewer questions count as better for T4. The interval is a 95% percentile bootstrap interval (10,000 resamples of the apps, seed 1) of the mean paired difference; the effect size is the matched-pairs rank-biserial correlation (W+ minus W-, divided by their sum; +1 means D higher on every differing app). Both are computed on the same per-app values as the test.
