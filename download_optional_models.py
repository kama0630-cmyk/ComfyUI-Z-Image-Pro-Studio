#!/usr/bin/env python3
"""Optional & shared encoder/utility model downloader for ComfyUI-Z-Image-Pro-Studio.

Downloads:
  - encoders : Shared Z-Image Qwen3-4B text encoder (qwen_3_4b.safetensors) and 16-ch VAE (ae.safetensors)
  - detailers: Optional Zone 4 detailer core models (SAM ViT-B, face_yolov8m, hand_yolov8s)
  - upscaler : Optional Zone 5 2x base upscaler (RealESRGAN_x2)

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
    # Group: detailers (Zone 4 Optional Selective Detailers)
    ModelSpec(
        key="sam_vit_b",
        group="detailers",
        rel_path="sams/sam_vit_b_01ec64.pth",
        url="https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth",
        description="Meta SAM ViT-B segmenter (seamless contour masking in Zone 4-0)",
    ),
    ModelSpec(
        key="face_yolov8m",
        group="detailers",
        rel_path="ultralytics/bbox/face_yolov8m.pt",
        url="https://huggingface.co/Bingsu/adetailer/resolve/main/face_yolov8m.pt",
        description="YOLOv8m face detector (Zone 4-1 Face Detailer)",
    ),
    ModelSpec(
        key="hand_yolov8s",
        group="detailers",
        rel_path="ultralytics/bbox/hand_yolov8s.pt",
        url="https://huggingface.co/Bingsu/adetailer/resolve/main/hand_yolov8s.pt",
        description="YOLOv8s hand detector (Zone 4-3 Hands Detailer)",
    ),
    # Group: upscaler (Zone 5 Optional Refiner)
    ModelSpec(
        key="realesrgan_x2",
        group="upscaler",
        rel_path="upscale_models/RealESRGAN_x2.pth",
        url="https://huggingface.co/ai-forever/Real-ESRGAN/resolve/main/RealESRGAN_x2.pth",
        description="RealESRGAN 2x upscaler base (Zone 5 Full-Frame Refiner)",
    ),
]

SPECIALIZED_DETECTOR_NOTE = (
    "Note on optional community detectors (Zone 4-2 Eyes / 4-4 Feet / 4-5 Optional Custom Detailer):\n"
    "  Community detectors such as Eyeful_v2-Paired.pt, foot-yolov8x-v20.pt, or any\n"
    "  specialized anatomy / custom YOLO bbox model are optional and not mirrored by\n"
    "  this script. Install them into models/ultralytics/bbox/, or pick any installed\n"
    "  detector inside those Zone 4 nodes."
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

    req = urllib.request.Request(spec.url, headers={"User-Agent": "ComfyUI-Z-Image-Pro-Studio/1.0"})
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
    print("  1. encoders  — Shared Z-Image Qwen3-4B text encoder and 16-ch VAE (ae.safetensors)")
    print("  2. detailers — Zone 4 Detailers core (SAM ViT-B, face_yolov8m, hand_yolov8s)")
    print("  3. upscaler  — Zone 5 Full-Frame Refiner (RealESRGAN_x2)")
    print("  4. all       — Download all 6 models above")
    print("  5. list      — Show status & URLs only")
    print("  0. exit\n")

    choice = input("Enter choice [0-5]: ").strip()
    mapping = {
        "1": "encoders",
        "2": "detailers",
        "3": "upscaler",
        "4": "all",
    }
    if choice == "0" or not choice:
        return 0
    if choice == "5":
        print_catalog(models_dir)
        return 0
    if choice not in mapping:
        print(f"Invalid selection: {choice}", file=sys.stderr)
        return 1

    group = mapping[choice]
    selected = MODELS if group == "all" else [m for m in MODELS if m.group == group]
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
        choices=["encoders", "detailers", "upscaler", "all"],
        default=None,
        help="Download all models in the specified group.",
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
            targets.extend(MODELS)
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
