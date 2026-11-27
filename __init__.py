"""显存一键卸载/清缓存节点（comfyui_herb_cleanup）。

用法（推荐接法，保证执行顺序在最末）：
    VAEDecode（或最后一个产图节点） → Unload All Models (herb) → SaveImage

节点会把上游数据原样透传，不影响出图内容；执行时卸载全部模型并
清空 CUDA 显存缓存与 Python 内存缓存。适合 8GB 显存卡在
SDXL + FaceID + FaceDetailer 这类重管线后回收显存。
"""

import gc

import torch

import comfy.model_management as model_management


def _do_unload():
    model_management.unload_all_models()
    try:
        model_management.soft_empty_cache(force=True)
    except TypeError:  # 兼容旧版签名
        model_management.soft_empty_cache()
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    free_gb = model_management.get_free_memory() / (1024 ** 3)
    return f"all models unloaded, cuda free {free_gb:.1f} GB"


class HerbUnloadAllModels:
    """透传任意类型输入，执行时清空全部模型与显存缓存。"""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"any_input": ("*",)}}

    RETURN_TYPES = ("*",)
    RETURN_NAMES = ("any_output",)
    FUNCTION = "unload"
    CATEGORY = "herb/cleanup"

    def unload(self, any_input):
        print("[herb_cleanup] " + _do_unload(), flush=True)
        return (any_input,)


NODE_CLASS_MAPPINGS = {
    "HerbUnloadAllModels": HerbUnloadAllModels,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "HerbUnloadAllModels": "Unload All Models (herb) 显存一键卸载",
}
