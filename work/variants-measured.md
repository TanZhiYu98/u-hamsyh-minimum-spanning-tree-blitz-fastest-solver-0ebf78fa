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
