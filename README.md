# ComfyUI Herb Cleanup

ComfyUI 自定义节点：一键卸载全部模型并释放显存/内存。

[![ComfyUI](https://img.shields.io/badge/ComfyUI-custom_node-8A2BE2)](https://github.com/comfyanonymous/ComfyUI)

## 功能

`Unload All Models (herb)` 节点在执行时会：

1. 调用 ComfyUI 官方 `model_management.unload_all_models()` 卸载全部已加载模型
2. 执行 `soft_empty_cache()` 清空调度缓存
3. 触发 Python GC 并调用 `torch.cuda.empty_cache()` 归还显存
4. 在控制台打印释放效果，例如 `[herb_cleanup] all models unloaded, cuda free 7.3 GB`

节点把上游数据原样透传（`*` 任意类型），不影响出图内容。

## 推荐接法

放在工作流**最末端**，保证执行顺序在最后：

```
VAEDecode（或最后一个产图节点） → Unload All Models (herb) → SaveImage
```

## 适用场景

- 8GB 显存卡跑 SDXL + FaceID + FaceDetailer 等重管线后回收显存
- 切换不同模型家族（如 SDXL → MOSS/Flux）之前清理旧权重
- 长时间挂机前把显存还给同卡上的其他程序（LLM、推理服务等）

## 注意

- 卸载后下一次出图需要重新加载模型，首张耗时会明显变长（例如 MOSS-Image 热跑约 8 秒/张，重载后首张约 116 秒）。批量出图时建议 bypass 本节点，改用空闲自动卸载方案（如 [comfyui-idle-free](https://github.com/mcc1/comfyui-idle-free)）。
- 本节点使用 ComfyUI 官方卸载接口，台账与权重同步清理，不会出现"缓存里模型还在、数据已被掏空"导致的 `storage of size 0` 类报错（区别于某些 gc 遍历强拆张量的实现）。

## 安装

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/WwwwwHM/comfyui_herb_cleanup.git
```

重启 ComfyUI 即可。无额外依赖（仅依赖 ComfyUI 内置的 `torch` 和 `comfy`）。

## 节点信息

| 项 | 值 |
|---|---|
| 节点名 | `HerbUnloadAllModels` |
| 显示名 | Unload All Models (herb) 显存一键卸载 |
| 输入 | `any_input`（`*` 任意类型） |
| 输出 | `any_output`（原样透传） |
| 分类 | `herb/cleanup` |
