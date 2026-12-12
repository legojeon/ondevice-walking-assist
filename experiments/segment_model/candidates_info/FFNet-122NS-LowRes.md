---
library_name: pytorch
license: bsd-3-clause
tags:
- android
pipeline_tag: image-segmentation

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_122ns_lowres/web-assets/model_demo.png)

# FFNet-122NS-LowRes: Optimized for Qualcomm Devices

FFNet-122NS-LowRes is a "fuss-free network" that segments street scene images with per-pixel classes like road, sidewalk, and pedestrian. Trained on the Cityscapes dataset.

This is based on the implementation of FFNet-122NS-LowRes found [here](https://github.com/Qualcomm-AI-research/FFNet).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/ffnet_122ns_lowres) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_122ns_lowres/releases/v0.67.0/ffnet_122ns_lowres-onnx-float.zip)
| ONNX | w8a8 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_122ns_lowres/releases/v0.67.0/ffnet_122ns_lowres-onnx-w8a8.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_122ns_lowres/releases/v0.67.0/ffnet_122ns_lowres-qnn_dlc-float.zip)
| QNN_DLC | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_122ns_lowres/releases/v0.67.0/ffnet_122ns_lowres-qnn_dlc-w8a8.zip)
| TFLITE | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_122ns_lowres/releases/v0.67.0/ffnet_122ns_lowres-tflite-float.zip)
| TFLITE | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_122ns_lowres/releases/v0.67.0/ffnet_122ns_lowres-tflite-w8a8.zip)

For more device-specific assets and performance metrics, visit **[FFNet-122NS-LowRes on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/ffnet_122ns_lowres)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/ffnet_122ns_lowres) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [FFNet-122NS-LowRes on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/ffnet_122ns_lowres) for usage instructions.

## Model Details

**Model Type:** Model_use_case.semantic_segmentation

**Model Stats:**
- Input resolution: 1024x512
- Model checkpoint: ffnet122NS_CCC_cityscapes_state_dict_quarts_pre_down
- Model size (float): 123 MB
- Model size (w8a8): 31.3 MB
- Number of output classes: 19
- Number of parameters: 32.1M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| FFNet-122NS-LowRes | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 5.989 ms | 5 - 189 MB | NPU
| FFNet-122NS-LowRes | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 7.546 ms | 6 - 184 MB | NPU
| FFNet-122NS-LowRes | ONNX | float | Snapdragon® X2 Elite | 7.251 ms | 10 - 10 MB | NPU
| FFNet-122NS-LowRes | ONNX | float | Snapdragon® X Elite | 14.068 ms | 57 - 57 MB | NPU
| FFNet-122NS-LowRes | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 9.48 ms | 13 - 251 MB | NPU
| FFNet-122NS-LowRes | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 23.029 ms | 1 - 227 MB | NPU
| FFNet-122NS-LowRes | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 26.446 ms | 6 - 16 MB | NPU
| FFNet-122NS-LowRes | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 13.444 ms | 0 - 60 MB | NPU
| FFNet-122NS-LowRes | ONNX | float | Qualcomm® QCS8450 | 23.029 ms | 1 - 227 MB | NPU
| FFNet-122NS-LowRes | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 24.161 ms | 6 - 15 MB | NPU
| FFNet-122NS-LowRes | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 14.068 ms | 57 - 57 MB | NPU
| FFNet-122NS-LowRes | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 7.546 ms | 6 - 184 MB | NPU
| FFNet-122NS-LowRes | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 5.125 ms | 2 - 185 MB | NPU
| FFNet-122NS-LowRes | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 6.785 ms | 2 - 183 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.76 ms | 0 - 221 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 2.35 ms | 0 - 215 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Snapdragon® X2 Elite | 2.023 ms | 4 - 4 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Snapdragon® X Elite | 4.433 ms | 31 - 31 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Snapdragon® 8 Gen 3 Mobile | 3.025 ms | 0 - 287 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Snapdragon® 8 Gen 1 Mobile | 5.231 ms | 3 - 292 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 22.69 ms | 2 - 5 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 4.511 ms | 2 - 6 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.256 ms | 0 - 33 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Qualcomm® QCS8450 | 5.231 ms | 3 - 292 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 4.291 ms | 2 - 6 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 4.433 ms | 31 - 31 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 62.161 ms | 0 - 218 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 9.57 ms | 3 - 221 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 2.35 ms | 0 - 215 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Snapdragon® 7 Gen 4 Mobile | 9.57 ms | 3 - 221 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.507 ms | 0 - 109 MB | NPU
| FFNet-122NS-LowRes | ONNX | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 1.931 ms | 0 - 217 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 6.123 ms | 6 - 192 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 7.924 ms | 41 - 222 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Snapdragon® X2 Elite | 7.949 ms | 6 - 6 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Snapdragon® X Elite | 15.707 ms | 6 - 6 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 11.28 ms | 6 - 231 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 24.725 ms | 6 - 222 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 26.709 ms | 6 - 17 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 14.696 ms | 6 - 8 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Qualcomm® QCS8450 | 24.725 ms | 6 - 222 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 25.503 ms | 8 - 19 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 15.707 ms | 6 - 6 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 7.924 ms | 41 - 222 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Qualcomm® SA8295P | 26.495 ms | 1 - 172 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 5.215 ms | 6 - 190 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 6.214 ms | 6 - 184 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.172 ms | 2 - 211 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 2.836 ms | 2 - 201 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Snapdragon® X2 Elite | 2.761 ms | 2 - 2 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Snapdragon® X Elite | 6.351 ms | 2 - 2 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Snapdragon® 8 Gen 3 Mobile | 4.019 ms | 2 - 159 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Snapdragon® 8 Gen 1 Mobile | 6.762 ms | 2 - 163 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 22.347 ms | 2 - 6 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 5.842 ms | 0 - 6 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 5.737 ms | 2 - 3 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Qualcomm® QCS8450 | 6.762 ms | 2 - 163 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 5.775 ms | 1 - 6 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 6.351 ms | 2 - 2 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 76.011 ms | 2 - 206 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 10.66 ms | 2 - 217 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 2.836 ms | 2 - 201 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Qualcomm® SA7255P | 15.669 ms | 2 - 101 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Qualcomm® SA8295P | 8.987 ms | 2 - 105 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Snapdragon® 7 Gen 4 Mobile | 10.66 ms | 2 - 217 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.787 ms | 2 - 96 MB | NPU
| FFNet-122NS-LowRes | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 2.534 ms | 2 - 203 MB | NPU
| FFNet-122NS-LowRes | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 6.138 ms | 2 - 223 MB | NPU
| FFNet-122NS-LowRes | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 7.932 ms | 1 - 214 MB | NPU
| FFNet-122NS-LowRes | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 11.271 ms | 2 - 305 MB | NPU
| FFNet-122NS-LowRes | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 24.758 ms | 2 - 296 MB | NPU
| FFNet-122NS-LowRes | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 26.742 ms | 0 - 74 MB | NPU
| FFNet-122NS-LowRes | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 14.788 ms | 2 - 5 MB | NPU
| FFNet-122NS-LowRes | TFLITE | float | Qualcomm® SA8775P | 138.013 ms | 3 - 25 MB | GPU
| FFNet-122NS-LowRes | TFLITE | float | Qualcomm® SA8650P | 138.013 ms | 3 - 25 MB | GPU
| FFNet-122NS-LowRes | TFLITE | float | Qualcomm® SA8255P | 138.013 ms | 3 - 25 MB | GPU
| FFNet-122NS-LowRes | TFLITE | float | Qualcomm® QCS8450 | 24.758 ms | 2 - 296 MB | NPU
| FFNet-122NS-LowRes | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 25.224 ms | 0 - 73 MB | NPU
| FFNet-122NS-LowRes | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 7.932 ms | 1 - 214 MB | NPU
| FFNet-122NS-LowRes | TFLITE | float | Qualcomm® SA8295P | 26.57 ms | 2 - 204 MB | NPU
| FFNet-122NS-LowRes | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 5.224 ms | 1 - 216 MB | NPU
| FFNet-122NS-LowRes | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 6.165 ms | 2 - 211 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.6 ms | 0 - 209 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 2.071 ms | 0 - 203 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Snapdragon® 8 Gen 3 Mobile | 2.771 ms | 0 - 163 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Snapdragon® 8 Gen 1 Mobile | 4.807 ms | 1 - 169 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 18.534 ms | 1 - 36 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 4.136 ms | 1 - 37 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 3.799 ms | 1 - 3 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Qualcomm® SA8775P | 140.334 ms | 9 - 35 MB | GPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Qualcomm® SA8650P | 140.334 ms | 9 - 35 MB | GPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Qualcomm® SA8255P | 140.334 ms | 9 - 35 MB | GPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Qualcomm® QCS8450 | 4.807 ms | 1 - 169 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 3.908 ms | 1 - 37 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 72.543 ms | 1 - 202 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 8.78 ms | 1 - 211 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 2.071 ms | 0 - 203 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Qualcomm® SA7255P | 12.446 ms | 0 - 98 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Qualcomm® SA8295P | 6.891 ms | 1 - 102 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Snapdragon® 7 Gen 4 Mobile | 8.78 ms | 1 - 211 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.295 ms | 0 - 91 MB | NPU
| FFNet-122NS-LowRes | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 1.533 ms | 0 - 199 MB | NPU

## License
* The license for the original implementation of FFNet-122NS-LowRes can be found
  [here](https://github.com/Qualcomm-AI-research/FFNet/blob/master/LICENSE).

## References
* [Simple and Efficient Architectures for Semantic Segmentation](https://arxiv.org/abs/2206.08236)
* [Source Model Implementation](https://github.com/Qualcomm-AI-research/FFNet)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
