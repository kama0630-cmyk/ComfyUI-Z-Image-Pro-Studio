# Z-Image Pro Studio — Zero-Error 4-Stage Fast Preview & Polish + AuraFlow Detail Daemon

> **v1.0.1 Release** — Works on **any Z-Image-capable GPU** (**8GB–12GB+ VRAM**; BF16, FP8, and GGUF Q4–Q8 supported). Includes both **`.safetensors` (`Z_Image_Pro_Studio.json`)** and **`GGUF` (`Z_Image_Pro_Studio_GGUF.json`)** editions, with `Zone 2-B` (`LoadImage` + `VAEEncode` + `VAEEncodeForInpaint`) and all optional detailers and upscalers **bypassed by default** so a first-time Pure T2I run works with zero validation errors — even without `example.png`.  
> **Verification Environment:** Tested and verified on **NVIDIA RTX 3080 Ti (12GB VRAM)**.

![Z-Image Pro Studio](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/banner_zimage_pro_studio.png)

---

## Visual Quick-Start (Zero-Error Setup in 3 Clicks)

Select **any Z-Image model** (`.safetensors` or `.gguf`), install the custom node pack via ComfyUI-Manager / Registry or GitHub, load [`Z_Image_Pro_Studio.json`](https://github.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/blob/main/workflows/Z_Image_Pro_Studio.json) (or [`Z_Image_Pro_Studio_GGUF.json`](https://github.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/blob/main/workflows/Z_Image_Pro_Studio_GGUF.json)), and click **Queue Prompt**:

![Visual Quick-Start Cheat Sheet](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/showcase_3_visual_quickstart.png)

* **No specific Z-Image checkpoint or LoRA promoted or required** — `Power Lora Loader` ships empty (0 missing-LoRA errors).
* **Zero collision with `ComfyUI-Krea2-Studio-Pack`, `ComfyUI-SDXL-Pro-Studio`, or `ComfyUI-FLUX-Pro-Studio`** — all 7 custom nodes use independent `ZImageStudio*` class IDs.
* **Built-in VRAM cleanup & SageAttention safe fallback** — no `ComfyUI-Easy-Use` required, and systems without `sageattention` never crash.

---

## Key Features

### 1. Step A (WHICH) vs. Step B (WHEN) — 4-Stage Fast Preview & Selective Polish
* **Step A · `WHICH` Tools (`Fast Groups Bypasser`)**: Toggle `Zone 2-B` (External Image / I2I / Inpaint), `Zone 4-0..4-5` (SAM / Face / Eyes / Hands / Feet / Optional Custom YOLO), or `Zone 5` (1.5x Refiner) ON together with their loaders in 1 click. All optional loaders start bypassed.
* **Step B · `WHEN` to Run (`ZImageStudioPreviewPolishSwitch`)**:
  1. **`1: [Fast Preview] Draft Roll`** — Runs Stage 1 sampling only (`8 steps`, `CFG 1.0`, `euler / simple`, `Shift 2.0`, `Detail Daemon`), caches the draft in RAM, and blocks downstream detailers & disk saving so `output/` stays clean.
  2. **`2: [Instant Save]`** — Skips Stage 1 sampling and detailers in `0.00s` and saves the RAM-cached draft immediately.
  3. **`3: [Polish & Save]`** — `0.00s` skips Stage 1 and runs **only** the `Zone 4-0..4-5` Detailers or `Zone 5` 1.5x Full-Frame Refiner + Quality Master Finisher you toggled ON in Step A.
  4. **`4: [External Image]`** — Toggle `Zone 2-B` **ON** in Step A, load an external image in `LoadImage`, equip desired detailers, and run.

> **Zone 4-5 (Optional Custom Detailer):** Ships bypassed as a clean custom slot so first runs never error. To refine custom targets, drop your preferred YOLO bbox model into `models/ultralytics/bbox/`, select it in Zone 4-5's detector node, and toggle `Zone 4-5` ON.
>
> **Turbo vs. Base Models:** Ships tuned for **Z-Image Turbo** (`8 steps`, `CFG 1.0`, `euler / simple`). For **Z-Image Base** models, raise Zone 3 `KSampler` to `25–30 steps` and `CFG 3.5–4.5`.

![Stage 1 Draft vs Stage 3 Polish Proof](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/showcase_1_preview_vs_polish.png)

### 2. Native AuraFlow Shift + Flow-Matching Detail Daemon
* **`ModelSamplingAuraFlow` + `ZImageStudioDetailDaemonPatcher`**: Tune contrast with `shift` (`1.0–1.5` soft natural light ↔ `2.0` balanced ↔ `2.5–3.0` crisp editorial) while Detail Daemon shapes mid-step Flow-Matching sigmas (`0..1` space) on Stage 1 only to bring out skin pores, fabric weave, and depth with `0.00s` overhead and `0 MB` extra VRAM.
* **`CLIPLoader (lumina2)` + `CLIPSetLastLayer (-2)`**: Native Z-Image `qwen_3_4b.safetensors` conditioning setup with 13 aspect-ratio presets + T2I / I2I / Inpaint lazy switching.

![AuraFlow Shift x Detail Daemon Real-Render Comparison](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/showcase_2_auraflow_and_daemon.png)

---

## Installation

### Option 1 — ComfyUI-Manager / Comfy Registry (1-Click, Recommended)
* **ComfyUI-Manager**: Search for **`Z-Image Pro Studio`** (or click **`Install Missing Custom Nodes`** after dropping either workflow JSON onto ComfyUI).
* **Comfy CLI**: `comfy node install z-image-pro-studio`

### Option 2 — Manual `git clone`
1. **Install This Custom Node Pack (Required)**:  
   https://github.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio
   ```bash
   cd ComfyUI/custom_nodes
   git clone https://github.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio.git
   cd ComfyUI-Z-Image-Pro-Studio
   pip install -r requirements.txt
   ```
2. **Community Node Packs (via ComfyUI Manager)**:
   * **Required**: `rgthree-comfy`
   * **Optional (only if enabling Zone 4/5 or GGUF)**: `ComfyUI-Impact-Pack` + `ComfyUI-Impact-Subpack` (Zone 4), `ComfyUI_UltimateSDUpscale` (Zone 5), `ComfyUI-KJNodes` (SageAttention, bypassed by default), `ComfyUI-GGUF` (only for `Z_Image_Pro_Studio_GGUF.json`)

---

## Shared Encoders & Optional Models (1-Command Downloader on GitHub)

Grab `download_optional_models.py` from the GitHub repository to fetch shared Z-Image encoders (`qwen_3_4b.safetensors`, `ae.safetensors`) or optional Zone 4 / Zone 5 models:

```bash
python download_optional_models.py --group encoders
python download_optional_models.py --group detailers
python download_optional_models.py --group upscaler
# Or interactive menu:
python download_optional_models.py
```

---

## Credits & Attribution
Integrated workflow rig and controller nodes built upon open-source work by **Alibaba Tongyi-MAI** (Z-Image & Qwen3-4B), **Black Forest Labs** (`ae.safetensors`), **comfyanonymous** (ComfyUI & split text encoders/VAE), **city96** (`ComfyUI-GGUF`), **rgthree**, **ltdrdata**, **kijai**, **ssitu**, **xinntao / ai-forever**, **Bingsu**, and **Meta** (SAM).

MIT License — full source, node documentation, and official download table at:  
https://github.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio
