---
library_name: pytorch
license: bsd-3-clause
tags:
- real_time
- android
pipeline_tag: image-segmentation

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s_lowres/web-assets/model_demo.png)

# FFNet-78S-LowRes: Optimized for Qualcomm Devices

FFNet-78S-LowRes is a "fuss-free network" that segments street scene images with per-pixel classes like road, sidewalk, and pedestrian. Trained on the Cityscapes dataset.

This is based on the implementation of FFNet-78S-LowRes found [here](https://github.com/Qualcomm-AI-research/FFNet).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/ffnet_78s_lowres) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s_lowres/releases/v0.67.0/ffnet_78s_lowres-onnx-float.zip)
| ONNX | w8a8 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s_lowres/releases/v0.67.0/ffnet_78s_lowres-onnx-w8a8.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s_lowres/releases/v0.67.0/ffnet_78s_lowres-qnn_dlc-float.zip)
| QNN_DLC | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s_lowres/releases/v0.67.0/ffnet_78s_lowres-qnn_dlc-w8a8.zip)
| TFLITE | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s_lowres/releases/v0.67.0/ffnet_78s_lowres-tflite-float.zip)
| TFLITE | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/ffnet_78s_lowres/releases/v0.67.0/ffnet_78s_lowres-tflite-w8a8.zip)

For more device-specific assets and performance metrics, visit **[FFNet-78S-LowRes on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/ffnet_78s_lowres)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/ffnet_78s_lowres) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [FFNet-78S-LowRes on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/ffnet_78s_lowres) for usage instructions.

## Model Details

**Model Type:** Model_use_case.semantic_segmentation

**Model Stats:**
- Input resolution: 1024x512
- Model checkpoint: ffnet78S_BCC_cityscapes_state_dict_quarts_pre_down
- Model size (float): 102 MB
- Model size (w8a8): 26.0 MB
- Number of output classes: 19
- Number of parameters: 26.8M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| FFNet-78S-LowRes | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 8.447 ms | 6 - 186 MB | NPU
| FFNet-78S-LowRes | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 10.692 ms | 5 - 183 MB | NPU
| FFNet-78S-LowRes | ONNX | float | Snapdragon® X2 Elite | 10.274 ms | 10 - 10 MB | NPU
| FFNet-78S-LowRes | ONNX | float | Snapdragon® X Elite | 19.273 ms | 47 - 47 MB | NPU
| FFNet-78S-LowRes | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 13.497 ms | 13 - 249 MB | NPU
| FFNet-78S-LowRes | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 32.918 ms | 11 - 241 MB | NPU
| FFNet-78S-LowRes | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 37.633 ms | 6 - 16 MB | NPU
| FFNet-78S-LowRes | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 18.599 ms | 0 - 52 MB | NPU
| FFNet-78S-LowRes | ONNX | float | Qualcomm® QCS8450 | 32.918 ms | 11 - 241 MB | NPU
| FFNet-78S-LowRes | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 34.006 ms | 6 - 15 MB | NPU
| FFNet-78S-LowRes | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 19.273 ms | 47 - 47 MB | NPU
| FFNet-78S-LowRes | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 10.692 ms | 5 - 183 MB | NPU
| FFNet-78S-LowRes | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 7.22 ms | 7 - 195 MB | NPU
| FFNet-78S-LowRes | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 8.863 ms | 12 - 189 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.263 ms | 0 - 198 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 3.04 ms | 0 - 191 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Snapdragon® X2 Elite | 2.681 ms | 4 - 4 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Snapdragon® X Elite | 5.745 ms | 26 - 26 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Snapdragon® 8 Gen 3 Mobile | 3.858 ms | 3 - 248 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Snapdragon® 8 Gen 1 Mobile | 6.842 ms | 3 - 251 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 24.903 ms | 4 - 7 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 5.832 ms | 2 - 6 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 5.462 ms | 2 - 139 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Qualcomm® QCS8450 | 6.842 ms | 3 - 251 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 5.301 ms | 2 - 6 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 5.745 ms | 26 - 26 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 105.422 ms | 2 - 205 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 12.209 ms | 3 - 211 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 3.04 ms | 0 - 191 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Snapdragon® 7 Gen 4 Mobile | 12.209 ms | 3 - 211 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.908 ms | 0 - 82 MB | NPU
| FFNet-78S-LowRes | ONNX | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 2.275 ms | 0 - 187 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 10.705 ms | 6 - 198 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 10.725 ms | 6 - 186 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Snapdragon® X2 Elite | 11.805 ms | 6 - 6 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Snapdragon® X Elite | 20.513 ms | 6 - 6 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 17.935 ms | 6 - 238 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 33.391 ms | 6 - 229 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 38.911 ms | 6 - 17 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 19.363 ms | 6 - 8 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Qualcomm® QCS8450 | 33.391 ms | 6 - 229 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 35.172 ms | 6 - 17 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 20.513 ms | 6 - 6 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 10.725 ms | 6 - 186 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Qualcomm® SA7255P | 128.89 ms | 0 - 174 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Qualcomm® SA8295P | 36.989 ms | 0 - 172 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 7.089 ms | 6 - 190 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 8.037 ms | 6 - 183 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.659 ms | 2 - 190 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 3.516 ms | 2 - 182 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Snapdragon® X2 Elite | 3.425 ms | 2 - 2 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Snapdragon® X Elite | 7.615 ms | 2 - 2 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Snapdragon® 8 Gen 3 Mobile | 4.934 ms | 2 - 130 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Snapdragon® 8 Gen 1 Mobile | 8.412 ms | 2 - 133 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 26.023 ms | 3 - 7 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 7.223 ms | 2 - 7 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 6.945 ms | 2 - 116 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Qualcomm® SA8775P | 7.344 ms | 2 - 80 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Qualcomm® SA8650P | 7.344 ms | 2 - 80 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Qualcomm® SA8255P | 7.344 ms | 2 - 80 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Qualcomm® QCS8450 | 8.412 ms | 2 - 133 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 6.941 ms | 2 - 6 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 7.615 ms | 2 - 2 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 101.857 ms | 1 - 194 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 13.374 ms | 2 - 211 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 3.516 ms | 2 - 182 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Qualcomm® SA8295P | 11.452 ms | 2 - 83 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Snapdragon® 7 Gen 4 Mobile | 13.374 ms | 2 - 211 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.183 ms | 2 - 75 MB | NPU
| FFNet-78S-LowRes | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 2.881 ms | 2 - 179 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 10.718 ms | 2 - 226 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 10.808 ms | 1 - 216 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 17.913 ms | 1 - 314 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 33.301 ms | 2 - 305 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 39.134 ms | 0 - 64 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 19.522 ms | 2 - 5 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Qualcomm® SA8775P | 34.266 ms | 2 - 210 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Qualcomm® SA8650P | 34.266 ms | 2 - 210 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Qualcomm® SA8255P | 34.266 ms | 2 - 210 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Qualcomm® QCS8450 | 33.301 ms | 2 - 305 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 35.289 ms | 0 - 63 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 10.808 ms | 1 - 216 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Qualcomm® SA7255P | 419.491 ms | 3 - 31 MB | GPU
| FFNet-78S-LowRes | TFLITE | float | Qualcomm® SA8295P | 36.966 ms | 2 - 209 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 7.146 ms | 2 - 219 MB | NPU
| FFNet-78S-LowRes | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 7.997 ms | 2 - 213 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.048 ms | 0 - 186 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 2.782 ms | 0 - 186 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Snapdragon® 8 Gen 3 Mobile | 3.661 ms | 8 - 141 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Snapdragon® 8 Gen 1 Mobile | 6.689 ms | 1 - 135 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 21.504 ms | 1 - 31 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 5.617 ms | 1 - 32 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 5.031 ms | 1 - 41 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Qualcomm® SA8775P | 5.536 ms | 1 - 78 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Qualcomm® SA8650P | 5.536 ms | 1 - 78 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Qualcomm® SA8255P | 5.536 ms | 1 - 78 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Qualcomm® QCS8450 | 6.689 ms | 1 - 135 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 5.1 ms | 0 - 31 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 105.542 ms | 1 - 192 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 11.692 ms | 1 - 204 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 2.782 ms | 0 - 186 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Qualcomm® SA8295P | 9.461 ms | 1 - 81 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Snapdragon® 7 Gen 4 Mobile | 11.692 ms | 1 - 204 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.712 ms | 0 - 71 MB | NPU
| FFNet-78S-LowRes | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 1.913 ms | 0 - 176 MB | NPU

## License
* The license for the original implementation of FFNet-78S-LowRes can be found
  [here](https://github.com/Qualcomm-AI-research/FFNet/blob/master/LICENSE).

## References
* [Simple and Efficient Architectures for Semantic Segmentation](https://arxiv.org/abs/2206.08236)
* [Source Model Implementation](https://github.com/Qualcomm-AI-research/FFNet)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
