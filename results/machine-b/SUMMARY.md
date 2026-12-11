## knobs

build b13151-f7c9e791e, INTEL(R) XEON(R) PLATINUM 8581C CPU @ 2.30GHz, 8 cores, avx2=True avx512f=True

Repeatable across fresh servers: True (3 repetitions x 7 settings x 5 prompts)

| Prompt | -ub 1 | -ub 16 | -ub 32 | -ub 64 | -ub 128 | -ub 256 | -ub 512 | Distinct answers |
|---|---|---|---|---|---|---|---|---|
| 1 | A | B | B | C | D | D | D | 4 |
| 2 | A | B | B | C | D | D | D | 4 |
| 3 | A | B | B | C | C | C | C | 3 |
| 4 | A | B | B | C | D | D | D | 4 |
| 5 | A | B | B | C | C | C | C | 3 |

First token of the visible answer where each setting differs from -ub 512 (blank = identical):

| Prompt | -ub 1 | -ub 16 | -ub 32 | -ub 64 | -ub 128 | -ub 256 |
|---|---|---|---|---|---|---|
| 1 | 34 | 196 | 196 | 81 |  |  |
| 2 | 98 | 23 | 23 | 98 |  |  |
| 3 | 26 | 87 | 87 |  |  |  |
| 4 | 53 | 19 | 19 | 53 |  |  |
| 5 | 15 | 16 | 16 |  |  |  |

prompt 1, -ub 1 vs 512, token 34: ...' indicating a diverse set of data points.' then ' The' vs ' These'
prompt 2, -ub 1 vs 512, token 98: ...'- **Bike speed** (in' then ' km' vs ' some'
prompt 3, -ub 1 vs 512, token 26: ...' the 60 items:\n\n- **' then 'Low' vs '7'
prompt 4, -ub 1 vs 512, token 53: ...'aporation, condensation, precipitation, and' then ' collection' vs ' runoff'
prompt 5, -ub 1 vs 512, token 15: ...'**\n\nHere is a summary of the readings' then ' from' vs ' provided'
## threads (-ub 512)

thread counts [1, 2, 4, 8]: distinct answers per prompt [4, 4, 2, 4, 3] 

## crowd: alone

15 runs, 1 distinct answers, counts [15]; filler {}
server counters during this phase: {'prompt_tokens_total': 11205.0, 'prompt_tokens_cached_total': 0.0, 'prompt_seconds_total': 38.4, 'tokens_predicted_total': 4035.0, 'tokens_predicted_seconds_total': 148.7, 'n_decode_total': 4035.0, 'spec_decode_num_draft_tokens_total': 0.0, 'spec_decode_num_accepted_tokens_total': 0.0, 'spec_decode_num_drafts_total': 0.0} 

## crowd: crowd

15 runs, 14 distinct answers, counts [2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]; filler {'ok': 458}
server counters during this phase: {'prompt_tokens_total': 263726.0, 'prompt_tokens_cached_total': 0.0, 'prompt_seconds_total': 927.4, 'tokens_predicted_total': 16908.0, 'tokens_predicted_seconds_total': 3664.0, 'n_decode_total': 4345.0, 'spec_decode_num_draft_tokens_total': 0.0, 'spec_decode_num_accepted_tokens_total': 0.0, 'spec_decode_num_drafts_total': 0.0} 

