"""Core studio controllers for ComfyUI-Z-Image-Pro-Studio.

Provides 3-mode T2I/I2I/Inpaint lazy switching, 13-preset native 16-channel Z-Image latent
resolution selection, 4-stage Fast Preview & Selective Polish switching with RAM caching,
lazy final save gating, Flow-Matching Detail Daemon sigma curve patching, post-refiner
soft-blend/detail/sensor-grain finishing, lightweight built-in VRAM cleanup,
conditioning Seed Variance diversity enhancer, and optional branch routing.
"""

from __future__ import annotations

import gc
import logging
import math

from comfy_execution.graph_utils import ExecutionBlocker

LOGGER = logging.getLogger("ZImageProStudio")


class ZImageStudioModeSwitch:
    """3-Mode Master Switch using lazy evaluation:
    - 1: T2I -> Empty 16-channel Z-Image latent, Denoise 1.0 (0s skip I2I & Inpaint)
    - 2: I2I -> Encoded latent from LoadImage, Denoise i2i_denoise (0s skip T2I & Inpaint)
    - 3: Inpaint -> Inpaint latent from LoadImage + Mask, Denoise 1.0 (0s skip T2I & I2I)
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": ([
                    "1: [T2I] New Generation (Empty Canvas)",
                    "2: [I2I] Image Remix (From LoadImage)",
                    "3: [Inpaint] Mask Inpainting (From LoadImage + Mask)",
                ], {"default": "1: [T2I] New Generation (Empty Canvas)"}),
                "i2i_denoise": ("FLOAT", {"default": 0.65, "min": 0.05, "max": 1.0, "step": 0.05}),
            },
            "optional": {
                "empty_latent": ("LATENT", {"lazy": True}),
                "i2i_latent": ("LATENT", {"lazy": True}),
                "inpaint_latent": ("LATENT", {"lazy": True}),
            },
        }

    RETURN_TYPES = ("LATENT", "FLOAT")
    RETURN_NAMES = ("latent", "denoise")
    FUNCTION = "switch"
    CATEGORY = "Z-Image Pro Studio"

    def check_lazy_status(self, mode, i2i_denoise, empty_latent=None, i2i_latent=None, inpaint_latent=None):
        if str(mode).startswith("1:"):
            return ["empty_latent"]
        if str(mode).startswith("2:"):
            return ["i2i_latent"]
        return ["inpaint_latent"]

    def switch(self, mode, i2i_denoise, empty_latent=None, i2i_latent=None, inpaint_latent=None):
        m = str(mode)
        if m.startswith("1:"):
            if empty_latent is None:
                raise ValueError("[Z-Image Mode Switch] empty_latent must be connected.")
            return (empty_latent, 1.0)
        if m.startswith("2:"):
            if i2i_latent is None:
                raise ValueError("[Z-Image Mode Switch] i2i_latent must be connected.")
            return (i2i_latent, float(i2i_denoise))
        if inpaint_latent is None:
            raise ValueError("[Z-Image Mode Switch] inpaint_latent must be connected.")
        return (inpaint_latent, 1.0)


class ZImageStudioResolutionSelector:
    """One-click 13-preset resolution selector + custom width/height override (16-channel Z-Image latent)."""

    PRESETS = {
        "Portrait 3:4 (896 x 1152)": (896, 1152),
        "Slim Vertical 9:16 (832 x 1216)": (832, 1216),
        "Full-Body Sheet 2:3 (896 x 1344)": (896, 1344),
        "Master Full-Body 2:3 (960 x 1440)": (960, 1440),
        "Tall Vertical 9:16 (768 x 1344)": (768, 1344),
        "Large Portrait 3:4 (1024 x 1344)": (1024, 1344),
        "Square 1:1 (1024 x 1024)": (1024, 1024),
        "Landscape 4:3 (1152 x 896)": (1152, 896),
        "Wide 3:2 (1216 x 832)": (1216, 832),
        "Large Landscape 4:3 (1344 x 1024)": (1344, 1024),
        "Cinematic 16:9 (1344 x 768)": (1344, 768),
        "Ultrawide 21:9 (1536 x 640)": (1536, 640),
        "Super Banner 4:1 (1600 x 400)": (1600, 400),
    }

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "preset": (
                    list(cls.PRESETS.keys()) + ["Custom (use custom_width / custom_height)"],
                    {"default": "Portrait 3:4 (896 x 1152)"},
                ),
                "custom_width": ("INT", {"default": 896, "min": 256, "max": 4096, "step": 16}),
                "custom_height": ("INT", {"default": 1152, "min": 256, "max": 4096, "step": 16}),
                "batch_size": ("INT", {"default": 1, "min": 1, "max": 16, "step": 1}),
            }
        }

    RETURN_TYPES = ("LATENT", "INT", "INT")
    RETURN_NAMES = ("LATENT", "width", "height")
    FUNCTION = "generate"
    CATEGORY = "Z-Image Pro Studio"

    def generate(self, preset, custom_width=896, custom_height=1152, batch_size=1):
        if "Custom" in str(preset) or preset not in self.PRESETS:
            w, h = custom_width, custom_height
        else:
            w, h = self.PRESETS[preset]

        w = max(256, (int(w) // 16) * 16)
        h = max(256, (int(h) // 16) * 16)

        import torch

        latent = torch.zeros([int(batch_size), 16, h // 8, w // 8], device="cpu")
        return ({"samples": latent}, w, h)


class ZImageStudioPreviewPolishSwitch:
    """4-Stage Fast Preview & Selective Polish Master Switch:
    - 1: Fast Preview -> Runs Stage 1 KSampler, caches image in RAM, blocks downstream detailers & save
    - 2: Instant Save -> 0s skips Stage 1 & all detailers/upscale, saves cached Stage 1 preview
    - 3: Polish & Save -> 0s skips Stage 1, routes cached preview through enabled detailers/upscaler
    - 4: External Image -> 0s skips Stage 1, routes LoadImage through enabled detailers/upscaler
    """

    _cached_image = None
    _last_mode = 1

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": ([
                    "1: [Fast Preview] Draft Roll (Skip Detailers & Save)",
                    "2: [Instant Save] Save Last Preview Directly (0s Skip)",
                    "3: [Polish & Save] Run Enabled Detailers/Upscale on Last Preview",
                    "4: [External Image] Run Enabled Detailers/Upscale on LoadImage",
                ], {"default": "1: [Fast Preview] Draft Roll (Skip Detailers & Save)"}),
            },
            "optional": {
                "live_preview_image": ("IMAGE", {"lazy": True}),
                "external_file_image": ("IMAGE", {"lazy": True}),
            },
        }

    RETURN_TYPES = ("IMAGE", "IMAGE", "IMAGE")
    RETURN_NAMES = ("image_for_step2", "preview_for_step1", "direct_save_image")
    FUNCTION = "switch"
    CATEGORY = "Z-Image Pro Studio"

    @classmethod
    def IS_CHANGED(cls, mode, live_preview_image=None, external_file_image=None):
        return float("NaN")

    def check_lazy_status(self, mode, live_preview_image=None, external_file_image=None):
        m = str(mode)
        if m.startswith("1"):
            return ["live_preview_image"] if live_preview_image is None else []
        if m.startswith("4"):
            return ["external_file_image"] if external_file_image is None else []
        return []

    def switch(self, mode, live_preview_image=None, external_file_image=None):
        m = str(mode)
        if m.startswith("1"):
            ZImageStudioPreviewPolishSwitch._last_mode = 1
            if live_preview_image is not None:
                ZImageStudioPreviewPolishSwitch._cached_image = live_preview_image
                LOGGER.info("[Z-Image Preview Switch] Stage 1 cached in RAM; downstream detailers/save blocked.")
                return (ExecutionBlocker(None), live_preview_image, ExecutionBlocker(None))
            if ZImageStudioPreviewPolishSwitch._cached_image is not None:
                return (ExecutionBlocker(None), ZImageStudioPreviewPolishSwitch._cached_image, ExecutionBlocker(None))
            raise ValueError("[Z-Image Preview Switch] No Stage 1 preview image received.")

        if m.startswith("2"):
            ZImageStudioPreviewPolishSwitch._last_mode = 2
            if ZImageStudioPreviewPolishSwitch._cached_image is not None:
                LOGGER.info("[Z-Image Preview Switch] Instant Save: 0s skipping Stage 1 and detailers.")
                img = ZImageStudioPreviewPolishSwitch._cached_image
                return (ExecutionBlocker(None), img, img)
            if live_preview_image is not None:
                ZImageStudioPreviewPolishSwitch._cached_image = live_preview_image
                return (ExecutionBlocker(None), live_preview_image, live_preview_image)
            raise ValueError("[Z-Image Preview Switch] Run mode '1: [Fast Preview] Draft Roll' at least once first.")

        if m.startswith("4"):
            ZImageStudioPreviewPolishSwitch._last_mode = 4
            if external_file_image is not None:
                LOGGER.info("[Z-Image Preview Switch] External Image: 0s skipping Stage 1; routing to detailers.")
                return (external_file_image, external_file_image, external_file_image)
            raise ValueError("[Z-Image Preview Switch] Select an image in the External LoadImage node first.")

        ZImageStudioPreviewPolishSwitch._last_mode = 3
        if ZImageStudioPreviewPolishSwitch._cached_image is not None:
            LOGGER.info("[Z-Image Preview Switch] Polish & Save: 0s skipping Stage 1; routing cached preview to detailers.")
            img = ZImageStudioPreviewPolishSwitch._cached_image
            return (img, img, img)
        if live_preview_image is not None:
            ZImageStudioPreviewPolishSwitch._cached_image = live_preview_image
            return (live_preview_image, live_preview_image, live_preview_image)
        raise ValueError("[Z-Image Preview Switch] Run mode '1: [Fast Preview] Draft Roll' at least once first.")


class ZImageStudioFinalSaveGate:
    """Routes final output to SaveImage and A/B Comparer depending on active Preview & Polish mode."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "direct_image": ("IMAGE",),
            },
            "optional": {
                "refined_image": ("IMAGE", {"lazy": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("final_image",)
    FUNCTION = "route"
    CATEGORY = "Z-Image Pro Studio"

    @classmethod
    def IS_CHANGED(cls, direct_image, refined_image=None):
        return float("NaN")

    def check_lazy_status(self, direct_image, refined_image=None):
        if ZImageStudioPreviewPolishSwitch._last_mode in (1, 2):
            return []
        return ["refined_image"] if refined_image is None else []

    def route(self, direct_image, refined_image=None):
        if ZImageStudioPreviewPolishSwitch._last_mode == 1:
            return (ExecutionBlocker(None),)
        if ZImageStudioPreviewPolishSwitch._last_mode == 2:
            return (direct_image,)
        if refined_image is not None and not isinstance(refined_image, ExecutionBlocker):
            return (refined_image,)
        return (direct_image,)


class ZImageStudioDetailDaemonPatcher:
    """Z-Image Flow-Matching Detail Daemon sigma curve adjuster for skin, fabric, and depth detail.

    Uses native 0..1 Flow-Matching progress (progress = 1.0 - sigma) over [start, end] with a
    cosine bell curve, while retaining a log-sigma fallback if attached to a sigma > 1.5 schedule.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": ("MODEL",),
                "enabled": ("BOOLEAN", {"default": True}),
                "detail_amount": ("FLOAT", {"default": 0.18, "min": -1.0, "max": 1.5, "step": 0.01}),
                "start": ("FLOAT", {"default": 0.20, "min": 0.0, "max": 1.0, "step": 0.01}),
                "end": ("FLOAT", {"default": 0.80, "min": 0.0, "max": 1.0, "step": 0.01}),
            }
        }

    RETURN_TYPES = ("MODEL",)
    RETURN_NAMES = ("model",)
    FUNCTION = "patch"
    CATEGORY = "Z-Image Pro Studio"

    def patch(self, model, enabled=True, detail_amount=0.18, start=0.20, end=0.80):
        if not enabled or abs(detail_amount) < 1e-4:
            return (model,)
        m = model.clone()
        s_val = float(min(start, end))
        e_val = float(max(start, end))
        amt = float(detail_amount)

        sigma_max = None
        sigma_min = None
        try:
            ms = m.get_model_object("model_sampling")
            if ms is not None:
                s_hi = getattr(ms, "sigma_max", None)
                s_lo = getattr(ms, "sigma_min", None)
                if s_hi is not None and s_lo is not None:
                    sigma_max = float(s_hi)
                    sigma_min = float(s_lo)
        except Exception:
            sigma_max = None
            sigma_min = None

        use_log_sigma = (
            sigma_max is not None
            and sigma_min is not None
            and sigma_max > 1.5
            and sigma_max > sigma_min > 0.0
        )
        if use_log_sigma:
            log_max = math.log(sigma_max)
            log_span = max(1e-6, log_max - math.log(sigma_min))

        def detail_daemon_unet_wrapper(apply_model, args):
            inp = args["input"]
            ts = args["timestep"]
            c = args["c"]
            try:
                sigma_val = float(ts.max().detach().cpu())
                progress = None
                if 0.0 < sigma_val <= 1.0 and not use_log_sigma:
                    progress = 1.0 - sigma_val
                elif use_log_sigma and sigma_val > 0.0:
                    progress = (log_max - math.log(max(sigma_val, 1e-6))) / log_span
                    progress = min(1.0, max(0.0, progress))
                elif 0.0 < sigma_val <= 1.0:
                    progress = 1.0 - sigma_val

                if progress is not None and s_val <= progress <= e_val and (e_val - s_val) > 1e-4:
                    mid = s_val + 0.5 * (e_val - s_val)
                    if progress <= mid:
                        t = (progress - s_val) / max(1e-6, (mid - s_val))
                        curve = 0.5 * (1.0 - math.cos(t * math.pi))
                    else:
                        t = (progress - mid) / max(1e-6, (e_val - mid))
                        curve = 0.5 * (1.0 + math.cos(t * math.pi))
                    dd_adj = curve * amt * 0.1
                    ts = ts * max(1e-5, 1.0 - dd_adj)
            except Exception:
                pass
            return apply_model(inp, ts, **c)

        m.set_model_unet_function_wrapper(detail_daemon_unet_wrapper)
        return (m,)


class ZImageStudioQualityMaster:
    """Post-refiner finisher: optional scaling, pre-refiner soft blend, fabric sharpen, sensor grain."""

    SCALE_MAP = {
        "1.0x (Keep Current Resolution - Recommended)": 1.0,
        "1.25x (Upscale 1.25x)": 1.25,
        "1.5x (Upscale 1.5x)": 1.5,
        "2.0x (Upscale 2.0x)": 2.0,
    }

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "target_scale": (
                    list(cls.SCALE_MAP.keys()) + ["Custom (use custom_scale)"],
                    {"default": "1.0x (Keep Current Resolution - Recommended)"},
                ),
                "custom_scale": ("FLOAT", {"default": 1.0, "min": 0.25, "max": 4.0, "step": 0.05}),
                "soft_blend": ("FLOAT", {"default": 0.25, "min": 0.0, "max": 1.0, "step": 0.05}),
                "fabric_detail": ("FLOAT", {"default": 0.00, "min": 0.0, "max": 1.0, "step": 0.02}),
                "sensor_grain": ("FLOAT", {"default": 0.012, "min": 0.0, "max": 0.15, "step": 0.005}),
            },
            "optional": {
                "base_image_opt": ("IMAGE",),
            },
        }

    RETURN_TYPES = ("IMAGE", "INT", "INT")
    RETURN_NAMES = ("image", "final_width", "final_height")
    FUNCTION = "process"
    CATEGORY = "Z-Image Pro Studio"

    def process(
        self,
        image,
        target_scale,
        custom_scale=1.0,
        soft_blend=0.25,
        fabric_detail=0.00,
        sensor_grain=0.012,
        base_image_opt=None,
    ):
        import torch
        import torch.nn.functional as F

        if "Custom" in str(target_scale) or target_scale not in self.SCALE_MAP:
            scale = float(custom_scale)
        else:
            scale = self.SCALE_MAP[target_scale]

        _, h, w, _ = image.shape
        target_h = (max(64, int(round(h * scale))) // 8) * 8
        target_w = (max(64, int(round(w * scale))) // 8) * 8

        out = image
        if target_h != h or target_w != w:
            permuted = image.permute(0, 3, 1, 2)
            resized = F.interpolate(permuted, size=(target_h, target_w), mode="bicubic", align_corners=False)
            out = resized.permute(0, 2, 3, 1).clamp(0.0, 1.0)

        if base_image_opt is not None and soft_blend > 0.001:
            b_perm = base_image_opt.permute(0, 3, 1, 2)
            if base_image_opt.shape[1] != target_h or base_image_opt.shape[2] != target_w:
                b_resized = F.interpolate(b_perm, size=(target_h, target_w), mode="bicubic", align_corners=False)
            else:
                b_resized = b_perm
            b_img = b_resized.permute(0, 2, 3, 1).to(out.device, dtype=out.dtype).clamp(0.0, 1.0)
            alpha = float(min(1.0, max(0.0, soft_blend)))
            out = ((1.0 - alpha) * out + alpha * b_img).clamp(0.0, 1.0)

        if fabric_detail > 0.001:
            p_out = out.permute(0, 3, 1, 2)
            blur = F.avg_pool2d(p_out, kernel_size=3, stride=1, padding=1)
            detail = p_out - blur
            p_out = p_out + detail * (fabric_detail * 0.8)
            out = p_out.permute(0, 2, 3, 1).clamp(0.0, 1.0)

        if sensor_grain > 0.001:
            noise = torch.randn_like(out) * sensor_grain
            lum = 0.299 * out[:, :, :, 0:1] + 0.587 * out[:, :, :, 1:2] + 0.114 * out[:, :, :, 2:3]
            weight = (1.0 - torch.abs(lum - 0.5) * 1.5).clamp(0.2, 1.0)
            out = (out + noise * weight).clamp(0.0, 1.0)

        return (out, target_w, target_h)


class ZImageStudioVRAMCleanup:
    """Lightweight built-in pass-through VRAM cleanup between Stage 1, Detailers, and Refiner."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "cleanup"
    CATEGORY = "Z-Image Pro Studio"

    def cleanup(self, image):
        gc.collect()
        try:
            import comfy.model_management as mm

            mm.soft_empty_cache()
        except Exception:
            pass
        try:
            import torch

            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except Exception:
            pass
        return (image,)


class ZImageStudioSeedVariance:
    """Injects deterministic variance into conditioning token embeddings to break Turbo same-face/pose collapse."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "conditioning": ("CONDITIONING",),
                "enabled": ("BOOLEAN", {"default": True}),
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFFFFFFFFFF}),
                "strength": ("FLOAT", {"default": 0.70, "min": 0.0, "max": 1.0, "step": 0.01}),
                "randomize_percent": ("FLOAT", {"default": 85.0, "min": 5.0, "max": 100.0, "step": 5.0}),
            },
            "optional": {
                "apply_to_pooled": ("BOOLEAN", {"default": False}),
            },
        }

    RETURN_TYPES = ("CONDITIONING",)
    RETURN_NAMES = ("conditioning",)
    FUNCTION = "apply"
    CATEGORY = "Z-Image Pro Studio"

    @staticmethod
    def _perturb_tensor(tensor, gen, strength: float, pct: float):
        import torch

        if tensor is None or not torch.is_tensor(tensor) or tensor.numel() == 0:
            return tensor
        orig_dtype = tensor.dtype
        orig_device = tensor.device
        t_f = tensor.detach().to(device="cpu", dtype=torch.float32)
        std = t_f.std(dim=-1, keepdim=True).clamp_min(1e-6)
        noise = torch.randn(t_f.shape, generator=gen, dtype=torch.float32) * std * float(strength)
        if pct < 99.9:
            mask = (torch.rand(t_f.shape, generator=gen, dtype=torch.float32) < (pct / 100.0)).to(torch.float32)
            noise = noise * mask
        orig_norm = t_f.norm(dim=-1, keepdim=True).clamp_min(1e-6)
        perturbed = t_f + noise
        new_norm = perturbed.norm(dim=-1, keepdim=True).clamp_min(1e-6)
        # Preserve token embedding norm so prompt meaning stays intact while diversifying layout/identity
        perturbed = perturbed * (orig_norm / new_norm)
        return perturbed.to(device=orig_device, dtype=orig_dtype)

    def apply(self, conditioning, enabled=True, seed=0, strength=0.70, randomize_percent=85.0, apply_to_pooled=False):
        if not enabled or abs(float(strength)) < 1e-4 or float(randomize_percent) <= 0.0:
            return (conditioning,)

        import torch

        gen = torch.Generator(device="cpu")
        gen.manual_seed(int(seed) & 0xFFFFFFFFFFFFFFFF)
        pct = max(0.0, min(100.0, float(randomize_percent)))
        s_val = float(strength)

        out_cond = []
        for entry in conditioning:
            t = entry[0]
            meta = dict(entry[1]) if len(entry) > 1 and isinstance(entry[1], dict) else {}
            t_new = self._perturb_tensor(t, gen, s_val, pct)
            if apply_to_pooled and "pooled_output" in meta and meta["pooled_output"] is not None:
                meta["pooled_output"] = self._perturb_tensor(meta["pooled_output"], gen, s_val * 0.5, pct)
            out_cond.append([t_new, meta])
        return (out_cond,)


class ZImageStudioOptionalRoute:
    """Pass-through router that returns override_image when active, or falls back to base_image when bypassed."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "base_image": ("IMAGE",),
            },
            "optional": {
                "override_image": ("IMAGE",),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "route"
    CATEGORY = "Z-Image Pro Studio"

    def route(self, base_image, override_image=None):
        if override_image is not None and not isinstance(override_image, ExecutionBlocker):
            return (override_image,)
        return (base_image,)


class ZImageStudioEngineSampler:
    """4-mode lazy-loading Z-Image Engine Sampler with single-latent Split-Sigma hybrid support.

    Only loads the checkpoint(s) required by the selected mode:
    - 1: Fast Base (Base + Fun-Lora-Distill 8s, cfg=1.0) -> loads distill_model + detailer_distill_opt
    - 2: Master Base (Pure Base 20s, cfg=master_cfg, real negative) -> loads base_model + detailer_distill_opt
    - 3: Hybrid ZiB->ZiT (Single-latent Split-Sigma Base->Turbo) -> loads base_model + turbo_model
    - 4: Pure Turbo (ZiT standalone 8s, cfg=1.0) -> loads turbo_model only
    """

    ENGINE_MODES = [
        "1: [Fast Base] ⚡ 8-Step Fast · All Genres (Base + Distill)",
        "2: [Master Base] 🎨 20-Step Precision · Full CFG/Neg (Pure Base)",
        "3: [Hybrid ZiB→ZiT] 🔀 14-Step Hybrid (Base Layout → Turbo Finish)",
        "4: [Pure Turbo] 🚀 8-Step Direct Turbo (ZiT Standalone)",
    ]

    @classmethod
    def INPUT_TYPES(cls):
        import comfy.samplers

        return {
            "required": {
                "engine_mode": (cls.ENGINE_MODES, {"default": cls.ENGINE_MODES[0]}),
                "positive": ("CONDITIONING",),
                "negative": ("CONDITIONING",),
                "latent_image": ("LATENT",),
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFFFFFFFFFF, "control_after_generate": True}),
                "denoise": ("FLOAT", {"default": 1.0, "min": 0.05, "max": 1.0, "step": 0.01}),
                "fast_steps": ("INT", {"default": 8, "min": 2, "max": 30, "step": 1}),
                "master_steps": ("INT", {"default": 20, "min": 8, "max": 60, "step": 1}),
                "master_cfg": ("FLOAT", {"default": 4.0, "min": 1.0, "max": 10.0, "step": 0.1}),
                "hybrid_steps": ("INT", {"default": 14, "min": 6, "max": 40, "step": 1}),
                "hybrid_split": ("INT", {"default": 8, "min": 2, "max": 35, "step": 1}),
                "sampler_name": (comfy.samplers.KSampler.SAMPLERS, {"default": "res_multistep"}),
                "scheduler": (comfy.samplers.KSampler.SCHEDULERS, {"default": "simple"}),
            },
            "optional": {
                "distill_model": ("MODEL", {"lazy": True}),
                "base_model": ("MODEL", {"lazy": True}),
                "turbo_model": ("MODEL", {"lazy": True}),
                "detailer_distill_opt": ("MODEL", {"lazy": True}),
            },
        }

    RETURN_TYPES = ("LATENT", "MODEL")
    RETURN_NAMES = ("latent", "detailer_model")
    FUNCTION = "sample"
    CATEGORY = "Z-Image Pro Studio"

    def check_lazy_status(
        self,
        engine_mode,
        positive,
        negative,
        latent_image,
        seed,
        denoise,
        fast_steps,
        master_steps,
        master_cfg,
        hybrid_steps,
        hybrid_split,
        sampler_name,
        scheduler,
        distill_model=None,
        base_model=None,
        turbo_model=None,
        detailer_distill_opt=None,
    ):
        m = str(engine_mode)
        needed = []
        if m.startswith("1:"):
            if distill_model is None:
                needed.append("distill_model")
            if detailer_distill_opt is None:
                needed.append("detailer_distill_opt")
        elif m.startswith("2:"):
            if base_model is None:
                needed.append("base_model")
            if detailer_distill_opt is None:
                needed.append("detailer_distill_opt")
        elif m.startswith("3:"):
            if base_model is None:
                needed.append("base_model")
            if turbo_model is None:
                needed.append("turbo_model")
        else:
            if turbo_model is None:
                needed.append("turbo_model")
        return needed

    @staticmethod
    def _zero_cond(cond):
        import torch

        out = []
        for entry in cond:
            t = entry[0]
            meta = dict(entry[1]) if len(entry) > 1 and isinstance(entry[1], dict) else {}
            if "pooled_output" in meta and meta["pooled_output"] is not None:
                meta["pooled_output"] = torch.zeros_like(meta["pooled_output"])
            out.append([torch.zeros_like(t), meta])
        return out

    @staticmethod
    def _calc_sigmas(model, scheduler: str, steps: int, denoise: float):
        import comfy.samplers
        import torch

        steps = max(1, int(steps))
        denoise = max(0.0, min(1.0, float(denoise)))
        if denoise <= 0.0:
            return torch.FloatTensor([])
        total_steps = steps if denoise >= 0.9999 else max(steps, int(round(steps / denoise)))
        sigmas = comfy.samplers.calculate_sigmas(model.get_model_object("model_sampling"), scheduler, total_steps).cpu()
        return sigmas[-(steps + 1):]

    @staticmethod
    def _run_guider_pass(model, pos, neg, cfg: float, sampler_name: str, sigmas, latent_dict, seed: int, add_noise: bool):
        import comfy.model_management
        import comfy.sample
        import comfy.samplers
        import comfy.utils
        import latent_preview
        import torch

        out_dict = latent_dict.copy()
        samples = out_dict["samples"]
        samples = comfy.sample.fix_empty_latent_channels(model, samples)
        out_dict["samples"] = samples

        noise_mask = out_dict.get("noise_mask", None)
        if add_noise:
            batch_inds = out_dict.get("batch_index", None)
            noise = comfy.sample.prepare_noise(samples, int(seed), batch_inds)
        else:
            noise = torch.zeros_like(samples)

        guider = comfy.samplers.CFGGuider(model)
        guider.set_conds(pos, neg)
        guider.set_cfg(float(cfg))
        sampler = comfy.samplers.sampler_object(sampler_name)
        n_steps = max(1, int(sigmas.shape[-1]) - 1)
        callback = latent_preview.prepare_callback(model, n_steps)
        disable_pbar = not comfy.utils.PROGRESS_BAR_ENABLED
        result = guider.sample(
            noise,
            samples,
            sampler,
            sigmas,
            denoise_mask=noise_mask,
            callback=callback,
            disable_pbar=disable_pbar,
            seed=int(seed),
        )
        out_dict["samples"] = result.to(comfy.model_management.intermediate_device())
        return out_dict

    def sample(
        self,
        engine_mode,
        positive,
        negative,
        latent_image,
        seed=0,
        denoise=1.0,
        fast_steps=8,
        master_steps=20,
        master_cfg=4.0,
        hybrid_steps=14,
        hybrid_split=8,
        sampler_name="res_multistep",
        scheduler="simple",
        distill_model=None,
        base_model=None,
        turbo_model=None,
        detailer_distill_opt=None,
    ):
        import comfy.utils  # noqa: F401

        m = str(engine_mode)
        if m.startswith("1:"):
            if distill_model is None:
                raise ValueError("[ZImageStudioEngineSampler] distill_model is required for mode 1 (Fast Base).")
            sigmas = self._calc_sigmas(distill_model, scheduler, fast_steps, denoise)
            out_lat = self._run_guider_pass(
                distill_model, positive, self._zero_cond(positive), 1.0,
                sampler_name, sigmas, latent_image, seed, add_noise=True,
            )
            det_model = detailer_distill_opt if detailer_distill_opt is not None else distill_model
            return (out_lat, det_model)

        if m.startswith("2:"):
            if base_model is None:
                raise ValueError("[ZImageStudioEngineSampler] base_model is required for mode 2 (Master Base).")
            sigmas = self._calc_sigmas(base_model, scheduler, master_steps, denoise)
            out_lat = self._run_guider_pass(
                base_model, positive, negative, float(master_cfg),
                sampler_name, sigmas, latent_image, seed, add_noise=True,
            )
            det_model = detailer_distill_opt if detailer_distill_opt is not None else base_model
            return (out_lat, det_model)

        if m.startswith("3:"):
            if base_model is None or turbo_model is None:
                raise ValueError("[ZImageStudioEngineSampler] Both base_model and turbo_model are required for mode 3 (Hybrid).")
            sigmas = self._calc_sigmas(base_model, scheduler, hybrid_steps, denoise)
            total_len = int(sigmas.shape[-1])
            if total_len < 3:
                out_lat = self._run_guider_pass(
                    base_model, positive, negative, float(master_cfg),
                    sampler_name, sigmas, latent_image, seed, add_noise=True,
                )
                return (out_lat, turbo_model)
            split = max(1, min(int(hybrid_split), total_len - 2))
            high_sigmas = sigmas[: split + 1]
            low_sigmas = sigmas[split:]
            LOGGER.info(f"[Z-Image EngineSampler] Hybrid ZiB->ZiT: steps={total_len-1}, split={split}, cfg={master_cfg}")
            pass1 = self._run_guider_pass(
                base_model, positive, negative, float(master_cfg),
                sampler_name, high_sigmas, latent_image, seed, add_noise=True,
            )
            pass2 = self._run_guider_pass(
                turbo_model, positive, self._zero_cond(positive), 1.0,
                sampler_name, low_sigmas, pass1, seed, add_noise=False,
            )
            return (pass2, turbo_model)

        if turbo_model is None:
            raise ValueError("[ZImageStudioEngineSampler] turbo_model is required for mode 4 (Pure Turbo).")
        sigmas = self._calc_sigmas(turbo_model, scheduler, fast_steps, denoise)
        out_lat = self._run_guider_pass(
            turbo_model, positive, self._zero_cond(positive), 1.0,
            sampler_name, sigmas, latent_image, seed, add_noise=True,
        )
        return (out_lat, turbo_model)

