---
library_name: pytorch
license: mit
tags:
- bu_auto
- android
pipeline_tag: image-segmentation

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/pspnet/web-assets/model_demo.png)

# PSPNet: Optimized for Qualcomm Devices

PSPNet (Pyramid Scene Parsing Network) is a semantic segmentation model that captures global context information by applying pyramid pooling modules. It is designed to improve scene understanding by aggregating contextual features at multiple scales.

This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/pspnet) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
There are two ways to deploy this model on your device:

### Option 1: Download Pre-Exported Models

Below are pre-exported model assets ready for deployment.

| Runtime | Precision | Chipset | SDK Versions | Download |
|---|---|---|---|---|
| ONNX | float | Universal | QAIRT 2.51, ONNX Runtime 1.30.0 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/pspnet/releases/v0.67.0/pspnet-onnx-float.zip)
| QNN_DLC | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/pspnet/releases/v0.67.0/pspnet-qnn_dlc-float.zip)
| TFLITE | float | Universal | QAIRT 2.51 | [Download](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/pspnet/releases/v0.67.0/pspnet-tflite-float.zip)

For more device-specific assets and performance metrics, visit **[PSPNet on Qualcomm® AI Hub](https://aihub.qualcomm.com/models/pspnet)**.


### Option 2: Export with Custom Configurations

Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/pspnet) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

This option is ideal if you need to customize the model beyond the default configuration provided here.

See our repository for [PSPNet on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/pspnet) for usage instructions.

## Model Details

**Model Type:** Model_use_case.semantic_segmentation

**Model Stats:**
- Input resolution: 1x3x473x473
- Model checkpoint: pspnet101_ade20k.pth
- Model size (float): 251 MB
- Number of parameters: 65.7M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| PSPNet | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 571.283 ms | 122 - 1765 MB | NPU
| PSPNet | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 568.897 ms | 145 - 1733 MB | NPU
| PSPNet | ONNX | float | Snapdragon® X2 Elite | 548.023 ms | 528 - 528 MB | NPU
| PSPNet | ONNX | float | Snapdragon® X Elite | 788.344 ms | 528 - 528 MB | NPU
| PSPNet | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 593.617 ms | 142 - 2936 MB | NPU
| PSPNet | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 1289.404 ms | 86 - 740 MB | NPU
| PSPNet | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 955.849 ms | 31 - 38 MB | NPU
| PSPNet | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 787.492 ms | 173 - 176 MB | NPU
| PSPNet | ONNX | float | Qualcomm® QCS8450 | 1289.404 ms | 86 - 740 MB | NPU
| PSPNet | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 872.904 ms | 8 - 14 MB | NPU
| PSPNet | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 788.344 ms | 528 - 528 MB | NPU
| PSPNet | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 568.897 ms | 145 - 1733 MB | NPU
| PSPNet | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 381.837 ms | 196 - 1455 MB | NPU
| PSPNet | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 668.316 ms | 214 - 1831 MB | NPU
| PSPNet | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 346.907 ms | 0 - 1143 MB | NPU
| PSPNet | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 408.902 ms | 0 - 1075 MB | NPU
| PSPNet | QNN_DLC | float | Snapdragon® X2 Elite | 340.207 ms | 3 - 3 MB | NPU
| PSPNet | QNN_DLC | float | Snapdragon® X Elite | 762.53 ms | 3 - 3 MB | NPU
| PSPNet | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 621.508 ms | 3 - 2801 MB | NPU
| PSPNet | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 1369.675 ms | 0 - 591 MB | NPU
| PSPNet | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 847.95 ms | 3 - 136 MB | NPU
| PSPNet | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 755.667 ms | 3 - 5 MB | NPU
| PSPNet | QNN_DLC | float | Qualcomm® SA8650P | 2618.077 ms | 2 - 1308 MB | NPU
| PSPNet | QNN_DLC | float | Qualcomm® SA8255P | 2618.077 ms | 2 - 1308 MB | NPU
| PSPNet | QNN_DLC | float | Qualcomm® QCS8450 | 1369.675 ms | 0 - 591 MB | NPU
| PSPNet | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 856.695 ms | 5 - 137 MB | NPU
| PSPNet | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 762.53 ms | 3 - 3 MB | NPU
| PSPNet | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 408.902 ms | 0 - 1075 MB | NPU
| PSPNet | QNN_DLC | float | Qualcomm® SA8295P | 971.062 ms | 3 - 481 MB | NPU
| PSPNet | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 326.617 ms | 2 - 1185 MB | NPU
| PSPNet | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 556.736 ms | 3 - 1124 MB | NPU
| PSPNet | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 553.786 ms | 112 - 1803 MB | NPU
| PSPNet | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 579.825 ms | 127 - 1759 MB | NPU
| PSPNet | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 605.29 ms | 134 - 3020 MB | NPU
| PSPNet | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 1446.797 ms | 27 - 953 MB | NPU
| PSPNet | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 905.327 ms | 98 - 378 MB | NPU
| PSPNet | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 778.534 ms | 128 - 131 MB | NPU
| PSPNet | TFLITE | float | Qualcomm® SA8650P | 2948.943 ms | 104 - 1502 MB | NPU
| PSPNet | TFLITE | float | Qualcomm® SA8255P | 2948.943 ms | 104 - 1502 MB | NPU
| PSPNet | TFLITE | float | Qualcomm® QCS8450 | 1446.797 ms | 27 - 953 MB | NPU
| PSPNet | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 869.114 ms | 66 - 345 MB | NPU
| PSPNet | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 579.825 ms | 127 - 1759 MB | NPU
| PSPNet | TFLITE | float | Qualcomm® SA7255P | 12019.731 ms | 518 - 525 MB | CPU
| PSPNet | TFLITE | float | Qualcomm® SA8295P | 888.092 ms | 112 - 826 MB | NPU
| PSPNet | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 375.722 ms | 83 - 1421 MB | NPU
| PSPNet | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 657.9 ms | 126 - 1794 MB | NPU

## License
* The license for the original implementation of PSPNet can be found
  [here](https://github.com/hszhao/semseg/blob/master/LICENSE).



## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
