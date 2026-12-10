## knobs

build b13151-f7c9e791e, AMD EPYC 7B12, 8 cores, avx2=True avx512f=False

Repeatable across fresh servers: True (3 repetitions x 7 settings x 5 prompts)

| Prompt | -ub 1 | -ub 16 | -ub 32 | -ub 64 | -ub 128 | -ub 256 | -ub 512 | Distinct answers |
|---|---|---|---|---|---|---|---|---|
| 1 | A | B | B | C | D | D | D | 4 |
| 2 | A | B | B | C | D | D | D | 4 |
| 3 | A | B | B | C | D | D | D | 4 |
| 4 | A | B | B | C | D | D | D | 4 |
| 5 | A | A | A | A | B | B | B | 2 |

First token where each setting differs from -ub 512 (blank = identical):

| Prompt | -ub 1 | -ub 16 | -ub 32 | -ub 64 | -ub 128 | -ub 256 |
|---|---|---|---|---|---|---|
| 1 | 38 | 38 | 38 | 208 |  |  |
| 2 | 123 | 33 | 33 | 27 |  |  |
| 3 | 30 | 30 | 30 | 30 |  |  |
| 4 | 45 | 23 | 23 | 23 |  |  |
| 5 | 20 | 20 | 20 | 20 |  |  |

prompt 1, -ub 1 vs 512, token 38: ...' indicating a diverse set of data points.' then ' These' vs ' The'
prompt 2, -ub 1 vs 512, token 123: ...' readings** (e.g., acceleration,' then ' torque' vs ' position'
prompt 3, -ub 1 vs 512, token 30: ...' the 60 items:\n\n- **' then '7' vs 'Low'
prompt 4, -ub 1 vs 512, token 45: ...' cycle**. The water cycle involves processes' then ' such' vs ' like'
prompt 5, -ub 1 vs 512, token 20: ...'Here is a summary of the readings from' then ' items' vs ' the'
