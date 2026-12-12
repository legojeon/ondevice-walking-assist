---
library_name: pytorch
license: gpl-3.0
tags:
- bu_auto
- real_time
- android
pipeline_tag: object-detection

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/yolov7/web-assets/model_demo.png)

# Yolo-v7: Optimized for Qualcomm Devices

YoloV7 is a machine learning model that predicts bounding boxes and classes of objects in an image.

This is based on the implementation of Yolo-v7 found [here](https://github.com/WongKinYiu/yolov7/).
This repository contains pre-exported model files optimized for Qualcomm® devices. You can use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov7) library to export with custom configurations. More details on model performance across various devices, can be found [here](#performance-summary).

Qualcomm AI Hub Models uses [Qualcomm AI Hub Workbench](https://workbench.aihub.qualcomm.com) to compile, profile, and evaluate this model. [Sign up](https://myaccount.qualcomm.com/signup) to run these models on a hosted Qualcomm® device.

## Getting Started
Due to licensing restrictions, we cannot distribute pre-exported model assets for this model.
Use the [Qualcomm® AI Hub Models](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov7) Python library to compile and export the model with your own:
- Custom weights (e.g., fine-tuned checkpoints)
- Custom input shapes
- Target device and runtime configurations

See our repository for [Yolo-v7 on GitHub](https://github.com/qualcomm/ai-hub-models/blob/v0.67.0/src/qai_hub_models/models/yolov7) for usage instructions.


## Model Details

**Model Type:** Model_use_case.object_detection

**Model Stats:**
- Input resolution: 640x640
- Model checkpoint: YoloV7 Tiny
- Model size (float): 23.8 MB
- Model size (w8a16): 6.66 MB
- Model size (w8a8): 6.23 MB
- Number of parameters: 6.24M

## Performance Summary
| Model | Runtime | Precision | Chipset | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit
|---|---|---|---|---|---|---
| Yolo-v7 | ONNX | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 5.242 ms | 1 - 168 MB | NPU
| Yolo-v7 | ONNX | float | Snapdragon® 8 Elite For Galaxy Mobile | 7.651 ms | 1 - 160 MB | NPU
| Yolo-v7 | ONNX | float | Snapdragon® X2 Elite | 6.825 ms | 5 - 5 MB | NPU
| Yolo-v7 | ONNX | float | Snapdragon® X Elite | 11.423 ms | 8 - 8 MB | NPU
| Yolo-v7 | ONNX | float | Snapdragon® 8 Gen 3 Mobile | 7.641 ms | 6 - 183 MB | NPU
| Yolo-v7 | ONNX | float | Snapdragon® 8 Gen 1 Mobile | 14.883 ms | 6 - 191 MB | NPU
| Yolo-v7 | ONNX | float | Qualcomm® Dragonwing™ IQ-8275 | 12.509 ms | 5 - 9 MB | NPU
| Yolo-v7 | ONNX | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 11.263 ms | 0 - 110 MB | NPU
| Yolo-v7 | ONNX | float | Qualcomm® QCS8450 | 14.883 ms | 6 - 191 MB | NPU
| Yolo-v7 | ONNX | float | Qualcomm® Dragonwing™ IQ-9075 | 13.356 ms | 5 - 8 MB | NPU
| Yolo-v7 | ONNX | float | Qualcomm® Dragonwing™ IQ-X7181 | 11.423 ms | 8 - 8 MB | NPU
| Yolo-v7 | ONNX | float | Qualcomm® Dragonwing™ Q-8750 | 7.651 ms | 1 - 160 MB | NPU
| Yolo-v7 | ONNX | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 4.544 ms | 6 - 164 MB | NPU
| Yolo-v7 | ONNX | float | Snapdragon® 8 Elite Gen 6 Mobile | 7.072 ms | 12 - 166 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.808 ms | 0 - 187 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 2.095 ms | 0 - 178 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Snapdragon® X2 Elite | 1.971 ms | 2 - 2 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Snapdragon® X Elite | 4.346 ms | 4 - 4 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Snapdragon® 8 Gen 3 Mobile | 2.936 ms | 0 - 204 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Snapdragon® 8 Gen 1 Mobile | 5.42 ms | 3 - 213 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 13.038 ms | 2 - 6 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 3.836 ms | 0 - 4 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 4.176 ms | 0 - 7 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Qualcomm® QCS8450 | 5.42 ms | 3 - 213 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 4.122 ms | 2 - 6 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 4.346 ms | 4 - 4 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 35.107 ms | 0 - 207 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 5.655 ms | 3 - 182 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 2.095 ms | 0 - 178 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Snapdragon® 7 Gen 4 Mobile | 5.655 ms | 3 - 182 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.937 ms | 0 - 177 MB | NPU
| Yolo-v7 | ONNX | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 2.61 ms | 0 - 172 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 0.96 ms | 0 - 61 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 1.141 ms | 0 - 62 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Snapdragon® X2 Elite | 1.017 ms | 1 - 1 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Snapdragon® X Elite | 2.445 ms | 6 - 6 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Snapdragon® 8 Gen 3 Mobile | 1.613 ms | 0 - 77 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Snapdragon® 8 Gen 1 Mobile | 3.175 ms | 0 - 84 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 7.396 ms | 1 - 4 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 2.22 ms | 0 - 4 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 2.343 ms | 0 - 8 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Qualcomm® QCS8450 | 3.175 ms | 0 - 84 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 2.488 ms | 0 - 4 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 2.445 ms | 6 - 6 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 15.988 ms | 2 - 170 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 3.577 ms | 2 - 168 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 1.141 ms | 0 - 62 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Snapdragon® 7 Gen 4 Mobile | 3.577 ms | 2 - 168 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 0.802 ms | 0 - 62 MB | NPU
| Yolo-v7 | ONNX | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 1.281 ms | 0 - 52 MB | NPU
| Yolo-v7 | QNN_DLC | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 4.703 ms | 5 - 158 MB | NPU
| Yolo-v7 | QNN_DLC | float | Snapdragon® 8 Elite For Galaxy Mobile | 6.036 ms | 0 - 151 MB | NPU
| Yolo-v7 | QNN_DLC | float | Snapdragon® X2 Elite | 5.897 ms | 5 - 5 MB | NPU
| Yolo-v7 | QNN_DLC | float | Snapdragon® X Elite | 9.466 ms | 5 - 5 MB | NPU
| Yolo-v7 | QNN_DLC | float | Snapdragon® 8 Gen 3 Mobile | 6.816 ms | 5 - 174 MB | NPU
| Yolo-v7 | QNN_DLC | float | Snapdragon® 8 Gen 1 Mobile | 13.379 ms | 5 - 180 MB | NPU
| Yolo-v7 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-8275 | 10.0 ms | 5 - 13 MB | NPU
| Yolo-v7 | QNN_DLC | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 9.079 ms | 5 - 16 MB | NPU
| Yolo-v7 | QNN_DLC | float | Qualcomm® QCS8450 | 13.379 ms | 5 - 180 MB | NPU
| Yolo-v7 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-9075 | 10.191 ms | 5 - 12 MB | NPU
| Yolo-v7 | QNN_DLC | float | Qualcomm® Dragonwing™ IQ-X7181 | 9.466 ms | 5 - 5 MB | NPU
| Yolo-v7 | QNN_DLC | float | Qualcomm® Dragonwing™ Q-8750 | 6.036 ms | 0 - 151 MB | NPU
| Yolo-v7 | QNN_DLC | float | Qualcomm® SA7255P | 21.881 ms | 1 - 145 MB | NPU
| Yolo-v7 | QNN_DLC | float | Qualcomm® SA8295P | 12.391 ms | 0 - 146 MB | NPU
| Yolo-v7 | QNN_DLC | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 3.986 ms | 5 - 152 MB | NPU
| Yolo-v7 | QNN_DLC | float | Snapdragon® 8 Elite Gen 6 Mobile | 5.267 ms | 5 - 149 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 1.354 ms | 0 - 165 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Snapdragon® 8 Elite For Galaxy Mobile | 1.806 ms | 0 - 162 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Snapdragon® X2 Elite | 1.764 ms | 2 - 2 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Snapdragon® X Elite | 3.863 ms | 2 - 2 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Snapdragon® 8 Gen 3 Mobile | 2.519 ms | 2 - 182 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Snapdragon® 8 Gen 1 Mobile | 4.817 ms | 2 - 192 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS6490 | 11.686 ms | 1 - 5 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-8275 | 3.235 ms | 2 - 7 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 3.418 ms | 2 - 4 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Qualcomm® SA8775P | 3.998 ms | 0 - 158 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Qualcomm® SA8650P | 3.998 ms | 0 - 158 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Qualcomm® SA8255P | 3.998 ms | 0 - 158 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Qualcomm® QCS8450 | 4.817 ms | 2 - 192 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-9075 | 3.553 ms | 1 - 6 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ IQ-X7181 | 3.863 ms | 2 - 2 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-6690 | 28.001 ms | 2 - 166 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-7790 | 4.529 ms | 2 - 167 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Qualcomm® Dragonwing™ Q-8750 | 1.806 ms | 0 - 162 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Qualcomm® SA8295P | 4.952 ms | 0 - 168 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Snapdragon® 7 Gen 4 Mobile | 4.529 ms | 2 - 167 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 1.786 ms | 2 - 166 MB | NPU
| Yolo-v7 | QNN_DLC | w8a16 | Snapdragon® 8 Elite Gen 6 Mobile | 2.277 ms | 2 - 160 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 0.756 ms | 0 - 44 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 1.002 ms | 1 - 47 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Snapdragon® X2 Elite | 1.044 ms | 1 - 1 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Snapdragon® X Elite | 2.263 ms | 1 - 1 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Snapdragon® 8 Gen 3 Mobile | 1.297 ms | 1 - 61 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Snapdragon® 8 Gen 1 Mobile | 2.733 ms | 1 - 68 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 6.967 ms | 1 - 4 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 1.803 ms | 1 - 5 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 1.995 ms | 1 - 2 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® SA8775P | 2.399 ms | 1 - 44 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® SA8650P | 2.399 ms | 1 - 44 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® SA8255P | 2.399 ms | 1 - 44 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® QCS8450 | 2.733 ms | 1 - 68 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 2.053 ms | 3 - 7 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ IQ-X7181 | 2.263 ms | 1 - 1 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 13.94 ms | 1 - 157 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 3.254 ms | 1 - 153 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 1.002 ms | 1 - 47 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® SA7255P | 4.397 ms | 1 - 43 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Qualcomm® SA8295P | 3.184 ms | 1 - 42 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Snapdragon® 7 Gen 4 Mobile | 3.254 ms | 1 - 153 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 0.721 ms | 1 - 43 MB | NPU
| Yolo-v7 | QNN_DLC | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 1.055 ms | 1 - 43 MB | NPU
| Yolo-v7 | TFLITE | float | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 4.723 ms | 0 - 157 MB | NPU
| Yolo-v7 | TFLITE | float | Snapdragon® 8 Elite For Galaxy Mobile | 6.015 ms | 1 - 157 MB | NPU
| Yolo-v7 | TFLITE | float | Snapdragon® 8 Gen 3 Mobile | 6.889 ms | 0 - 179 MB | NPU
| Yolo-v7 | TFLITE | float | Snapdragon® 8 Gen 1 Mobile | 13.402 ms | 0 - 181 MB | NPU
| Yolo-v7 | TFLITE | float | Qualcomm® Dragonwing™ IQ-8275 | 10.047 ms | 1 - 21 MB | NPU
| Yolo-v7 | TFLITE | float | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 9.124 ms | 1 - 2 MB | NPU
| Yolo-v7 | TFLITE | float | Qualcomm® SA8775P | 10.806 ms | 1 - 150 MB | NPU
| Yolo-v7 | TFLITE | float | Qualcomm® SA8650P | 10.806 ms | 1 - 150 MB | NPU
| Yolo-v7 | TFLITE | float | Qualcomm® SA8255P | 10.806 ms | 1 - 150 MB | NPU
| Yolo-v7 | TFLITE | float | Qualcomm® QCS8450 | 13.402 ms | 0 - 181 MB | NPU
| Yolo-v7 | TFLITE | float | Qualcomm® Dragonwing™ IQ-9075 | 10.325 ms | 1 - 21 MB | NPU
| Yolo-v7 | TFLITE | float | Qualcomm® Dragonwing™ Q-8750 | 6.015 ms | 1 - 157 MB | NPU
| Yolo-v7 | TFLITE | float | Qualcomm® SA7255P | 79.759 ms | 17 - 42 MB | GPU
| Yolo-v7 | TFLITE | float | Qualcomm® SA8295P | 12.362 ms | 1 - 152 MB | NPU
| Yolo-v7 | TFLITE | float | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 4.082 ms | 1 - 154 MB | NPU
| Yolo-v7 | TFLITE | float | Snapdragon® 8 Elite Gen 6 Mobile | 5.268 ms | 1 - 151 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 5 For Galaxy Mobile | 0.903 ms | 0 - 62 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Snapdragon® 8 Elite For Galaxy Mobile | 1.099 ms | 0 - 53 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Snapdragon® 8 Gen 3 Mobile | 1.398 ms | 0 - 68 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Snapdragon® 8 Gen 1 Mobile | 3.058 ms | 0 - 70 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS6490 | 7.604 ms | 0 - 10 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-8275 | 1.932 ms | 0 - 11 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Qualcomm® Dragonwing™ QCS8550 (Proxy) | 2.088 ms | 0 - 2 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Qualcomm® SA8775P | 2.607 ms | 0 - 57 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Qualcomm® SA8650P | 2.607 ms | 0 - 57 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Qualcomm® SA8255P | 2.607 ms | 0 - 57 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Qualcomm® QCS8450 | 3.058 ms | 0 - 70 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Qualcomm® Dragonwing™ IQ-9075 | 2.166 ms | 0 - 10 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-6690 | 13.936 ms | 0 - 160 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-7790 | 3.405 ms | 0 - 154 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Qualcomm® Dragonwing™ Q-8750 | 1.099 ms | 0 - 53 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Qualcomm® SA7255P | 4.637 ms | 0 - 47 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Qualcomm® SA8295P | 3.531 ms | 0 - 45 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Snapdragon® 7 Gen 4 Mobile | 3.405 ms | 0 - 154 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Snapdragon® 8 Elite Extreme Gen 6 Mobile | 0.78 ms | 0 - 61 MB | NPU
| Yolo-v7 | TFLITE | w8a8 | Snapdragon® 8 Elite Gen 6 Mobile | 1.013 ms | 0 - 42 MB | NPU

## License
* The license for the original implementation of Yolo-v7 can be found
  [here](https://github.com/WongKinYiu/yolov7/blob/main/LICENSE.md).

## References
* [YOLOv7: Trainable bag-of-freebies sets new state-of-the-art for real-time object detectors](https://arxiv.org/abs/2207.02696)
* [Source Model Implementation](https://github.com/WongKinYiu/yolov7/)

## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).
