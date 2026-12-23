# Third-Party Notices & Model Provenance

This document records the licenses, upstream sources, and attribution notices for models, custom nodes, and techniques used by **ComfyUI-Z-Image-Pro-Studio v3.0**.

> **Zero Bundled Weights**: This repository does **not** redistribute any model weights, LoRAs, or checkpoints. All models referenced in the workflow metadata are downloaded directly from their official upstream repositories by the user.

---

## 1. Core Diffusion Models, Encoders & LoRAs

| Component | Filename | Upstream Source | License |
| :--- | :--- | :--- | :--- |
| **Z-Image Base** | `z_image_bf16.safetensors` | [Tongyi-MAI/Z-Image](https://huggingface.co/Tongyi-MAI/Z-Image) · [Comfy-Org/z_image](https://huggingface.co/Comfy-Org/z_image) | **Apache-2.0** |
| **Z-Image Turbo** | `z_image_turbo_bf16.safetensors` | [Tongyi-MAI/Z-Image-Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo) · [Comfy-Org/z_image_turbo](https://huggingface.co/Comfy-Org/z_image_turbo) | **Apache-2.0** |
| **Fun-Lora-Distill (8-Step 2603)** | `Z-Image-Fun-Lora-Distill-8-Steps-2603-ComfyUI.safetensors` | [alibaba-pai/Z-Image-Fun-Lora-Distill](https://huggingface.co/alibaba-pai/Z-Image-Fun-Lora-Distill) | **Apache-2.0** |
| **Fun ControlNet Union 2.1 / Tile 2.1** | `Z-Image-Turbo-Fun-Controlnet-Union-2.1-lite-2602-8steps.safetensors` | [alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1](https://huggingface.co/alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1) | **Apache-2.0** |
| **Qwen3-4B Text Encoder** | `qwen_3_4b.safetensors` | [Comfy-Org/z_image_turbo](https://huggingface.co/Comfy-Org/z_image_turbo/resolve/main/split_files/text_encoders/qwen_3_4b.safetensors) | **Apache-2.0** |
| **Z-Image 16ch VAE (`ae.safetensors`)** | `ae.safetensors` | [Comfy-Org/z_image_turbo](https://huggingface.co/Comfy-Org/z_image_turbo/resolve/main/split_files/vae/ae.safetensors) | **Apache-2.0** *(pinned to Tongyi-MAI / Comfy-Org source; **not** FLUX.1 dev)* |
| **SeedVR2 (3B INT8 / 7B Sharp FP8)** | `seedvr2_3b_int8_convrot.safetensors`, `seedvr2_ema_vae_fp16.safetensors` | [ByteDance-Seed/SeedVR2](https://huggingface.co/ByteDance-Seed) · [Comfy-Org/SeedVR2](https://huggingface.co/Comfy-Org/SeedVR2) | **Apache-2.0** |

---

## 2. Optional Segmentation & Detailer Models

| Component | Filename | Upstream Source | License / Note |
| :--- | :--- | :--- | :--- |
| **BiRefNet-general (Zone 4-0 Cross-World)** | `BiRefNet-general` (via `ComfyUI-RMBG`) | [ZhengPeng7/BiRefNet](https://github.com/ZhengPeng7/BiRefNet) | **MIT** *(selected instead of non-commercial RMBG-2.0 defaults)* |
| **Segment Anything (SAM ViT-B)** | `sam_vit_b_01ec64.pth` | [facebookresearch/segment-anything](https://github.com/facebookresearch/segment-anything) | **Apache-2.0** |
| **YOLOv8 Detailer Detectors** | `face_yolov8m.pt`, `Eyeful_v2-Paired.pt`, `hand_yolov8s.pt`, `foot-yolov8x-v20.pt`, `vagina-v4.2.pt` *(optional, default OFF)* | Upstream Hugging Face detector repos (`Bingsu/adetailer`, `ashllay/YOLO_Models`, `vladmandic/yolo-detailers`, `kuuroo/U_ltralytics`) | Refer to each upstream repository's license terms. |

---

## 3. Ecosystem Custom Nodes & Technique Attribution

- **ComfyUI** — [comfyanonymous/ComfyUI](https://github.com/comfyanonymous/ComfyUI) (GPL-3.0)
- **rgthree-comfy** (`Fast Groups Bypasser`, `Context`, `Power Lora Loader`, `Image Comparer`) — [rgthree/rgthree-comfy](https://github.com/rgthree/rgthree-comfy) (MIT)
- **ComfyUI-Impact-Pack** (`FaceDetailer`, `UltralyticsDetectorProvider`, `SAMLoader`) — [ltdrdata/ComfyUI-Impact-Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack) (GPL-3.0)
- **ComfyUI-RMBG** (`BiRefNetRMBG` wrapper using `BiRefNet-general` MIT) — [1038lab/ComfyUI-RMBG](https://github.com/1038lab/ComfyUI-RMBG)
- **Split-Sigma Single-Latent Hybrid Technique (`ZImageStudioEngineSampler`)**: Implemented natively in our own code (`studio_controllers.py`) using ComfyUI's `CFGGuider` and `calculate_sigmas`. Concept inspired by community dual-stage single-latent workflows (including the *EmberFrame v5.0* concept).

---

## 4. Intentionally Excluded Components

For licensing, stability, and genre-neutral quality reasons, v3.0 does **not** use or require: `RenormCFG`, `CLIPSetLastLayer`, `NAGuidance`, `FreSca`, `RES4LYF`, `TeaCache`, `CUDA Graphs`, `SageAttention`, `RMBG-2.0` (commercial default), `CacheDiT`, `Power Nodes`, or `Seamless Tiling`.
