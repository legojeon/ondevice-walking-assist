---
library_name: pytorch
license: gpl-3.0
tags:
- real_time
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/yolov6/web-assets/model_demo.png)

# Yolo-v6: Optimized for Qualcomm Devices

YoloV6 is a machine learning model that predicts bounding boxes and classes of objects in an image.

This is based on the implementation of Yolo-v6 found [here](https://github.com/meituan/YOLOv6/).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov6) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
Due to licensing restrictions, we cannot distribute pre-exported model assets for this model.
Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov6) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

See our repository for [Yolo-v6 on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov6) for usage instructions.


## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Input resolution: 640x640
- Model checkpoint: YoloV6-N
- Model size (float): 17.9 MB
- Model size (w8a16): 5.03 MB
- Model size (w8a8): 4.68 MB
- Number of parameters: 4.68M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| Yolo-v6 | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 4.053 ms | 3 - 182 MB | NPU
| Yolo-v6 | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 4.48 ms | 0 - 172 MB | NPU
| Yolo-v6 | ONNX | float | Snapdragon® X2 Elite | 4.06 ms | 5 - 5 MB | NPU
| Yolo-v6 | ONNX | float | Snapdragon® X Elite | 9.033 ms | 9 - 9 MB | NPU
| Yolo-v6 | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 5.209 ms | 5 - 210 MB | NPU
| Yolo-v6 | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 11.699 ms | 5 - 214 MB | NPU
| Yolo-v6 | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 8.952 ms | 5 - 9 MB | NPU
| Yolo-v6 | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 8.895 ms | 0 - 11 MB | NPU
| Yolo-v6 | ONNX | float | Qualcomm® QCS8450 | 11.699 ms | 5 - 214 MB | NPU
| Yolo-v6 | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 10.31 ms | 5 - 8 MB | NPU
| Yolo-v6 | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 9.033 ms | 9 - 9 MB | NPU
| Yolo-v6 | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 4.48 ms | 0 - 172 MB | NPU
| Yolo-v6 | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 4.666 ms | 5 - 180 MB | NPU
| Yolo-v6 | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 3.884 ms | 5 - 180 MB | NPU
| Yolo-v6 | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.709 ms | 5 - 191 MB | NPU
| Yolo-v6 | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 2.063 ms | 0 - 190 MB | NPU
| Yolo-v6 | QNN_DLC | float | Snapdragon® X2 Elite | 2.71 ms | 5 - 5 MB | NPU
| Yolo-v6 | QNN_DLC | float | Snapdragon® X Elite | 4.012 ms | 5 - 5 MB | NPU
| Yolo-v6 | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 4.247 ms | 5 - 194 MB | NPU
| Yolo-v6 | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 5.614 ms | 5 - 195 MB | NPU
| Yolo-v6 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 4.981 ms | 5 - 13 MB | NPU
| Yolo-v6 | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 3.613 ms | 5 - 85 MB | NPU
| Yolo-v6 | QNN_DLC | float | Qualcomm® QCS8450 | 5.614 ms | 5 - 195 MB | NPU
| Yolo-v6 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 5.122 ms | 5 - 12 MB | NPU
| Yolo-v6 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 4.012 ms | 5 - 5 MB | NPU
| Yolo-v6 | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 2.063 ms | 0 - 190 MB | NPU
| Yolo-v6 | QNN_DLC | float | Qualcomm® SA8295P | 6.095 ms | 0 - 167 MB | NPU
| Yolo-v6 | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.364 ms | 5 - 75 MB | NPU
| Yolo-v6 | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 1.694 ms | 5 - 188 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.203 ms | 2 - 91 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 1.5 ms | 2 - 79 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Snapdragon® X2 Elite | 1.738 ms | 2 - 2 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Snapdragon® X Elite | 3.648 ms | 2 - 2 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Snapdragon® 8 Gen 3 Mobile | 2.3 ms | 0 - 86 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Snapdragon® 8 Gen 1 Mobile | 3.951 ms | 2 - 101 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 9.654 ms | 1 - 5 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 2.881 ms | 1 - 6 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 3.124 ms | 2 - 4 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Qualcomm® SA8650P | 4.133 ms | 1 - 67 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Qualcomm® SA8255P | 4.133 ms | 1 - 67 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Qualcomm® QCS8450 | 3.951 ms | 2 - 101 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 3.372 ms | 1 - 6 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 3.648 ms | 2 - 2 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 23.55 ms | 2 - 176 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 5.836 ms | 2 - 187 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 1.5 ms | 2 - 79 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Qualcomm® SA8295P | 4.221 ms | 0 - 76 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Snapdragon® 7 Gen 4 Mobile | 5.836 ms | 2 - 187 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 0.882 ms | 2 - 80 MB | NPU
| Yolo-v6 | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 1.144 ms | 2 - 174 MB | NPU
| Yolo-v6 | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 3.274 ms | 0 - 177 MB | NPU
| Yolo-v6 | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 3.987 ms | 0 - 177 MB | NPU
| Yolo-v6 | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 4.374 ms | 0 - 202 MB | NPU
| Yolo-v6 | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 9.386 ms | 0 - 203 MB | NPU
| Yolo-v6 | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 7.689 ms | 0 - 21 MB | NPU
| Yolo-v6 | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 6.432 ms | 0 - 3 MB | NPU
| Yolo-v6 | TFLITE | float | Qualcomm® SA8650P | 8.297 ms | 0 - 173 MB | NPU
| Yolo-v6 | TFLITE | float | Qualcomm® SA8255P | 8.297 ms | 0 - 173 MB | NPU
| Yolo-v6 | TFLITE | float | Qualcomm® QCS8450 | 9.386 ms | 0 - 203 MB | NPU
| Yolo-v6 | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 8.063 ms | 0 - 21 MB | NPU
| Yolo-v6 | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 3.987 ms | 0 - 177 MB | NPU
| Yolo-v6 | TFLITE | float | Qualcomm® SA7255P | 64.868 ms | 6 - 34 MB | GPU
| Yolo-v6 | TFLITE | float | Qualcomm® SA8295P | 9.411 ms | 0 - 177 MB | NPU
| Yolo-v6 | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.335 ms | 0 - 176 MB | NPU
| Yolo-v6 | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 3.219 ms | 0 - 175 MB | NPU

## License
* The license for the original implementation of Yolo-v6 can be found
  [here](https://github.com/meituan/YOLOv6/blob/47625514e7480706a46ff3c0cd0252907ac12f22/LICENSE).

## References
* [YOLOv6: A Single-Stage Object Detection Framework for Industrial Applications](https://arxiv.org/abs/2209.02976)
* [Source Model Implementation](https://github.com/meituan/YOLOv6/)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
