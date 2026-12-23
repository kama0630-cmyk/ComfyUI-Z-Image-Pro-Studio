# Z-Image Pro Studio — Two Hearts, One Workflow (Base × Turbo Cross-World)

## About this version (`v3.0`)

- **Dual-Engine Lazy 4-Mode Deck (`[2-8]`)**: Switch cleanly between **`1. Fast Base`** (default, 8-step `Base + Fun-Lora-Distill 2603`), **`2. Master Base`** (20s pure Base), **`3. Hybrid ZiB → ZiT`** (single-latent Split-Sigma), and **`4. Pure Turbo`** (8s standalone ZiT). Loads only the model(s) required by your active mode; pro tuning collapses cleanly inside `[2-8]`.
- **Zone `4-0` Cross-World Fusion (New · Default OFF)**: Fuse photoreal and 2D anime worlds with one switch using **`BiRefNet-general` (MIT)** auto-masking + `ZiT` 8-step rerender (`invert_output` swaps subject vs. background).
- **Verified Split LoRA Setup**: Load **Base LoRAs in `[1-4]`** and run **`Fast Base (8s)`** for native fidelity at Turbo-class speed; load **Turbo LoRAs in `[1-7]`** for **`Pure Turbo` / `Hybrid`**.
- **Cleaner Genre-Neutral Output**: Removed `RenormCFG` haze & `CLIPSetLastLayer`; unified Zone `5-1` **`SeedVR2`** (`3B INT8` neutral default / `7B Sharp FP8` dropdown) + Zone `5-2` `2K` toggle; Clean Context Bus isolates Stage 1 modifiers from Zone 4 detailers.
- **Single Flagship + Full Attribution**: Consolidates into one clean `ZImage_Pro_Studio_v3.0.json` (**74 nodes · 15 groups · 11 switches**) with embedded `properties.models`, ComfyUI template thumbnail, and `THIRD_PARTY_NOTICES.md`.

---

## About your model

![Z-Image Pro Studio v3.0 — Two Hearts, One Workflow](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/banner_zimage_pro_studio.png)

**Z-Image Pro Studio v3.0** brings **Z-Image Base** and **Z-Image Turbo** together inside one clean, model-agnostic ComfyUI studio rig (**74 nodes · 129 links · 15 groups · 4 in-canvas Scrollbooks**).

Built around **Quality → Speed → Convenience** with **genre-neutral defaults** — portraits, architecture, product design, landscapes, and anime all render crisply out of the box without forced sharpening or film grain. All 11 optional extensions start safely **OFF** so first runs finish cleanly.

---

### Visual Quick-Start (Zero-Error Setup)

![Visual Quick-Start Cheat Sheet](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/showcase_3_visual_quickstart.png)

1. Drop **`ZImage_Pro_Studio_v3.0.json`** onto ComfyUI and click **Install Missing Custom Nodes** (or run `comfy node install z-image-pro-studio`).
2. Download missing models directly from the popup (`properties.models` embedded across 14 loaders), or close (`×`) and pick any Z-Image checkpoints/LoRAs you already own.
3. Click **Run** — `1. Fast Base` + `1. Fast Preview` renders immediately without cluttering `output/`.

---

### 1. Genre-Neutral Quality Across 4 Engine Modes

Choose modes by name on the 2×2 LED deck inside `[2-8]`. Expand **`▶ Expand Advanced Tuning`** whenever you want manual control over Steps, CFG, Hybrid Split, Sampler, or Scheduler.

![Genre-Neutral Quality Across 4 Engine Modes](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/showcase_4_glam_2k_restoration.png)

---

### 2. Zone `4-0` Cross-World Dual-Engine Fusion (`BiRefNet-general` MIT)

Toggle **`4-0 ON`** in `[2-7]`, set your Layer 2 style prompt inside `[4-0a]`, switch `[2-6]` to **`3. Polish & Save`**, and click **Run**. Flip `invert_output` inside `[4-0b]` to swap foreground subject and background world instantly.

![Zone 4-0 Cross-World Dual-Engine Fusion](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/showcase_1_preview_vs_polish.png)

---

### 3. Verified Split LoRA Operating Rule

Our controlled benchmark across **official vanilla `z_image_turbo_bf16`**, painterly style LoRAs, and photorealistic texture LoRAs confirmed that **Base-trained LoRAs do not transfer cleanly onto Turbo checkpoints**. Instead:

- **Base-trained LoRA** → load in **`[1-4]` ZiB slot** and run **`1. Fast Base` (8s)** for native LoRA fidelity at Turbo-class speed.
- **Turbo-trained LoRA** → load in **`[1-7]` ZiT slot** and run **`4. Pure Turbo`** or **`3. Hybrid`**.

![Dual-Engine LoRA Transfer Proof](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio/main/assets/showcase_2_auraflow_and_daemon.png)

---

### 4. Golden 2-Switch Rule (`[2-7] WHICH` × `[2-6] WHEN`)

- **`1. Fast Preview`**: Draft roll in RAM + `ComfyUI/temp/` (keeps `output/` spotless).
- **`2. Instant Save`**: Saves the winning draft immediately (skips Stage 1).
- **`3. Polish & Save`**: Runs only the zones switched ON in `[2-7]` (`4-0` Cross-World, `4-1..4-5` Detailers, `5-1/5-2` SeedVR2) on your last draft.
- **`4. External Image`**: Load any image in `[2-5]` and process through your armed zones.

> **Preview Rescue Tip:** Forgot to save a `Mode 1` draft before rolling again? **Do not restart ComfyUI yet** — previous session drafts remain inside **`ComfyUI/temp/`** until restart.

*Note on Zone `4-5`*: Ships bypassed by default as an optional custom YOLO detailer slot — swap `[4-5a]` with any compatible `.pt` detector you prefer.

---

### 5. Installation & Links

- **Required Node Pack**: `rgthree-comfy`
- **Optional Node Packs**: `ComfyUI-RMBG` (`Zone 4-0`, uses `BiRefNet-general` MIT), `ComfyUI-Impact-Pack` + `Subpack` (`Zone 4-1..4-5`)
- **CLI Model Helper (GitHub)**: `download_optional_models.py` (`--group encoders / distill / detailers / controlnet / seedvr2 / all`)
- **Attribution & License**: MIT Code License — full upstream model provenance (including `ae.safetensors` pinned to Tongyi-MAI / Comfy-Org Apache-2.0) is in `THIRD_PARTY_NOTICES.md`.

Hope you enjoy exploring **Two Hearts, One Workflow**. Drop feedback or share your Cross-World mixes below!

- **Official Studio Gallery**: https://kama0630-cmyk.github.io/
- **GitHub**: https://github.com/kama0630-cmyk/ComfyUI-Z-Image-Pro-Studio
- **Comfy Registry**: https://registry.comfy.org/publishers/kama0630
- **X**: https://x.com/kamaprostudio
