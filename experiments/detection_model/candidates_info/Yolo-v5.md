---
library_name: pytorch
license: agpl-3.0
tags:
- real_time
- bu_auto
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/yolov5/web-assets/model_demo.png)

# Yolo-v5: Optimized for Qualcomm Devices

YoloV5 is a machine learning model that predicts bounding boxes and classes of objects in an image.

This is based on the implementation of Yolo-v5 found [here](https://github.com/ultralytics/yolov5).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov5) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
Due to licensing restrictions, we cannot distribute pre-exported model assets for this model.
Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov5) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

See our repository for [Yolo-v5 on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov5) for usage instructions.


## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Input resolution: 640x640
- Model checkpoint: YoloV5-M
- Model size (float): 81.1 MB
- Model size (w8a16): 21.8 MB
- Number of parameters: 21.2M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| Yolo-v5 | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 5.67 ms | 3 - 197 MB | NPU
| Yolo-v5 | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 7.35 ms | 2 - 193 MB | NPU
| Yolo-v5 | ONNX | float | Snapdragon® X2 Elite | 7.102 ms | 5 - 5 MB | NPU
| Yolo-v5 | ONNX | float | Snapdragon® X Elite | 13.38 ms | 47 - 47 MB | NPU
| Yolo-v5 | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 9.729 ms | 3 - 234 MB | NPU
| Yolo-v5 | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 31.423 ms | 1 - 265 MB | NPU
| Yolo-v5 | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 23.084 ms | 5 - 13 MB | NPU
| Yolo-v5 | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 12.844 ms | 0 - 53 MB | NPU
| Yolo-v5 | ONNX | float | Qualcomm® QCS8450 | 31.423 ms | 1 - 265 MB | NPU
| Yolo-v5 | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 21.178 ms | 5 - 13 MB | NPU
| Yolo-v5 | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 13.38 ms | 47 - 47 MB | NPU
| Yolo-v5 | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 7.35 ms | 2 - 193 MB | NPU
| Yolo-v5 | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 5.072 ms | 3 - 197 MB | NPU
| Yolo-v5 | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 6.533 ms | 3 - 190 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 3.771 ms | 0 - 258 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 4.922 ms | 1 - 252 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Snapdragon® X2 Elite | 4.576 ms | 2 - 2 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Snapdragon® X Elite | 10.254 ms | 24 - 24 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Snapdragon® 8 Gen 3 Mobile | 6.497 ms | 3 - 296 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Snapdragon® 8 Gen 1 Mobile | 12.951 ms | 3 - 298 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 44.98 ms | 2 - 6 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 8.897 ms | 2 - 7 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 9.661 ms | 0 - 178 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Qualcomm® QCS8450 | 12.951 ms | 3 - 298 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 10.44 ms | 2 - 6 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 10.254 ms | 24 - 24 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 100.493 ms | 0 - 284 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 13.691 ms | 0 - 258 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 4.922 ms | 1 - 252 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Snapdragon® 7 Gen 4 Mobile | 13.691 ms | 0 - 258 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.802 ms | 0 - 261 MB | NPU
| Yolo-v5 | ONNX | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 3.63 ms | 3 - 241 MB | NPU
| Yolo-v5 | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 4.639 ms | 5 - 196 MB | NPU
| Yolo-v5 | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 6.11 ms | 5 - 195 MB | NPU
| Yolo-v5 | QNN_DLC | float | Snapdragon® X Elite | 11.851 ms | 5 - 5 MB | NPU
| Yolo-v5 | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 8.336 ms | 5 - 226 MB | NPU
| Yolo-v5 | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 23.336 ms | 5 - 256 MB | NPU
| Yolo-v5 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 19.27 ms | 5 - 13 MB | NPU
| Yolo-v5 | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 10.935 ms | 5 - 7 MB | NPU
| Yolo-v5 | QNN_DLC | float | Qualcomm® QCS8450 | 23.336 ms | 5 - 256 MB | NPU
| Yolo-v5 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 17.337 ms | 5 - 12 MB | NPU
| Yolo-v5 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 11.851 ms | 5 - 5 MB | NPU
| Yolo-v5 | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 6.11 ms | 5 - 195 MB | NPU
| Yolo-v5 | QNN_DLC | float | Qualcomm® SA8295P | 21.32 ms | 0 - 212 MB | NPU
| Yolo-v5 | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 4.304 ms | 5 - 199 MB | NPU
| Yolo-v5 | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 4.377 ms | 5 - 186 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 3.819 ms | 2 - 243 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 4.737 ms | 2 - 240 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Snapdragon® X2 Elite | 4.488 ms | 2 - 2 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Snapdragon® X Elite | 10.552 ms | 2 - 2 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Snapdragon® 8 Gen 3 Mobile | 5.823 ms | 2 - 272 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Snapdragon® 8 Gen 1 Mobile | 13.386 ms | 2 - 281 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 38.204 ms | 1 - 6 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 9.221 ms | 2 - 8 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 9.785 ms | 2 - 4 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Qualcomm® SA8650P | 9.033 ms | 1 - 226 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Qualcomm® SA8255P | 9.033 ms | 1 - 226 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Qualcomm® QCS8450 | 13.386 ms | 2 - 281 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 9.636 ms | 1 - 6 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 10.552 ms | 2 - 2 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 127.951 ms | 2 - 270 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 16.057 ms | 2 - 249 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 4.737 ms | 2 - 240 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Qualcomm® SA8295P | 13.695 ms | 1 - 235 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Snapdragon® 7 Gen 4 Mobile | 16.057 ms | 2 - 249 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 2.383 ms | 2 - 247 MB | NPU
| Yolo-v5 | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 3.143 ms | 2 - 225 MB | NPU
| Yolo-v5 | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 4.559 ms | 0 - 225 MB | NPU
| Yolo-v5 | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 6.083 ms | 0 - 218 MB | NPU
| Yolo-v5 | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 8.074 ms | 0 - 278 MB | NPU
| Yolo-v5 | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 23.408 ms | 0 - 306 MB | NPU
| Yolo-v5 | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 19.145 ms | 0 - 58 MB | NPU
| Yolo-v5 | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 11.144 ms | 0 - 3 MB | NPU
| Yolo-v5 | TFLITE | float | Qualcomm® SA8650P | 16.993 ms | 0 - 215 MB | NPU
| Yolo-v5 | TFLITE | float | Qualcomm® SA8255P | 16.993 ms | 0 - 215 MB | NPU
| Yolo-v5 | TFLITE | float | Qualcomm® QCS8450 | 23.408 ms | 0 - 306 MB | NPU
| Yolo-v5 | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 17.258 ms | 0 - 58 MB | NPU
| Yolo-v5 | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 6.083 ms | 0 - 218 MB | NPU
| Yolo-v5 | TFLITE | float | Qualcomm® SA7255P | 252.961 ms | 3 - 24 MB | GPU
| Yolo-v5 | TFLITE | float | Qualcomm® SA8295P | 21.861 ms | 0 - 241 MB | NPU
| Yolo-v5 | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 4.043 ms | 0 - 221 MB | NPU
| Yolo-v5 | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 4.231 ms | 0 - 215 MB | NPU

## License
* The license for the original implementation of Yolo-v5 can be found
  [here](https://github.com/ultralytics/yolov5?tab=AGPL-3.0-1-ov-file#readme).

## References
* [Source Model Implementation](https://github.com/ultralytics/yolov5)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
