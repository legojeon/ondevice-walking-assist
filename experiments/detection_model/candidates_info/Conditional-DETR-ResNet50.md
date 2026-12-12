---
library_name: pytorch
license: apache-2.0
tags:
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/conditional_detr_resnet50/web-assets/model_demo.png)

# Conditional-DETR-ResNet50: Optimized for Qualcomm Devices

DETR is a machine learning model that can detect objects (trained on COCO dataset).

This is based on the implementation of Conditional-DETR-ResNet50 found [here](https://github.com/huggingface/transformers/tree/main/src/transformers/models/conditional_detr).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/conditional_detr_resnet50) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/conditional_detr_resnet50/releases/v0.67.0/conditional_detr_resnet50-onnx-float.zip)
| ONNX | w8a16_mixed_fp16 | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/conditional_detr_resnet50/releases/v0.67.0/conditional_detr_resnet50-onnx-w8a16_mixed_fp16.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/conditional_detr_resnet50/releases/v0.67.0/conditional_detr_resnet50-qnn_dlc-float.zip)
| QNN_DLC | w8a16_mixed_fp16 | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/conditional_detr_resnet50/releases/v0.67.0/conditional_detr_resnet50-qnn_dlc-w8a16_mixed_fp16.zip)
| TFLITE | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/conditional_detr_resnet50/releases/v0.67.0/conditional_detr_resnet50-tflite-float.zip)

For more device-specific assets and performance metrics, visit **[Conditional-DETR-ResNet50 on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/conditional_detr_resnet50)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/conditional_detr_resnet50) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [Conditional-DETR-ResNet50 on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/conditional_detr_resnet50) for usage instructions.

## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Input resolution: 480x480
- Model checkpoint: ResNet50
- Model size (float): 166 MB
- Number of parameters: 43.6M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| Conditional-DETR-ResNet50 | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 9.923 ms | 3 - 312 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 11.603 ms | 1 - 303 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | float | Snapdragon® X2 Elite | 10.083 ms | 5 - 5 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | float | Snapdragon® X Elite | 20.261 ms | 82 - 82 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 15.558 ms | 3 - 408 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 30.804 ms | 1 - 363 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 31.375 ms | 5 - 14 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 20.644 ms | 5 - 8 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | float | Qualcomm® QCS8450 | 30.804 ms | 1 - 363 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 30.363 ms | 5 - 13 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 20.261 ms | 82 - 82 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 11.603 ms | 1 - 303 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 6.699 ms | 1 - 300 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 9.606 ms | 5 - 305 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 8.984 ms | 1 - 352 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® 8 Elite For Galaxy Mobile | 9.807 ms | 2 - 340 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® X2 Elite | 8.042 ms | 2 - 2 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® X Elite | 18.065 ms | 52 - 52 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® 8 Gen 3 Mobile | 47.381 ms | 21 - 394 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® 8 Gen 1 Mobile | 25.749 ms | 0 - 418 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ IQ-8275 | 19.459 ms | 1 - 7 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 18.587 ms | 0 - 57 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Qualcomm® QCS8450 | 25.749 ms | 0 - 418 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ IQ-9075 | 19.697 ms | 0 - 6 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ IQ-X7181 | 18.065 ms | 52 - 52 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ Q-8750 | 9.807 ms | 2 - 340 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 6.433 ms | 3 - 343 MB | NPU
| Conditional-DETR-ResNet50 | ONNX | w8a16_mixed_fp16 | Snapdragon® 8 Elite Gen 6 Mobile | 9.332 ms | 3 - 335 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 9.026 ms | 5 - 320 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 11.2 ms | 0 - 302 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Snapdragon® X2 Elite | 10.584 ms | 5 - 5 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Snapdragon® X Elite | 22.322 ms | 5 - 5 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 16.667 ms | 3 - 387 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 31.542 ms | 5 - 342 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 32.683 ms | 5 - 12 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 21.988 ms | 5 - 7 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Qualcomm® SA8775P | 31.015 ms | 1 - 294 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Qualcomm® SA8650P | 31.015 ms | 1 - 294 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Qualcomm® SA8255P | 31.015 ms | 1 - 294 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Qualcomm® QCS8450 | 31.542 ms | 5 - 342 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 31.535 ms | 5 - 12 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 22.322 ms | 5 - 5 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 11.2 ms | 0 - 302 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Qualcomm® SA8295P | 33.871 ms | 0 - 256 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 7.072 ms | 5 - 300 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 9.76 ms | 5 - 307 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 9.412 ms | 2 - 336 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® 8 Elite For Galaxy Mobile | 10.436 ms | 2 - 321 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® X2 Elite | 9.402 ms | 3 - 3 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® X Elite | 20.211 ms | 3 - 3 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® 8 Gen 3 Mobile | 19.02 ms | 2 - 419 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ IQ-8275 | 20.54 ms | 2 - 8 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 20.035 ms | 3 - 4 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® SA8775P | 20.905 ms | 1 - 328 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® SA8650P | 20.905 ms | 1 - 328 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® SA8255P | 20.905 ms | 1 - 328 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ IQ-9075 | 21.477 ms | 3 - 8 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ IQ-X7181 | 20.211 ms | 3 - 3 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® Dragonwing™ Q-8750 | 10.436 ms | 2 - 321 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Qualcomm® SA7255P | 45.688 ms | 1 - 328 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 7.188 ms | 2 - 323 MB | NPU
| Conditional-DETR-ResNet50 | QNN_DLC | w8a16_mixed_fp16 | Snapdragon® 8 Elite Gen 6 Mobile | 10.901 ms | 2 - 314 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 9.115 ms | 0 - 345 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 11.761 ms | 0 - 331 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 16.117 ms | 0 - 406 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 31.35 ms | 0 - 357 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 30.052 ms | 0 - 94 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 21.099 ms | 0 - 2 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Qualcomm® SA8775P | 28.973 ms | 0 - 377 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Qualcomm® SA8650P | 28.973 ms | 0 - 377 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Qualcomm® SA8255P | 28.973 ms | 0 - 377 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Qualcomm® QCS8450 | 31.35 ms | 0 - 357 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 29.535 ms | 0 - 94 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 11.761 ms | 0 - 331 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Qualcomm® SA8295P | 33.357 ms | 0 - 278 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 7.622 ms | 0 - 331 MB | NPU
| Conditional-DETR-ResNet50 | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 9.686 ms | 0 - 336 MB | NPU

## License
* The license for the original implementation of Conditional-DETR-ResNet50 can be found
  [here](https://github.com/huggingface/transformers/blob/main/LICENSE).

## References
* [Conditional {DETR} for Fast Training Convergence](https://arxiv.org/abs/2108.06152)
* [Source Model Implementation](https://github.com/huggingface/transformers/tree/main/src/transformers/models/conditional_detr)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
