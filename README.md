# ComfyUI-Z-Image-Pro-Studio

![Z-Image Pro Studio V2.0](assets/banner_zimage_pro_studio.png)

An integrated, model-agnostic ComfyUI studio rig, **1-Click LED Cockpit UI**, and native node pack for **Z-Image** — supporting `.safetensors` BF16/FP8 models via [`workflows/ZImage_Pro_Studio_v2.0.json`](workflows/ZImage_Pro_Studio_v2.0.json) and quantized `.gguf` Q4–Q8 models via [`workflows/ZImage_Pro_Studio_GGUF_v2.0.json`](workflows/ZImage_Pro_Studio_GGUF_v2.0.json).

Built on a symmetrical **5-Row, 13-Group, 63-Node** studio layout with **4 In-Canvas Markdown Scrollbooks**, **9 central toggle switches**, **4-Stage Fast Preview & Selective Polish**, **built-in `Seed Variance`**, **native `Fun ControlNet Union 2.1`**, and **native `SeedVR2 3B INT8` 1-Step 2K AI Restoration** — plus embedded **`properties.models` 1-click auto-download links** so both beginners and power users with custom checkpoints/LoRAs can run with zero errors.

> **Zero-Error First Run:** Model-agnostic Z-Image studio rig (BF16, FP8, and GGUF Q4–Q8 supported). ControlNet, 4-1..4-5 Detailers, Classic Refiner, and SeedVR2 2K start **bypassed by default** so base Stage 1 stays ultra-fast.  

## Visual Quick-Start (Zero-Error Setup in 3 Clicks)

![Visual Quick-Start Cheat Sheet](assets/showcase_3_visual_quickstart.png)

---

## 1. What's New in V2.0 (4-Pillar Native Upgrade)

1. **Built-in `Seed Variance [1-B]` — Break Z-Image-Turbo Same-Face & Same-Pose Collapse**
   - `ZImageStudioSeedVariance` perturbs conditioning token diversity with norm preservation (default **ON**, `strength = 0.70`, `85%`, zero external custom nodes) to turn cloned static poses into lively, varied angles, expressions, and framing — toggle OFF in 1 click inside `[2-7]` whenever you want strict seed determinism.

![Seed Variance OFF vs ON Real Comparison](assets/showcase_2_auraflow_and_daemon.png)

2. **Native `SeedVR2 3B INT8` 1-Step 2K AI Upscaler `[5-2]` + `4-1..4-5` Selective Detailers**
   - Uses ComfyUI's native `SeedVR2Preprocess` → `VAEEncodeTiled` → `SeedVR2Conditioning` → `KSampler (1 step)` → `VAEDecodeTiled` → `SeedVR2PostProcessing (CIELAB)` pipeline with `ZImageStudioOptionalRoute` (`[B-5]`) and built-in `ZImageStudioVRAMCleanup` to restore `1792×2304` 2K lashes, eyes, skin pores, and fabric weave cleanly without tile seams.

![Stage 1 Draft vs SeedVR2 2K Pure Coastal Proof](assets/showcase_1_preview_vs_polish.png)

![Stage 1 Draft vs SeedVR2 2K Resort Glam Restoration](assets/showcase_4_glam_2k_restoration.png)

3. **Native `Fun ControlNet Union 2.1` `[1-C]`**
   - Wired cleanly via ComfyUI native `ModelPatchLoader` + `ZImageFunControlnet` (supports Canny, Depth, OpenPose, HED, and Inpaint masks; bypassed by default until toggled ON in `[2-7]`).

4. **1-Click LED Cockpit UI (`web/zimage_studio_cockpit.js`) & Engine Alignment**
   - Interactive LED mode buttons (`1. Fast Preview`, `2. Instant Save`, `3. Polish & Save`, `4. External Image`), clickable aspect-ratio cards, `T2I / I2I / Inpaint` selector, and 4 scroll-guarded in-canvas Scrollbooks.
   - Properly aligned **`CLIPLoader (type: lumina2)` + `CLIPSetLastLayer (-2)`** for Qwen3-4B + **Flow-Matching `ZImageStudioDetailDaemonPatcher`** (`0.18`, ON by default) + **`SAMLoader`** ready for selective contour masking.

---

## 2. Installation (1-Click Missing Nodes & Missing Models)

### Option 1 — ComfyUI-Manager / Comfy Registry (1-Click, Recommended)
1. **Nodes (1-Click)**: Search for **`Z-Image Pro Studio`** in ComfyUI-Manager, or drop [`workflows/ZImage_Pro_Studio_v2.0.json`](workflows/ZImage_Pro_Studio_v2.0.json) (or [`ZImage_Pro_Studio_GGUF_v2.0.json`](workflows/ZImage_Pro_Studio_GGUF_v2.0.json)) onto ComfyUI and click **`Install Missing Custom Nodes`**.
2. **Or via Comfy CLI**: `comfy node install z-image-pro-studio`

### Option 2 — Manual `git clone`
```bash
cd ComfyUI/custom_nodes
git clone https://github.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio.git
cd ComfyUI-Z-Image-Pro-Studio
pip install -r requirements.txt
```

### Required & Optional Community Node Packs
| Custom Node Pack | Repository | Required? | Purpose in Workflow |
| :--- | :--- | :---: | :--- |
| **rgthree-comfy** | https://github.com/rgthree/rgthree-comfy | **Yes** | `Power Lora Loader`, `Fast Groups Bypasser`, `Context`, `Image Comparer` |
| **ComfyUI-Impact-Pack** + **Impact-Subpack** | https://github.com/ltdrdata/ComfyUI-Impact-Pack & https://github.com/ltdrdata/ComfyUI-Impact-Subpack | Optional *(4-1..4-5)* | `FaceDetailer`, `SAMLoader`, `UltralyticsDetectorProvider` |
| **ComfyUI_UltimateSDUpscale** | https://github.com/ssitu/ComfyUI_UltimateSDUpscale | Optional *(5-1)* | `UltimateSDUpscale` 1.5x classic full-frame refiner |
| **ComfyUI-GGUF** | https://github.com/city96/ComfyUI-GGUF | Optional *(GGUF edition)* | `UnetLoaderGGUF` for `ZImage_Pro_Studio_GGUF_v2.0.json` |

---

## 3. Models, 1-Click Auto-Download & Using Your Own Models / LoRAs

**1-Click Auto-Download + In-Canvas Links:** Both workflow JSONs embed verified `properties.models` metadata on every loader so dropping the JSON onto ComfyUI triggers the built-in **Missing Models** 1-click downloader automatically, and the **Zone 1 & V2.0 Scrollbooks** include direct clickable Hugging Face links.

> **Already Using Your Own Z-Image Checkpoint, GGUF, or LoRAs?**  
> All reference checkpoints (`z_image_turbo_bf16.safetensors` / `z_image_turbo-Q6_K.gguf`) and optional extras are verified defaults — **NEVER mandatory**. Simply close (`×`) the Missing Models popup and swap freely:
> * **Custom `.safetensors` (BF16 / FP8 / Fine-tunes):** Pick any installed Z-Image model in **`[1-1]` UNET Model**.
> * **Custom GGUF (Q4–Q8):** Pick any installed `.gguf` in **`[1-1]`** inside `ZImage_Pro_Studio_GGUF_v2.0.json`.
> * **Custom LoRAs:** **`[1-8]` Power Lora Loader** ships **100% empty** — drop in your own style or character LoRAs anytime.
> * **Bypassed Modules Stay Error-Free:** `[1-C]`, `[4-1..4-5]`, `[5-1]`, and `[5-2]` start bypassed so missing optional files never block generation.

### Direct Download Table & 1-Command Script
| Group / Zone | Model File | Target Folder (`ComfyUI/models/...`) | Direct Official Source |
| :---: | :--- | :--- | :--- |
| **Required (`encoders`)** | `qwen_3_4b.safetensors` | `text_encoders/` | [Download Qwen3-4B (Comfy-Org)](https://huggingface.co/Comfy-Org/z_image_turbo/resolve/main/split_files/text_encoders/qwen_3_4b.safetensors) |
| **Required (`encoders`)** | `ae.safetensors` | `vae/` | [Download 16ch VAE (Comfy-Org)](https://huggingface.co/Comfy-Org/z_image_turbo/resolve/main/split_files/vae/ae.safetensors) |
| **Default Checkpoint** | `z_image_turbo_bf16.safetensors` *(or any Z-Image)* | `diffusion_models/` | [Download Z-Image Turbo BF16](https://huggingface.co/Comfy-Org/z_image_turbo/resolve/main/split_files/diffusion_models/z_image_turbo_bf16.safetensors) |
| **Default GGUF** | `z_image_turbo-Q6_K.gguf` *(GGUF edition)* | `unet/` | [Download Z-Image Turbo Q6_K GGUF](https://huggingface.co/jayn7/Z-Image-Turbo-GGUF/resolve/main/z_image_turbo-Q6_K.gguf) |
| **Optional `1-C`** | `Z-Image-Turbo-Fun-Controlnet-Union-2.1-lite-2602-8steps.safetensors` | `model_patches/` | [Download Fun ControlNet 2.1 Lite (1.88GB)](https://huggingface.co/alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1/resolve/main/Z-Image-Turbo-Fun-Controlnet-Union-2.1-lite-2602-8steps.safetensors) |
| **Optional `4-1..4-4`** | `sam_vit_b_01ec64.pth`, `face_yolov8m.pt`, `Eyeful_v2-Paired.pt`, `hand_yolov8s.pt`, `foot-yolov8x-v20.pt` | `sams/`, `ultralytics/bbox/` | [SAM ViT-B](https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth) · [face_yolov8m](https://huggingface.co/Bingsu/adetailer/resolve/main/face_yolov8m.pt) · [Eyeful_v2-Paired](https://huggingface.co/ashllay/YOLO_Models/resolve/main/bbox/Eyeful_v2-Paired.pt) · [hand_yolov8s](https://huggingface.co/Bingsu/adetailer/resolve/main/hand_yolov8s.pt) · [foot-yolov8x-v20](https://huggingface.co/vladmandic/yolo-detailers/resolve/main/foot-yolov8x-v20.pt) |
| **Optional `4-5` (NSFW)** | `vagina-v4.2.pt` *(or any chest/body/intimate YOLO `.pt`)* | `ultralytics/bbox/` | [vagina-v4.2.pt (kuuroo)](https://huggingface.co/kuuroo/U_ltralytics/resolve/main/bbox/vagina-v4.2.pt) |
| **Optional `5-1`** | `RealESRGAN_x2.pth` | `upscale_models/` | [Download RealESRGAN_x2](https://huggingface.co/ai-forever/Real-ESRGAN/resolve/main/RealESRGAN_x2.pth) |
| **Optional `5-2`** | `seedvr2_3b_int8_convrot.safetensors` + `seedvr2_ema_vae_fp16.safetensors` | `diffusion_models/` + `vae/` | [SeedVR2 3B INT8](https://huggingface.co/Comfy-Org/SeedVR2/resolve/main/diffusion_models/seedvr2_3b_int8_convrot.safetensors) · [SeedVR2 EMA VAE](https://huggingface.co/Comfy-Org/SeedVR2/resolve/main/vae/seedvr2_ema_vae_fp16.safetensors) |

```bash
# Optional 1-command CLI downloader (from GitHub repo; excluded from Registry ZIP via .comfyignore)
python download_optional_models.py --list
python download_optional_models.py --group encoders    # qwen_3_4b + ae.safetensors
python download_optional_models.py --group detailers   # SAM ViT-B + Face, Eyeful Eyes, Hands, Feet YOLO
python download_optional_models.py --group upscaler    # RealESRGAN_x2 (Zone 5-1)
python download_optional_models.py --group controlnet  # Fun ControlNet Union 2.1 Lite (Zone 1-C)
python download_optional_models.py --group seedvr2     # SeedVR2 3B INT8 + EMA VAE (Zone 5-2)
python download_optional_models.py --group all         # All 10 core/SFW models above
python download_optional_models.py --group intimate    # Opt-in Zone 4-5 NSFW anatomy detector (vagina-v4.2.pt)
```

---

## 4. Complete Beginner Step-by-Step Guide (When & How to Use Every Zone)

### The Golden 2-Switch Rule: `[2-7]` (`WHICH`) × `[2-6]` (`WHEN`)
* **`[2-7] Selective Zone ON/OFF`** chooses **WHICH** tools are equipped (9 switches).
* **`[2-6] 4-Stage Master Switch`** chooses **WHEN** to run Stage 1 vs. Saving vs. Polishing.

| Step | What You Do | `[2-6]` Mode | `[2-7]` Switches | Speed / Result |
| :---: | :--- | :--- | :--- | :--- |
| **1. Roll Drafts** | Type prompt in `[2-1]`, pick aspect ratio in `[2-3]`, click **Queue Prompt** | `1: [Fast Preview]` | `1-B Seed Variance` **ON** *(all `4-x`/`5-x` OFF)* | **~7–10s** — Shows preview in `[3-1]`, keeps `output/` clean |
| **2. Keep As-Is** | Draft looks perfect already? Save immediately without re-sampling | `2: [Instant Save]` | Same as Step 1 | **0.00s** — Saves RAM draft directly to `ComfyUI/output/` |
| **3. 2K Master Polish** | Want razor-sharp eyes, hands, or 2K restoration on a winning draft? | `3: [Polish & Save]` | Toggle **`4-1..4-5`** and/or **`5-2 SeedVR2 2K`** **ON** | **0.00s Stage 1 skip** → Polishes draft, saves to `output/`, shows A/B slider in `[3-3]` |
| **4. Fix Any External Image** | Load an image in `[2-5]` and fix face/hands or upscale to 2K | `4: [External Image]` | Toggle desired **`4-x`** / **`5-x`** zones **ON** | **0.00s Stage 1 skip** → Polishes your image and saves to `output/` |

> **💡 Preview Storage, Auto-Cleanup & Accidental Skip Rescue (`ComfyUI/temp/` Tip)**  
> * **Where Previews Go:** `Mode 1 (Fast Preview)` keeps your **`ComfyUI/output/`** folder completely clean of B-cuts by caching the image in RAM and writing temporary preview PNGs only into **`ComfyUI/temp/`**.  
> * **Forgot to Save Before Rolling the Next Seed?** **Do NOT close or restart ComfyUI yet!** Every previous `Mode 1` draft preview you rolled in the current session is **still preserved inside `ComfyUI/temp/`** — copy and rescue it before closing ComfyUI *(ComfyUI automatically clears `temp/` upon restart)*.  
> * **Finalized Renders:** `Mode 2`, `Mode 3`, and `Mode 4` save cleanly into **`ComfyUI/output/ZImage_Pro_Studio_*.png`**.

### Detailed Zone-by-Zone Guide (When to Enable Each Switch)
* **Zone 1 (`[1-1 ~ 1-8]` Engine Room — Leave Always ON)**:
  * `[1-2] AuraFlow Shift` (`2.0` balanced; `1.0–1.5` soft natural light; `2.5–3.0` crisp editorial) + `[1-3] Detail Daemon` (`0.18` ON by default, `0s` overhead).
  * **Turbo vs. Base**: Ships tuned for **Turbo** (`8 steps`, `CFG 1.0`, `euler / simple`). For **Z-Image Base**, raise `[2-8] KSampler` to `25–30 steps` and `CFG 3.5–4.5`.
* **Zone 2 (`[2-4]` Stage 1 Mode & `[2-5]` External Image)**:
  * `1: [T2I]` (new generation from `[2-3]` presets), `2: [I2I]` (remix `[2-5]` image via `i2i_denoise`), `3: [Inpaint]` (right-click `[2-5]` → **Open in MaskEditor**, paint mask, run).
* **`🎲 [1-B]` Seed Variance *(Default ON, `0.70 / 85%`)***:
  * Keep **ON** while rolling seeds so Z-Image-Turbo produces diverse poses, expressions, and framing. Toggle **OFF** in `[2-7]` only when you want to lock an exact seed's layout and make small prompt edits.
* **`🎮 [1-C]` Fun ControlNet Union 2.1 *(Default OFF)***:
  * Enable **ON** in `[2-7]` only when guiding composition with a Canny/Depth/OpenPose image loaded in `[1-C2]`.
* **`👤👁️🖐️🦶🔞 [4-1 ~ 4-5]` Selective Detailers *(Default OFF)***:
  * Enable **only the specific regions** that need cleanup on a winning draft (`4-1` Face, `4-2` Eyes, `4-3` Hands, `4-4` Feet, **`🔞 4-5` Intimate & Body Detailer**). `[1-4] SAMLoader` automatically masks contours cleanly.
  * **`🔞 [4-5]` Optional NSFW Anatomy Slot**: Pre-wired with `vagina-v4.2.pt` (1-click downloadable via Missing Models or `--group intimate`, bypassed by default so SFW workflows get zero errors). Need to polish female/male chest, body curves, or other adult details instead? Drop your preferred YOLO `.pt` into `models/ultralytics/bbox/`, pick it in `[4-5a]`, and toggle `4-5` ON in `[2-7]`.
* **`🚀 [5-2]` SeedVR2 3B INT8 2K vs. `🌟 [5-1]` Classic 1.5x Refiner *(Default OFF)***:
  * For final 2K output (`1792×2304`), we recommend toggling **`[5-2] SeedVR2 2K` ON alone** (seamless 1-step diffusion restoration + CIELAB color lock). Avoid toggling both `5-1` and `5-2` ON together to prevent 3x over-scaling and excess VRAM usage.

---

## 5. Included Custom Nodes (`9 ZImageStudio*` + LED Cockpit JS)

All 9 nodes use independent `ZImageStudio*` IDs (zero collision with `Krea2`, `SDXL`, `FLUX`, or `Wan22` packs):
* `ZImageStudioModeSwitch` — Lazy `T2I / I2I / Inpaint` router
* `ZImageStudioResolutionSelector` — 13 golden-ratio presets + custom size (`16ch` Z-Image latent)
* `ZImageStudioPreviewPolishSwitch` — 4-stage Fast Preview / Instant Save / Polish / External Image router
* `ZImageStudioFinalSaveGate` — Lazy output gate for `SaveImage` & A/B Comparer
* `ZImageStudioDetailDaemonPatcher` — Flow-Matching (`0..1`) Detail Daemon sigma curve patcher
* `ZImageStudioQualityMaster` — Soft blend, fabric sharpen, and optical sensor grain finisher
* `ZImageStudioVRAMCleanup` — Built-in pass-through VRAM cleaner between stages
* `ZImageStudioSeedVariance` — Conditioning token diversity injector to break Turbo collapse
* `ZImageStudioOptionalRoute` — Bypass-safe branch router for `[5-2]` SeedVR2 2K

## Credits & License
Built upon open-source work by **Alibaba Tongyi-MAI / PAI**, **ByteDance Seed** (SeedVR2), **Black Forest Labs**, **comfyanonymous**, **city96**, **rgthree**, **ltdrdata**, **ssitu**, **xinntao / ai-forever**, **Bingsu**, and **Meta** (SAM).  
MIT License — see [LICENSE](LICENSE).

---

## Official Gallery & Community - Kama Pro Studio
> 🏛️ **Official 2K Artbook Gallery:** Browse and download 2K visual artbooks and wallpapers directly at [**kama0630-cmyk.github.io**](https://kama0630-cmyk.github.io/)
>
> 📣 **Follow Updates:** [**@kamaprostudio**](https://x.com/kamaprostudio) on X · [Instagram](https://www.instagram.com/kamaprostudio) · [Pinterest](https://www.pinterest.com/kamaprostudio)  
> ☕ **Optional Support:** If these open-source workflows save you time, you can optionally support the studio at [**ko-fi.com/kamaprostudio**](https://ko-fi.com/kamaprostudio).
