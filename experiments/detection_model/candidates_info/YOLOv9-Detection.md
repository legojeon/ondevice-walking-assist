---
library_name: pytorch
license: agpl-3.0
tags:
- real_time
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/yolov9_det/web-assets/model_demo.png)

# YOLOv9-Detection: Optimized for Qualcomm Devices

Ultralytics YOLOv9 is a machine learning model that predicts bounding boxes and classes of objects in an image.

This is based on the implementation of YOLOv9-Detection found [here](https://github.com/ultralytics/ultralytics/tree/main/ultralytics/models/yolo/detect).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov9_det) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
Due to licensing restrictions, we cannot distribute pre-exported model assets for this model.
Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov9_det) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

See our repository for [YOLOv9-Detection on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov9_det) for usage instructions.


## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Input resolution: 640x640
- Model checkpoint: YOLOv9-T
- Model size (float): 8.84 MB
- Model size (w8a16): 3.25 MB
- Model size (w8a8): 3.23 MB
- Model size (w8a8_mixed_int16): 3.74 MB

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| YOLOv9-Detection | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 3.647 ms | 3 - 214 MB | NPU
| YOLOv9-Detection | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 3.884 ms | 1 - 208 MB | NPU
| YOLOv9-Detection | ONNX | float | Snapdragon® X2 Elite | 3.457 ms | 5 - 5 MB | NPU
| YOLOv9-Detection | ONNX | float | Snapdragon® X Elite | 9.219 ms | 5 - 5 MB | NPU
| YOLOv9-Detection | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 6.869 ms | 5 - 244 MB | NPU
| YOLOv9-Detection | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 14.592 ms | 5 - 248 MB | NPU
| YOLOv9-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 10.313 ms | 5 - 9 MB | NPU
| YOLOv9-Detection | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 9.178 ms | 5 - 9 MB | NPU
| YOLOv9-Detection | ONNX | float | Qualcomm® QCS8450 | 14.592 ms | 5 - 248 MB | NPU
| YOLOv9-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 12.399 ms | 5 - 8 MB | NPU
| YOLOv9-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 9.219 ms | 5 - 5 MB | NPU
| YOLOv9-Detection | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 3.884 ms | 1 - 208 MB | NPU
| YOLOv9-Detection | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 3.788 ms | 3 - 211 MB | NPU
| YOLOv9-Detection | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 3.981 ms | 3 - 215 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 101.119 ms | 0 - 138 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 121.032 ms | 1 - 135 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Snapdragon® X2 Elite | 101.541 ms | 2 - 2 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Snapdragon® X Elite | 318.109 ms | 1 - 1 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Snapdragon® 8 Gen 3 Mobile | 226.602 ms | 3 - 165 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Snapdragon® 8 Gen 1 Mobile | 328.719 ms | 3 - 166 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 453.379 ms | 2 - 6 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 293.705 ms | 2 - 7 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 303.57 ms | 3 - 7 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Qualcomm® QCS8450 | 328.719 ms | 3 - 166 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 302.038 ms | 2 - 6 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 318.109 ms | 1 - 1 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 509.888 ms | 2 - 235 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 196.303 ms | 3 - 247 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 121.032 ms | 1 - 135 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Snapdragon® 7 Gen 4 Mobile | 196.303 ms | 3 - 247 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 81.429 ms | 3 - 252 MB | NPU
| YOLOv9-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 138.272 ms | 3 - 237 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 110.602 ms | 0 - 107 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 133.436 ms | 2 - 101 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Snapdragon® X2 Elite | 110.715 ms | 1 - 1 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Snapdragon® X Elite | 187.804 ms | 0 - 0 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Snapdragon® 8 Gen 3 Mobile | 136.129 ms | 2 - 126 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Snapdragon® 8 Gen 1 Mobile | 198.09 ms | 2 - 126 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 445.638 ms | 1 - 5 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 177.148 ms | 1 - 5 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 179.327 ms | 0 - 5 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Qualcomm® QCS8450 | 198.09 ms | 2 - 126 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 182.742 ms | 1 - 5 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 187.804 ms | 0 - 0 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 600.844 ms | 0 - 212 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 193.43 ms | 2 - 214 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 133.436 ms | 2 - 101 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Snapdragon® 7 Gen 4 Mobile | 193.43 ms | 2 - 214 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 112.037 ms | 2 - 109 MB | NPU
| YOLOv9-Detection | ONNX | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 177.901 ms | 2 - 104 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.42 ms | 3 - 86 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 3.034 ms | 0 - 83 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Snapdragon® X2 Elite | 3.164 ms | 5 - 5 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Snapdragon® X Elite | 8.463 ms | 5 - 5 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 5.93 ms | 5 - 222 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 11.404 ms | 4 - 117 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 8.664 ms | 5 - 12 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 7.698 ms | 5 - 73 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Qualcomm® QCS8450 | 11.404 ms | 4 - 117 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 9.672 ms | 5 - 12 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 8.463 ms | 5 - 5 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 3.034 ms | 0 - 83 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Qualcomm® SA8295P | 12.725 ms | 0 - 86 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.266 ms | 5 - 83 MB | NPU
| YOLOv9-Detection | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 3.058 ms | 5 - 85 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 80.116 ms | 2 - 221 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 120.997 ms | 0 - 210 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Snapdragon® X2 Elite | 80.587 ms | 2 - 2 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Snapdragon® X Elite | 260.166 ms | 2 - 2 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Gen 3 Mobile | 157.236 ms | 2 - 126 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Gen 1 Mobile | 343.575 ms | 2 - 243 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 454.088 ms | 0 - 5 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 211.44 ms | 2 - 7 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 248.117 ms | 3 - 4 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Qualcomm® SA8775P | 241.045 ms | 1 - 212 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Qualcomm® SA8650P | 241.045 ms | 1 - 212 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Qualcomm® SA8255P | 241.045 ms | 1 - 212 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Qualcomm® QCS8450 | 343.575 ms | 2 - 243 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 240.309 ms | 3 - 8 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 260.166 ms | 2 - 2 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 517.83 ms | 2 - 204 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 269.893 ms | 2 - 215 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 120.997 ms | 0 - 210 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Qualcomm® SA8295P | 301.651 ms | 0 - 215 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Snapdragon® 7 Gen 4 Mobile | 269.893 ms | 2 - 215 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 80.772 ms | 2 - 221 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 137.428 ms | 2 - 201 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 110.838 ms | 1 - 71 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 124.334 ms | 2 - 68 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Snapdragon® X2 Elite | 109.175 ms | 1 - 1 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Snapdragon® X Elite | 188.189 ms | 1 - 1 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Gen 3 Mobile | 136.208 ms | 1 - 84 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Gen 1 Mobile | 198.29 ms | 1 - 90 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 403.28 ms | 3 - 6 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 170.997 ms | 1 - 5 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 180.162 ms | 1 - 3 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Qualcomm® QCS8450 | 198.29 ms | 1 - 90 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 181.923 ms | 2 - 6 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 188.189 ms | 1 - 1 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 560.021 ms | 3 - 185 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 187.224 ms | 1 - 182 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 124.334 ms | 2 - 68 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Qualcomm® SA8295P | 202.876 ms | 1 - 72 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Snapdragon® 7 Gen 4 Mobile | 187.224 ms | 1 - 182 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 102.668 ms | 1 - 70 MB | NPU
| YOLOv9-Detection | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 176.675 ms | 1 - 70 MB | NPU
| YOLOv9-Detection | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.389 ms | 0 - 81 MB | NPU
| YOLOv9-Detection | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 2.895 ms | 0 - 85 MB | NPU
| YOLOv9-Detection | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 5.497 ms | 0 - 112 MB | NPU
| YOLOv9-Detection | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 11.274 ms | 0 - 113 MB | NPU
| YOLOv9-Detection | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 8.514 ms | 0 - 15 MB | NPU
| YOLOv9-Detection | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 7.569 ms | 0 - 3 MB | NPU
| YOLOv9-Detection | TFLITE | float | Qualcomm® SA8775P | 25.795 ms | 3 - 36 MB | GPU
| YOLOv9-Detection | TFLITE | float | Qualcomm® SA8650P | 25.795 ms | 3 - 36 MB | GPU
| YOLOv9-Detection | TFLITE | float | Qualcomm® SA8255P | 25.795 ms | 3 - 36 MB | GPU
| YOLOv9-Detection | TFLITE | float | Qualcomm® QCS8450 | 11.274 ms | 0 - 113 MB | NPU
| YOLOv9-Detection | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 9.801 ms | 0 - 15 MB | NPU
| YOLOv9-Detection | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 2.895 ms | 0 - 85 MB | NPU
| YOLOv9-Detection | TFLITE | float | Qualcomm® SA7255P | 55.119 ms | 3 - 36 MB | GPU
| YOLOv9-Detection | TFLITE | float | Qualcomm® SA8295P | 12.624 ms | 0 - 86 MB | NPU
| YOLOv9-Detection | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.165 ms | 0 - 85 MB | NPU
| YOLOv9-Detection | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 3.027 ms | 0 - 86 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 100.564 ms | 0 - 70 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 133.32 ms | 0 - 63 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Snapdragon® 8 Gen 3 Mobile | 136.575 ms | 0 - 80 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Snapdragon® 8 Gen 1 Mobile | 197.9 ms | 0 - 86 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 438.862 ms | 0 - 7 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 166.114 ms | 0 - 8 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 178.737 ms | 0 - 2 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Qualcomm® SA8775P | 29.781 ms | 8 - 43 MB | GPU
| YOLOv9-Detection | TFLITE | w8a8 | Qualcomm® SA8650P | 29.781 ms | 8 - 43 MB | GPU
| YOLOv9-Detection | TFLITE | w8a8 | Qualcomm® SA8255P | 29.781 ms | 8 - 43 MB | GPU
| YOLOv9-Detection | TFLITE | w8a8 | Qualcomm® QCS8450 | 197.9 ms | 0 - 86 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 169.42 ms | 0 - 8 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 572.512 ms | 0 - 178 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 180.82 ms | 0 - 63 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 133.32 ms | 0 - 63 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Qualcomm® SA7255P | 59.736 ms | 8 - 43 MB | GPU
| YOLOv9-Detection | TFLITE | w8a8 | Qualcomm® SA8295P | 202.667 ms | 0 - 61 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Snapdragon® 7 Gen 4 Mobile | 180.82 ms | 0 - 63 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 93.131 ms | 0 - 70 MB | NPU
| YOLOv9-Detection | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 175.129 ms | 0 - 67 MB | NPU

## License
* The license for the original implementation of YOLOv9-Detection can be found
  [here](https://github.com/ultralytics/ultralytics/blob/main/LICENSE).

## References
* [Ultralytics YOLOv9 Docs: Object Detection](https://docs.ultralytics.com/tasks/detect/)
* [Source Model Implementation](https://github.com/ultralytics/ultralytics/tree/main/ultralytics/models/yolo/detect)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
