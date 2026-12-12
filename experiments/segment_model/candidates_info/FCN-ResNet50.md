---
library_name: pytorch
license: bsd-3-clause
tags:
- android
pipeline_tag: image-segmentation

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/fcn_resnet50/web-assets/model_demo.png)

# FCN-ResNet50: Optimized for Qualcomm Devices

FCN_ResNet50 is a machine learning model that can segment images from the COCO dataset. It uses ResNet50 as a backbone.

This is based on the implementation of FCN-ResNet50 found [here](https://github.com/pytorch/vision/blob/main/torchvision/models/segmentation/fcn.py).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/fcn_resnet50) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/fcn_resnet50/releases/v0.67.0/fcn_resnet50-onnx-float.zip)
| ONNX | w8a8 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/fcn_resnet50/releases/v0.67.0/fcn_resnet50-onnx-w8a8.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/fcn_resnet50/releases/v0.67.0/fcn_resnet50-qnn_dlc-float.zip)
| QNN_DLC | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/fcn_resnet50/releases/v0.67.0/fcn_resnet50-qnn_dlc-w8a8.zip)
| TFLITE | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/fcn_resnet50/releases/v0.67.0/fcn_resnet50-tflite-float.zip)
| TFLITE | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/fcn_resnet50/releases/v0.67.0/fcn_resnet50-tflite-w8a8.zip)

For more device-specific assets and performance metrics, visit **[FCN-ResNet50 on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/fcn_resnet50)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/fcn_resnet50) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [FCN-ResNet50 on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/fcn_resnet50) for usage instructions.

## Model Details

**Model Type:** Model_use_case.semantic_segmentation

**Model Stats:**
- Input resolution: 224x224
- Model checkpoint: COCO_WITH_VOC_LABELS_V1
- Model size (float): 126 MB
- Model size (w8a8): 32.2 MB
- Number of output classes: 21
- Number of parameters: 33.0M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| FCN-ResNet50 | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 30.975 ms | 1 - 406 MB | NPU
| FCN-ResNet50 | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 26.729 ms | 1 - 323 MB | NPU
| FCN-ResNet50 | ONNX | float | Snapdragon® X2 Elite | 28.062 ms | 3 - 3 MB | NPU
| FCN-ResNet50 | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 32.756 ms | 0 - 449 MB | NPU
| FCN-ResNet50 | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 85.767 ms | 4 - 303 MB | NPU
| FCN-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 82.715 ms | 3 - 10 MB | NPU
| FCN-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 43.494 ms | 0 - 250 MB | NPU
| FCN-ResNet50 | ONNX | float | Qualcomm® QCS8450 | 85.767 ms | 4 - 303 MB | NPU
| FCN-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 72.589 ms | 3 - 9 MB | NPU
| FCN-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 26.729 ms | 1 - 323 MB | NPU
| FCN-ResNet50 | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 15.421 ms | 0 - 288 MB | NPU
| FCN-ResNet50 | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 21.912 ms | 1 - 337 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 6.258 ms | 0 - 225 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 7.881 ms | 1 - 191 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Snapdragon® X2 Elite | 6.552 ms | 2 - 2 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Snapdragon® X Elite | 13.251 ms | 32 - 32 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Snapdragon® 8 Gen 3 Mobile | 9.669 ms | 0 - 277 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Snapdragon® 8 Gen 1 Mobile | 15.567 ms | 0 - 262 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 106.591 ms | 1 - 5 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 13.901 ms | 1 - 5 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 13.025 ms | 0 - 41 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Qualcomm® QCS8450 | 15.567 ms | 0 - 262 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 13.407 ms | 1 - 5 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 13.251 ms | 32 - 32 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 374.61 ms | 0 - 310 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 25.391 ms | 1 - 254 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 7.881 ms | 1 - 191 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Snapdragon® 7 Gen 4 Mobile | 25.391 ms | 1 - 254 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 5.026 ms | 0 - 213 MB | NPU
| FCN-ResNet50 | ONNX | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 5.632 ms | 0 - 214 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 31.259 ms | 1 - 411 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 38.253 ms | 3 - 399 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Snapdragon® X2 Elite | 28.534 ms | 3 - 3 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Snapdragon® X Elite | 57.281 ms | 3 - 3 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 45.431 ms | 2 - 498 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 87.477 ms | 3 - 307 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 98.78 ms | 3 - 10 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 59.582 ms | 3 - 5 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Qualcomm® QCS8450 | 87.477 ms | 3 - 307 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 87.329 ms | 3 - 9 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 57.281 ms | 3 - 3 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 38.253 ms | 3 - 399 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Qualcomm® SA8295P | 94.443 ms | 0 - 238 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 15.404 ms | 3 - 298 MB | NPU
| FCN-ResNet50 | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 21.56 ms | 3 - 371 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 6.434 ms | 1 - 223 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 8.153 ms | 1 - 190 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Snapdragon® X2 Elite | 7.137 ms | 1 - 1 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Snapdragon® X Elite | 13.97 ms | 1 - 1 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Snapdragon® 8 Gen 3 Mobile | 10.154 ms | 1 - 268 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Snapdragon® 8 Gen 1 Mobile | 17.423 ms | 1 - 256 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 107.512 ms | 3 - 6 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 14.361 ms | 1 - 5 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 13.48 ms | 1 - 2 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Qualcomm® QCS8450 | 17.423 ms | 1 - 256 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 14.407 ms | 1 - 4 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 13.97 ms | 1 - 1 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 469.119 ms | 1 - 317 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 25.721 ms | 1 - 255 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 8.153 ms | 1 - 190 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Qualcomm® SA8295P | 20.253 ms | 1 - 200 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Snapdragon® 7 Gen 4 Mobile | 25.721 ms | 1 - 255 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 5.141 ms | 1 - 211 MB | NPU
| FCN-ResNet50 | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 5.94 ms | 1 - 211 MB | NPU
| FCN-ResNet50 | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 31.43 ms | 0 - 438 MB | NPU
| FCN-ResNet50 | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 37.924 ms | 0 - 421 MB | NPU
| FCN-ResNet50 | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 46.544 ms | 0 - 527 MB | NPU
| FCN-ResNet50 | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 87.001 ms | 1 - 358 MB | NPU
| FCN-ResNet50 | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 99.072 ms | 0 - 75 MB | NPU
| FCN-ResNet50 | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 59.354 ms | 0 - 4 MB | NPU
| FCN-ResNet50 | TFLITE | float | Qualcomm® SA8775P | 2270.49 ms | 15 - 36 MB | CPU
| FCN-ResNet50 | TFLITE | float | Qualcomm® SA8650P | 2270.49 ms | 15 - 36 MB | CPU
| FCN-ResNet50 | TFLITE | float | Qualcomm® SA8255P | 2270.49 ms | 15 - 36 MB | CPU
| FCN-ResNet50 | TFLITE | float | Qualcomm® QCS8450 | 87.001 ms | 1 - 358 MB | NPU
| FCN-ResNet50 | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 88.189 ms | 0 - 74 MB | NPU
| FCN-ResNet50 | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 37.924 ms | 0 - 421 MB | NPU
| FCN-ResNet50 | TFLITE | float | Qualcomm® SA7255P | 3365.099 ms | 1 - 21 MB | CPU
| FCN-ResNet50 | TFLITE | float | Qualcomm® SA8295P | 94.253 ms | 1 - 287 MB | NPU
| FCN-ResNet50 | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 15.44 ms | 0 - 340 MB | NPU
| FCN-ResNet50 | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 21.824 ms | 0 - 383 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 6.179 ms | 0 - 223 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 7.883 ms | 0 - 189 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Snapdragon® 8 Gen 3 Mobile | 9.575 ms | 0 - 268 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Snapdragon® 8 Gen 1 Mobile | 15.69 ms | 0 - 258 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 117.796 ms | 0 - 37 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 13.61 ms | 0 - 37 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 12.611 ms | 0 - 2 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Qualcomm® SA8775P | 546.815 ms | 1 - 23 MB | CPU
| FCN-ResNet50 | TFLITE | w8a8 | Qualcomm® SA8650P | 546.815 ms | 1 - 23 MB | CPU
| FCN-ResNet50 | TFLITE | w8a8 | Qualcomm® SA8255P | 546.815 ms | 1 - 23 MB | CPU
| FCN-ResNet50 | TFLITE | w8a8 | Qualcomm® QCS8450 | 15.69 ms | 0 - 258 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 13.467 ms | 0 - 36 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 440.693 ms | 0 - 305 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 26.114 ms | 0 - 252 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 7.883 ms | 0 - 189 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Qualcomm® SA7255P | 765.679 ms | 7 - 30 MB | CPU
| FCN-ResNet50 | TFLITE | w8a8 | Qualcomm® SA8295P | 19.217 ms | 0 - 198 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Snapdragon® 7 Gen 4 Mobile | 26.114 ms | 0 - 252 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 5.004 ms | 0 - 209 MB | NPU
| FCN-ResNet50 | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 5.318 ms | 0 - 208 MB | NPU

## License
* The license for the original implementation of FCN-ResNet50 can be found
  [here](https://github.com/pytorch/vision/blob/main/LICENSE).

## References
* [Fully Convolutional Networks for Semantic Segmentation](https://arxiv.org/abs/1411.4038)
* [Source Model Implementation](https://github.com/pytorch/vision/blob/main/torchvision/models/segmentation/fcn.py)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
