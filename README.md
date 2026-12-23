# Z-Image Pro Studio — Two Hearts, One Workflow (Base × Turbo Cross-World)

![Z-Image Pro Studio v3.0 — Two Hearts, One Workflow](assets/banner_zimage_pro_studio.png)

A dual-engine ComfyUI studio rig, **1-Click LED Cockpit UI**, and native node pack uniting **Z-Image Base** and **Z-Image Turbo** inside one clean flagship workflow: [`workflows/ZImage_Pro_Studio_v3.0.json`](workflows/ZImage_Pro_Studio_v3.0.json) (**74 nodes · 129 links · 15 groups · 11 optional switches · 4 in-canvas Scrollbooks · 14 embedded `properties.models` links**).

Designed around three priorities — **Quality → Speed → Convenience** — with **genre-neutral defaults** (portraits, architecture, design, landscapes, and anime all work cleanly out of the box without forced sharpening, film grain, or `RenormCFG` haze).

> **Zero-Error First Run:** All 11 optional zones (`1-A`, `1-B`, `1-C`, `4-0..4-5`, `5-1`, `5-2`) start safely **bypassed (OFF)** so clicking **Run** immediately delivers a clean draft preview.

---

## Visual Quick-Start Cheat Sheet

![Visual Quick-Start Cheat Sheet](assets/showcase_3_visual_quickstart.png)

---

## 1. What's New in V3.0 ("Two Hearts, One Workflow")

### 1. 4-Mode Lazy Dual-Engine Deck (`[2-8] ZImageStudioEngineSampler`)
Pick a mode by name inside the **2×2 LED deck** — ComfyUI loads **only** the checkpoint(s) required for the active mode:

| Mode | Engine Path | Steps / CFG | Best For |
| :--- | :--- | :---: | :--- |
| **`1. Fast Base`** *(Default)* | `z_image_bf16` + `Fun-Lora-Distill-2603` | 8s / CFG 1.0 | Daily all-genre default + **full Base LoRA compatibility at Turbo-class speed** |
| **`2. Master Base`** | Pure `z_image_bf16` | 20s / CFG 4.0 | Maximum precision with full negative prompt control |
| **`3. Hybrid ZiB → ZiT`** | Single-latent Split-Sigma (`Base → Turbo`) | 14s (split 8) | Base composition & semantics finished by Turbo speed |
| **`4. Pure Turbo`** | Standalone `z_image_turbo_bf16` | 8s / CFG 1.0 | Ultra-fast iteration & Turbo-trained LoRAs |

- **Pro Controls Collapsed by Default**: Click **`▶ Expand Advanced Tuning (Steps · CFG · Sampler)`** inside `[2-8]` to adjust `fast_steps`, `master_steps`, `master_cfg`, `hybrid_steps`, `hybrid_split`, `sampler_name`, and `scheduler`.
- **Clean Native Setup**: Removed `RenormCFG` and `CLIPSetLastLayer` (matching official `Comfy-Org` `res_multistep / simple` settings with AuraFlow `shift=3.0` to eliminate washed-out haze).

![Genre-Neutral Quality Across 4 Engine Modes](assets/showcase_4_glam_2k_restoration.png)

### 2. Zone `4-0`: Cross-World Dual-Engine Fusion (`BiRefNet-general` MIT)
Fuse two completely different visual worlds (e.g., photoreal rain-slicked street × 2D anime character, or 2D anime train station × photoreal portrait) in a single click — **zero manual masking**, default **OFF**.
- Uses **`BiRefNet-general` (MIT)** via `ComfyUI-RMBG` (no non-commercial `RMBG-2.0` defaults) + `DifferentialDiffusion` soft seam + `ZiT` 8-step rerender (`denoise=0.78`) + background-preserving composite.
- Flip `invert_output` inside `[4-0b]` to swap foreground subject vs. background world.

![Zone 4-0 Cross-World Dual-Engine Fusion](assets/showcase_1_preview_vs_polish.png)

### 3. Verified Split LoRA Architecture (`[1-4]` Base vs. `[1-7]` Turbo)
Controlled testing across **official vanilla `z_image_turbo_bf16`**, painterly style LoRAs (`Watercolor`), and photorealistic skin texture LoRAs (`Skin Texture v2.1`) proved that **Base-trained LoRAs do not meaningfully transfer onto Turbo checkpoints** — even at strength `1.00`.

- **Base-trained LoRAs** (style or realism) → load in **`[1-4]` ZiB LoRA Stack** and run **`1. Fast Base` (8s)** for native fidelity at Turbo-class speed.
- **Turbo-trained LoRAs** → load in **`[1-7]` ZiT LoRA Stack** and run **`4. Pure Turbo`** or **`3. Hybrid`**.

![Dual-Engine LoRA Transfer Proof](assets/showcase_2_auraflow_and_daemon.png)

### 4. Built-in Optional Extensions (All Default OFF)
- **`[1-A]` Detail Daemon** (`ZImageStudioDetailDaemonPatcher`): Native Flow-Matching sigma curve enhancer.
- **`[1-B]` Seed Variance** (`ZImageStudioSeedVariance`): Norm-preserving conditioning diversity patcher.
- **`[1-C]` Fun ControlNet Union 2.1 / Tile**: Native `ModelPatchLoader` + `ZImageFunControlnet`.
- **`[4-1 ~ 4-5]` Selective Detailers**: Face, Eyes, Hands, Feet, and optional Intimate/Body slot (isolated behind a Clean Context Bus so Stage 1 modifiers never leak into Zone 4).
- **`[5-1]` SeedVR2 AI Restoration + `[5-2]` 2K Native Output Switch**: Neutral `seedvr2_3b_int8_convrot` default (selectable `7B Sharp FP8` via dropdown). `5-1 ON + 5-2 OFF` = `1.0x` supersampling; `5-1 ON + 5-2 ON` = native `2K` upscale.

---

## 2. Golden 2-Switch Rule (`[2-7] WHICH` × `[2-6] WHEN`)

| Step | Action | `[2-6]` Mode | `[2-7]` Switches |
| :---: | :--- | :--- | :--- |
| **1. Draft** | Write prompt, pick aspect ratio in `[2-3]`, click **Run** | `1. Fast Preview` | Optional zones OFF (RAM + `temp/`) |
| **2. Instant Save** | Keep draft as-is (skips Stage 1) | `2. Instant Save` | Same as Step 1 |
| **3. Polish / Cross-World** | Apply armed zones to the last draft (skips Stage 1) | `3. Polish & Save` | Arm `4-0`, `4-1..4-5`, `5-1`/`5-2` as desired |
| **4. External Image** | Load any image in `[2-5]` and process through armed zones | `4. External Image` | Arm desired `4-x` / `5-x` zones |

> **Preview Rescue Tip (`ComfyUI/temp/`):** Forgot to save a `Mode 1` draft before rolling again? **Do not restart ComfyUI yet** — session drafts remain in `ComfyUI/temp/` until restart.

---

## 3. Installation & Model Provenance

### Option 1 — ComfyUI-Manager / Comfy Registry (Recommended)
1. Drop [`workflows/ZImage_Pro_Studio_v3.0.json`](workflows/ZImage_Pro_Studio_v3.0.json) onto ComfyUI and click **`Install Missing Custom Nodes`**, or run:
   ```bash
   comfy node install z-image-pro-studio
   ```
2. Click **Download** on the Missing Models popup (14 loaders include verified `properties.models` URLs) — or close (`×`) and pick your own Z-Image models/LoRAs.

### Option 2 — Manual `git clone`
```bash
cd ComfyUI/custom_nodes
git clone https://github.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio.git
cd ComfyUI-Z-Image-Pro-Studio
pip install -r requirements.txt
```

### Required & Optional Community Packs
| Pack | Required? | Purpose |
| :--- | :---: | :--- |
| [rgthree-comfy](https://github.com/rgthree/rgthree-comfy) | **Yes** | `Power Lora Loader`, `Fast Groups Bypasser`, `Context`, `Image Comparer` |
| [ComfyUI-RMBG](https://github.com/1038lab/ComfyUI-RMBG) | Optional *(Zone 4-0)* | `BiRefNetRMBG` (`BiRefNet-general`, MIT) |
| [ComfyUI-Impact-Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack) + [Subpack](https://github.com/ltdrdata/ComfyUI-Impact-Subpack) | Optional *(Zone 4-1..4-5)* | `FaceDetailer`, `SAMLoader`, `UltralyticsDetectorProvider` |

### 1-Command Optional Model Downloader (GitHub Only)
`download_optional_models.py` is kept in GitHub and excluded from the Registry ZIP via `.comfyignore`:
```bash
python download_optional_models.py --list
python download_optional_models.py --group encoders    # qwen_3_4b + ae.safetensors (Apache-2.0)
python download_optional_models.py --group distill     # Fun-Lora-Distill-8-Steps-2603-ComfyUI
python download_optional_models.py --group detailers   # SAM ViT-B + Face, Eyes, Hands, Feet YOLO
python download_optional_models.py --group controlnet  # Fun ControlNet Union 2.1 Lite
python download_optional_models.py --group seedvr2     # SeedVR2 3B INT8 + EMA VAE
python download_optional_models.py --group all         # All SFW groups above
```

---

## 4. Licensing & Third-Party Notices

Code in this repository is licensed under the [MIT License](LICENSE). All upstream model licenses, provenance pins (including `ae.safetensors` pinned strictly to the **Tongyi-MAI / Comfy-Org Apache-2.0** source rather than FLUX.1 dev), `BiRefNet-general` (MIT), and Split-Sigma attribution notes are documented in **[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)**.

---

## 5. Kama Pro Studio Links

Thank you for checking out **Z-Image Pro Studio v3.0**. We hope it makes your creative sessions faster, cleaner, and more fun — drop a note anytime if you run into questions or share what you build.

- **GitHub**: https://github.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio
- **Comfy Registry**: https://registry.comfy.org/publishers/kama0630
- **X (Updates & Guides)**: https://x.com/kamaprostudio
- **Ko-fi (Optional Coffee Support)**: https://ko-fi.com/kamaprostudio
