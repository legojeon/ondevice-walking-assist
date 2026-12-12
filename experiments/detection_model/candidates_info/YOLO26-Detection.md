---
library_name: pytorch
license: agpl-3.0
tags:
- real_time
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/yolo26_det/web-assets/model_demo.png)

# YOLO26-Detection: Optimized for Qualcomm Devices

Ultralytics YOLO26 is a machine learning model that predicts bounding boxes and classes of objects in an image.

This is based on the implementation of YOLO26-Detection found [here](https://github.com/ultralytics/ultralytics/tree/main/ultralytics/models/yolo/detect).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolo26_det) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
Due to licensing restrictions, we cannot distribute pre-exported model assets for this model.
Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolo26_det) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

See our repository for [YOLO26-Detection on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolo26_det) for usage instructions.


## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Input resolution: 640x640
- Model checkpoint: YOLO26-N
- Model size (float): 9.2 MB
- Model size (w8a16): 3.2 MB
- Number of parameters: 2.4M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| YOLO26-Detection | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 3.518 ms | 1 - 171 MB | NPU
| YOLO26-Detection | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 3.985 ms | 3 - 170 MB | NPU
| YOLO26-Detection | ONNX | float | Snapdragon® X2 Elite | 3.64 ms | 5 - 5 MB | NPU
| YOLO26-Detection | ONNX | float | Snapdragon® X Elite | 7.779 ms | 8 - 8 MB | NPU
| YOLO26-Detection | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 5.618 ms | 5 - 201 MB | NPU
| YOLO26-Detection | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 13.746 ms | 5 - 214 MB | NPU
| YOLO26-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 8.068 ms | 5 - 9 MB | NPU
| YOLO26-Detection | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 7.793 ms | 0 - 107 MB | NPU
| YOLO26-Detection | ONNX | float | Qualcomm® QCS8450 | 13.746 ms | 5 - 214 MB | NPU
| YOLO26-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 8.867 ms | 5 - 8 MB | NPU
| YOLO26-Detection | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 7.779 ms | 8 - 8 MB | NPU
| YOLO26-Detection | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 3.985 ms | 3 - 170 MB | NPU
| YOLO26-Detection | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 3.614 ms | 1 - 169 MB | NPU
| YOLO26-Detection | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 4.175 ms | 12 - 179 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.217 ms | 2 - 93 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 2.518 ms | 0 - 83 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Snapdragon® X2 Elite | 2.366 ms | 2 - 2 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Snapdragon® X Elite | 5.765 ms | 1 - 1 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Snapdragon® 8 Gen 3 Mobile | 3.505 ms | 0 - 217 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Snapdragon® 8 Gen 1 Mobile | 7.059 ms | 3 - 221 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 20.0 ms | 2 - 6 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 4.77 ms | 2 - 7 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 5.461 ms | 2 - 6 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Qualcomm® QCS8450 | 7.059 ms | 3 - 221 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 5.848 ms | 2 - 6 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 5.765 ms | 1 - 1 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 32.459 ms | 0 - 192 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 7.293 ms | 3 - 197 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 2.518 ms | 0 - 83 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Snapdragon® 7 Gen 4 Mobile | 7.293 ms | 3 - 197 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.399 ms | 0 - 88 MB | NPU
| YOLO26-Detection | ONNX | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 2.248 ms | 0 - 190 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.483 ms | 4 - 90 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 1.816 ms | 5 - 78 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Snapdragon® X2 Elite | 2.128 ms | 5 - 5 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Snapdragon® X Elite | 3.7 ms | 5 - 5 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 3.343 ms | 5 - 174 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 6.775 ms | 5 - 86 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 4.078 ms | 5 - 13 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 3.322 ms | 3 - 5 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Qualcomm® QCS8450 | 6.775 ms | 5 - 86 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 4.083 ms | 7 - 14 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 3.7 ms | 5 - 5 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 1.816 ms | 5 - 78 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Qualcomm® SA8295P | 7.685 ms | 0 - 56 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.382 ms | 5 - 67 MB | NPU
| YOLO26-Detection | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 1.64 ms | 5 - 70 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.205 ms | 2 - 186 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 2.57 ms | 2 - 181 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Snapdragon® X2 Elite | 2.642 ms | 2 - 2 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Snapdragon® X Elite | 5.407 ms | 2 - 2 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Gen 3 Mobile | 2.93 ms | 2 - 194 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 4.601 ms | 2 - 7 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.895 ms | 2 - 4 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Qualcomm® SA8650P | 5.126 ms | 0 - 176 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Qualcomm® SA8255P | 5.126 ms | 0 - 176 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 5.286 ms | 1 - 6 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 5.407 ms | 2 - 2 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 22.051 ms | 2 - 180 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 6.357 ms | 2 - 186 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 2.57 ms | 2 - 181 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Snapdragon® 7 Gen 4 Mobile | 6.357 ms | 2 - 186 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.642 ms | 2 - 188 MB | NPU
| YOLO26-Detection | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 1.961 ms | 2 - 177 MB | NPU
| YOLO26-Detection | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 2.219 ms | 0 - 154 MB | NPU
| YOLO26-Detection | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 3.005 ms | 0 - 160 MB | NPU
| YOLO26-Detection | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 3.907 ms | 0 - 181 MB | NPU
| YOLO26-Detection | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 10.094 ms | 0 - 196 MB | NPU
| YOLO26-Detection | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 5.802 ms | 0 - 18 MB | NPU
| YOLO26-Detection | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 5.299 ms | 0 - 3 MB | NPU
| YOLO26-Detection | TFLITE | float | Qualcomm® SA8775P | 18.619 ms | 3 - 32 MB | GPU
| YOLO26-Detection | TFLITE | float | Qualcomm® SA8650P | 18.619 ms | 3 - 32 MB | GPU
| YOLO26-Detection | TFLITE | float | Qualcomm® SA8255P | 18.619 ms | 3 - 32 MB | GPU
| YOLO26-Detection | TFLITE | float | Qualcomm® QCS8450 | 10.094 ms | 0 - 196 MB | NPU
| YOLO26-Detection | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 6.25 ms | 0 - 18 MB | NPU
| YOLO26-Detection | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 3.005 ms | 0 - 160 MB | NPU
| YOLO26-Detection | TFLITE | float | Qualcomm® SA7255P | 39.092 ms | 3 - 31 MB | GPU
| YOLO26-Detection | TFLITE | float | Qualcomm® SA8295P | 10.483 ms | 0 - 169 MB | NPU
| YOLO26-Detection | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.864 ms | 0 - 159 MB | NPU
| YOLO26-Detection | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 2.572 ms | 0 - 159 MB | NPU

## License
* The license for the original implementation of YOLO26-Detection can be found
  [here](https://github.com/ultralytics/ultralytics/blob/main/LICENSE).

## References
* [Ultralytics YOLO26: NMS-Free Real-Time Object Detection for Edge Devices](https://docs.ultralytics.com/models/yolo26/)
* [Source Model Implementation](https://github.com/ultralytics/ultralytics/tree/main/ultralytics/models/yolo/detect)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
