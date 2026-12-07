# Z-Image Pro Studio V2.0 — 1-Click LED Cockpit, Seed Variance, ControlNet 2.1 & SeedVR2 2K

> **v2.0.0 Release** — Works on **any Z-Image-capable GPU** (**8GB–12GB+ VRAM**; BF16, FP8, and GGUF Q4–Q8 supported). Includes both **`.safetensors` (`ZImage_Pro_Studio_v2.0.json`)** and **`GGUF` (`ZImage_Pro_Studio_GGUF_v2.0.json`)** editions on a clean **63-node / 13-group** cockpit with **4 In-Canvas Scrollbooks**, **`properties.models` 1-click auto-download**, and bypassed optional zones so first runs work with **zero errors**.  
> **Verification Environment:** Tested and verified on **NVIDIA RTX 3080 Ti (12GB VRAM)**.

![Z-Image Pro Studio V2.0](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/banner_zimage_pro_studio.png)

---

## Visual Quick-Start (Zero-Error Setup in 3 Clicks)

Drop [`ZImage_Pro_Studio_v2.0.json`](https://github.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/blob/main/workflows/ZImage_Pro_Studio_v2.0.json) (or [`ZImage_Pro_Studio_GGUF_v2.0.json`](https://github.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/blob/main/workflows/ZImage_Pro_Studio_GGUF_v2.0.json)) onto ComfyUI, click **Install Missing Custom Nodes**, and click **Queue Prompt**:

![Visual Quick-Start Cheat Sheet](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/showcase_3_visual_quickstart.png)

* **Using Your Own Z-Image Checkpoint, GGUF, or LoRAs?** Default checkpoints (`z_image_turbo_bf16.safetensors` / `z_image_turbo-Q6_K.gguf`) and optional extras are **NOT mandatory** — close (`×`) the Missing Models popup anytime, pick your own model in `[1-1]`, and drop your own LoRAs into empty `[1-8] Power Lora Loader`.
* **1-Click LED Cockpit UI (`zimage_studio_cockpit.js`)**: LED mode buttons, clickable aspect-ratio cards, `T2I/I2I/Inpaint` switcher, and `[2-7]` 9-switch central control.
* **Native Z-Image Engine Alignment**: `CLIPLoader (lumina2)` + `CLIPSetLastLayer (-2)` + Flow-Matching `Detail Daemon (0.18)` + built-in `VRAM Cleanup`.

---

## How & When to Use Every Switch (`[2-7] WHICH` × `[2-6] WHEN`)

1. **Step 1 — Draft Fast (`1: [Fast Preview]`):** Keep **`🎲 [1-B] Seed Variance` ON** (and `4-x`/`5-x` OFF) to roll diverse Stage 1 drafts (`~7–10s`) into `[3-1]` without cluttering `output/`.
2. **Step 2 — Instant Save (`2: [Instant Save]`):** Draft looks great as-is? Switch `[2-6]` to Mode 2 and click Queue once → saves in **`0.00s`**.
3. **Step 3 — Selective Polish & 2K (`3: [Polish & Save]`):** Love a draft and want crisp eyes/hands/2K? Toggle **`[4-1..4-5]`** and/or **`🚀 [5-2] SeedVR2 2K`** **ON** in `[2-7]`, switch `[2-6]` to Mode 3, and Queue (**`0.00s` Stage 1 skip**).
4. **Step 4 — External Image (`4: [External Image]`):** Load any photo in `[2-5]`, toggle desired `[4-x]`/`[5-x]` zones **ON** in `[2-7]`, and run Mode 4.

> **💡 Preview Storage & Accidental Skip Rescue Tip (`ComfyUI/temp/`):**  
> `Mode 1` keeps `ComfyUI/output/` spotless by caching in RAM and saving temporary PNGs only to **`ComfyUI/temp/`**. **Forgot to click Save before rolling the next seed? Do NOT restart ComfyUI yet!** Your previous `Mode 1` preview PNGs remain safely inside **`ComfyUI/temp/`** until ComfyUI restarts (auto-cleaned on restart), so you can rescue them anytime!

---

## What's New in V2.0 (4-Pillar Native Upgrade)

### 1. Built-in `Seed Variance [1-B]` — Escape Z-Image-Turbo "Same-Face & Same-Pose Collapse"
* **Default ON** (`strength = 0.70`, `85%`, zero external nodes): Turns cloned static Turbo poses into fresh angles, poses, and expressions on the exact same seed — toggle OFF in `[2-7]` only when locking an exact layout for minor prompt edits.

![Seed Variance OFF vs ON Real Comparison](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/showcase_2_auraflow_and_daemon.png)

### 2. Native `SeedVR2 3B INT8` 1-Step 2K Restoration `[5-2]` + `[4-1..4-5]` Selective Detailers
* Draft at `896×1152`, then polish to **`1792×2304` 2K** with `[4-1/4-2]` + `[5-2] SeedVR2 2K` enabled (`[5-2]` alone recommended over `5-1` for seam-free eyelashes, iris catchlights, skin pores, and fabric texture with CIELAB color lock).
* **`🔞 [4-5]` Optional Intimate & Body Detailer (NSFW):** Pre-wired with `vagina-v4.2.pt` (1-click downloadable, bypassed by default so SFW users never see errors). Swap `[4-5a]` freely with any female/male chest, body, or intimate YOLO `.pt` detector whenever needed.

![Stage 1 Draft vs SeedVR2 2K Pure Coastal Proof](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/showcase_1_preview_vs_polish.png)

![Stage 1 Draft vs SeedVR2 2K Resort Glam Restoration](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/showcase_4_glam_2k_restoration.png)

### 3. Native `Fun ControlNet Union 2.1` `[1-C]`
* Drop a Canny/Depth/OpenPose/Inpaint guide into `[1-C2]` and toggle `[1-C]` **ON** in `[2-7]`. *(Turbo defaults: `8 steps / CFG 1.0 / euler / simple`; Z-Image Base: `25–30 steps / CFG 3.5–4.5`.)*

---

## Installation & 1-Command Model Downloader (GitHub)

* **ComfyUI-Manager / Comfy Registry**: Search **`Z-Image Pro Studio`** or run `comfy node install z-image-pro-studio`.
* **Required / Optional Packs**: `rgthree-comfy` *(required)*; optional: `ComfyUI-Impact-Pack` + `Subpack`, `ComfyUI_UltimateSDUpscale`, `ComfyUI-GGUF` *(GGUF edition)*.
* **1-Click Models + GitHub Downloader**: Both JSONs embed `properties.models` across all **13 model/YOLO/upscaler loaders** for ComfyUI's built-in Missing Models popup, or grab `download_optional_models.py` on GitHub:
  * `python download_optional_models.py --group encoders` (`qwen_3_4b.safetensors` + `ae.safetensors`)
  * `python download_optional_models.py --group detailers` (`sam_vit_b_01ec64.pth`, `face_yolov8m.pt`, `Eyeful_v2-Paired.pt`, `hand_yolov8s.pt`, `foot-yolov8x-v20.pt`)
  * `python download_optional_models.py --group upscaler` (`RealESRGAN_x2.pth`) · `--group controlnet` (`Fun ControlNet 2.1 Lite`) · `--group seedvr2` (`SeedVR2 3B INT8` + `EMA VAE`) · `--group intimate` *(opt-in `vagina-v4.2.pt`)*

MIT License — https://github.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio
