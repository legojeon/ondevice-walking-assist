# Qwen3-0.6B on the NPU

The Genie model uses W8A16 (INT8 weights, 16-bit integer activations) with a context length of 1,024. Its config, tokenizer and run logs are included in the folder.

To run the two extra configurations, finish the [device placement](../README.md) setup and place the separately provided `qwen3_0_6b_w8a16_cl1024.bin` in `experiments/device_placement/models/slm_npu/qwen3-0.6b/`.

```bash
(
set -e
cd experiments/device_placement
(cd models/slm_npu/qwen3-0.6b && sha256sum -c SHA256SUMS)
CONFIGS="npu:npu gpu:npu" scripts/bench_mot17_all.sh 02 04 05 09
)
```
