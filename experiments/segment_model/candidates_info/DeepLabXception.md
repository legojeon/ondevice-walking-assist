---
library_name: pytorch
license: bsd-3-clause
tags:
- bu_auto
- android
pipeline_tag: image-segmentation

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplab_xception/web-assets/model_demo.png)

# DeepLabXception: Optimized for Qualcomm Devices

DeepLabXception is a semantic segmentation model supporting multiple backbones like ResNet-101 and Xception, with flexible dataset compatibility including COCO, VOC, and Cityscapes.

This is based on the implementation of DeepLabXception found [here](https://github.com/LikeLy-Journey/SegmenTron).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/deeplab_xception) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplab_xception/releases/v0.67.0/deeplab_xception-onnx-float.zip)
| ONNX | w8a16 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplab_xception/releases/v0.67.0/deeplab_xception-onnx-w8a16.zip)
| ONNX | w8a8 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplab_xception/releases/v0.67.0/deeplab_xception-onnx-w8a8.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplab_xception/releases/v0.67.0/deeplab_xception-qnn_dlc-float.zip)
| QNN_DLC | w8a16 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplab_xception/releases/v0.67.0/deeplab_xception-qnn_dlc-w8a16.zip)
| QNN_DLC | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplab_xception/releases/v0.67.0/deeplab_xception-qnn_dlc-w8a8.zip)
| TFLITE | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplab_xception/releases/v0.67.0/deeplab_xception-tflite-float.zip)
| TFLITE | w8a8 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/deeplab_xception/releases/v0.67.0/deeplab_xception-tflite-w8a8.zip)

For more device-specific assets and performance metrics, visit **[DeepLabXception on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/deeplab_xception)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/deeplab_xception) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [DeepLabXception on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/deeplab_xception) for usage instructions.

## Model Details

**Model Type:** Model_use_case.semantic_segmentation

**Model Stats:**
- Input resolution: 480x520
- Model checkpoint: COCO_WITH_VOC_LABELS_V1
- Model size (float): 158 MB
- Number of output classes: 21
- Number of parameters: 41.26M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| DeepLabXception | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 9.121 ms | 2 - 248 MB | NPU
| DeepLabXception | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 11.839 ms | 1 - 239 MB | NPU
| DeepLabXception | ONNX | float | Snapdragon® X2 Elite | 9.988 ms | 3 - 3 MB | NPU
| DeepLabXception | ONNX | float | Snapdragon® X Elite | 21.473 ms | 86 - 86 MB | NPU
| DeepLabXception | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 15.431 ms | 3 - 349 MB | NPU
| DeepLabXception | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 36.827 ms | 2 - 342 MB | NPU
| DeepLabXception | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 33.649 ms | 3 - 10 MB | NPU
| DeepLabXception | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 20.709 ms | 0 - 95 MB | NPU
| DeepLabXception | ONNX | float | Qualcomm® QCS8450 | 36.827 ms | 2 - 342 MB | NPU
| DeepLabXception | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 30.036 ms | 3 - 9 MB | NPU
| DeepLabXception | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 21.473 ms | 86 - 86 MB | NPU
| DeepLabXception | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 11.839 ms | 1 - 239 MB | NPU
| DeepLabXception | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 7.397 ms | 3 - 241 MB | NPU
| DeepLabXception | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 8.867 ms | 3 - 243 MB | NPU
| DeepLabXception | ONNX | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 6.792 ms | 0 - 306 MB | NPU
| DeepLabXception | ONNX | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 9.073 ms | 1 - 283 MB | NPU
| DeepLabXception | ONNX | w8a16 | Snapdragon® X2 Elite | 7.981 ms | 1 - 1 MB | NPU
| DeepLabXception | ONNX | w8a16 | Snapdragon® X Elite | 15.883 ms | 45 - 45 MB | NPU
| DeepLabXception | ONNX | w8a16 | Snapdragon® 8 Gen 3 Mobile | 11.95 ms | 0 - 395 MB | NPU
| DeepLabXception | ONNX | w8a16 | Snapdragon® 8 Gen 1 Mobile | 20.475 ms | 0 - 408 MB | NPU
| DeepLabXception | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 79.93 ms | 1 - 5 MB | NPU
| DeepLabXception | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 15.453 ms | 1 - 6 MB | NPU
| DeepLabXception | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 15.459 ms | 0 - 49 MB | NPU
| DeepLabXception | ONNX | w8a16 | Qualcomm® QCS8450 | 20.475 ms | 0 - 408 MB | NPU
| DeepLabXception | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 15.861 ms | 1 - 5 MB | NPU
| DeepLabXception | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 15.883 ms | 45 - 45 MB | NPU
| DeepLabXception | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 212.336 ms | 2 - 379 MB | NPU
| DeepLabXception | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 28.226 ms | 2 - 316 MB | NPU
| DeepLabXception | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 9.073 ms | 1 - 283 MB | NPU
| DeepLabXception | ONNX | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 4.708 ms | 2 - 287 MB | NPU
| DeepLabXception | ONNX | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 6.816 ms | 2 - 285 MB | NPU
| DeepLabXception | ONNX | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 3.059 ms | 0 - 294 MB | NPU
| DeepLabXception | ONNX | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 4.104 ms | 0 - 272 MB | NPU
| DeepLabXception | ONNX | w8a8 | Snapdragon® X2 Elite | 3.395 ms | 2 - 2 MB | NPU
| DeepLabXception | ONNX | w8a8 | Snapdragon® X Elite | 7.833 ms | 45 - 45 MB | NPU
| DeepLabXception | ONNX | w8a8 | Snapdragon® 8 Gen 3 Mobile | 5.18 ms | 0 - 356 MB | NPU
| DeepLabXception | ONNX | w8a8 | Snapdragon® 8 Gen 1 Mobile | 10.134 ms | 0 - 372 MB | NPU
| DeepLabXception | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 39.303 ms | 0 - 4 MB | NPU
| DeepLabXception | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 6.971 ms | 0 - 5 MB | NPU
| DeepLabXception | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 7.436 ms | 0 - 50 MB | NPU
| DeepLabXception | ONNX | w8a8 | Qualcomm® QCS8450 | 10.134 ms | 0 - 372 MB | NPU
| DeepLabXception | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 7.066 ms | 0 - 5 MB | NPU
| DeepLabXception | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 7.833 ms | 45 - 45 MB | NPU
| DeepLabXception | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 127.706 ms | 0 - 292 MB | NPU
| DeepLabXception | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 12.298 ms | 1 - 279 MB | NPU
| DeepLabXception | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 4.104 ms | 0 - 272 MB | NPU
| DeepLabXception | ONNX | w8a8 | Snapdragon® 7 Gen 4 Mobile | 12.298 ms | 1 - 279 MB | NPU
| DeepLabXception | ONNX | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.43 ms | 0 - 165 MB | NPU
| DeepLabXception | ONNX | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 3.086 ms | 0 - 271 MB | NPU
| DeepLabXception | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 9.07 ms | 3 - 252 MB | NPU
| DeepLabXception | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 11.864 ms | 0 - 238 MB | NPU
| DeepLabXception | QNN_DLC | float | Snapdragon® X2 Elite | 10.944 ms | 3 - 3 MB | NPU
| DeepLabXception | QNN_DLC | float | Snapdragon® X Elite | 22.037 ms | 3 - 3 MB | NPU
| DeepLabXception | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 15.952 ms | 3 - 348 MB | NPU
| DeepLabXception | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 36.827 ms | 2 - 336 MB | NPU
| DeepLabXception | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 33.484 ms | 3 - 9 MB | NPU
| DeepLabXception | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 21.179 ms | 3 - 22 MB | NPU
| DeepLabXception | QNN_DLC | float | Qualcomm® SA8775P | 29.708 ms | 1 - 232 MB | NPU
| DeepLabXception | QNN_DLC | float | Qualcomm® SA8650P | 29.708 ms | 1 - 232 MB | NPU
| DeepLabXception | QNN_DLC | float | Qualcomm® SA8255P | 29.708 ms | 1 - 232 MB | NPU
| DeepLabXception | QNN_DLC | float | Qualcomm® QCS8450 | 36.827 ms | 2 - 336 MB | NPU
| DeepLabXception | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 29.693 ms | 3 - 8 MB | NPU
| DeepLabXception | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 22.037 ms | 3 - 3 MB | NPU
| DeepLabXception | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 11.864 ms | 0 - 238 MB | NPU
| DeepLabXception | QNN_DLC | float | Qualcomm® SA8295P | 38.402 ms | 0 - 223 MB | NPU
| DeepLabXception | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 7.316 ms | 3 - 242 MB | NPU
| DeepLabXception | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 8.767 ms | 3 - 241 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 7.242 ms | 1 - 297 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 9.363 ms | 2 - 277 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Snapdragon® X2 Elite | 8.786 ms | 1 - 1 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Snapdragon® X Elite | 17.335 ms | 1 - 1 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Snapdragon® 8 Gen 3 Mobile | 12.811 ms | 0 - 393 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Snapdragon® 8 Gen 1 Mobile | 22.113 ms | 1 - 405 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 83.295 ms | 1 - 5 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 16.676 ms | 1 - 6 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 16.622 ms | 2 - 15 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Qualcomm® SA8775P | 16.282 ms | 2 - 284 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Qualcomm® SA8650P | 16.282 ms | 2 - 284 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Qualcomm® SA8255P | 16.282 ms | 2 - 284 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Qualcomm® QCS8450 | 22.113 ms | 1 - 405 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 16.578 ms | 1 - 5 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 17.335 ms | 1 - 1 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 283.359 ms | 1 - 372 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 28.3 ms | 1 - 312 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 9.363 ms | 2 - 277 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Qualcomm® SA8295P | 23.701 ms | 2 - 287 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 5.331 ms | 1 - 276 MB | NPU
| DeepLabXception | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 7.863 ms | 1 - 278 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 3.449 ms | 1 - 284 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 4.302 ms | 1 - 263 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Snapdragon® X2 Elite | 3.838 ms | 1 - 1 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Snapdragon® X Elite | 8.818 ms | 1 - 1 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Snapdragon® 8 Gen 3 Mobile | 5.589 ms | 1 - 347 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Snapdragon® 8 Gen 1 Mobile | 12.578 ms | 1 - 363 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 39.696 ms | 1 - 4 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 7.529 ms | 1 - 5 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 8.041 ms | 1 - 3 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Qualcomm® SA8775P | 8.074 ms | 1 - 269 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Qualcomm® SA8650P | 8.074 ms | 1 - 269 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Qualcomm® SA8255P | 8.074 ms | 1 - 269 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Qualcomm® QCS8450 | 12.578 ms | 1 - 363 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 7.716 ms | 1 - 4 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 8.818 ms | 1 - 1 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 129.693 ms | 1 - 293 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 12.457 ms | 1 - 274 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 4.302 ms | 1 - 263 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Qualcomm® SA8295P | 12.718 ms | 1 - 274 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Snapdragon® 7 Gen 4 Mobile | 12.457 ms | 1 - 274 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.531 ms | 1 - 156 MB | NPU
| DeepLabXception | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 3.318 ms | 1 - 264 MB | NPU
| DeepLabXception | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 9.065 ms | 0 - 351 MB | NPU
| DeepLabXception | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 11.88 ms | 0 - 342 MB | NPU
| DeepLabXception | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 15.993 ms | 0 - 446 MB | NPU
| DeepLabXception | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 36.8 ms | 1 - 437 MB | NPU
| DeepLabXception | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 33.032 ms | 0 - 94 MB | NPU
| DeepLabXception | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 21.105 ms | 0 - 2 MB | NPU
| DeepLabXception | TFLITE | float | Qualcomm® SA8775P | 29.677 ms | 0 - 333 MB | NPU
| DeepLabXception | TFLITE | float | Qualcomm® SA8650P | 29.677 ms | 0 - 333 MB | NPU
| DeepLabXception | TFLITE | float | Qualcomm® SA8255P | 29.677 ms | 0 - 333 MB | NPU
| DeepLabXception | TFLITE | float | Qualcomm® QCS8450 | 36.8 ms | 1 - 437 MB | NPU
| DeepLabXception | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 29.708 ms | 0 - 93 MB | NPU
| DeepLabXception | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 11.88 ms | 0 - 342 MB | NPU
| DeepLabXception | TFLITE | float | Qualcomm® SA7255P | 524.179 ms | 21 - 51 MB | GPU
| DeepLabXception | TFLITE | float | Qualcomm® SA8295P | 38.89 ms | 0 - 323 MB | NPU
| DeepLabXception | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 7.253 ms | 0 - 345 MB | NPU
| DeepLabXception | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 9.008 ms | 0 - 340 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.936 ms | 0 - 266 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 3.808 ms | 0 - 254 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Snapdragon® 8 Gen 3 Mobile | 4.996 ms | 0 - 344 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Snapdragon® 8 Gen 1 Mobile | 10.772 ms | 1 - 353 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 31.614 ms | 0 - 58 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 6.538 ms | 0 - 49 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 6.947 ms | 0 - 2 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Qualcomm® SA8775P | 7.166 ms | 0 - 258 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Qualcomm® SA8650P | 7.166 ms | 0 - 258 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Qualcomm® SA8255P | 7.166 ms | 0 - 258 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Qualcomm® QCS8450 | 10.772 ms | 1 - 353 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 6.774 ms | 0 - 48 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 90.077 ms | 0 - 275 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 10.881 ms | 0 - 256 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 3.808 ms | 0 - 254 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Qualcomm® SA7255P | 532.997 ms | 28 - 59 MB | GPU
| DeepLabXception | TFLITE | w8a8 | Qualcomm® SA8295P | 11.794 ms | 0 - 263 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Snapdragon® 7 Gen 4 Mobile | 10.881 ms | 0 - 256 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.327 ms | 0 - 157 MB | NPU
| DeepLabXception | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 2.845 ms | 0 - 266 MB | NPU

## License
* The license for the original implementation of DeepLabXception can be found
  [here](https://github.com/pytorch/vision/blob/main/LICENSE).

## References
* [Encoder-Decoder with Atrous Separable Convolution for Semantic Image Segmentation](https://arxiv.org/abs/1802.02611)
* [Source Model Implementation](https://github.com/LikeLy-Journey/SegmenTron)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
