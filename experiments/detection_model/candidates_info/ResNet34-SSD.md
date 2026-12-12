---
library_name: pytorch
license: apache-2.0
tags:
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/resnet34_ssd1200/web-assets/model_demo.png)

# ResNet34-SSD: Optimized for Qualcomm Devices

ResNet34-SSD is a single-stage object detection model that integrates the ResNet34 backbone with the SSD (Single Shot MultiBox Detector) framework. It is optimized for real-time detection tasks and supports multiple deployment backends including PyTorch, TensorFlow, and ONNX.

This is based on the implementation of ResNet34-SSD found [here](https://github.com/mlcommons/inference/tree/33894a19c4af6207f7cfdda75f84570f04836de5/vision/classification_and_detection).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/resnet34_ssd1200) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/resnet34_ssd1200/releases/v0.67.0/resnet34_ssd1200-onnx-float.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/resnet34_ssd1200/releases/v0.67.0/resnet34_ssd1200-qnn_dlc-float.zip)
| TFLITE | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/resnet34_ssd1200/releases/v0.67.0/resnet34_ssd1200-tflite-float.zip)

For more device-specific assets and performance metrics, visit **[ResNet34-SSD on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/resnet34_ssd1200)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/resnet34_ssd1200) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [ResNet34-SSD on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/resnet34_ssd1200) for usage instructions.

## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Input resolution: 1x3x1200x1200
- Model checkpoint: resnet34-ssd1200
- Model size (float): 76.2 MB
- Number of parameters: 20.0M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| ResNet34-SSD | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 33.777 ms | 1 - 277 MB | NPU
| ResNet34-SSD | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 44.87 ms | 2 - 250 MB | NPU
| ResNet34-SSD | ONNX | float | Snapdragon® X2 Elite | 36.651 ms | 17 - 17 MB | NPU
| ResNet34-SSD | ONNX | float | Snapdragon® X Elite | 72.024 ms | 28 - 28 MB | NPU
| ResNet34-SSD | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 50.488 ms | 18 - 384 MB | NPU
| ResNet34-SSD | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 115.379 ms | 1 - 291 MB | NPU
| ResNet34-SSD | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 129.08 ms | 16 - 37 MB | NPU
| ResNet34-SSD | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 72.944 ms | 17 - 19 MB | NPU
| ResNet34-SSD | ONNX | float | Qualcomm® QCS8450 | 115.379 ms | 1 - 291 MB | NPU
| ResNet34-SSD | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 72.024 ms | 28 - 28 MB | NPU
| ResNet34-SSD | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 44.87 ms | 2 - 250 MB | NPU
| ResNet34-SSD | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 30.143 ms | 0 - 251 MB | NPU
| ResNet34-SSD | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 32.731 ms | 18 - 270 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 30.887 ms | 12 - 326 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 41.344 ms | 13 - 282 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Snapdragon® X2 Elite | 37.69 ms | 17 - 17 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Snapdragon® X Elite | 67.649 ms | 17 - 17 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 55.524 ms | 16 - 368 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 112.126 ms | 4 - 310 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 121.978 ms | 17 - 36 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 66.768 ms | 17 - 19 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Qualcomm® SA8775P | 109.815 ms | 16 - 286 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Qualcomm® SA8650P | 109.815 ms | 16 - 286 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Qualcomm® SA8255P | 109.815 ms | 16 - 286 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Qualcomm® QCS8450 | 112.126 ms | 4 - 310 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 110.796 ms | 17 - 36 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 67.649 ms | 17 - 17 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 41.344 ms | 13 - 282 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Qualcomm® SA7255P | 409.55 ms | 16 - 279 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Qualcomm® SA8295P | 121.903 ms | 0 - 209 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 25.195 ms | 17 - 288 MB | NPU
| ResNet34-SSD | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 38.002 ms | 8 - 362 MB | NPU
| ResNet34-SSD | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 30.267 ms | 0 - 315 MB | NPU
| ResNet34-SSD | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 39.231 ms | 0 - 272 MB | NPU
| ResNet34-SSD | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 50.656 ms | 9 - 402 MB | NPU
| ResNet34-SSD | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 113.346 ms | 1 - 331 MB | NPU
| ResNet34-SSD | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 121.729 ms | 0 - 64 MB | NPU
| ResNet34-SSD | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 67.913 ms | 1 - 4 MB | NPU
| ResNet34-SSD | TFLITE | float | Qualcomm® SA8775P | 110.441 ms | 1 - 262 MB | NPU
| ResNet34-SSD | TFLITE | float | Qualcomm® SA8650P | 110.441 ms | 1 - 262 MB | NPU
| ResNet34-SSD | TFLITE | float | Qualcomm® SA8255P | 110.441 ms | 1 - 262 MB | NPU
| ResNet34-SSD | TFLITE | float | Qualcomm® QCS8450 | 113.346 ms | 1 - 331 MB | NPU
| ResNet34-SSD | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 110.095 ms | 0 - 63 MB | NPU
| ResNet34-SSD | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 39.231 ms | 0 - 272 MB | NPU
| ResNet34-SSD | TFLITE | float | Qualcomm® SA7255P | 997.513 ms | 0 - 91 MB | GPU
| ResNet34-SSD | TFLITE | float | Qualcomm® SA8295P | 122.846 ms | 1 - 213 MB | NPU
| ResNet34-SSD | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 24.6 ms | 0 - 277 MB | NPU
| ResNet34-SSD | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 30.796 ms | 0 - 276 MB | NPU

## License
* The license for the original implementation of ResNet34-SSD can be found
  [here](https://github.com/mlcommons/inference/blob/33894a19c4af6207f7cfdda75f84570f04836de5/LICENSE.md).

## References
* [Source Model Implementation](https://github.com/mlcommons/inference/tree/33894a19c4af6207f7cfdda75f84570f04836de5/vision/classification_and_detection)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
