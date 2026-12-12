# 요청: Qwen3-0.6B를 Rubik Pi 3 NPU(Genie)용으로 만들어 보드로 보내기

> 실험 당시 보낸 요청서를 그대로 둔 것이다. 아래의 `/home/ubuntu/rubikpi-multimodel-devcmp/`는 당시 보드 경로이고, 제출본에서는 `experiments/device_placement/`에 해당한다. 번들은 `experiments/device_placement/models/slm_npu/qwen3-0.6b/`에 두면 된다.

보드에서 SLM을 NPU로 돌렸을 때의 지연을 기존 배치(GPU, CPU)와 비교하려고 한다. 보드에는 LLM을 NPU용으로 변환할 도구가 없어서(QAIRT 변환·양자화 도구는 x86 전용) 워크스테이션에서 만들어 보내야 한다.

## 대상 보드

| 항목 | 값 |
|---|---|
| 보드 | Thundercomm Rubik Pi 3, **QCS6490** (`/sys/devices/soc0/soc_id` = 498) |
| NPU | Hexagon **HTP v68** (fp16 미지원 → 정수 양자화 필수) |
| 런타임 | **QAIRT / QNN / Genie 2.46.0** (apt `qairt-libs 2.46.0`), `/usr/bin/genie-t2t-run`, `/usr/lib/libGenie.so`, `/usr/lib/libQnnHtpV68Stub.so` |
| 메모리 | 7.1 GiB, swap 없음 |

## 만들 것

- **모델:** `Qwen/Qwen3-0.6B`. 보드의 GPU/CPU 경로가 같은 모델의 Q8_0 GGUF를 쓰므로 같은 모델이어야 비교가 된다.
- **형식:** Genie 번들. `genie_config.json`, HTP 백엔드 확장 설정(json), `tokenizer.json`, context binary(`*.bin`, 분할돼도 됨)
- **SDK 버전:** **QAIRT 2.46.0으로 생성.** 더 새 버전으로 만든 context binary는 보드 런타임(2.46)에서 열리지 않을 수 있다.
- **양자화:** 정수만 가능. W8A16을 기본으로 하고, W4A16은 v68에서 되는지 확인된 경우에만 쓴다.
- **컨텍스트 길이:** 1024 이상, 2048 권장. 보드 쪽 프롬프트가 약 410토큰(시스템 + 예시)이고, 장면 JSON 약 80토큰, 출력 최대 24토큰이다.
- **그래프:** Genie 표준 구조. prefill용 AR-N(예: AR128)과 decode용 AR1.
- **백엔드 설정:** `dsp_arch` v68, `soc_model`은 QCS6490 값. 설정 파일 안의 경로는 번들 폴더 기준 상대 경로로 쓴다.

## 방법 (판단해서 선택)

1. **Qualcomm AI Hub (`qai-hub-models`):** QCS6490 대상으로 Qwen3 0.6B를 export할 수 있는지 먼저 확인한다. 레시피가 있으면 가장 빠르다.
2. **QAIRT 2.46 SDK의 GenAI/Genie LLM 예제:** AIMET 양자화를 쓰는 방식이다. x86 Linux와 NVIDIA GPU가 권장된다.

둘 다 v68을 지원하지 않으면, 시도한 내용과 막힌 지점을 정리해서 알려 준다.

## 보드로 전송

```bash
scp -r <번들 폴더> ubuntu@<보드>:/home/ubuntu/rubikpi-multimodel-devcmp/models/slm_npu/qwen3-0.6b/
```

## 보드에서 확인 (ssh로 직접 실행)

```bash
cd /home/ubuntu/rubikpi-multimodel-devcmp/models/slm_npu/qwen3-0.6b
genie-t2t-run -c genie_config.json -p $'<|im_start|>user\nSay hello in one short sentence.<|im_end|>\n<|im_start|>assistant\n'
```

정상적인 문장이 나오고 KPIS(prompt processing / token generation 속도)가 출력되면 된다.

## 지켜야 할 것

- 보드의 QAIRT 시스템 패키지(2.46)를 바꾸거나 업그레이드하지 않는다. 기존 NPU 비전 경로가 이 버전에 맞춰져 있다.
- 보드의 `~/rubikpi-multimodel-v2`, `~/rubikpi-multimodel`은 건드리지 않는다. 번들은 위 경로에만 둔다.

## 끝나면 알려 줄 것

- 사용한 방법, QAIRT 버전, 양자화 방식, 컨텍스트 길이, AR 크기
- 파일 목록과 sha256
- 보드에서 `genie-t2t-run`을 돌린 결과: 출력 문장, prompt processing / token generation 속도

## 그다음 (보드 쪽에서 할 일, 참고)

번들이 오면 보드의 `rubikpi-multimodel-devcmp`에 `slm.device = npu`를 추가한다. Genie C API(`GenieDialog_*`)를 쓰고, 고정 프롬프트 앞부분은 `GenieDialog_save/restore`로 재사용한다. 그런 다음 "Only NPU"와 "비전 GPU + SLM NPU" 배치를 기존 배치와 같은 영상, 같은 조건으로 측정한다.
