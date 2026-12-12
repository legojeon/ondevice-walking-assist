---
library_name: pytorch
license: bsd-3-clause
tags:
- real_time
- bu_iot
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/foot_track_net/web-assets/model_demo.png)

# Person-Foot-Detection: Optimized for Qualcomm Devices

Real-time multiple person detection with accurate feet localization optimized for mobile and edge.

This is based on the implementation of Person-Foot-Detection found [here](https://github.com/qualcomm/ai-hub-models/blob/main/src/qai_hub_models/models/foot_track_net/model.py).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/foot_track_net) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/foot_track_net/releases/v0.67.0/foot_track_net-onnx-float.zip)
| ONNX | w8a16 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/foot_track_net/releases/v0.67.0/foot_track_net-onnx-w8a16.zip)
| ONNX | w8a8 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/foot_track_net/releases/v0.67.0/foot_track_net-onnx-w8a8.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/foot_track_net/releases/v0.67.0/foot_track_net-qnn_dlc-float.zip)
| QNN_DLC | w8a16 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/foot_track_net/releases/v0.67.0/foot_track_net-qnn_dlc-w8a16.zip)
| QNN_DLC | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/foot_track_net/releases/v0.67.0/foot_track_net-qnn_dlc-w8a8.zip)
| TFLITE | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/foot_track_net/releases/v0.67.0/foot_track_net-tflite-float.zip)
| TFLITE | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/foot_track_net/releases/v0.67.0/foot_track_net-tflite-w8a8.zip)

For more device-specific assets and performance metrics, visit **[Person-Foot-Detection on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/foot_track_net)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/foot_track_net) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [Person-Foot-Detection on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/foot_track_net) for usage instructions.

## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Inference latency: RealTime
- Input resolution: 640x480
- Model size (float): 9.69 MB
- Model size (w8a16): 2.90 MB
- Model size (w8a8): 2.62 MB
- Number of output classes: 2
- Number of parameters: 2.53M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| Person-Foot-Detection | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.42 ms | 0 - 153 MB | NPU
| Person-Foot-Detection | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 2.783 ms | 3 - 156 MB | NPU
| Person-Foot-Detection | ONNX | float | Snapdragon® X2 Elite | 2.567 ms | 16 - 16 MB | NPU
| Person-Foot-Detection | ONNX | float | Snapdragon® X Elite | 4.794 ms | 16 - 16 MB | NPU
| Person-Foot-Detection | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 3.373 ms | 0 - 177 MB | NPU
| Person-Foot-Detection | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 7.729 ms | 17 - 200 MB | NPU
| Person-Foot-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 7.304 ms | 15 - 19 MB | NPU
| Person-Foot-Detection | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.73 ms | 15 - 19 MB | NPU
| Person-Foot-Detection | ONNX | float | Qualcomm® QCS8450 | 7.729 ms | 17 - 200 MB | NPU
| Person-Foot-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 7.066 ms | 15 - 18 MB | NPU
| Person-Foot-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 4.794 ms | 16 - 16 MB | NPU
| Person-Foot-Detection | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 2.783 ms | 3 - 156 MB | NPU
| Person-Foot-Detection | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.808 ms | 1 - 152 MB | NPU
| Person-Foot-Detection | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 2.204 ms | 3 - 155 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.343 ms | 0 - 172 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 2.407 ms | 0 - 169 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Snapdragon® X2 Elite | 2.414 ms | 8 - 8 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Snapdragon® X Elite | 4.178 ms | 7 - 7 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Snapdragon® 8 Gen 3 Mobile | 2.834 ms | 0 - 192 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Snapdragon® 8 Gen 1 Mobile | 5.434 ms | 7 - 198 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 19.302 ms | 6 - 9 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 4.013 ms | 6 - 10 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.162 ms | 0 - 3 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Qualcomm® QCS8450 | 5.434 ms | 7 - 198 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 4.396 ms | 8 - 11 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 4.178 ms | 7 - 7 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 47.336 ms | 0 - 167 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 5.462 ms | 7 - 171 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 2.407 ms | 0 - 169 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Snapdragon® 7 Gen 4 Mobile | 5.462 ms | 7 - 171 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.351 ms | 0 - 169 MB | NPU
| Person-Foot-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 2.002 ms | 0 - 165 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 0.56 ms | 0 - 51 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 0.697 ms | 0 - 51 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Snapdragon® X2 Elite | 0.607 ms | 8 - 8 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Snapdragon® X Elite | 1.272 ms | 6 - 6 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Snapdragon® 8 Gen 3 Mobile | 0.855 ms | 0 - 67 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Snapdragon® 8 Gen 1 Mobile | 1.611 ms | 0 - 73 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 6.996 ms | 4 - 7 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 1.34 ms | 0 - 4 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 1.274 ms | 0 - 4 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Qualcomm® QCS8450 | 1.611 ms | 0 - 73 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 1.334 ms | 0 - 4 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 1.272 ms | 6 - 6 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 18.734 ms | 4 - 164 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 2.019 ms | 0 - 157 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 0.697 ms | 0 - 51 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Snapdragon® 7 Gen 4 Mobile | 2.019 ms | 0 - 157 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 0.491 ms | 0 - 51 MB | NPU
| Person-Foot-Detection | ONNX | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 0.542 ms | 0 - 51 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.334 ms | 1 - 156 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 2.918 ms | 0 - 151 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Snapdragon® X2 Elite | 3.002 ms | 4 - 4 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Snapdragon® X Elite | 5.005 ms | 4 - 4 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 3.172 ms | 0 - 177 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 8.61 ms | 4 - 182 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 7.16 ms | 4 - 15 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.453 ms | 4 - 5 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Qualcomm® QCS8450 | 8.61 ms | 4 - 182 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 6.714 ms | 4 - 14 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 5.005 ms | 4 - 4 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 2.918 ms | 0 - 151 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Qualcomm® SA8295P | 8.12 ms | 1 - 151 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.722 ms | 4 - 46 MB | NPU
| Person-Foot-Detection | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 2.201 ms | 4 - 152 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.643 ms | 2 - 161 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 1.785 ms | 2 - 160 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Snapdragon® X2 Elite | 2.213 ms | 2 - 2 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Snapdragon® X Elite | 3.757 ms | 2 - 2 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Gen 3 Mobile | 2.14 ms | 2 - 179 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Gen 1 Mobile | 4.737 ms | 2 - 180 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 17.798 ms | 1 - 7 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 3.129 ms | 1 - 8 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 3.319 ms | 2 - 3 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Qualcomm® SA8650P | 3.821 ms | 2 - 161 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Qualcomm® SA8255P | 3.821 ms | 2 - 161 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Qualcomm® QCS8450 | 4.737 ms | 2 - 180 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 3.567 ms | 1 - 8 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 3.757 ms | 2 - 2 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 46.802 ms | 2 - 158 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 5.264 ms | 2 - 155 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 1.785 ms | 2 - 160 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Qualcomm® SA8295P | 4.871 ms | 2 - 153 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Snapdragon® 7 Gen 4 Mobile | 5.264 ms | 2 - 155 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.148 ms | 2 - 166 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 1.476 ms | 2 - 161 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 0.518 ms | 0 - 149 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 0.635 ms | 0 - 146 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Snapdragon® X2 Elite | 0.758 ms | 1 - 1 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Snapdragon® X Elite | 1.367 ms | 1 - 1 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Gen 3 Mobile | 0.776 ms | 1 - 59 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Gen 1 Mobile | 1.5 ms | 1 - 63 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 6.607 ms | 0 - 4 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 1.196 ms | 1 - 6 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 1.167 ms | 1 - 3 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Qualcomm® QCS8450 | 1.5 ms | 1 - 63 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 1.207 ms | 0 - 5 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 1.367 ms | 1 - 1 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 17.412 ms | 1 - 151 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 1.785 ms | 1 - 147 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 0.635 ms | 0 - 146 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Qualcomm® SA7255P | 3.478 ms | 1 - 43 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Qualcomm® SA8295P | 2.067 ms | 0 - 40 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Snapdragon® 7 Gen 4 Mobile | 1.785 ms | 1 - 147 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 0.478 ms | 1 - 43 MB | NPU
| Person-Foot-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 0.509 ms | 1 - 151 MB | NPU
| Person-Foot-Detection | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.189 ms | 0 - 153 MB | NPU
| Person-Foot-Detection | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 2.613 ms | 0 - 148 MB | NPU
| Person-Foot-Detection | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 3.089 ms | 5 - 175 MB | NPU
| Person-Foot-Detection | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 7.689 ms | 5 - 184 MB | NPU
| Person-Foot-Detection | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 7.056 ms | 5 - 22 MB | NPU
| Person-Foot-Detection | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.66 ms | 5 - 86 MB | NPU
| Person-Foot-Detection | TFLITE | float | Qualcomm® SA8775P | 48.52 ms | 5 - 33 MB | GPU
| Person-Foot-Detection | TFLITE | float | Qualcomm® SA8650P | 48.52 ms | 5 - 33 MB | GPU
| Person-Foot-Detection | TFLITE | float | Qualcomm® SA8255P | 48.52 ms | 5 - 33 MB | GPU
| Person-Foot-Detection | TFLITE | float | Qualcomm® QCS8450 | 7.689 ms | 5 - 184 MB | NPU
| Person-Foot-Detection | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 6.816 ms | 4 - 20 MB | NPU
| Person-Foot-Detection | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 2.613 ms | 0 - 148 MB | NPU
| Person-Foot-Detection | TFLITE | float | Qualcomm® SA7255P | 21.981 ms | 5 - 152 MB | NPU
| Person-Foot-Detection | TFLITE | float | Qualcomm® SA8295P | 7.82 ms | 5 - 153 MB | NPU
| Person-Foot-Detection | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.712 ms | 0 - 151 MB | NPU
| Person-Foot-Detection | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 2.079 ms | 0 - 149 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 0.519 ms | 0 - 148 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 0.644 ms | 0 - 151 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Snapdragon® 8 Gen 3 Mobile | 0.787 ms | 0 - 57 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Snapdragon® 8 Gen 1 Mobile | 1.448 ms | 0 - 61 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 6.739 ms | 1 - 8 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 1.21 ms | 0 - 8 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 1.134 ms | 0 - 2 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Qualcomm® SA8775P | 50.866 ms | 10 - 38 MB | GPU
| Person-Foot-Detection | TFLITE | w8a8 | Qualcomm® SA8650P | 50.866 ms | 10 - 38 MB | GPU
| Person-Foot-Detection | TFLITE | w8a8 | Qualcomm® SA8255P | 50.866 ms | 10 - 38 MB | GPU
| Person-Foot-Detection | TFLITE | w8a8 | Qualcomm® QCS8450 | 1.448 ms | 0 - 61 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 1.202 ms | 0 - 7 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 19.927 ms | 1 - 152 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 1.799 ms | 0 - 146 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 0.644 ms | 0 - 151 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Qualcomm® SA7255P | 3.55 ms | 1 - 43 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Qualcomm® SA8295P | 2.071 ms | 0 - 40 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Snapdragon® 7 Gen 4 Mobile | 1.799 ms | 0 - 146 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 0.489 ms | 0 - 41 MB | NPU
| Person-Foot-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 0.536 ms | 0 - 148 MB | NPU

## License
* The license for the original implementation of Person-Foot-Detection can be found
  [here](https://github.com/qualcomm/ai-hub-models/blob/main/LICENSE).

## References
* [Source Model Implementation](https://github.com/qualcomm/ai-hub-models/blob/main/src/qai_hub_models/models/foot_track_net/model.py)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
