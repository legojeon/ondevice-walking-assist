---
library_name: pytorch
license: agpl-3.0
tags:
- real_time
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/yolov11_det/web-assets/model_demo.png)

# YOLOv11-Detection: Optimized for Qualcomm Devices

Ultralytics YOLOv11 is a machine learning model that predicts bounding boxes and classes of objects in an image.

This is based on the implementation of YOLOv11-Detection found [here](https://github.com/ultralytics/ultralytics/tree/main/ultralytics/models/yolo/detect).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov11_det) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
Due to licensing restrictions, we cannot distribute pre-exported model assets for this model.
Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov11_det) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

See our repository for [YOLOv11-Detection on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov11_det) for usage instructions.


## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Input resolution: 640x640
- Model checkpoint: YOLO11-N
- Model size (float): 10.1 MB
- Model size (w8a16): 3.30 MB
- Model size (w8a8): 2.83 MB
- Number of parameters: 2.64M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| YOLOv11-Detection | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.849 ms | 1 - 183 MB | NPU
| YOLOv11-Detection | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 3.173 ms | 0 - 177 MB | NPU
| YOLOv11-Detection | ONNX | float | Snapdragon® X2 Elite | 3.116 ms | 5 - 5 MB | NPU
| YOLOv11-Detection | ONNX | float | Snapdragon® X Elite | 6.244 ms | 5 - 5 MB | NPU
| YOLOv11-Detection | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 3.805 ms | 5 - 225 MB | NPU
| YOLOv11-Detection | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 10.219 ms | 5 - 208 MB | NPU
| YOLOv11-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 6.323 ms | 5 - 9 MB | NPU
| YOLOv11-Detection | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 6.01 ms | 5 - 9 MB | NPU
| YOLOv11-Detection | ONNX | float | Qualcomm® QCS8450 | 10.219 ms | 5 - 208 MB | NPU
| YOLOv11-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 6.917 ms | 5 - 8 MB | NPU
| YOLOv11-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 6.244 ms | 5 - 5 MB | NPU
| YOLOv11-Detection | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 3.173 ms | 0 - 177 MB | NPU
| YOLOv11-Detection | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 3.215 ms | 1 - 179 MB | NPU
| YOLOv11-Detection | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 2.737 ms | 1 - 179 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.185 ms | 0 - 87 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 2.428 ms | 0 - 79 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Snapdragon® X2 Elite | 2.336 ms | 2 - 2 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Snapdragon® X Elite | 5.543 ms | 1 - 1 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Snapdragon® 8 Gen 3 Mobile | 3.363 ms | 0 - 215 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Snapdragon® 8 Gen 1 Mobile | 6.832 ms | 3 - 216 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 19.371 ms | 2 - 6 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 4.532 ms | 2 - 7 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 5.227 ms | 2 - 6 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Qualcomm® QCS8450 | 6.832 ms | 3 - 216 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 5.403 ms | 2 - 6 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 5.543 ms | 1 - 1 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 24.442 ms | 0 - 190 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 6.828 ms | 3 - 195 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 2.428 ms | 0 - 79 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Snapdragon® 7 Gen 4 Mobile | 6.828 ms | 3 - 195 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.416 ms | 0 - 84 MB | NPU
| YOLOv11-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 2.226 ms | 0 - 186 MB | NPU
| YOLOv11-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 9.403 ms | 2 - 335 MB | NPU
| YOLOv11-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Elite For Galaxy Mobile | 8.517 ms | 2 - 318 MB | NPU
| YOLOv11-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® X2 Elite | 10.981 ms | 4 - 4 MB | NPU
| YOLOv11-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® X Elite | 15.573 ms | 5 - 5 MB | NPU
| YOLOv11-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Gen 3 Mobile | 9.877 ms | 13 - 327 MB | NPU
| YOLOv11-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ IQ-8275 | 15.143 ms | 4 - 7 MB | NPU
| YOLOv11-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 14.251 ms | 4 - 8 MB | NPU
| YOLOv11-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ IQ-9075 | 16.68 ms | 4 - 6 MB | NPU
| YOLOv11-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ IQ-X7181 | 15.573 ms | 5 - 5 MB | NPU
| YOLOv11-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ Q-8750 | 8.517 ms | 2 - 318 MB | NPU
| YOLOv11-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 7.818 ms | 5 - 343 MB | NPU
| YOLOv11-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Elite Gen 6 Mobile | 9.592 ms | 5 - 322 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.646 ms | 2 - 68 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 1.977 ms | 0 - 71 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Snapdragon® X2 Elite | 2.333 ms | 5 - 5 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Snapdragon® X Elite | 4.263 ms | 5 - 5 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 2.986 ms | 0 - 193 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 7.115 ms | 3 - 87 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 4.48 ms | 5 - 13 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 3.769 ms | 5 - 63 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Qualcomm® SA8650P | 5.494 ms | 0 - 172 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Qualcomm® SA8255P | 5.494 ms | 0 - 172 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Qualcomm® QCS8450 | 7.115 ms | 3 - 87 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 4.549 ms | 5 - 12 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 4.263 ms | 5 - 5 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 1.977 ms | 0 - 71 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Qualcomm® SA8295P | 7.894 ms | 0 - 55 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.509 ms | 5 - 67 MB | NPU
| YOLOv11-Detection | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 1.83 ms | 5 - 73 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.058 ms | 2 - 185 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 2.406 ms | 0 - 176 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Snapdragon® X2 Elite | 2.593 ms | 2 - 2 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Snapdragon® X Elite | 5.635 ms | 2 - 2 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Gen 3 Mobile | 2.769 ms | 2 - 190 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 4.796 ms | 2 - 7 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.982 ms | 2 - 4 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Qualcomm® SA8650P | 4.708 ms | 0 - 171 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Qualcomm® SA8255P | 4.708 ms | 0 - 171 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 5.235 ms | 2 - 7 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 5.635 ms | 2 - 2 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 25.667 ms | 2 - 190 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 6.536 ms | 2 - 178 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 2.406 ms | 0 - 176 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Snapdragon® 7 Gen 4 Mobile | 6.536 ms | 2 - 178 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.383 ms | 2 - 75 MB | NPU
| YOLOv11-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 1.729 ms | 2 - 175 MB | NPU
| YOLOv11-Detection | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.61 ms | 0 - 75 MB | NPU
| YOLOv11-Detection | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 1.955 ms | 0 - 73 MB | NPU
| YOLOv11-Detection | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 2.622 ms | 0 - 87 MB | NPU
| YOLOv11-Detection | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 7.132 ms | 0 - 85 MB | NPU
| YOLOv11-Detection | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 4.424 ms | 0 - 15 MB | NPU
| YOLOv11-Detection | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 3.545 ms | 0 - 2 MB | NPU
| YOLOv11-Detection | TFLITE | float | Qualcomm® SA8650P | 5.136 ms | 0 - 70 MB | NPU
| YOLOv11-Detection | TFLITE | float | Qualcomm® SA8255P | 5.136 ms | 0 - 70 MB | NPU
| YOLOv11-Detection | TFLITE | float | Qualcomm® QCS8450 | 7.132 ms | 0 - 85 MB | NPU
| YOLOv11-Detection | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 4.514 ms | 0 - 14 MB | NPU
| YOLOv11-Detection | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 1.955 ms | 0 - 73 MB | NPU
| YOLOv11-Detection | TFLITE | float | Qualcomm® SA8295P | 7.906 ms | 0 - 57 MB | NPU
| YOLOv11-Detection | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.468 ms | 0 - 68 MB | NPU
| YOLOv11-Detection | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 1.762 ms | 0 - 73 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 0.728 ms | 0 - 44 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 0.805 ms | 0 - 43 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Snapdragon® 8 Gen 3 Mobile | 1.097 ms | 0 - 56 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Snapdragon® 8 Gen 1 Mobile | 1.886 ms | 0 - 64 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 4.183 ms | 0 - 7 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 1.489 ms | 0 - 7 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 1.617 ms | 0 - 3 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Qualcomm® SA8775P | 2.048 ms | 0 - 44 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Qualcomm® SA8650P | 2.048 ms | 0 - 44 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Qualcomm® SA8255P | 2.048 ms | 0 - 44 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Qualcomm® QCS8450 | 1.886 ms | 0 - 64 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 1.7 ms | 0 - 7 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 7.657 ms | 0 - 156 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 1.702 ms | 0 - 151 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 0.805 ms | 0 - 43 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Qualcomm® SA8295P | 2.331 ms | 0 - 41 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Snapdragon® 7 Gen 4 Mobile | 1.702 ms | 0 - 151 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 0.658 ms | 0 - 43 MB | NPU
| YOLOv11-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 0.883 ms | 0 - 44 MB | NPU

## License
* The license for the original implementation of YOLOv11-Detection can be found
  [here](https://github.com/ultralytics/ultralytics/blob/main/LICENSE).

## References
* [Ultralytics YOLOv11 Docs: Object Detection](https://docs.ultralytics.com/tasks/detect/)
* [Source Model Implementation](https://github.com/ultralytics/ultralytics/tree/main/ultralytics/models/yolo/detect)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
