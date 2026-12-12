---
library_name: pytorch
license: mit
tags:
- real_time
- android
pipeline_tag: image-segmentation

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ddrnet23_slim/web-assets/model_demo.png)

# DDRNet23-Slim: Optimized for Qualcomm Devices

DDRNet23Slim is a machine learning model that segments an image into semantic classes, specifically designed for road-based scenes. It is designed for the application of self-driving cars.

This is based on the implementation of DDRNet23-Slim found [here](https://github.com/chenjun2hao/DDRNet.pytorch).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/ddrnet23_slim) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ddrnet23_slim/releases/v0.67.0/ddrnet23_slim-onnx-float.zip)
| ONNX | w8a8 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ddrnet23_slim/releases/v0.67.0/ddrnet23_slim-onnx-w8a8.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ddrnet23_slim/releases/v0.67.0/ddrnet23_slim-qnn_dlc-float.zip)
| QNN_DLC | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ddrnet23_slim/releases/v0.67.0/ddrnet23_slim-qnn_dlc-w8a8.zip)
| TFLITE | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ddrnet23_slim/releases/v0.67.0/ddrnet23_slim-tflite-float.zip)
| TFLITE | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ddrnet23_slim/releases/v0.67.0/ddrnet23_slim-tflite-w8a8.zip)

For more device-specific assets and performance metrics, visit **[DDRNet23-Slim on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/ddrnet23_slim)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/ddrnet23_slim) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [DDRNet23-Slim on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/ddrnet23_slim) for usage instructions.

## Model Details

**Model Type:** Model_use_case.semantic_segmentation

**Model Stats:**
- Inference latency: RealTime
- Input resolution: 2048x1024
- Model checkpoint: DDRNet23s_imagenet.pth
- Model size (float): 21.7 MB
- Model size (w8a8): 6.11 MB
- Number of output classes: 19
- Number of parameters: 6.13M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| DDRNet23-Slim | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 9.177 ms | 5 - 207 MB | NPU
| DDRNet23-Slim | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 13.625 ms | 7 - 189 MB | NPU
| DDRNet23-Slim | ONNX | float | Snapdragon® X2 Elite | 9.626 ms | 24 - 24 MB | NPU
| DDRNet23-Slim | ONNX | float | Snapdragon® X Elite | 24.907 ms | 24 - 24 MB | NPU
| DDRNet23-Slim | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 19.643 ms | 29 - 289 MB | NPU
| DDRNet23-Slim | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 35.534 ms | 24 - 289 MB | NPU
| DDRNet23-Slim | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 31.77 ms | 24 - 52 MB | NPU
| DDRNet23-Slim | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 25.583 ms | 24 - 26 MB | NPU
| DDRNet23-Slim | ONNX | float | Qualcomm® QCS8450 | 35.534 ms | 24 - 289 MB | NPU
| DDRNet23-Slim | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 32.227 ms | 24 - 51 MB | NPU
| DDRNet23-Slim | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 24.907 ms | 24 - 24 MB | NPU
| DDRNet23-Slim | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 13.625 ms | 7 - 189 MB | NPU
| DDRNet23-Slim | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 9.026 ms | 31 - 213 MB | NPU
| DDRNet23-Slim | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 9.96 ms | 29 - 209 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 26.598 ms | 1 - 202 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 39.921 ms | 1 - 196 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Snapdragon® X2 Elite | 26.954 ms | 7 - 7 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Snapdragon® X Elite | 53.208 ms | 7 - 7 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Snapdragon® 8 Gen 3 Mobile | 37.856 ms | 2 - 240 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Snapdragon® 8 Gen 1 Mobile | 52.949 ms | 8 - 246 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 109.772 ms | 6 - 9 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 49.51 ms | 6 - 10 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 51.148 ms | 6 - 16 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Qualcomm® QCS8450 | 52.949 ms | 8 - 246 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 52.179 ms | 6 - 10 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 53.208 ms | 7 - 7 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 199.755 ms | 6 - 195 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 53.258 ms | 7 - 210 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 39.921 ms | 1 - 196 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Snapdragon® 7 Gen 4 Mobile | 53.258 ms | 7 - 210 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 34.658 ms | 6 - 195 MB | NPU
| DDRNet23-Slim | ONNX | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 54.349 ms | 7 - 190 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 8.978 ms | 0 - 221 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 12.882 ms | 22 - 231 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Snapdragon® X2 Elite | 10.696 ms | 24 - 24 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Snapdragon® X Elite | 26.458 ms | 24 - 24 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 22.473 ms | 24 - 290 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 35.259 ms | 24 - 292 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 32.674 ms | 24 - 53 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 25.577 ms | 24 - 27 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Qualcomm® SA8775P | 33.345 ms | 24 - 213 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Qualcomm® SA8650P | 33.345 ms | 24 - 213 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Qualcomm® SA8255P | 33.345 ms | 24 - 213 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Qualcomm® QCS8450 | 35.259 ms | 24 - 292 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 34.15 ms | 24 - 53 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 26.458 ms | 24 - 24 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 12.882 ms | 22 - 231 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Qualcomm® SA8295P | 36.118 ms | 24 - 222 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 7.715 ms | 7 - 215 MB | NPU
| DDRNet23-Slim | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 11.704 ms | 24 - 209 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 28.309 ms | 6 - 231 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 39.189 ms | 6 - 215 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Snapdragon® X2 Elite | 28.944 ms | 6 - 6 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Snapdragon® X Elite | 58.346 ms | 6 - 6 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Snapdragon® 8 Gen 3 Mobile | 42.321 ms | 6 - 247 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Snapdragon® 8 Gen 1 Mobile | 56.428 ms | 6 - 246 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 114.513 ms | 6 - 15 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 55.082 ms | 6 - 16 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 55.683 ms | 6 - 8 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Qualcomm® QCS8450 | 56.428 ms | 6 - 246 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 57.196 ms | 6 - 15 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 58.346 ms | 6 - 6 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 215.691 ms | 6 - 185 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 57.102 ms | 6 - 209 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 39.189 ms | 6 - 215 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Qualcomm® SA8295P | 63.26 ms | 6 - 201 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Snapdragon® 7 Gen 4 Mobile | 57.102 ms | 6 - 209 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 51.928 ms | 6 - 99 MB | NPU
| DDRNet23-Slim | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 56.721 ms | 6 - 184 MB | NPU
| DDRNet23-Slim | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 9.015 ms | 1 - 228 MB | NPU
| DDRNet23-Slim | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 12.798 ms | 1 - 214 MB | NPU
| DDRNet23-Slim | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 22.584 ms | 10 - 282 MB | NPU
| DDRNet23-Slim | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 35.116 ms | 3 - 279 MB | NPU
| DDRNet23-Slim | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 32.819 ms | 0 - 42 MB | NPU
| DDRNet23-Slim | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 25.756 ms | 3 - 19 MB | NPU
| DDRNet23-Slim | TFLITE | float | Qualcomm® QCS8450 | 35.116 ms | 3 - 279 MB | NPU
| DDRNet23-Slim | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 34.702 ms | 0 - 41 MB | NPU
| DDRNet23-Slim | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 12.798 ms | 1 - 214 MB | NPU
| DDRNet23-Slim | TFLITE | float | Qualcomm® SA7255P | 541.856 ms | 3 - 31 MB | GPU
| DDRNet23-Slim | TFLITE | float | Qualcomm® SA8295P | 35.795 ms | 2 - 206 MB | NPU
| DDRNet23-Slim | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 7.805 ms | 2 - 214 MB | NPU
| DDRNet23-Slim | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 11.539 ms | 2 - 192 MB | NPU

## License
* The license for the original implementation of DDRNet23-Slim can be found
  [here](https://github.com/chenjun2hao/DDRNet.pytorch/blob/main/LICENSE).

## References
* [Deep Dual-resolution Networks for Real-time and Accurate Semantic Segmentation of Road Scenes](https://arxiv.org/abs/2101.06085)
* [Source Model Implementation](https://github.com/chenjun2hao/DDRNet.pytorch)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
