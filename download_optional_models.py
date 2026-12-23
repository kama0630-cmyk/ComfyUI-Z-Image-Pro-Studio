#!/usr/bin/env python3
"""Optional & shared encoder/utility model downloader for ComfyUI-Z-Image-Pro-Studio.

Downloads:
  - encoders   : Shared Z-Image Qwen3-4B text encoder (qwen_3_4b.safetensors) and 16-ch VAE (ae.safetensors)
  - distill    : Base-to-8-step acceleration LoRA (Z-Image-Fun-Lora-Distill-8-Steps-2603-ComfyUI.safetensors)
  - detailers  : Optional Zone 4-1..4-4 detailer models (SAM ViT-B, face_yolov8m, Eyeful_v2-Paired, hand_yolov8s, foot-yolov8x-v20)
  - seedvr2    : Optional Zone 5-1 1-step AI restoration & 2K upscaler (seedvr2_3b_int8_convrot + seedvr2_ema_vae_fp16)
  - controlnet : Optional Zone 1-C Fun ControlNet Union 2.1 Lite
  - intimate   : Opt-in Zone 4-5 adult anatomy YOLO detector (vagina-v4.2.pt; NOT included in --group all)

Zero third-party checkpoints or LoRAs are bundled or promoted. Select any Z-Image
diffusion model (.safetensors or .gguf) you prefer in Zone 1.
"""

from __future__ import annotations

import argparse
import pathlib
import sys
import urllib.request
from dataclasses import dataclass


@dataclass(frozen=True)
class ModelSpec:
    key: str
    group: str
    rel_path: str
    url: str
    description: str


MODELS: list[ModelSpec] = [
    # Group: encoders (Shared Z-Image Qwen3-4B Text Encoder & VAE)
    ModelSpec(
        key="qwen_3_4b",
        group="encoders",
        rel_path="text_encoders/qwen_3_4b.safetensors",
        url="https://huggingface.co/Comfy-Org/z_image_turbo/resolve/main/split_files/text_encoders/qwen_3_4b.safetensors",
        description="Z-Image Qwen3-4B text encoder (Zone 1 CLIPLoader, type: lumina2)",
    ),
    ModelSpec(
        key="zimage_ae",
        group="encoders",
        rel_path="vae/ae.safetensors",
        url="https://huggingface.co/Comfy-Org/z_image_turbo/resolve/main/split_files/vae/ae.safetensors",
        description="Z-Image 16-channel AutoEncoder VAE (Zone 1 VAELoader)",
    ),
    ModelSpec(
        key="fun_distill_2603",
        group="distill",
        rel_path="loras/Z-Image-Fun-Lora-Distill-8-Steps-2603-ComfyUI.safetensors",
        url="https://huggingface.co/alibaba-pai/Z-Image-Fun-Lora-Distill/resolve/main/Z-Image-Fun-Lora-Distill-8-Steps-2603-ComfyUI.safetensors",
        description="Z-Image Base 8-step distillation LoRA 2603 (Zone 1-3 Fast Base mode)",
    ),
    # Group: detailers (Zone 4 Optional Selective Detailers)
    ModelSpec(
        key="sam_vit_b",
        group="detailers",
        rel_path="sams/sam_vit_b_01ec64.pth",
        url="https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth",
        description="Meta SAM ViT-B segmenter (seamless contour masking in Zone 1-4)",
    ),
    ModelSpec(
        key="face_yolov8m",
        group="detailers",
        rel_path="ultralytics/bbox/face_yolov8m.pt",
        url="https://huggingface.co/Bingsu/adetailer/resolve/main/face_yolov8m.pt",
        description="YOLOv8m face detector (Zone 4-1 Face Detailer)",
    ),
    ModelSpec(
        key="eyeful_v2",
        group="detailers",
        rel_path="ultralytics/bbox/Eyeful_v2-Paired.pt",
        url="https://huggingface.co/ashllay/YOLO_Models/resolve/main/bbox/Eyeful_v2-Paired.pt",
        description="Eyeful v2 paired iris/lashes detector (Zone 4-2 Eyes Detailer)",
    ),
    ModelSpec(
        key="hand_yolov8s",
        group="detailers",
        rel_path="ultralytics/bbox/hand_yolov8s.pt",
        url="https://huggingface.co/Bingsu/adetailer/resolve/main/hand_yolov8s.pt",
        description="YOLOv8s hand detector (Zone 4-3 Hands Detailer)",
    ),
    ModelSpec(
        key="foot_yolov8x",
        group="detailers",
        rel_path="ultralytics/bbox/foot-yolov8x-v20.pt",
        url="https://huggingface.co/vladmandic/yolo-detailers/resolve/main/foot-yolov8x-v20.pt",
        description="YOLOv8x feet/lower-body detector (Zone 4-4 Feet Detailer)",
    ),
    # Group: seedvr2 (Zone 5-1 Next-Gen 1-Step AI Restoration & Zone 5-2 2K Toggle)
    ModelSpec(
        key="seedvr2_3b_int8",
        group="seedvr2",
        rel_path="diffusion_models/seedvr2_3b_int8_convrot.safetensors",
        url="https://huggingface.co/Comfy-Org/SeedVR2/resolve/main/diffusion_models/seedvr2_3b_int8_convrot.safetensors",
        description="SeedVR2 3B INT8 1-step restoration & 2K upscaler (Zone 5-1, default neutral)",
    ),
    ModelSpec(
        key="seedvr2_vae",
        group="seedvr2",
        rel_path="vae/seedvr2_ema_vae_fp16.safetensors",
        url="https://huggingface.co/Comfy-Org/SeedVR2/resolve/main/vae/seedvr2_ema_vae_fp16.safetensors",
        description="SeedVR2 dedicated EMA FP16 VAE (Zone 5-1)",
    ),
    # Group: controlnet (Zone 1-C Fun ControlNet Union 2.1 Lite)
    ModelSpec(
        key="fun_cnet_lite",
        group="controlnet",
        rel_path="model_patches/Z-Image-Turbo-Fun-Controlnet-Union-2.1-lite-2602-8steps.safetensors",
        url="https://huggingface.co/alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1/resolve/main/Z-Image-Turbo-Fun-Controlnet-Union-2.1-lite-2602-8steps.safetensors",
        description="Z-Image-Turbo Fun ControlNet Union 2.1 Lite 8-step (Zone 1-C, 1.88 GB)",
    ),
    # Group: intimate (Opt-in Zone 4-5 NSFW Anatomy & Body Detailer)
    ModelSpec(
        key="intimate_yolo",
        group="intimate",
        rel_path="ultralytics/bbox/vagina-v4.2.pt",
        url="https://huggingface.co/kuuroo/U_ltralytics/resolve/main/bbox/vagina-v4.2.pt",
        description="Optional adult anatomy YOLO detector for Zone 4-5 (swappable with any chest/body/intimate .pt)",
    ),
]

SPECIALIZED_DETECTOR_NOTE = (
    "Note on Zone 4-5 (Optional Intimate & Body Detailer — NSFW):\n"
    "  Zone 4-5 ships bypassed by default so SFW users never experience errors or extra\n"
    "  downloads unless enabled. It is pre-wired with vagina-v4.2.pt (available via\n"
    "  1-click Missing Models or `--group intimate`), and you can swap [4-5a] freely\n"
    "  with any female/male chest, body, or intimate YOLO .pt inside models/ultralytics/bbox/."
)


def detect_models_dir() -> pathlib.Path:
    """Resolve ComfyUI/models relative to ComfyUI/custom_nodes/ComfyUI-Z-Image-Pro-Studio."""
    here = pathlib.Path(__file__).resolve()
    candidates = [
        here.parents[2] / "models",
        here.parent / "models",
        pathlib.Path.cwd() / "models",
    ]
    for cand in candidates:
        if cand.is_dir():
            return cand
    return here.parents[2] / "models"


def format_bytes(num_bytes: int) -> str:
    units = ("B", "KB", "MB", "GB")
    size = float(num_bytes)
    for unit in units:
        if size < 1024.0 or unit == units[-1]:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{num_bytes} B"


def download_file(spec: ModelSpec, models_dir: pathlib.Path, force: bool = False) -> None:
    dest = models_dir / spec.rel_path
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and not force:
        print(f"[SKIP] {spec.key}: already exists at {dest}")
        return

    tmp_path = dest.with_name(dest.name + ".part")
    print(f"[DOWN] {spec.key} -> {dest}")
    print(f"       URL: {spec.url}")

    req = urllib.request.Request(spec.url, headers={"User-Agent": "ComfyUI-Z-Image-Pro-Studio/3.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp, tmp_path.open("wb") as out_f:
            total = int(resp.headers.get("Content-Length") or 0)
            downloaded = 0
            chunk_size = 1024 * 256
            while True:
                chunk = resp.read(chunk_size)
                if not chunk:
                    break
                out_f.write(chunk)
                downloaded += len(chunk)
                if total > 0:
                    pct = (downloaded / total) * 100.0
                    print(
                        f"\r       {pct:5.1f}% ({format_bytes(downloaded)} / {format_bytes(total)})",
                        end="",
                        flush=True,
                    )
                else:
                    print(f"\r       {format_bytes(downloaded)}", end="", flush=True)
        print()
        tmp_path.replace(dest)
        print(f"[DONE] Saved {dest}")
    except Exception as exc:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        print(f"\n[FAIL] {spec.key}: {exc}", file=sys.stderr)
        raise


def print_catalog(models_dir: pathlib.Path) -> None:
    print(f"Target models directory: {models_dir}\n")
    current_group = None
    for m in MODELS:
        if m.group != current_group:
            current_group = m.group
            print(f"[{current_group.upper()}]")
        exists = (models_dir / m.rel_path).exists()
        status = "INSTALLED" if exists else "missing"
        print(f"  - {m.key:16s} [{status:9s}] -> {m.rel_path}")
        print(f"    {m.description}")
        print(f"    {m.url}")
    print("\n" + SPECIALIZED_DETECTOR_NOTE)


def interactive_select(models_dir: pathlib.Path, force: bool) -> int:
    print("=== Z-Image Pro Studio — Optional & Shared Model Downloader ===")
    print(f"Models directory: {models_dir}\n")
    print("Choose a group to download:")
    print("  1. encoders   — Shared Z-Image Qwen3-4B text encoder and 16-ch VAE (ae.safetensors)")
    print("  2. distill    — Base 8-step distillation LoRA 2603 (Fast Base mode)")
    print("  3. detailers  — Zone 4-1..4-4 Detailers (SAM ViT-B, Face, Eyeful Eyes, Hands, Feet)")
    print("  4. seedvr2    — Zone 5-1 SeedVR2 3B INT8 + EMA VAE (2K via Zone 5-2 toggle)")
    print("  5. controlnet — Zone 1-C Fun ControlNet Union 2.1 Lite")
    print("  6. all        — Download all 10 core/SFW models above (excludes opt-in intimate)")
    print("  7. intimate   — Opt-in Zone 4-5 adult anatomy YOLO detector (vagina-v4.2.pt)")
    print("  8. list       — Show status & URLs only")
    print("  0. exit\n")

    choice = input("Enter choice [0-8]: ").strip()
    mapping = {
        "1": "encoders",
        "2": "distill",
        "3": "detailers",
        "4": "seedvr2",
        "5": "controlnet",
        "6": "all",
        "7": "intimate",
    }
    if choice == "0" or not choice:
        return 0
    if choice == "8":
        print_catalog(models_dir)
        return 0
    if choice not in mapping:
        print(f"Invalid selection: {choice}", file=sys.stderr)
        return 1

    group = mapping[choice]
    selected = [m for m in MODELS if m.group != "intimate"] if group == "all" else [m for m in MODELS if m.group == group]
    for spec in selected:
        download_file(spec, models_dir, force=force)
    print("\n" + SPECIALIZED_DETECTOR_NOTE)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Download shared Z-Image encoders/VAE and optional Detailer/Upscaler models for ComfyUI-Z-Image-Pro-Studio."
    )
    parser.add_argument(
        "--models-dir",
        type=pathlib.Path,
        default=None,
        help="Path to ComfyUI/models directory (auto-detected by default).",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all models, target paths, URLs, and local status without downloading.",
    )
    parser.add_argument(
        "--group",
        choices=["encoders", "distill", "detailers", "seedvr2", "controlnet", "intimate", "all"],
        default=None,
        help="Download all models in the specified group ('all' downloads all SFW groups; 'intimate' is explicit opt-in).",
    )
    parser.add_argument(
        "--item",
        action="append",
        choices=[m.key for m in MODELS],
        default=None,
        help="Download specific model key(s). Can be repeated.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download even if the target file already exists.",
    )
    args = parser.parse_args(argv)

    models_dir = args.models_dir.resolve() if args.models_dir else detect_models_dir()

    if args.list:
        print_catalog(models_dir)
        return 0

    if not args.group and not args.item:
        return interactive_select(models_dir, force=args.force)

    targets: list[ModelSpec] = []
    if args.group:
        if args.group == "all":
            targets.extend(m for m in MODELS if m.group != "intimate")
        else:
            targets.extend(m for m in MODELS if m.group == args.group)
    if args.item:
        by_key = {m.key: m for m in MODELS}
        for k in args.item:
            if by_key[k] not in targets:
                targets.append(by_key[k])

    for spec in targets:
        download_file(spec, models_dir, force=args.force)
    print("\n" + SPECIALIZED_DETECTOR_NOTE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
