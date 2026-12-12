---
library_name: pytorch
license: apache-2.0
tags:
- real_time
- android
pipeline_tag: image-segmentation

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/segformer_base/web-assets/model_demo.png)

# Segformer-Base: Optimized for Qualcomm Devices

Segformer Base is a machine learning model that predicts masks and classes of objects in an image.

This is based on the implementation of Segformer-Base found [here](https://github.com/huggingface/transformers/tree/main/src/transformers/models/segformer).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/segformer_base) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/segformer_base/releases/v0.67.0/segformer_base-onnx-float.zip)
| ONNX | w8a16 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/segformer_base/releases/v0.67.0/segformer_base-onnx-w8a16.zip)
| ONNX | w8a8 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/segformer_base/releases/v0.67.0/segformer_base-onnx-w8a8.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/segformer_base/releases/v0.67.0/segformer_base-qnn_dlc-float.zip)
| QNN_DLC | w8a16 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/segformer_base/releases/v0.67.0/segformer_base-qnn_dlc-w8a16.zip)
| QNN_DLC | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/segformer_base/releases/v0.67.0/segformer_base-qnn_dlc-w8a8.zip)
| TFLITE | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/segformer_base/releases/v0.67.0/segformer_base-tflite-float.zip)
| TFLITE | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/segformer_base/releases/v0.67.0/segformer_base-tflite-w8a8.zip)

For more device-specific assets and performance metrics, visit **[Segformer-Base on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/segformer_base)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/segformer_base) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [Segformer-Base on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/segformer_base) for usage instructions.

## Model Details

**Model Type:** Model_use_case.semantic_segmentation

**Model Stats:**
- Input resolution: 512x512
- Model checkpoint: nvidia/segformer-b0-finetuned-ade-512-512
- Model size (float): 14.4 MB
- Model size (w8a16): 4.57 MB
- Model size (w8a8): 3.90 MB
- Number of output classes: 150
- Number of parameters: 3.75M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| Segformer-Base | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 12.719 ms | 21 - 566 MB | NPU
| Segformer-Base | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 14.484 ms | 21 - 567 MB | NPU
| Segformer-Base | ONNX | float | Snapdragon® X2 Elite | 13.342 ms | 35 - 35 MB | NPU
| Segformer-Base | ONNX | float | Snapdragon® X Elite | 25.484 ms | 35 - 35 MB | NPU
| Segformer-Base | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 17.846 ms | 23 - 631 MB | NPU
| Segformer-Base | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 26.896 ms | 23 - 629 MB | NPU
| Segformer-Base | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 27.002 ms | 22 - 26 MB | NPU
| Segformer-Base | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 24.505 ms | 19 - 254 MB | NPU
| Segformer-Base | ONNX | float | Qualcomm® QCS8450 | 26.896 ms | 23 - 629 MB | NPU
| Segformer-Base | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 29.875 ms | 24 - 28 MB | NPU
| Segformer-Base | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 25.484 ms | 35 - 35 MB | NPU
| Segformer-Base | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 14.484 ms | 21 - 567 MB | NPU
| Segformer-Base | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 10.163 ms | 24 - 556 MB | NPU
| Segformer-Base | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 14.084 ms | 24 - 478 MB | NPU
| Segformer-Base | ONNX | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 6.784 ms | 11 - 209 MB | NPU
| Segformer-Base | ONNX | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 8.123 ms | 14 - 208 MB | NPU
| Segformer-Base | ONNX | w8a16 | Snapdragon® X2 Elite | 6.098 ms | 18 - 18 MB | NPU
| Segformer-Base | ONNX | w8a16 | Snapdragon® X Elite | 14.915 ms | 17 - 17 MB | NPU
| Segformer-Base | ONNX | w8a16 | Snapdragon® 8 Gen 3 Mobile | 11.163 ms | 12 - 239 MB | NPU
| Segformer-Base | ONNX | w8a16 | Snapdragon® 8 Gen 1 Mobile | 17.727 ms | 11 - 238 MB | NPU
| Segformer-Base | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 57.266 ms | 13 - 17 MB | NPU
| Segformer-Base | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 14.571 ms | 11 - 15 MB | NPU
| Segformer-Base | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 15.009 ms | 10 - 21 MB | NPU
| Segformer-Base | ONNX | w8a16 | Qualcomm® QCS8450 | 17.727 ms | 11 - 238 MB | NPU
| Segformer-Base | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 15.613 ms | 12 - 16 MB | NPU
| Segformer-Base | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 14.915 ms | 17 - 17 MB | NPU
| Segformer-Base | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 73.694 ms | 3 - 227 MB | NPU
| Segformer-Base | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 21.643 ms | 13 - 223 MB | NPU
| Segformer-Base | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 8.123 ms | 14 - 208 MB | NPU
| Segformer-Base | ONNX | w8a16 | Snapdragon® 7 Gen 4 Mobile | 21.643 ms | 13 - 223 MB | NPU
| Segformer-Base | ONNX | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 8.491 ms | 14 - 248 MB | NPU
| Segformer-Base | ONNX | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 10.916 ms | 14 - 248 MB | NPU
| Segformer-Base | ONNX | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.976 ms | 0 - 189 MB | NPU
| Segformer-Base | ONNX | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 2.479 ms | 0 - 186 MB | NPU
| Segformer-Base | ONNX | w8a8 | Snapdragon® X2 Elite | 2.016 ms | 9 - 9 MB | NPU
| Segformer-Base | ONNX | w8a8 | Snapdragon® X Elite | 4.975 ms | 5 - 5 MB | NPU
| Segformer-Base | ONNX | w8a8 | Snapdragon® 8 Gen 3 Mobile | 3.296 ms | 0 - 209 MB | NPU
| Segformer-Base | ONNX | w8a8 | Snapdragon® 8 Gen 1 Mobile | 5.67 ms | 6 - 216 MB | NPU
| Segformer-Base | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 17.166 ms | 7 - 11 MB | NPU
| Segformer-Base | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 4.466 ms | 3 - 7 MB | NPU
| Segformer-Base | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.79 ms | 5 - 91 MB | NPU
| Segformer-Base | ONNX | w8a8 | Qualcomm® QCS8450 | 5.67 ms | 6 - 216 MB | NPU
| Segformer-Base | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 4.961 ms | 5 - 9 MB | NPU
| Segformer-Base | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 4.975 ms | 5 - 5 MB | NPU
| Segformer-Base | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 30.926 ms | 0 - 196 MB | NPU
| Segformer-Base | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 5.824 ms | 9 - 200 MB | NPU
| Segformer-Base | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 2.479 ms | 0 - 186 MB | NPU
| Segformer-Base | ONNX | w8a8 | Snapdragon® 7 Gen 4 Mobile | 5.824 ms | 9 - 200 MB | NPU
| Segformer-Base | ONNX | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.608 ms | 0 - 184 MB | NPU
| Segformer-Base | ONNX | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 2.656 ms | 0 - 183 MB | NPU
| Segformer-Base | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 67.495 ms | 3 - 199 MB | NPU
| Segformer-Base | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 84.684 ms | 0 - 190 MB | NPU
| Segformer-Base | QNN_DLC | float | Snapdragon® X2 Elite | 75.654 ms | 3 - 3 MB | NPU
| Segformer-Base | QNN_DLC | float | Snapdragon® X Elite | 106.163 ms | 3 - 3 MB | NPU
| Segformer-Base | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 16.35 ms | 0 - 211 MB | NPU
| Segformer-Base | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 160.014 ms | 0 - 232 MB | NPU
| Segformer-Base | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 107.751 ms | 3 - 18 MB | NPU
| Segformer-Base | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 109.029 ms | 3 - 5 MB | NPU
| Segformer-Base | QNN_DLC | float | Qualcomm® SA8650P | 24.435 ms | 0 - 193 MB | NPU
| Segformer-Base | QNN_DLC | float | Qualcomm® SA8255P | 24.435 ms | 0 - 193 MB | NPU
| Segformer-Base | QNN_DLC | float | Qualcomm® QCS8450 | 160.014 ms | 0 - 232 MB | NPU
| Segformer-Base | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 109.496 ms | 3 - 18 MB | NPU
| Segformer-Base | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 106.163 ms | 3 - 3 MB | NPU
| Segformer-Base | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 84.684 ms | 0 - 190 MB | NPU
| Segformer-Base | QNN_DLC | float | Qualcomm® SA8295P | 116.132 ms | 0 - 192 MB | NPU
| Segformer-Base | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 59.554 ms | 3 - 193 MB | NPU
| Segformer-Base | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 32.964 ms | 3 - 196 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 8.138 ms | 1 - 196 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 9.527 ms | 2 - 190 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Snapdragon® X2 Elite | 7.781 ms | 2 - 2 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Snapdragon® X Elite | 17.79 ms | 2 - 2 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Snapdragon® 8 Gen 3 Mobile | 10.516 ms | 2 - 213 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 17.103 ms | 2 - 11 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 17.735 ms | 2 - 3 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Qualcomm® SA8650P | 20.163 ms | 2 - 206 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Qualcomm® SA8255P | 20.163 ms | 2 - 206 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 18.494 ms | 0 - 9 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 17.79 ms | 2 - 2 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 88.276 ms | 2 - 265 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 25.36 ms | 2 - 228 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 9.527 ms | 2 - 190 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Qualcomm® SA7255P | 30.311 ms | 2 - 190 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Snapdragon® 7 Gen 4 Mobile | 25.36 ms | 2 - 228 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 13.25 ms | 2 - 235 MB | NPU
| Segformer-Base | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 10.768 ms | 2 - 255 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 3.29 ms | 1 - 179 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 3.895 ms | 1 - 174 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Snapdragon® X2 Elite | 3.568 ms | 1 - 1 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Snapdragon® X Elite | 8.167 ms | 1 - 1 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Snapdragon® 8 Gen 3 Mobile | 3.964 ms | 0 - 191 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Snapdragon® 8 Gen 1 Mobile | 8.479 ms | 0 - 202 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 24.398 ms | 2 - 8 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 6.844 ms | 1 - 7 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 7.511 ms | 1 - 3 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Qualcomm® SA8650P | 6.413 ms | 1 - 172 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Qualcomm® SA8255P | 6.413 ms | 1 - 172 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Qualcomm® QCS8450 | 8.479 ms | 0 - 202 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 7.488 ms | 3 - 8 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 8.167 ms | 1 - 1 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 41.834 ms | 1 - 192 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 9.605 ms | 1 - 188 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 3.895 ms | 1 - 174 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Qualcomm® SA8295P | 9.394 ms | 1 - 179 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Snapdragon® 7 Gen 4 Mobile | 9.605 ms | 1 - 188 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.635 ms | 0 - 177 MB | NPU
| Segformer-Base | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 3.767 ms | 0 - 174 MB | NPU
| Segformer-Base | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 12.792 ms | 8 - 194 MB | NPU
| Segformer-Base | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 14.255 ms | 8 - 190 MB | NPU
| Segformer-Base | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 18.017 ms | 8 - 225 MB | NPU
| Segformer-Base | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 29.781 ms | 9 - 227 MB | NPU
| Segformer-Base | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 23.758 ms | 9 - 34 MB | NPU
| Segformer-Base | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 23.59 ms | 9 - 12 MB | NPU
| Segformer-Base | TFLITE | float | Qualcomm® SA8650P | 24.464 ms | 9 - 202 MB | NPU
| Segformer-Base | TFLITE | float | Qualcomm® SA8255P | 24.464 ms | 9 - 202 MB | NPU
| Segformer-Base | TFLITE | float | Qualcomm® QCS8450 | 29.781 ms | 9 - 227 MB | NPU
| Segformer-Base | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 25.688 ms | 8 - 32 MB | NPU
| Segformer-Base | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 14.255 ms | 8 - 190 MB | NPU
| Segformer-Base | TFLITE | float | Qualcomm® SA7255P | 49.03 ms | 9 - 187 MB | NPU
| Segformer-Base | TFLITE | float | Qualcomm® SA8295P | 29.516 ms | 9 - 190 MB | NPU
| Segformer-Base | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 9.439 ms | 8 - 193 MB | NPU
| Segformer-Base | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 16.095 ms | 8 - 189 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 4.543 ms | 2 - 189 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 5.319 ms | 2 - 194 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Snapdragon® 8 Gen 3 Mobile | 6.706 ms | 2 - 202 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Snapdragon® 8 Gen 1 Mobile | 10.19 ms | 2 - 212 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 120.421 ms | 15 - 51 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 8.813 ms | 2 - 14 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 9.274 ms | 2 - 5 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Qualcomm® SA8650P | 10.058 ms | 2 - 188 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Qualcomm® SA8255P | 10.058 ms | 2 - 188 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Qualcomm® QCS8450 | 10.19 ms | 2 - 212 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 9.508 ms | 1 - 12 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 97.391 ms | 15 - 189 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 39.989 ms | 15 - 184 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 5.319 ms | 2 - 194 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Qualcomm® SA7255P | 17.202 ms | 2 - 187 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Qualcomm® SA8295P | 11.764 ms | 2 - 189 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Snapdragon® 7 Gen 4 Mobile | 39.989 ms | 15 - 184 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 3.567 ms | 0 - 189 MB | NPU
| Segformer-Base | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 5.173 ms | 2 - 188 MB | NPU

## License
* The license for the original implementation of Segformer-Base can be found
  [here](https://github.com/huggingface/transformers/blob/main/LICENSE).

## References
* [SegFormer: Simple and Efficient Design for Semantic Segmentation with Transformers](https://arxiv.org/abs/2105.15203)
* [Source Model Implementation](https://github.com/huggingface/transformers/tree/main/src/transformers/models/segformer)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
