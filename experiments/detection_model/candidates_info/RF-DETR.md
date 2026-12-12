---
library_name: pytorch
license: apache-2.0
tags:
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/rf_detr/web-assets/model_demo.png)

# RF-DETR: Optimized for Qualcomm Devices

DETR is a machine learning model that can detect objects (trained on COCO dataset).

This is based on the implementation of RF-DETR found [here](https://github.com/roboflow/rf-detr).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/rf_detr) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/rf_detr/releases/v0.67.0/rf_detr-onnx-float.zip)
| ONNX | w8a16 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/rf_detr/releases/v0.67.0/rf_detr-onnx-w8a16.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/rf_detr/releases/v0.67.0/rf_detr-qnn_dlc-float.zip)

For more device-specific assets and performance metrics, visit **[RF-DETR on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/rf_detr)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/rf_detr) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [RF-DETR on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/rf_detr) for usage instructions.

## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Input resolution: 512x512
- Model checkpoint: RF-DETR-small
- Model size (float): 110 MB
- Model size (w8a16): 31.8 MB
- Number of parameters: 28.5M
- Supported variants: nano (384x384), small (512x512), medium (576x576), base (560x560)

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| RF-DETR | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 17.901 ms | 11 - 304 MB | NPU
| RF-DETR | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 20.849 ms | 10 - 298 MB | NPU
| RF-DETR | ONNX | float | Snapdragon® X2 Elite | 19.003 ms | 18 - 18 MB | NPU
| RF-DETR | ONNX | float | Snapdragon® X Elite | 38.074 ms | 58 - 58 MB | NPU
| RF-DETR | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 28.956 ms | 0 - 391 MB | NPU
| RF-DETR | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 68.583 ms | 13 - 424 MB | NPU
| RF-DETR | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 47.643 ms | 9 - 16 MB | NPU
| RF-DETR | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 38.21 ms | 11 - 14 MB | NPU
| RF-DETR | ONNX | float | Qualcomm® QCS8450 | 68.583 ms | 13 - 424 MB | NPU
| RF-DETR | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 47.659 ms | 11 - 18 MB | NPU
| RF-DETR | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 38.074 ms | 58 - 58 MB | NPU
| RF-DETR | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 20.849 ms | 10 - 298 MB | NPU
| RF-DETR | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 14.254 ms | 8 - 298 MB | NPU
| RF-DETR | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 21.025 ms | 4 - 310 MB | NPU
| RF-DETR | ONNX | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 15.242 ms | 4 - 360 MB | NPU
| RF-DETR | ONNX | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 17.244 ms | 7 - 354 MB | NPU
| RF-DETR | ONNX | w8a16 | Snapdragon® X2 Elite | 15.184 ms | 8 - 8 MB | NPU
| RF-DETR | ONNX | w8a16 | Snapdragon® X Elite | 30.164 ms | 31 - 31 MB | NPU
| RF-DETR | ONNX | w8a16 | Snapdragon® 8 Gen 1 Mobile | 37.407 ms | 6 - 442 MB | NPU
| RF-DETR | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 125.026 ms | 6 - 11 MB | NPU
| RF-DETR | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 31.764 ms | 5 - 10 MB | NPU
| RF-DETR | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 31.176 ms | 6 - 9 MB | NPU
| RF-DETR | ONNX | w8a16 | Qualcomm® QCS8450 | 37.407 ms | 6 - 442 MB | NPU
| RF-DETR | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 35.25 ms | 5 - 9 MB | NPU
| RF-DETR | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 30.164 ms | 31 - 31 MB | NPU
| RF-DETR | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 313.163 ms | 0 - 483 MB | NPU
| RF-DETR | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 39.233 ms | 7 - 419 MB | NPU
| RF-DETR | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 17.244 ms | 7 - 354 MB | NPU
| RF-DETR | ONNX | w8a16 | Snapdragon® 7 Gen 4 Mobile | 39.233 ms | 7 - 419 MB | NPU
| RF-DETR | ONNX | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 10.725 ms | 6 - 388 MB | NPU
| RF-DETR | ONNX | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 15.627 ms | 6 - 398 MB | NPU
| RF-DETR | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 16.878 ms | 3 - 338 MB | NPU
| RF-DETR | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 19.626 ms | 3 - 335 MB | NPU
| RF-DETR | QNN_DLC | float | Snapdragon® X2 Elite | 17.666 ms | 3 - 3 MB | NPU
| RF-DETR | QNN_DLC | float | Snapdragon® X Elite | 37.126 ms | 3 - 3 MB | NPU
| RF-DETR | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 29.022 ms | 0 - 447 MB | NPU
| RF-DETR | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 62.647 ms | 0 - 448 MB | NPU
| RF-DETR | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 43.506 ms | 3 - 9 MB | NPU
| RF-DETR | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 35.69 ms | 3 - 5 MB | NPU
| RF-DETR | QNN_DLC | float | Qualcomm® SA8650P | 47.412 ms | 1 - 330 MB | NPU
| RF-DETR | QNN_DLC | float | Qualcomm® SA8255P | 47.412 ms | 1 - 330 MB | NPU
| RF-DETR | QNN_DLC | float | Qualcomm® QCS8450 | 62.647 ms | 0 - 448 MB | NPU
| RF-DETR | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 41.881 ms | 5 - 10 MB | NPU
| RF-DETR | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 37.126 ms | 3 - 3 MB | NPU
| RF-DETR | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 19.626 ms | 3 - 335 MB | NPU
| RF-DETR | QNN_DLC | float | Qualcomm® SA8295P | 64.682 ms | 0 - 337 MB | NPU
| RF-DETR | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 13.076 ms | 3 - 334 MB | NPU
| RF-DETR | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 18.838 ms | 3 - 355 MB | NPU

## License
* The license for the original implementation of RF-DETR can be found
  [here](https://github.com/roboflow/rf-detr/blob/develop/LICENSE).

## References
* [RF-DETR A SOTA Real-Time Object Detection Model](https://blog.roboflow.com/rf-detr/)
* [Source Model Implementation](https://github.com/roboflow/rf-detr)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
