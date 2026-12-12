---
library_name: pytorch
license: agpl-3.0
tags:
- real_time
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/yolov10_det/web-assets/model_demo.png)

# YOLOv10-Detection: Optimized for Qualcomm Devices

Ultralytics YOLOv10 is a machine learning model that predicts bounding boxes and classes of objects in an image.

This is based on the implementation of YOLOv10-Detection found [here](https://github.com/ultralytics/ultralytics/tree/main/ultralytics/models/yolo/detect).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov10_det) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
Due to licensing restrictions, we cannot distribute pre-exported model assets for this model.
Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov10_det) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

See our repository for [YOLOv10-Detection on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov10_det) for usage instructions.


## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Input resolution: 640x640
- Model checkpoint: YOLOv10-N
- Model size (float): 8.95 MB
- Model size (w8a16): 3.04 MB
- Model size (w8a8): 2.55 MB
- Number of parameters: 2.33M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| YOLOv10-Detection | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.904 ms | 2 - 185 MB | NPU
| YOLOv10-Detection | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 3.246 ms | 0 - 177 MB | NPU
| YOLOv10-Detection | ONNX | float | Snapdragon® X2 Elite | 3.141 ms | 5 - 5 MB | NPU
| YOLOv10-Detection | ONNX | float | Snapdragon® X Elite | 6.32 ms | 5 - 5 MB | NPU
| YOLOv10-Detection | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 3.829 ms | 5 - 220 MB | NPU
| YOLOv10-Detection | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 10.264 ms | 5 - 209 MB | NPU
| YOLOv10-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 6.274 ms | 5 - 9 MB | NPU
| YOLOv10-Detection | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 5.947 ms | 5 - 9 MB | NPU
| YOLOv10-Detection | ONNX | float | Qualcomm® QCS8450 | 10.264 ms | 5 - 209 MB | NPU
| YOLOv10-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 6.976 ms | 5 - 8 MB | NPU
| YOLOv10-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 6.32 ms | 5 - 5 MB | NPU
| YOLOv10-Detection | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 3.246 ms | 0 - 177 MB | NPU
| YOLOv10-Detection | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 3.294 ms | 1 - 180 MB | NPU
| YOLOv10-Detection | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 2.638 ms | 0 - 177 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.203 ms | 0 - 85 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 2.454 ms | 0 - 81 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Snapdragon® X2 Elite | 2.353 ms | 2 - 2 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Snapdragon® X Elite | 5.484 ms | 2 - 2 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Snapdragon® 8 Gen 3 Mobile | 3.291 ms | 2 - 105 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Snapdragon® 8 Gen 1 Mobile | 6.331 ms | 3 - 105 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 20.252 ms | 2 - 6 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 4.432 ms | 2 - 7 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 5.292 ms | 2 - 6 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Qualcomm® QCS8450 | 6.331 ms | 3 - 105 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 5.403 ms | 2 - 6 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 5.484 ms | 2 - 2 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 22.669 ms | 0 - 189 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 6.842 ms | 3 - 187 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 2.454 ms | 0 - 81 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Snapdragon® 7 Gen 4 Mobile | 6.842 ms | 3 - 187 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.503 ms | 0 - 193 MB | NPU
| YOLOv10-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 2.666 ms | 0 - 186 MB | NPU
| YOLOv10-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 3.421 ms | 5 - 117 MB | NPU
| YOLOv10-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Elite For Galaxy Mobile | 3.871 ms | 5 - 112 MB | NPU
| YOLOv10-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® X2 Elite | 3.572 ms | 10 - 10 MB | NPU
| YOLOv10-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® X Elite | 8.017 ms | 9 - 9 MB | NPU
| YOLOv10-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Gen 3 Mobile | 6.768 ms | 8 - 212 MB | NPU
| YOLOv10-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ IQ-8275 | 7.827 ms | 6 - 11 MB | NPU
| YOLOv10-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 7.762 ms | 6 - 10 MB | NPU
| YOLOv10-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ IQ-9075 | 8.384 ms | 7 - 10 MB | NPU
| YOLOv10-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ IQ-X7181 | 8.017 ms | 9 - 9 MB | NPU
| YOLOv10-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ Q-8750 | 3.871 ms | 5 - 112 MB | NPU
| YOLOv10-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.769 ms | 0 - 107 MB | NPU
| YOLOv10-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Elite Gen 6 Mobile | 4.192 ms | 7 - 100 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.645 ms | 4 - 68 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 2.015 ms | 5 - 72 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Snapdragon® X2 Elite | 2.341 ms | 5 - 5 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Snapdragon® X Elite | 4.264 ms | 5 - 5 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 3.032 ms | 0 - 198 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 7.21 ms | 5 - 90 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 4.552 ms | 5 - 13 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 3.709 ms | 3 - 5 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Qualcomm® SA8650P | 5.666 ms | 0 - 172 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Qualcomm® SA8255P | 5.666 ms | 0 - 172 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Qualcomm® QCS8450 | 7.21 ms | 5 - 90 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 4.611 ms | 5 - 12 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 4.264 ms | 5 - 5 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 2.015 ms | 5 - 72 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Qualcomm® SA8295P | 8.051 ms | 0 - 57 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.521 ms | 5 - 66 MB | NPU
| YOLOv10-Detection | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 1.831 ms | 5 - 72 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.072 ms | 2 - 187 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 2.428 ms | 2 - 179 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Snapdragon® X2 Elite | 2.505 ms | 2 - 2 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Snapdragon® X Elite | 5.708 ms | 2 - 2 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Gen 3 Mobile | 2.8 ms | 2 - 189 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 4.841 ms | 2 - 7 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.935 ms | 2 - 87 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Qualcomm® SA8650P | 4.695 ms | 2 - 173 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Qualcomm® SA8255P | 4.695 ms | 2 - 173 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 5.297 ms | 2 - 7 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 5.708 ms | 2 - 2 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 25.525 ms | 1 - 182 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 6.215 ms | 2 - 178 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 2.428 ms | 2 - 179 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Snapdragon® 7 Gen 4 Mobile | 6.215 ms | 2 - 178 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.69 ms | 2 - 185 MB | NPU
| YOLOv10-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 1.775 ms | 4 - 177 MB | NPU
| YOLOv10-Detection | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.631 ms | 0 - 74 MB | NPU
| YOLOv10-Detection | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 1.965 ms | 0 - 66 MB | NPU
| YOLOv10-Detection | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 2.643 ms | 0 - 86 MB | NPU
| YOLOv10-Detection | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 7.228 ms | 0 - 88 MB | NPU
| YOLOv10-Detection | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 4.527 ms | 0 - 14 MB | NPU
| YOLOv10-Detection | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 3.571 ms | 0 - 2 MB | NPU
| YOLOv10-Detection | TFLITE | float | Qualcomm® SA8650P | 5.173 ms | 0 - 70 MB | NPU
| YOLOv10-Detection | TFLITE | float | Qualcomm® SA8255P | 5.173 ms | 0 - 70 MB | NPU
| YOLOv10-Detection | TFLITE | float | Qualcomm® QCS8450 | 7.228 ms | 0 - 88 MB | NPU
| YOLOv10-Detection | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 4.604 ms | 0 - 14 MB | NPU
| YOLOv10-Detection | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 1.965 ms | 0 - 66 MB | NPU
| YOLOv10-Detection | TFLITE | float | Qualcomm® SA8295P | 8.028 ms | 0 - 59 MB | NPU
| YOLOv10-Detection | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.483 ms | 0 - 68 MB | NPU
| YOLOv10-Detection | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 1.777 ms | 0 - 72 MB | NPU

## License
* The license for the original implementation of YOLOv10-Detection can be found
  [here](https://github.com/ultralytics/ultralytics/blob/main/LICENSE).

## References
* [YOLOv10: Real-Time End-to-End Object Detection](https://arxiv.org/abs/2405.14458)
* [Source Model Implementation](https://github.com/ultralytics/ultralytics/tree/main/ultralytics/models/yolo/detect)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
