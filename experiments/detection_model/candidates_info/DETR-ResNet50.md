---
library_name: pytorch
license: apache-2.0
tags:
- bu_auto
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/detr_resnet50/web-assets/model_demo.png)

# DETR-ResNet50: Optimized for Qualcomm Devices

DETR is a machine learning model that can detect objects (trained on COCO dataset).

This is based on the implementation of DETR-ResNet50 found [here](https://github.com/facebookresearch/detr).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/detr_resnet50) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/detr_resnet50/releases/v0.67.0/detr_resnet50-onnx-float.zip)
| ONNX | w8a16_mixed_fp16 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/detr_resnet50/releases/v0.67.0/detr_resnet50-onnx-w8a16_mixed_fp16.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/detr_resnet50/releases/v0.67.0/detr_resnet50-qnn_dlc-float.zip)
| QNN_DLC | w8a16_mixed_fp16 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/detr_resnet50/releases/v0.67.0/detr_resnet50-qnn_dlc-w8a16_mixed_fp16.zip)
| TFLITE | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/detr_resnet50/releases/v0.67.0/detr_resnet50-tflite-float.zip)

For more device-specific assets and performance metrics, visit **[DETR-ResNet50 on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/detr_resnet50)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/detr_resnet50) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [DETR-ResNet50 on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/detr_resnet50) for usage instructions.

## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Input resolution: 480x480
- Model checkpoint: ResNet50
- Model size (float): 158 MB
- Number of parameters: 41.4M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| DETR-ResNet50 | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 8.458 ms | 3 - 277 MB | NPU
| DETR-ResNet50 | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 10.297 ms | 1 - 259 MB | NPU
| DETR-ResNet50 | ONNX | float | Snapdragon® X2 Elite | 8.345 ms | 5 - 5 MB | NPU
| DETR-ResNet50 | ONNX | float | Snapdragon® X Elite | 16.466 ms | 78 - 78 MB | NPU
| DETR-ResNet50 | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 12.998 ms | 0 - 362 MB | NPU
| DETR-ResNet50 | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 27.392 ms | 1 - 312 MB | NPU
| DETR-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 28.431 ms | 5 - 14 MB | NPU
| DETR-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 16.545 ms | 0 - 95 MB | NPU
| DETR-ResNet50 | ONNX | float | Qualcomm® QCS8450 | 27.392 ms | 1 - 312 MB | NPU
| DETR-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 26.645 ms | 5 - 13 MB | NPU
| DETR-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 16.466 ms | 78 - 78 MB | NPU
| DETR-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 10.297 ms | 1 - 259 MB | NPU
| DETR-ResNet50 | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 6.272 ms | 5 - 265 MB | NPU
| DETR-ResNet50 | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 7.694 ms | 1 - 263 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 6.8 ms | 1 - 318 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® 8 Elite For Galaxy Mobile | 9.881 ms | 1 - 296 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® X2 Elite | 7.129 ms | 2 - 2 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® X Elite | 16.545 ms | 45 - 45 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® 8 Gen 3 Mobile | 37.101 ms | 19 - 364 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® 8 Gen 1 Mobile | 25.778 ms | 0 - 349 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ IQ-8275 | 18.769 ms | 1 - 7 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 17.142 ms | 0 - 49 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Qualcomm® QCS8450 | 25.778 ms | 0 - 349 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ IQ-9075 | 18.914 ms | 1 - 6 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ IQ-X7181 | 16.545 ms | 45 - 45 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ Q-8750 | 9.881 ms | 1 - 296 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 6.365 ms | 3 - 298 MB | NPU
| DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® 8 Elite Gen 6 Mobile | 8.889 ms | 3 - 293 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 8.068 ms | 5 - 279 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 10.041 ms | 0 - 260 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Snapdragon® X2 Elite | 9.039 ms | 5 - 5 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Snapdragon® X Elite | 18.748 ms | 5 - 5 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 13.581 ms | 5 - 342 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 28.014 ms | 5 - 297 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 27.282 ms | 5 - 12 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 18.293 ms | 5 - 7 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Qualcomm® SA8775P | 25.988 ms | 1 - 252 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Qualcomm® SA8650P | 25.988 ms | 1 - 252 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Qualcomm® SA8255P | 25.988 ms | 1 - 252 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Qualcomm® QCS8450 | 28.014 ms | 5 - 297 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 26.684 ms | 7 - 14 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 18.748 ms | 5 - 5 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 10.041 ms | 0 - 260 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Qualcomm® SA7255P | 84.941 ms | 0 - 253 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Qualcomm® SA8295P | 31.14 ms | 0 - 217 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 6.598 ms | 5 - 264 MB | NPU
| DETR-ResNet50 | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 8.267 ms | 5 - 269 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 7.509 ms | 2 - 301 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® 8 Elite For Galaxy Mobile | 10.618 ms | 2 - 282 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® X2 Elite | 8.358 ms | 3 - 3 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® X Elite | 19.239 ms | 3 - 3 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® 8 Gen 3 Mobile | 17.762 ms | 2 - 371 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ IQ-8275 | 19.637 ms | 3 - 9 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 19.466 ms | 3 - 5 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® SA8775P | 19.773 ms | 1 - 287 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® SA8650P | 19.773 ms | 1 - 287 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® SA8255P | 19.773 ms | 1 - 287 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ IQ-9075 | 20.422 ms | 5 - 10 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ IQ-X7181 | 19.239 ms | 3 - 3 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ Q-8750 | 10.618 ms | 2 - 282 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® SA7255P | 43.108 ms | 1 - 287 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 7.152 ms | 2 - 280 MB | NPU
| DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® 8 Elite Gen 6 Mobile | 10.142 ms | 2 - 275 MB | NPU
| DETR-ResNet50 | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 7.527 ms | 0 - 303 MB | NPU
| DETR-ResNet50 | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 9.712 ms | 0 - 290 MB | NPU
| DETR-ResNet50 | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 13.575 ms | 0 - 362 MB | NPU
| DETR-ResNet50 | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 27.125 ms | 1 - 314 MB | NPU
| DETR-ResNet50 | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 26.995 ms | 0 - 90 MB | NPU
| DETR-ResNet50 | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 17.745 ms | 0 - 3 MB | NPU
| DETR-ResNet50 | TFLITE | float | Qualcomm® SA8775P | 201.027 ms | 1 - 19 MB | CPU
| DETR-ResNet50 | TFLITE | float | Qualcomm® SA8650P | 201.027 ms | 1 - 19 MB | CPU
| DETR-ResNet50 | TFLITE | float | Qualcomm® SA8255P | 201.027 ms | 1 - 19 MB | CPU
| DETR-ResNet50 | TFLITE | float | Qualcomm® QCS8450 | 27.125 ms | 1 - 314 MB | NPU
| DETR-ResNet50 | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 26.201 ms | 0 - 89 MB | NPU
| DETR-ResNet50 | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 9.712 ms | 0 - 290 MB | NPU
| DETR-ResNet50 | TFLITE | float | Qualcomm® SA7255P | 397.715 ms | 1 - 20 MB | CPU
| DETR-ResNet50 | TFLITE | float | Qualcomm® SA8295P | 28.796 ms | 0 - 238 MB | NPU
| DETR-ResNet50 | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 6.351 ms | 0 - 290 MB | NPU
| DETR-ResNet50 | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 8.023 ms | 0 - 290 MB | NPU

## License
* The license for the original implementation of DETR-ResNet50 can be found
  [here](https://github.com/facebookresearch/detr/blob/main/LICENSE).

## References
* [End-to-End Object Detection with Transformers](https://arxiv.org/abs/2005.12872)
* [Source Model Implementation](https://github.com/facebookresearch/detr)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
