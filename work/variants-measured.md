# MST variant measurements

All candidates returned the exact expected result on the seven kit inputs and sixteen generated inputs. The probe reads each input once, passes the same bytes to each implementation, and reports the median of five CPU samples after a warm-up. The run order rotates. These timings are local solver CPU in milliseconds. The startup-inclusive fresh-process results are recorded separately.

## First trial

`packed` is the checkpoint. `fast_tuple` sorts `(weight, u, v)` tuples. `indexed` sorts edge indices and uses union by size. `three_maps` uses parallel token slices and keeps the packed kernel. `bytes_keys` zero-pads weight tokens to 19 bytes. `tuple_key` sorts edge tuples by weight only. `rank_index` links the higher root ID to the lower one. `packed_map` builds packed keys with built-in maps and includes a generator for unpacking. `isolated` adds endpoint coverage to `indexed`. `dense` dispatches to matrix Prim at the proposed threshold.

| workload | packed | fast_tuple | indexed | three_maps | bytes_keys | tuple_key | rank_index | packed_map | isolated | dense |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| p1-practice | 76.46 | 84.70 | 76.62 | 82.49 | 79.68 | 72.43 | 65.35 | 79.09 | 86.01 | 79.21 |
| s1-sparse-max | 199.46 | 242.24 | 189.30 | 211.43 | 199.65 | 182.15 | 167.57 | 201.82 | 218.46 | 195.51 |
| s2a-dense-k447 | 122.12 | 178.38 | 114.96 | 110.94 | 119.69 | 114.10 | 103.61 | 109.28 | 124.38 | 100.82 |
| s2b-dense-core | 192.57 | 244.56 | 203.72 | 186.80 | 190.42 | 176.64 | 173.49 | 208.16 | 218.62 | 201.99 |
| s3-ties-123 | 97.15 | 167.23 | 88.93 | 106.48 | 131.73 | 89.50 | 81.78 | 102.22 | 101.10 | 88.17 |
| s4a-disc-two-halves | 184.96 | 214.96 | 191.06 | 183.44 | 201.03 | 177.54 | 158.01 | 183.30 | 190.40 | 195.47 |
| s4b-disc-one-vertex | 192.42 | 237.02 | 185.48 | 183.23 | 194.44 | 186.23 | 168.69 | 199.18 | 74.32 | 196.45 |
| s5a-chain-rising | 166.31 | 197.61 | 151.97 | 174.63 | 191.19 | 155.09 | 144.79 | 178.64 | 162.99 | 153.03 |
| s5b-star | 174.88 | 238.45 | 169.44 | 166.45 | 179.93 | 162.22 | 149.62 | 176.02 | 188.13 | 178.55 |
| s5c-zeros-giants | 137.91 | 189.24 | 126.71 | 147.43 | 148.29 | 134.56 | 116.32 | 135.72 | 129.89 | 126.04 |
| s5d-loops-repeats | 146.37 | 183.40 | 145.81 | 144.17 | 138.87 | 126.72 | 120.91 | 155.77 | 143.20 | 143.81 |
| **HIDDEN8** | **1222.11** | **1606.29** | **1174.36** | **1216.77** | **1305.16** | **1145.95** | **1043.74** | **1240.12** | **1114.42** | **1182.35** |

All twelve tiny cases were between 0.00 and 0.01 ms at table precision. The whole-file byte split stayed in place. Three maps gained 0.4%, inside noise. The indexed variant with union by size gained 3.9%. Linking by root index reduced the aggregate 14.6% from the checkpoint and won on all eight stand-ins against the original packed approach.

## Follow-up trial

`short_find` starts from the parent of each endpoint. `covered_rank` checks endpoint coverage before sorting. `decoded` decodes ASCII before splitting. `digits` accumulates decimal digits in a Python loop. `dense` uses the matrix and mapped relaxation, with index linking as its fallback. `dense_select` replaces the minimum selection with two list passes. `dense_relax` also replaces mapped relaxation with a list comprehension.

| workload | rank_index | short_find | covered_rank | decoded | digits | dense | dense_select | dense_relax |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| p1-practice | 72.85 | 74.47 | 76.44 | 72.71 | 194.18 | 71.55 | 73.01 | 71.13 |
| s1-sparse-max | 176.69 | 175.21 | 182.83 | 180.48 | 433.03 | 173.69 | 168.34 | 168.43 |
| s2a-dense-k447 | 100.26 | 99.85 | 105.20 | 104.95 | 302.36 | 86.58 | 84.68 | 84.34 |
| s2b-dense-core | 177.33 | 171.36 | 182.01 | 184.46 | 420.89 | 177.81 | 172.67 | 172.49 |
| s3-ties-123 | 83.17 | 82.76 | 90.23 | 87.85 | 157.62 | 81.80 | 81.85 | 82.32 |
| s4a-disc-two-halves | 170.79 | 166.89 | 179.76 | 184.05 | 326.84 | 167.83 | 166.93 | 176.95 |
| s4b-disc-one-vertex | 170.52 | 175.28 | 56.99 | 183.06 | 413.58 | 172.64 | 175.53 | 176.36 |
| s5a-chain-rising | 142.49 | 145.52 | 152.93 | 150.96 | 274.18 | 134.81 | 142.85 | 139.22 |
| s5b-star | 153.56 | 154.76 | 155.94 | 161.28 | 408.95 | 151.60 | 161.18 | 153.23 |
| s5c-zeros-giants | 114.59 | 117.99 | 124.07 | 123.49 | 307.99 | 118.05 | 120.15 | 119.79 |
| s5d-loops-repeats | 127.77 | 125.77 | 130.82 | 127.11 | 298.90 | 120.45 | 123.36 | 126.12 |
| **HIDDEN8** | **1063.16** | **1068.80** | **995.94** | **1122.74** | **2490.42** | **1033.76** | **1056.52** | **1058.33** |

Endpoint coverage saved 6.3% across HIDDEN8 and 66.6% on the isolated-vertex workload, with a 3.59 ms cost on practice. Matrix Prim cleared the 15% gate against the paired packed checkpoint on the dense case (100.82 vs 122.12 ms in the first trial). The alternative Prim selector and relaxation improved its follow-up measurement by only 2–3%, so mapped relaxation and the original selector stayed. Text decoding, the byte digit loop, and the alternate path-halving loop lost on the aggregate. Binary array and struct parsing still requires decimal conversion, so neither supplied a viable text parser.
