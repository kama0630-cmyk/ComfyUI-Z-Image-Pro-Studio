from .sage_fallback import ensure_sageattention_safe_fallback
from .studio_controllers import (
    ZImageStudioDetailDaemonPatcher,
    ZImageStudioEngineSampler,
    ZImageStudioFinalSaveGate,
    ZImageStudioModeSwitch,
    ZImageStudioOptionalRoute,
    ZImageStudioPreviewPolishSwitch,
    ZImageStudioQualityMaster,
    ZImageStudioResolutionSelector,
    ZImageStudioSeedVariance,
    ZImageStudioVRAMCleanup,
)

try:
    ensure_sageattention_safe_fallback()
except Exception:
    pass

WEB_DIRECTORY = "./web"

NODE_CLASS_MAPPINGS = {
    "ZImageStudioModeSwitch": ZImageStudioModeSwitch,
    "ZImageStudioResolutionSelector": ZImageStudioResolutionSelector,
    "ZImageStudioPreviewPolishSwitch": ZImageStudioPreviewPolishSwitch,
    "ZImageStudioFinalSaveGate": ZImageStudioFinalSaveGate,
    "ZImageStudioDetailDaemonPatcher": ZImageStudioDetailDaemonPatcher,
    "ZImageStudioQualityMaster": ZImageStudioQualityMaster,
    "ZImageStudioVRAMCleanup": ZImageStudioVRAMCleanup,
    "ZImageStudioSeedVariance": ZImageStudioSeedVariance,
    "ZImageStudioOptionalRoute": ZImageStudioOptionalRoute,
    "ZImageStudioEngineSampler": ZImageStudioEngineSampler,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ZImageStudioModeSwitch": "Z-Image Studio Mode Switch (T2I / I2I / Inpaint)",
    "ZImageStudioResolutionSelector": "Z-Image Studio Resolution Preset Selector",
    "ZImageStudioPreviewPolishSwitch": "Z-Image Studio 4-Stage Preview & Polish Switch",
    "ZImageStudioFinalSaveGate": "Z-Image Studio Smart Final Save Gate",
    "ZImageStudioDetailDaemonPatcher": "Z-Image Studio Detail Daemon Patcher",
    "ZImageStudioQualityMaster": "Z-Image Studio Quality Master Finisher",
    "ZImageStudioVRAMCleanup": "Z-Image Studio VRAM Cleanup Pass-Through",
    "ZImageStudioSeedVariance": "Z-Image Studio Seed Variance Enhancer",
    "ZImageStudioOptionalRoute": "Z-Image Studio Optional Branch Router",
    "ZImageStudioEngineSampler": "Z-Image Studio 4-Mode Engine Sampler (Lazy)",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
