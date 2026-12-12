---
library_name: pytorch
license: mit
tags:
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/web-assets/model_demo.png)

# CenterNet-2D: Optimized for Qualcomm Devices

CenterNet-2D is machine learning model that detects objects by finding their center points.

This is based on the implementation of CenterNet-2D found [here](https://github.com/xingyizhou/CenterNet).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/centernet_2d) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| PRECOMPILED_QNN_ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-precompiled_qnn_onnx-float-qualcomm_snapdragon_8_elite_gen5_for_galaxy.zip)
| PRECOMPILED_QNN_ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-precompiled_qnn_onnx-float-qualcomm_snapdragon_8_elite_for_galaxy.zip)
| PRECOMPILED_QNN_ONNX | float | Snapdragon® X2 Elite | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-precompiled_qnn_onnx-float-qualcomm_snapdragon_x2_elite.zip)
| PRECOMPILED_QNN_ONNX | float | Snapdragon® X Elite | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-precompiled_qnn_onnx-float-qualcomm_snapdragon_x_elite.zip)
| PRECOMPILED_QNN_ONNX | float | Snapdragon® 8 Gen 3 Mobile | QAIRT 2.50, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-precompiled_qnn_onnx-float-qualcomm_snapdragon_8gen3.zip)
| PRECOMPILED_QNN_ONNX | float | Snapdragon® 8 Gen 1 Mobile | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-precompiled_qnn_onnx-float-qualcomm_snapdragon_8gen1.zip)
| PRECOMPILED_QNN_ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-precompiled_qnn_onnx-float-qualcomm_qcs8275.zip)
| PRECOMPILED_QNN_ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-precompiled_qnn_onnx-float-qualcomm_qcs8550_proxy.zip)
| PRECOMPILED_QNN_ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-precompiled_qnn_onnx-float-qualcomm_qcs9075.zip)
| PRECOMPILED_QNN_ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-precompiled_qnn_onnx-float-qualcomm_snapdragon_8_elite_extreme_gen6.zip)
| PRECOMPILED_QNN_ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-precompiled_qnn_onnx-float-qualcomm_snapdragon_8_elite_gen6.zip)
| QNN_CONTEXT_BINARY | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_snapdragon_8_elite_gen5_for_galaxy.zip)
| QNN_CONTEXT_BINARY | float | Snapdragon® 8 Elite For Galaxy Mobile | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_snapdragon_8_elite_for_galaxy.zip)
| QNN_CONTEXT_BINARY | float | Snapdragon® X2 Elite | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_snapdragon_x2_elite.zip)
| QNN_CONTEXT_BINARY | float | Snapdragon® X Elite | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_snapdragon_x_elite.zip)
| QNN_CONTEXT_BINARY | float | Snapdragon® 8 Gen 3 Mobile | QAIRT 2.50 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_snapdragon_8gen3.zip)
| QNN_CONTEXT_BINARY | float | Snapdragon® 8 Gen 1 Mobile | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_snapdragon_8gen1.zip)
| QNN_CONTEXT_BINARY | float | Qualcomm® Dragonwing™ IQ-8275 | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_qcs8275.zip)
| QNN_CONTEXT_BINARY | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_qcs8550_proxy.zip)
| QNN_CONTEXT_BINARY | float | Qualcomm® SA8775P | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_sa8775p.zip)
| QNN_CONTEXT_BINARY | float | Qualcomm® Dragonwing™ IQ-9075 | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_qcs9075.zip)
| QNN_CONTEXT_BINARY | float | Qualcomm® SA7255P | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_sa7255p.zip)
| QNN_CONTEXT_BINARY | float | Qualcomm® SA8295P | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_sa8295p.zip)
| QNN_CONTEXT_BINARY | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_snapdragon_8_elite_extreme_gen6.zip)
| QNN_CONTEXT_BINARY | float | Snapdragon® 8 Elite Gen 6 Mobile | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/centernet_2d/releases/v0.67.0/centernet_2d-qnn_context_binary-float-qualcomm_snapdragon_8_elite_gen6.zip)

For more device-specific assets and performance metrics, visit **[CenterNet-2D on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/centernet_2d)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/centernet_2d) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [CenterNet-2D on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/centernet_2d) for usage instructions.

## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Input resolution: 1 x 3 x 512 x 512
- Model checkpoint: ctdet_coco_dla_2x.pth
- Model size: 37.6 MB
- Number of parameters: 20.2M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 176.686 ms | 14 - 21 MB | NPU
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 203.485 ms | 15 - 21 MB | NPU
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Snapdragon® X2 Elite | 158.674 ms | 35 - 35 MB | NPU
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Snapdragon® X Elite | 324.422 ms | 54 - 54 MB | NPU
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Snapdragon® 8 Gen 3 Mobile | 194.371 ms | 16 - 23 MB | NPU
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Snapdragon® 8 Gen 1 Mobile | 371.794 ms | 15 - 29 MB | NPU
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 316.979 ms | 6 - 13 MB | NPU
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 335.755 ms | 0 - 62 MB | NPU
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Qualcomm® QCS8450 | 371.794 ms | 15 - 29 MB | NPU
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 307.324 ms | 10 - 16 MB | NPU
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 324.422 ms | 54 - 54 MB | NPU
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 203.485 ms | 15 - 21 MB | NPU
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 122.317 ms | 19 - 26 MB | NPU
| CenterNet-2D | PRECOMPILED_QNN_ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 176.937 ms | 19 - 25 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 175.983 ms | 3 - 11 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Snapdragon® 8 Elite For Galaxy Mobile | 205.301 ms | 0 - 13 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Snapdragon® X2 Elite | 157.459 ms | 3 - 3 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Snapdragon® X Elite | 323.91 ms | 3 - 3 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Snapdragon® 8 Gen 3 Mobile | 195.437 ms | 3 - 11 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Snapdragon® 8 Gen 1 Mobile | 374.815 ms | 3 - 12 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Qualcomm® Dragonwing™ IQ-8275 | 315.705 ms | 3 - 14 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 337.338 ms | 3 - 10 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Qualcomm® SA8650P | 279.954 ms | 1 - 10 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Qualcomm® SA8255P | 279.954 ms | 1 - 10 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Qualcomm® QCS8450 | 374.815 ms | 3 - 12 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Qualcomm® Dragonwing™ IQ-9075 | 306.309 ms | 3 - 14 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Qualcomm® Dragonwing™ IQ-X7181 | 323.91 ms | 3 - 3 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Qualcomm® Dragonwing™ Q-8750 | 205.301 ms | 0 - 13 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Qualcomm® SA8295P | 382.377 ms | 0 - 6 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 120.301 ms | 5 - 14 MB | NPU
| CenterNet-2D | QNN_CONTEXT_BINARY | float | Snapdragon® 8 Elite Gen 6 Mobile | 176.903 ms | 3 - 12 MB | NPU

## License
* The license for the original implementation of CenterNet-2D can be found
  [here](https://github.com/xingyizhou/CenterNet/blob/master/LICENSE).

## References
* [Objects as Points](https://arxiv.org/abs/1904.07850)
* [Source Model Implementation](https://github.com/xingyizhou/CenterNet)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
