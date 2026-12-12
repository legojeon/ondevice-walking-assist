---
library_name: pytorch
license: bsd-3-clause
tags:
- android
pipeline_tag: image-segmentation

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s/web-assets/model_demo.png)

# FFNet-78S: Optimized for Qualcomm Devices

FFNet-78S is a "fuss-free network" that segments street scene images with per-pixel classes like road, sidewalk, and pedestrian. Trained on the Cityscapes dataset.

This is based on the implementation of FFNet-78S found [here](https://github.com/Qualcomm-AI-research/FFNet).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/ffnet_78s) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s/releases/v0.67.0/ffnet_78s-onnx-float.zip)
| ONNX | w8a8 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s/releases/v0.67.0/ffnet_78s-onnx-w8a8.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s/releases/v0.67.0/ffnet_78s-qnn_dlc-float.zip)
| QNN_DLC | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s/releases/v0.67.0/ffnet_78s-qnn_dlc-w8a8.zip)
| TFLITE | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s/releases/v0.67.0/ffnet_78s-tflite-float.zip)
| TFLITE | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s/releases/v0.67.0/ffnet_78s-tflite-w8a8.zip)

For more device-specific assets and performance metrics, visit **[FFNet-78S on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/ffnet_78s)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/ffnet_78s) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [FFNet-78S on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/ffnet_78s) for usage instructions.

## Model Details

**Model Type:** Model_use_case.semantic_segmentation

**Model Stats:**
- Input resolution: 2048x1024
- Model checkpoint: ffnet78S_dBBB_cityscapes_state_dict_quarts
- Model size (float): 105 MB
- Model size (w8a8): 26.7 MB
- Number of output classes: 19
- Number of parameters: 27.5M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| FFNet-78S | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 14.278 ms | 5 - 221 MB | NPU
| FFNet-78S | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 18.778 ms | 6 - 200 MB | NPU
| FFNet-78S | ONNX | float | Snapdragon® X2 Elite | 15.688 ms | 24 - 24 MB | NPU
| FFNet-78S | ONNX | float | Snapdragon® X Elite | 34.717 ms | 31 - 31 MB | NPU
| FFNet-78S | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 25.923 ms | 13 - 296 MB | NPU
| FFNet-78S | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 54.262 ms | 0 - 273 MB | NPU
| FFNet-78S | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 55.451 ms | 24 - 52 MB | NPU
| FFNet-78S | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 35.091 ms | 24 - 54 MB | NPU
| FFNet-78S | ONNX | float | Qualcomm® QCS8450 | 54.262 ms | 0 - 273 MB | NPU
| FFNet-78S | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 51.932 ms | 24 - 51 MB | NPU
| FFNet-78S | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 34.717 ms | 31 - 31 MB | NPU
| FFNet-78S | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 18.778 ms | 6 - 200 MB | NPU
| FFNet-78S | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 13.084 ms | 12 - 206 MB | NPU
| FFNet-78S | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 14.46 ms | 31 - 224 MB | NPU
| FFNet-78S | ONNX | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 4.255 ms | 2 - 212 MB | NPU
| FFNet-78S | ONNX | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 5.723 ms | 1 - 209 MB | NPU
| FFNet-78S | ONNX | w8a8 | Snapdragon® X2 Elite | 4.784 ms | 7 - 7 MB | NPU
| FFNet-78S | ONNX | w8a8 | Snapdragon® X Elite | 12.187 ms | 22 - 22 MB | NPU
| FFNet-78S | ONNX | w8a8 | Snapdragon® 8 Gen 3 Mobile | 7.585 ms | 9 - 291 MB | NPU
| FFNet-78S | ONNX | w8a8 | Snapdragon® 8 Gen 1 Mobile | 16.282 ms | 7 - 293 MB | NPU
| FFNet-78S | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 49.493 ms | 6 - 9 MB | NPU
| FFNet-78S | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 11.297 ms | 6 - 10 MB | NPU
| FFNet-78S | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 11.64 ms | 6 - 151 MB | NPU
| FFNet-78S | ONNX | w8a8 | Qualcomm® QCS8450 | 16.282 ms | 7 - 293 MB | NPU
| FFNet-78S | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 12.863 ms | 6 - 10 MB | NPU
| FFNet-78S | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 12.187 ms | 22 - 22 MB | NPU
| FFNet-78S | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 150.983 ms | 4 - 230 MB | NPU
| FFNet-78S | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 16.462 ms | 7 - 238 MB | NPU
| FFNet-78S | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 5.723 ms | 1 - 209 MB | NPU
| FFNet-78S | ONNX | w8a8 | Snapdragon® 7 Gen 4 Mobile | 16.462 ms | 7 - 238 MB | NPU
| FFNet-78S | ONNX | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 3.646 ms | 6 - 210 MB | NPU
| FFNet-78S | ONNX | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 5.17 ms | 7 - 205 MB | NPU
| FFNet-78S | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 13.621 ms | 18 - 246 MB | NPU
| FFNet-78S | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 18.992 ms | 18 - 234 MB | NPU
| FFNet-78S | QNN_DLC | float | Snapdragon® X2 Elite | 16.386 ms | 24 - 24 MB | NPU
| FFNet-78S | QNN_DLC | float | Snapdragon® X Elite | 36.035 ms | 24 - 24 MB | NPU
| FFNet-78S | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 29.431 ms | 16 - 298 MB | NPU
| FFNet-78S | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 54.316 ms | 4 - 279 MB | NPU
| FFNet-78S | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 57.193 ms | 24 - 53 MB | NPU
| FFNet-78S | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 34.929 ms | 24 - 26 MB | NPU
| FFNet-78S | QNN_DLC | float | Qualcomm® SA8775P | 53.617 ms | 24 - 221 MB | NPU
| FFNet-78S | QNN_DLC | float | Qualcomm® SA8650P | 53.617 ms | 24 - 221 MB | NPU
| FFNet-78S | QNN_DLC | float | Qualcomm® SA8255P | 53.617 ms | 24 - 221 MB | NPU
| FFNet-78S | QNN_DLC | float | Qualcomm® QCS8450 | 54.316 ms | 4 - 279 MB | NPU
| FFNet-78S | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 54.72 ms | 24 - 53 MB | NPU
| FFNet-78S | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 36.035 ms | 24 - 24 MB | NPU
| FFNet-78S | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 18.992 ms | 18 - 234 MB | NPU
| FFNet-78S | QNN_DLC | float | Qualcomm® SA7255P | 177.286 ms | 24 - 221 MB | NPU
| FFNet-78S | QNN_DLC | float | Qualcomm® SA8295P | 58.954 ms | 24 - 218 MB | NPU
| FFNet-78S | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 11.938 ms | 7 - 225 MB | NPU
| FFNet-78S | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 15.355 ms | 12 - 208 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 6.029 ms | 6 - 238 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 8.091 ms | 6 - 228 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Snapdragon® X2 Elite | 7.148 ms | 6 - 6 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Snapdragon® X Elite | 17.678 ms | 6 - 6 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Snapdragon® 8 Gen 3 Mobile | 11.724 ms | 6 - 282 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Snapdragon® 8 Gen 1 Mobile | 19.875 ms | 6 - 283 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 53.342 ms | 6 - 15 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 16.692 ms | 6 - 16 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 16.715 ms | 6 - 8 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® SA8775P | 17.248 ms | 6 - 215 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® SA8650P | 17.248 ms | 6 - 215 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® SA8255P | 17.248 ms | 6 - 215 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® QCS8450 | 19.875 ms | 6 - 283 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 17.967 ms | 6 - 15 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 17.678 ms | 6 - 6 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 146.808 ms | 6 - 221 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 21.761 ms | 6 - 235 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 8.091 ms | 6 - 228 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® SA7255P | 38.958 ms | 6 - 215 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Qualcomm® SA8295P | 23.26 ms | 6 - 219 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Snapdragon® 7 Gen 4 Mobile | 21.761 ms | 6 - 235 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 4.897 ms | 6 - 111 MB | NPU
| FFNet-78S | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 7.614 ms | 6 - 195 MB | NPU
| FFNet-78S | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 13.607 ms | 2 - 260 MB | NPU
| FFNet-78S | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 18.946 ms | 2 - 252 MB | NPU
| FFNet-78S | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 29.647 ms | 1 - 363 MB | NPU
| FFNet-78S | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 53.782 ms | 3 - 356 MB | NPU
| FFNet-78S | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 57.008 ms | 0 - 83 MB | NPU
| FFNet-78S | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 36.286 ms | 0 - 2 MB | NPU
| FFNet-78S | TFLITE | float | Qualcomm® QCS8450 | 53.782 ms | 3 - 356 MB | NPU
| FFNet-78S | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 55.239 ms | 0 - 83 MB | NPU
| FFNet-78S | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 18.946 ms | 2 - 252 MB | NPU
| FFNet-78S | TFLITE | float | Qualcomm® SA7255P | 177.427 ms | 3 - 231 MB | NPU
| FFNet-78S | TFLITE | float | Qualcomm® SA8295P | 58.987 ms | 3 - 230 MB | NPU
| FFNet-78S | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 11.982 ms | 2 - 253 MB | NPU
| FFNet-78S | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 15.464 ms | 2 - 231 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 3.771 ms | 1 - 229 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 4.938 ms | 1 - 222 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Snapdragon® 8 Gen 3 Mobile | 6.471 ms | 1 - 279 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Snapdragon® 8 Gen 1 Mobile | 11.441 ms | 1 - 282 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 37.774 ms | 1 - 37 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 9.525 ms | 1 - 38 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 9.068 ms | 1 - 3 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Qualcomm® QCS8450 | 11.441 ms | 1 - 282 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 9.375 ms | 1 - 37 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 144.391 ms | 1 - 212 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 14.324 ms | 1 - 226 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 4.938 ms | 1 - 222 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Qualcomm® SA7255P | 26.167 ms | 1 - 209 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Qualcomm® SA8295P | 14.88 ms | 1 - 213 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Snapdragon® 7 Gen 4 Mobile | 14.324 ms | 1 - 226 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.819 ms | 1 - 104 MB | NPU
| FFNet-78S | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 3.732 ms | 1 - 190 MB | NPU

## License
* The license for the original implementation of FFNet-78S can be found
  [here](https://github.com/Qualcomm-AI-research/FFNet/blob/master/LICENSE).

## References
* [Simple and Efficient Architectures for Semantic Segmentation](https://arxiv.org/abs/2206.08236)
* [Source Model Implementation](https://github.com/Qualcomm-AI-research/FFNet)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
