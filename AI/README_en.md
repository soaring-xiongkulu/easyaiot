# 🤖 AI Module

AI Module is an integrated platform for AI model train, deployment, management, and serviceization. The platform supports the complete lifecycle management of YOLOv8 object detection models, including train, export, and deployment as online services.

## Features

- **Model Training**: Supports YOLOv8 object detection model train
- **Model Export** supports ONNX, OpenVINO, RK3568/RK3576/RK3588 RKNN, BM1684 and BM1688 BModel, Ascend 310B, 310P, 300V, and 300I DUO OM, HiSilicon Hi3519DV500/Hi3516DV500 SVP OM, D-Robotics RDK X5 (Sunrise 5) BPU BIN, and NVIDIA TensorRT. Each converter loads its SDK on demand. [Model conversion modules](../MODEL-CONVERTER/README.md)
- **Model Deployment**: Supports deploying models as RESTful API services
- **Service Management**: Provides model service start, stop, status query and other functions
- **Log Tracking**: Complete train process log recording and querying
- **RustFS Integration**: Supports reading datasets and model files from RustFS storage
- **Nacos Integration**: Supports service registration and discovery
