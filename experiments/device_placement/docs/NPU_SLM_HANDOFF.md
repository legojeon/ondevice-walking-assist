# NPU용 Qwen3-0.6B

Genie 모델은 W8A16(INT8 가중치, 16비트 정수 활성값), 문맥 길이 1,024를 사용한다. 설정·토크나이저·실행 로그는 폴더에 포함된다.

추가 두 조건을 실행하려면 [장치 배치](../README.md) 준비 후 `experiments/device_placement/models/slm_npu/qwen3-0.6b/`에 별도 파일 `qwen3_0_6b_w8a16_cl1024.bin`을 넣는다.

```bash
(
set -e
cd experiments/device_placement
(cd models/slm_npu/qwen3-0.6b && sha256sum -c SHA256SUMS)
CONFIGS="npu:npu gpu:npu" scripts/bench_mot17_all.sh 02 04 05 09
)
```
