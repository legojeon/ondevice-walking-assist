---
library_name: pytorch
license: mit
tags:
- android
pipeline_tag: image-segmentation

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplabv3_plus_mobilenet/web-assets/model_demo.png)

# DeepLabV3-Plus-MobileNet: Optimized for Qualcomm Devices

DeepLabV3 is designed for semantic segmentation at multiple scales, trained on the various datasets. It uses MobileNet as a backbone.

This is based on the implementation of DeepLabV3-Plus-MobileNet found [here](https://github.com/jfzhang95/pytorch-deeplab-xception).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/deeplabv3_plus_mobilenet) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplabv3_plus_mobilenet/releases/v0.67.0/deeplabv3_plus_mobilenet-onnx-float.zip)
| ONNX | w8a16 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplabv3_plus_mobilenet/releases/v0.67.0/deeplabv3_plus_mobilenet-onnx-w8a16.zip)
| ONNX | w8a8 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplabv3_plus_mobilenet/releases/v0.67.0/deeplabv3_plus_mobilenet-onnx-w8a8.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplabv3_plus_mobilenet/releases/v0.67.0/deeplabv3_plus_mobilenet-qnn_dlc-float.zip)
| QNN_DLC | w8a16 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplabv3_plus_mobilenet/releases/v0.67.0/deeplabv3_plus_mobilenet-qnn_dlc-w8a16.zip)
| QNN_DLC | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplabv3_plus_mobilenet/releases/v0.67.0/deeplabv3_plus_mobilenet-qnn_dlc-w8a8.zip)
| TFLITE | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplabv3_plus_mobilenet/releases/v0.67.0/deeplabv3_plus_mobilenet-tflite-float.zip)
| TFLITE | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplabv3_plus_mobilenet/releases/v0.67.0/deeplabv3_plus_mobilenet-tflite-w8a8.zip)

For more device-specific assets and performance metrics, visit **[DeepLabV3-Plus-MobileNet on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/deeplabv3_plus_mobilenet)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/deeplabv3_plus_mobilenet) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [DeepLabV3-Plus-MobileNet on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/deeplabv3_plus_mobilenet) for usage instructions.

## Model Details

**Model Type:** Model_use_case.semantic_segmentation

**Model Stats:**
- Input resolution: 513x513
- Model checkpoint: VOC2012
- Model size (float): 22.2 MB
- Model size (w8a16): 6.67 MB
- Number of output classes: 21
- Number of parameters: 5.80M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| DeepLabV3-Plus-MobileNet | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 4.198 ms | 3 - 169 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 6.106 ms | 1 - 161 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | float | Snapdragon® X2 Elite | 4.778 ms | 3 - 3 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | float | Snapdragon® X Elite | 11.513 ms | 10 - 10 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 7.228 ms | 4 - 199 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 17.009 ms | 4 - 197 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 17.549 ms | 3 - 7 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 11.017 ms | 0 - 109 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | float | Qualcomm® QCS8450 | 17.009 ms | 4 - 197 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 17.34 ms | 3 - 7 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 11.513 ms | 10 - 10 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 6.106 ms | 1 - 161 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 3.309 ms | 2 - 54 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 4.385 ms | 4 - 162 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.908 ms | 0 - 184 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 4.027 ms | 1 - 181 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Snapdragon® X2 Elite | 3.452 ms | 2 - 2 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Snapdragon® X Elite | 7.667 ms | 6 - 6 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Snapdragon® 8 Gen 3 Mobile | 5.177 ms | 2 - 212 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Snapdragon® 8 Gen 1 Mobile | 9.067 ms | 0 - 211 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 31.46 ms | 2 - 5 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 7.43 ms | 2 - 6 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 7.253 ms | 0 - 8 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Qualcomm® QCS8450 | 9.067 ms | 0 - 211 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 7.347 ms | 2 - 5 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 7.667 ms | 6 - 6 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 103.789 ms | 2 - 209 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 12.447 ms | 2 - 179 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 4.027 ms | 1 - 181 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Snapdragon® 7 Gen 4 Mobile | 12.447 ms | 2 - 179 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.16 ms | 0 - 181 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 3.263 ms | 0 - 178 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.405 ms | 0 - 173 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 1.903 ms | 0 - 177 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Snapdragon® X2 Elite | 1.605 ms | 2 - 2 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Snapdragon® X Elite | 3.687 ms | 6 - 6 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Snapdragon® 8 Gen 3 Mobile | 2.371 ms | 0 - 199 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Snapdragon® 8 Gen 1 Mobile | 4.802 ms | 1 - 201 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 14.495 ms | 1 - 5 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 3.376 ms | 0 - 4 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 3.531 ms | 0 - 9 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Qualcomm® QCS8450 | 4.802 ms | 1 - 201 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 3.582 ms | 1 - 5 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 3.687 ms | 6 - 6 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 46.812 ms | 1 - 183 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 5.347 ms | 1 - 170 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 1.903 ms | 0 - 177 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Snapdragon® 7 Gen 4 Mobile | 5.347 ms | 1 - 170 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.258 ms | 0 - 66 MB | NPU
| DeepLabV3-Plus-MobileNet | ONNX | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 1.765 ms | 0 - 172 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 4.147 ms | 3 - 179 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 5.891 ms | 0 - 172 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Snapdragon® X2 Elite | 5.33 ms | 3 - 3 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Snapdragon® X Elite | 11.524 ms | 3 - 3 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 8.083 ms | 3 - 201 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 17.145 ms | 0 - 198 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 18.613 ms | 3 - 10 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 10.693 ms | 3 - 5 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Qualcomm® SA8775P | 16.587 ms | 1 - 162 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Qualcomm® SA8650P | 16.587 ms | 1 - 162 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Qualcomm® SA8255P | 16.587 ms | 1 - 162 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Qualcomm® QCS8450 | 17.145 ms | 0 - 198 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 17.107 ms | 5 - 11 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 11.524 ms | 3 - 3 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 5.891 ms | 0 - 172 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Qualcomm® SA8295P | 19.256 ms | 2 - 167 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 3.373 ms | 3 - 60 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 4.61 ms | 3 - 168 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 3.2 ms | 2 - 178 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 4.526 ms | 2 - 176 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Snapdragon® X2 Elite | 4.346 ms | 2 - 2 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Snapdragon® X Elite | 9.353 ms | 2 - 2 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Snapdragon® 8 Gen 3 Mobile | 6.172 ms | 2 - 210 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Snapdragon® 8 Gen 1 Mobile | 10.588 ms | 2 - 211 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 35.219 ms | 3 - 7 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 8.718 ms | 2 - 6 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 8.624 ms | 2 - 83 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Qualcomm® SA8650P | 9.077 ms | 2 - 177 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Qualcomm® SA8255P | 9.077 ms | 2 - 177 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Qualcomm® QCS8450 | 10.588 ms | 2 - 211 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 8.734 ms | 0 - 4 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 9.353 ms | 2 - 2 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 109.74 ms | 2 - 201 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 14.016 ms | 2 - 177 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 4.526 ms | 2 - 176 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Qualcomm® SA8295P | 12.756 ms | 2 - 180 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Snapdragon® 7 Gen 4 Mobile | 14.016 ms | 2 - 177 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.69 ms | 2 - 174 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 4.29 ms | 2 - 173 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.609 ms | 0 - 169 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 2.116 ms | 0 - 165 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Snapdragon® X2 Elite | 2.086 ms | 1 - 1 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Snapdragon® X Elite | 4.626 ms | 1 - 1 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Snapdragon® 8 Gen 3 Mobile | 2.869 ms | 1 - 185 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Snapdragon® 8 Gen 1 Mobile | 6.585 ms | 1 - 191 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 15.445 ms | 1 - 4 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 3.979 ms | 1 - 5 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.119 ms | 1 - 3 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Qualcomm® QCS8450 | 6.585 ms | 1 - 191 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 4.195 ms | 1 - 4 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 4.626 ms | 1 - 1 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 48.553 ms | 0 - 178 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 6.407 ms | 1 - 166 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 2.116 ms | 0 - 165 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Qualcomm® SA7255P | 10.611 ms | 1 - 164 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Qualcomm® SA8295P | 6.147 ms | 0 - 161 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Snapdragon® 7 Gen 4 Mobile | 6.407 ms | 1 - 166 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.444 ms | 1 - 61 MB | NPU
| DeepLabV3-Plus-MobileNet | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 2.064 ms | 0 - 167 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 4.147 ms | 0 - 175 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 5.899 ms | 0 - 169 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 8.068 ms | 0 - 207 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 17.145 ms | 0 - 205 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 18.189 ms | 0 - 20 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 10.646 ms | 0 - 2 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Qualcomm® SA8775P | 16.642 ms | 0 - 163 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Qualcomm® SA8650P | 16.642 ms | 0 - 163 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Qualcomm® SA8255P | 16.642 ms | 0 - 163 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Qualcomm® QCS8450 | 17.145 ms | 0 - 205 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 16.885 ms | 0 - 19 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 5.899 ms | 0 - 169 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Qualcomm® SA7255P | 150.74 ms | 21 - 47 MB | GPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Qualcomm® SA8295P | 19.29 ms | 0 - 166 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 3.38 ms | 0 - 59 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 4.552 ms | 0 - 167 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.631 ms | 0 - 174 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 2.155 ms | 0 - 167 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Snapdragon® 8 Gen 3 Mobile | 2.753 ms | 0 - 193 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Snapdragon® 8 Gen 1 Mobile | 5.881 ms | 0 - 198 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 16.995 ms | 0 - 12 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 3.975 ms | 0 - 11 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.01 ms | 0 - 2 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Qualcomm® SA8775P | 4.518 ms | 0 - 167 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Qualcomm® SA8650P | 4.518 ms | 0 - 167 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Qualcomm® SA8255P | 4.518 ms | 0 - 167 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Qualcomm® QCS8450 | 5.881 ms | 0 - 198 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 4.154 ms | 0 - 10 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 50.235 ms | 0 - 185 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 6.264 ms | 0 - 177 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 2.155 ms | 0 - 167 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Qualcomm® SA7255P | 151.348 ms | 30 - 58 MB | GPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Qualcomm® SA8295P | 6.043 ms | 0 - 171 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Snapdragon® 7 Gen 4 Mobile | 6.264 ms | 0 - 177 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.423 ms | 0 - 65 MB | NPU
| DeepLabV3-Plus-MobileNet | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 2.145 ms | 0 - 174 MB | NPU

## License
* The license for the original implementation of DeepLabV3-Plus-MobileNet can be found
  [here](https://github.com/jfzhang95/pytorch-deeplab-xception/blob/master/LICENSE).

## References
* [Rethinking Atrous Convolution for Semantic Image Segmentation](https://arxiv.org/abs/1706.05587)
* [Source Model Implementation](https://github.com/jfzhang95/pytorch-deeplab-xception)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
