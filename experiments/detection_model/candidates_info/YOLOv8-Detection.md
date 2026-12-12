---
library_name: pytorch
license: agpl-3.0
tags:
- real_time
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/yolov8_det/web-assets/model_demo.png)

# YOLOv8-Detection: Optimized for Qualcomm Devices

Ultralytics YOLOv8 is a machine learning model that predicts bounding boxes and classes of objects in an image.

This is based on the implementation of YOLOv8-Detection found [here](https://github.com/ultralytics/ultralytics/tree/main/ultralytics/models/yolo/detect).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov8_det) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
Due to licensing restrictions, we cannot distribute pre-exported model assets for this model.
Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov8_det) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

See our repository for [YOLOv8-Detection on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov8_det) for usage instructions.


## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Input resolution: 640x640
- Model checkpoint: YOLOv8-N
- Model size (float): 12.2 MB
- Model size (w8a16): 3.60 MB
- Model size (w8a8): 3.25 MB
- Number of parameters: 3.18M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| YOLOv8-Detection | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.696 ms | 3 - 182 MB | NPU
| YOLOv8-Detection | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 3.07 ms | 2 - 174 MB | NPU
| YOLOv8-Detection | ONNX | float | Snapdragon® X2 Elite | 2.91 ms | 5 - 5 MB | NPU
| YOLOv8-Detection | ONNX | float | Snapdragon® X Elite | 5.852 ms | 5 - 5 MB | NPU
| YOLOv8-Detection | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 3.617 ms | 1 - 239 MB | NPU
| YOLOv8-Detection | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 9.872 ms | 5 - 199 MB | NPU
| YOLOv8-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 6.224 ms | 5 - 9 MB | NPU
| YOLOv8-Detection | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 5.622 ms | 5 - 12 MB | NPU
| YOLOv8-Detection | ONNX | float | Qualcomm® QCS8450 | 9.872 ms | 5 - 199 MB | NPU
| YOLOv8-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 6.731 ms | 5 - 8 MB | NPU
| YOLOv8-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 5.852 ms | 5 - 5 MB | NPU
| YOLOv8-Detection | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 3.07 ms | 2 - 174 MB | NPU
| YOLOv8-Detection | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.833 ms | 3 - 178 MB | NPU
| YOLOv8-Detection | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 2.479 ms | 1 - 179 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.961 ms | 0 - 72 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 2.185 ms | 0 - 74 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Snapdragon® X2 Elite | 2.327 ms | 2 - 2 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Snapdragon® X Elite | 4.886 ms | 1 - 1 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Snapdragon® 8 Gen 3 Mobile | 2.916 ms | 0 - 96 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Snapdragon® 8 Gen 1 Mobile | 5.719 ms | 3 - 97 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 17.657 ms | 2 - 6 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 3.987 ms | 2 - 7 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.629 ms | 2 - 6 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Qualcomm® QCS8450 | 5.719 ms | 3 - 97 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 4.791 ms | 2 - 6 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 4.886 ms | 1 - 1 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 31.47 ms | 0 - 181 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 6.393 ms | 3 - 179 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 2.185 ms | 0 - 74 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Snapdragon® 7 Gen 4 Mobile | 6.393 ms | 3 - 179 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.234 ms | 0 - 73 MB | NPU
| YOLOv8-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 2.522 ms | 0 - 178 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 0.631 ms | 0 - 52 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 0.729 ms | 0 - 51 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Snapdragon® X2 Elite | 0.664 ms | 1 - 1 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Snapdragon® X Elite | 1.587 ms | 0 - 0 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Snapdragon® 8 Gen 3 Mobile | 1.013 ms | 0 - 70 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Snapdragon® 8 Gen 1 Mobile | 1.819 ms | 0 - 75 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 4.752 ms | 1 - 4 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 1.43 ms | 0 - 4 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 1.517 ms | 0 - 5 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Qualcomm® QCS8450 | 1.819 ms | 0 - 75 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 1.575 ms | 0 - 4 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 1.587 ms | 0 - 0 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 9.635 ms | 1 - 166 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 1.929 ms | 0 - 160 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 0.729 ms | 0 - 51 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Snapdragon® 7 Gen 4 Mobile | 1.929 ms | 0 - 160 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 0.56 ms | 0 - 53 MB | NPU
| YOLOv8-Detection | ONNX | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 0.8 ms | 0 - 53 MB | NPU
| YOLOv8-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.975 ms | 1 - 223 MB | NPU
| YOLOv8-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Elite For Galaxy Mobile | 3.026 ms | 0 - 207 MB | NPU
| YOLOv8-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® X2 Elite | 3.063 ms | 2 - 2 MB | NPU
| YOLOv8-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® X Elite | 6.56 ms | 0 - 0 MB | NPU
| YOLOv8-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Gen 3 Mobile | 4.372 ms | 3 - 236 MB | NPU
| YOLOv8-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ IQ-8275 | 5.861 ms | 2 - 7 MB | NPU
| YOLOv8-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 6.248 ms | 2 - 7 MB | NPU
| YOLOv8-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ IQ-9075 | 6.525 ms | 2 - 6 MB | NPU
| YOLOv8-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ IQ-X7181 | 6.56 ms | 0 - 0 MB | NPU
| YOLOv8-Detection | ONNX | w8a8_mixed_int16 | Qualcomm® Dragonwing™ Q-8750 | 3.026 ms | 0 - 207 MB | NPU
| YOLOv8-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.02 ms | 0 - 99 MB | NPU
| YOLOv8-Detection | ONNX | w8a8_mixed_int16 | Snapdragon® 8 Elite Gen 6 Mobile | 3.4 ms | 0 - 196 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.474 ms | 1 - 66 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 1.787 ms | 0 - 68 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Snapdragon® X2 Elite | 2.693 ms | 5 - 5 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Snapdragon® X Elite | 3.856 ms | 5 - 5 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 2.808 ms | 5 - 195 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 6.409 ms | 4 - 81 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 4.442 ms | 5 - 13 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 3.359 ms | 5 - 6 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Qualcomm® QCS8450 | 6.409 ms | 4 - 81 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 4.333 ms | 7 - 14 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 3.856 ms | 5 - 5 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 1.787 ms | 0 - 68 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Qualcomm® SA8295P | 7.11 ms | 0 - 51 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.38 ms | 5 - 64 MB | NPU
| YOLOv8-Detection | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 1.641 ms | 5 - 72 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.715 ms | 2 - 180 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 2.049 ms | 0 - 175 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Snapdragon® X2 Elite | 2.154 ms | 2 - 2 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Snapdragon® X Elite | 4.78 ms | 2 - 2 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Gen 3 Mobile | 2.244 ms | 2 - 73 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Gen 1 Mobile | 5.387 ms | 2 - 193 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 13.955 ms | 1 - 5 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 4.153 ms | 2 - 8 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.155 ms | 2 - 4 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Qualcomm® SA8650P | 3.896 ms | 0 - 58 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Qualcomm® SA8255P | 3.896 ms | 0 - 58 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Qualcomm® QCS8450 | 5.387 ms | 2 - 193 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 4.546 ms | 3 - 8 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 4.78 ms | 2 - 2 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 25.929 ms | 2 - 174 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 5.507 ms | 2 - 170 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 2.049 ms | 0 - 175 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Qualcomm® SA8295P | 5.824 ms | 4 - 169 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Snapdragon® 7 Gen 4 Mobile | 5.507 ms | 2 - 170 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.014 ms | 2 - 67 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 1.309 ms | 2 - 168 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 0.752 ms | 1 - 43 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 0.861 ms | 1 - 41 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Snapdragon® X2 Elite | 1.027 ms | 1 - 1 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Snapdragon® X Elite | 2.09 ms | 1 - 1 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Gen 3 Mobile | 0.944 ms | 1 - 55 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Gen 1 Mobile | 2.124 ms | 1 - 61 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 4.697 ms | 1 - 4 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 1.703 ms | 1 - 5 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 1.706 ms | 1 - 3 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Qualcomm® QCS8450 | 2.124 ms | 1 - 61 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 1.941 ms | 1 - 5 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 2.09 ms | 1 - 1 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 10.813 ms | 1 - 156 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 2.129 ms | 1 - 149 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 0.861 ms | 1 - 41 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Qualcomm® SA8295P | 2.588 ms | 0 - 40 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Snapdragon® 7 Gen 4 Mobile | 2.129 ms | 1 - 149 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 0.659 ms | 1 - 43 MB | NPU
| YOLOv8-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 0.853 ms | 1 - 43 MB | NPU
| YOLOv8-Detection | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.482 ms | 0 - 74 MB | NPU
| YOLOv8-Detection | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 1.812 ms | 0 - 67 MB | NPU
| YOLOv8-Detection | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 2.409 ms | 0 - 82 MB | NPU
| YOLOv8-Detection | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 6.363 ms | 0 - 83 MB | NPU
| YOLOv8-Detection | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 4.446 ms | 0 - 16 MB | NPU
| YOLOv8-Detection | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 3.252 ms | 0 - 2 MB | NPU
| YOLOv8-Detection | TFLITE | float | Qualcomm® SA8650P | 4.907 ms | 0 - 67 MB | NPU
| YOLOv8-Detection | TFLITE | float | Qualcomm® SA8255P | 4.907 ms | 0 - 67 MB | NPU
| YOLOv8-Detection | TFLITE | float | Qualcomm® QCS8450 | 6.363 ms | 0 - 83 MB | NPU
| YOLOv8-Detection | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 4.385 ms | 0 - 15 MB | NPU
| YOLOv8-Detection | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 1.812 ms | 0 - 67 MB | NPU
| YOLOv8-Detection | TFLITE | float | Qualcomm® SA7255P | 53.626 ms | 3 - 30 MB | GPU
| YOLOv8-Detection | TFLITE | float | Qualcomm® SA8295P | 7.155 ms | 0 - 54 MB | NPU
| YOLOv8-Detection | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.361 ms | 0 - 67 MB | NPU
| YOLOv8-Detection | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 1.598 ms | 0 - 74 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 0.582 ms | 0 - 42 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 0.656 ms | 0 - 39 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Snapdragon® 8 Gen 3 Mobile | 0.886 ms | 0 - 55 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Snapdragon® 8 Gen 1 Mobile | 1.558 ms | 0 - 61 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 3.875 ms | 0 - 7 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 1.242 ms | 0 - 8 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 1.302 ms | 0 - 2 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Qualcomm® SA8650P | 1.655 ms | 0 - 43 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Qualcomm® SA8255P | 1.655 ms | 0 - 43 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Qualcomm® QCS8450 | 1.558 ms | 0 - 61 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 1.365 ms | 0 - 7 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 8.364 ms | 0 - 152 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 1.458 ms | 0 - 39 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 0.656 ms | 0 - 39 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Qualcomm® SA8295P | 2.007 ms | 0 - 38 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Snapdragon® 7 Gen 4 Mobile | 1.458 ms | 0 - 39 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 0.526 ms | 0 - 41 MB | NPU
| YOLOv8-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 0.718 ms | 0 - 40 MB | NPU

## License
* The license for the original implementation of YOLOv8-Detection can be found
  [here](https://github.com/ultralytics/ultralytics/blob/main/LICENSE).

## References
* [Ultralytics YOLOv8 Docs: Object Detection](https://docs.ultralytics.com/tasks/detect/)
* [Source Model Implementation](https://github.com/ultralytics/ultralytics/tree/main/ultralytics/models/yolo/detect)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
