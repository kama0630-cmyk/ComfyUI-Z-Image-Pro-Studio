from .sage_fallback import ensure_sageattention_safe_fallback
from .studio_controllers import (
    ZImageStudioDetailDaemonPatcher,
    ZImageStudioFinalSaveGate,
    ZImageStudioModeSwitch,
    ZImageStudioPreviewPolishSwitch,
    ZImageStudioQualityMaster,
    ZImageStudioResolutionSelector,
    ZImageStudioVRAMCleanup,
)

try:
    ensure_sageattention_safe_fallback()
except Exception:
    pass

NODE_CLASS_MAPPINGS = {
    "ZImageStudioModeSwitch": ZImageStudioModeSwitch,
    "ZImageStudioResolutionSelector": ZImageStudioResolutionSelector,
    "ZImageStudioPreviewPolishSwitch": ZImageStudioPreviewPolishSwitch,
    "ZImageStudioFinalSaveGate": ZImageStudioFinalSaveGate,
    "ZImageStudioDetailDaemonPatcher": ZImageStudioDetailDaemonPatcher,
    "ZImageStudioQualityMaster": ZImageStudioQualityMaster,
    "ZImageStudioVRAMCleanup": ZImageStudioVRAMCleanup,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ZImageStudioModeSwitch": "Z-Image Studio Mode Switch (T2I / I2I / Inpaint)",
    "ZImageStudioResolutionSelector": "Z-Image Studio Resolution Preset Selector",
    "ZImageStudioPreviewPolishSwitch": "Z-Image Studio 4-Stage Preview & Polish Switch",
    "ZImageStudioFinalSaveGate": "Z-Image Studio Smart Final Save Gate",
    "ZImageStudioDetailDaemonPatcher": "Z-Image Studio Detail Daemon Patcher",
    "ZImageStudioQualityMaster": "Z-Image Studio Quality Master Finisher",
    "ZImageStudioVRAMCleanup": "Z-Image Studio VRAM Cleanup Pass-Through",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
