---
library_name: pytorch
license: other
tags:
- real_time
- android
pipeline_tag: image-segmentation

---

![](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/efficientvit_l2_seg/web-assets/model_demo.png)

# EfficientViT-l2-seg: Optimized for Mobile Deployment
## Semantic segmentation in higher resuolution


EfficientViT is a machine learning model that can segment images from the Cityscape dataset. It has lightweight and hardware-efficient operations and thus delivers significant speedup on diverse hardware platforms

This model is an implementation of EfficientViT-l2-seg found [here](https://github.com/CVHub520/efficientvit).


This repository provides scripts to run EfficientViT-l2-seg on Qualcomm® devices.
More details on model performance across various devices, can be found
[here](https://aihub.qualcomm.com/models/efficientvit_l2_seg).



### Model Details

- **Model Type:** Model_use_case.semantic_segmentation
- **Model Stats:**
  - Model checkpoint: l2.pt
  - Input resolution: 2048x1024
  - Number of output classes: 19
  - Model size (float): 201 MB

| Model | Precision | Device | Chipset | Target Runtime | Inference Time (ms) | Peak Memory Range (MB) | Primary Compute Unit | Target Model
|---|---|---|---|---|---|---|---|---|
| EfficientViT-l2-seg | float | QCS8550 (Proxy) | Qualcomm® QCS8550 (Proxy) | ONNX | 1294.364 ms | 27 - 172 MB | NPU | [EfficientViT-l2-seg.onnx.zip](https://huggingface.co/qualcomm/EfficientViT-l2-seg/blob/main/EfficientViT-l2-seg.onnx.zip) |
| EfficientViT-l2-seg | float | Samsung Galaxy S24 | Snapdragon® 8 Gen 3 Mobile | ONNX | 1404.22 ms | 132 - 477 MB | NPU | [EfficientViT-l2-seg.onnx.zip](https://huggingface.co/qualcomm/EfficientViT-l2-seg/blob/main/EfficientViT-l2-seg.onnx.zip) |
| EfficientViT-l2-seg | float | Samsung Galaxy S25 | Snapdragon® 8 Elite For Galaxy Mobile | ONNX | 999.604 ms | 109 - 507 MB | NPU | [EfficientViT-l2-seg.onnx.zip](https://huggingface.co/qualcomm/EfficientViT-l2-seg/blob/main/EfficientViT-l2-seg.onnx.zip) |
| EfficientViT-l2-seg | float | Snapdragon 8 Elite Gen 5 QRD | Snapdragon® 8 Elite Gen5 Mobile | ONNX | 869.393 ms | 188 - 667 MB | NPU | [EfficientViT-l2-seg.onnx.zip](https://huggingface.co/qualcomm/EfficientViT-l2-seg/blob/main/EfficientViT-l2-seg.onnx.zip) |
| EfficientViT-l2-seg | float | Snapdragon X Elite CRD | Snapdragon® X Elite | ONNX | 2140.025 ms | 149 - 149 MB | NPU | [EfficientViT-l2-seg.onnx.zip](https://huggingface.co/qualcomm/EfficientViT-l2-seg/blob/main/EfficientViT-l2-seg.onnx.zip) |




## Installation


Install the package via pip:
```bash
# NOTE: 3.10 <= PYTHON_VERSION < 3.14 is supported.
pip install "qai-hub-models[efficientvit-l2-seg]"
```


## Configure Qualcomm® AI Hub Workbench to run this model on a cloud-hosted device

Sign-in to [Qualcomm® AI Hub Workbench](https://workbench.aihub.qualcomm.com/) with your
Qualcomm® ID. Once signed in navigate to `Account -> Settings -> API Token`.

With this API token, you can configure your client to run models on the cloud
hosted devices.
```bash
qai-hub configure --api_token API_TOKEN
```
Navigate to [docs](https://workbench.aihub.qualcomm.com/docs/) for more information.



## Demo off target

The package contains a simple end-to-end demo that downloads pre-trained
weights and runs this model on a sample input.

```bash
python -m qai_hub_models.models.efficientvit_l2_seg.demo
```

The above demo runs a reference implementation of pre-processing, model
inference, and post processing.

**NOTE**: If you want running in a Jupyter Notebook or Google Colab like
environment, please add the following to your cell (instead of the above).
```
%run -m qai_hub_models.models.efficientvit_l2_seg.demo
```


### Run model on a cloud-hosted device

In addition to the demo, you can also run the model on a cloud-hosted Qualcomm®
device. This script does the following:
* Performance check on-device on a cloud-hosted device
* Downloads compiled assets that can be deployed on-device for Android.
* Accuracy check between PyTorch and on-device outputs.

```bash
python -m qai_hub_models.models.efficientvit_l2_seg.export
```



## How does this work?

This [export script](https://aihub.qualcomm.com/models/efficientvit_l2_seg/qai_hub_models/models/EfficientViT-l2-seg/export.py)
leverages [Qualcomm® AI Hub](https://aihub.qualcomm.com/) to optimize, validate, and deploy this model
on-device. Lets go through each step below in detail:

Step 1: **Compile model for on-device deployment**

To compile a PyTorch model for on-device deployment, we first trace the model
in memory using the `jit.trace` and then call the `submit_compile_job` API.

```python
import torch

import qai_hub as hub
from qai_hub_models.models.efficientvit_l2_seg import Model

# Load the model
torch_model = Model.from_pretrained()

# Device
device = hub.Device("Samsung Galaxy S25")

# Trace model
input_shape = torch_model.get_input_spec()
sample_inputs = torch_model.sample_inputs()

pt_model = torch.jit.trace(torch_model, [torch.tensor(data[0]) for _, data in sample_inputs.items()])

# Compile model on a specific device
compile_job = hub.submit_compile_job(
    model=pt_model,
    device=device,
    input_specs=torch_model.get_input_spec(),
)

# Get target model to run on-device
target_model = compile_job.get_target_model()

```


Step 2: **Performance profiling on cloud-hosted device**

After compiling models from step 1. Models can be profiled model on-device using the
`target_model`. Note that this scripts runs the model on a device automatically
provisioned in the cloud.  Once the job is submitted, you can navigate to a
provided job URL to view a variety of on-device performance metrics.
```python
profile_job = hub.submit_profile_job(
    model=target_model,
    device=device,
)
        
```

Step 3: **Verify on-device accuracy**

To verify the accuracy of the model on-device, you can run on-device inference
on sample input data on the same cloud hosted device.
```python
input_data = torch_model.sample_inputs()
inference_job = hub.submit_inference_job(
    model=target_model,
    device=device,
    inputs=input_data,
)
    on_device_output = inference_job.download_output_data()

```
With the output of the model, you can compute like PSNR, relative errors or
spot check the output with expected output.

**Note**: This on-device profiling and inference requires access to Qualcomm®
AI Hub Workbench. [Sign up for access](https://myaccount.qualcomm.com/signup).



## Run demo on a cloud-hosted device

You can also run the demo on-device.

```bash
python -m qai_hub_models.models.efficientvit_l2_seg.demo --eval-mode on-device
```

**NOTE**: If you want running in a Jupyter Notebook or Google Colab like
environment, please add the following to your cell (instead of the above).
```
%run -m qai_hub_models.models.efficientvit_l2_seg.demo -- --eval-mode on-device
```


## Deploying compiled model to Android


The models can be deployed using multiple runtimes:
- TensorFlow Lite (`.tflite` export): [This
  tutorial](https://www.tensorflow.org/lite/android/quickstart) provides a
  guide to deploy the .tflite model in an Android application.


- QNN (`.so` export ): This [sample
  app](https://docs.qualcomm.com/bundle/publicresource/topics/80-63442-50/sample_app.html)
provides instructions on how to use the `.so` shared library  in an Android application.


## View on Qualcomm® AI Hub
Get more details on EfficientViT-l2-seg's performance across various devices [here](https://aihub.qualcomm.com/models/efficientvit_l2_seg).
Explore all available models on [Qualcomm® AI Hub](https://aihub.qualcomm.com/)


## License
* The license for the original implementation of EfficientViT-l2-seg can be found
  [here](https://github.com/CVHub520/efficientvit/blob/main/LICENSE).
* The license for the compiled assets for on-device deployment can be found [here](https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/Qualcomm+AI+Hub+Proprietary+License.pdf)



## References
* [EfficientViT: Multi-Scale Linear Attention for High-Resolution Dense Prediction](https://arxiv.org/abs/2205.14756)
* [Source Model Implementation](https://github.com/CVHub520/efficientvit)



## Community
* Join [our AI Hub Slack community](https://aihub.qualcomm.com/community/slack) to collaborate, post questions and learn more about on-device AI.
* For questions or feedback please [reach out to us](mailto:ai-hub-support@qti.qualcomm.com).


