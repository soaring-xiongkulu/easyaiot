"""盒子侧抓拍采集 Agent（ONVIF 快照路径）。

三类帧：
- full   全量帧：默认 1 路 × 10 秒，10 分钟窗口「单路一包」zip + manifest，按 P3 补传令牌限速上传
- event  事件帧：事件期内 5 秒/张，1080p，逐张实时上传、抢占优先
- sample 抽样帧：5 分钟/张，单对象上传（不打包，供云端直接分析）

本包只依赖标准库（可选 PIL / onvif-zeep / ffmpeg 增强），Python 3.8 兼容。
"""

__all__ = ["settings", "store", "capture", "packer", "transport", "shaper", "agent"]