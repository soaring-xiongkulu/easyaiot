"""Rebuild README diagrams with Python 3, Pillow and Noto Sans CJK SC.

Run python3 .scripts/docs/render_architecture.py from the repository root.
Chip targets follow AI/app/services/model_conversion_service.py and
VIDEO/app/services/{runtime_config_service,runtime_placement_service}.py.
"""

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".image"
FONT = Path("/usr/share/fonts/opentype/noto")
NAVY, INK, TEXT = "#102D52", "#102F53", "#34516D"
BLUE, TEAL, VIOLET = "#135CC0", "#006F69", "#5844A3"
SKY, MINT = "#E7F1FF", "#DFF6F1"
LINE, PAPER, WHITE = "#C7D9EB", "#F3F7FC", "#FFFFFF"
W, X, S = 1440, 44, 2
SPAN = W - 2 * X


@lru_cache(None)
def face(size, bold):
    weight = "Bold" if bold else "Regular"
    return ImageFont.truetype(str(FONT / f"NotoSansCJK-{weight}.ttc"), size * S, index=2)


class Chart:
    def __init__(self, height, title, subtitle, topic):
        self.image = Image.new("RGB", (W * S, height * S), PAPER)
        self.pen = ImageDraw.Draw(self.image)
        self.box(0, 0, W, 128, NAVY)
        self.box(0, 124, W, 4, "#3DA7FF")
        self.label(X, 44, title, 40, WHITE, True, 1030)
        self.label(X, 94, subtitle, 22, "#CEE2FA", limit=1300)
        self.label(W - X, 44, "EasyAIoT", 29, WHITE, True, right=True)
        self.label(W - X, 93, topic, 18, "#91DDE6", True, right=True)
        for y, color in [(50, "#6EACFF"), (40, "#50DCD2"), (30, "#E2F6FF")]:
            self.pen.polygon(
                [(x * S, v * S) for x, v in [(1215, y), (1236, y + 9), (1215, y + 18), (1194, y + 9)]], color
            )

    def label(self, x, y, value, size=21, color=TEXT, bold=False, limit=None, right=False, center=False):
        f = face(size, bold)
        l, t, r, b = f.getbbox(value)
        width = (r - l) / S
        if (limit and width > limit) or (not right and x + width > W - X + 1):
            raise ValueError(f"{value} needs {width} at x={x}, available {limit}")
        self.pen.text(
            (round(x * S - ((l + r) / 2 if center else r if right else l)), round(y * S - (t + b) / 2)),
            value,
            color,
            font=f,
        )

    def box(self, x, y, w, h, fill=WHITE, border=None, radius=0):
        self.pen.rounded_rectangle(
            (x * S, y * S, (x + w) * S - 1, (y + h) * S - 1), radius * S, fill, border, S
        )

    def line(self, points, color=LINE, width=2):
        self.pen.line([(x * S, y * S) for x, y in points], color, width * S, joint="curve")

    def arrow(self, points, color=BLUE):
        x, y = points[-1]
        a, b = points[-2]
        dx, dy = (x > a) - (x < a), (y > b) - (y < b)
        self.line(points[:-1] + [(x - dx * 9, y - dy * 9)], color, 3)
        wings = [(x - 11 * dx + k * dy, y - 11 * dy + k * dx) for k in (-7, 7)]
        self.pen.polygon([(x * S, y * S) for x, y in [(x, y)] + wings], color)

    def heading(self, y, title, hint=""):
        self.box(X, y - 11, 6, 23, BLUE, radius=2)
        self.label(X + 18, y, title, 25, INK, True, 660)
        if hint:
            self.label(W - X, y, hint, 20, TEXT, right=True, limit=668)

    def card(self, x, y, w, h, title, *lines, accent=BLUE, fill=WHITE):
        self.box(x, y, w, h, fill, LINE, 12)
        top = y + (h - 34 * len(lines)) / 2 - 3
        self.label(x + 19, top, title, 24, accent, True, w - 36)
        for i, value in enumerate(lines):
            self.label(x + 19, top + 39 + 32 * i, value, 21, TEXT, limit=w - 36)

    def row(self, y, cards, h=126, flow=False, reverse=False, x=X, span=SPAN, accent=BLUE):
        gap = 42 if flow else 16
        width = (span - gap * (len(cards) - 1)) // len(cards)
        for i, item in enumerate(cards):
            left = x + i * (width + gap)
            self.card(left, y, width, h, *item, accent=accent)
            if flow and i:
                ends = [(left - gap + 5, y + h // 2), (left - 5, y + h // 2)]
                self.arrow(ends[::-1] if reverse else ends, accent)

    def table(self, y, widths, headers, rows, height=64, focus=-1):
        assert sum(widths) == SPAN
        self.box(X, y, SPAN, 54, NAVY, radius=9)
        self.box(X, y + 36, SPAN, 18, NAVY)
        for i, values in enumerate([headers] + rows):
            assert len(values) == len(widths)
            top = y if not i else y + 54 + (i - 1) * height
            center = top + (height / 2 if i else 27)
            if i:
                self.box(X, top, SPAN, height, WHITE if i % 2 else "#EAF1FA")
                self.line([(X, top + height), (W - X, top + height)], LINE, 1)
            left = X
            for j, (value, width) in enumerate(zip(values, widths)):
                color = WHITE if not i else (TEAL if j == focus else INK if j == 0 else TEXT)
                self.label(left + 17, center, value, 21, color, not i or j in (0, focus), width - 27)
                left += width

    def band(self, y, title, text, accent=TEAL, fill=MINT):
        self.box(X, y, SPAN, 74, fill, radius=10)
        self.label(X + 20, y + 37, title, 22, accent, True, 215)
        self.line([(X + 244, y + 18), (X + 244, y + 56)], accent, 1)
        self.label(X + 266, y + 37, text, 21, INK, limit=SPAN - 285)

    def save(self, filename, bottom):
        assert (bottom + 36) * S <= self.image.height, filename
        result = self.image.crop((0, 0, W * S, (bottom + 36) * S))
        path = OUT / filename
        if path.suffix == ".jpg":
            result.save(path, quality=90, subsampling=0, optimize=True)
        else:
            result.save(path, optimize=True)


# Platform, runtime target, binary directory, registered model, execution path.
CHIPS = [
    ("x86_64 / ARM", "generic", "RUNTIME", "ONNX / OpenVINO", "CPU · ONNX Runtime"),
    ("RK3568", "rk3568", "RUNTIME-RK3568", ".rknn", "MPP → RGA → 单核 NPU"),
    ("RK3576", "rk3576", "RUNTIME-RK3576", ".rknn", "MPP → RGA → 双核 NPU"),
    ("RK3588", "rk3588", "RUNTIME-RK3588", ".rknn", "MPP → RGA → 三核 NPU"),
    ("BM1684", "bm1684", "RUNTIME-BM1684", ".bmodel", "VPU → BMCV → BMRuntime"),
    ("BM1688 / CV186X", "bm1688", "RUNTIME-BM1688", ".bmodel", "VPSS / BMCV → 双核 TPU"),
    ("昇腾 310B1 / 310B4", "ascend310b", "RUNTIME-ASCEND-310B", ".om", "DVPP → VPC → AscendCL"),
    ("昇腾 310P", "ascend310p", "RUNTIME-ASCEND-310P", ".om", "VDEC 探测与软解回退"),
    ("Atlas 300V", "ascend300v", "RUNTIME-ASCEND-310P", ".om", "Ascend310P4 独立目标"),
    ("Atlas 300I Duo", "ascend300iduo", "RUNTIME-ASCEND-300I-DUO", ".om", "两颗 Ascend310P3 轮询"),
    ("NVIDIA RTX", "nvidia", "RUNTIME-NVIDIA", ".engine", "NVDEC → CUDA → TensorRT"),
    ("Jetson AGX Orin", "nvidia", "RUNTIME-NVIDIA", ".engine", "NVMM → VIC → EGL"),
]


def mapping():
    table_bottom = 304 + 54 + 60 * len(CHIPS)
    c = Chart(
        table_bottom + 150,
        "异构推理运行时与模型映射",
        "按实际执行设备选择目标，核对运行时目录、权重格式和硬件路径。",
        "RUNTIME MAP",
    )
    c.row(
        162,
        [
            ("VIDEO 解析任务", "选定执行位置与目标芯片"),
            ("运行环境检查", "核对驱动、SDK 与二进制"),
            ("模型匹配", "按目标读取权重和类别"),
            ("RUNTIME 执行", "加载模型并启动视频任务"),
        ],
        110,
        True,
    )
    c.table(
        304,
        [238, 208, 344, 230, 332],
        ["设备 / 平台", "运行时目标", "模块目录", "模型", "执行特征"],
        CHIPS,
        60,
        3,
    )
    c.band(
        table_bottom + 26,
        "共用模块",
        "Atlas 300V 复用 310P 模块，按独立目标登记模型。RTX 与 Jetson 共用 NVIDIA 模块，在各自设备构建引擎。",
    )
    c.save("easyaiot-runtime-architecture.png", table_bottom + 100)


def platform():
    c = Chart(1550, "云边端一体化平台总体架构", "设备接入、模型交付、视频分析与业务联动", "PLATFORM")
    c.heading(170, "业务应用与运维入口")
    c.row(
        202,
        [
            ("WEB / APP", "任务配置与告警处置"),
            ("VISUALIZE / TWIN", "组态大屏与数字孪生"),
            ("PANEL / TERMINAL", "交付、巡检与远程运维"),
            ("HARNESS / IDEA", "智能助手与在线开发"),
        ],
        102,
    )
    c.arrow([(206, 304), (206, 366)])
    c.label(225, 334, "业务 API", 20, BLUE, True)
    c.arrow([(1228, 366), (1228, 304)], TEAL)
    c.label(1208, 334, "状态与告警", 20, TEAL, True, right=True)
    c.box(X, 366, SPAN, 276, SKY, LINE, 14)
    c.label(68, 403, "平台服务", 25, INK, True)
    c.label(242, 403, "DEVICE / iot-gateway     统一鉴权与 API 路由", 22, BLUE, True)
    c.row(
        438,
        [
            ("DEVICE / iot-node", "设备管理与规则", "算力节点调度"),
            ("VIDEO", "视频接入与任务编排", "权重匹配与告警管理"),
            ("AI", "数据标注与训练", "模型登记与导出"),
            ("POST", "场景规则研判", "生成业务事件"),
            ("TRANSFORM", "事件路由与投递", "对接 MES / ERP"),
        ],
        126,
        x=64,
        span=1312,
    )
    c.label(82, 602, "AI", 22, BLUE, True)
    c.arrow([(123, 602), (184, 602)])
    c.label(205, 602, "MODEL-CONVERTER   按芯片编译", 22, INK, True)
    c.arrow([(587, 602), (650, 602)])
    c.label(670, 602, "AI   登记目标产物", 22, INK, True)
    c.arrow([(906, 602), (968, 602)])
    c.label(991, 602, "VIDEO   按任务选用权重", 22, INK, True)
    c.arrow([(206, 642), (206, 717)])
    c.label(225, 678, "任务配置、模型与启停指令", 21, BLUE, True)
    c.arrow([(1228, 717), (1228, 642)], TEAL)
    c.label(1208, 678, "心跳、遥测、检测结果与告警", 21, TEAL, True, right=True)
    c.box(X, 717, SPAN, 334, "#E1F4F3", LINE, 14)
    c.label(68, 754, "边缘执行与现场接入", 25, INK, True)
    c.label(1370, 754, "RUNTIME   ·   本机执行或指定算力节点", 21, TEAL, True, right=True)
    c.row(
        790,
        [
            ("SENTINEL", "节点就绪检查与工作负载管理"),
            ("RTC", "消费级摄像机桥接与转流"),
            ("EDGE", "工业协议采集与 MQTT 上报"),
        ],
        100,
        x=64,
        span=1312,
        accent=TEAL,
    )
    c.row(
        906,
        [
            ("通用主机", "x86_64 / ARM", "ONNX Runtime"),
            ("瑞芯微", "RK3568 / RK3576", "RK3588  ·  RKNN"),
            ("算能", "BM1684 / BM1688", "CV186X  ·  BModel"),
            ("昇腾 / Atlas", "310B / 310P", "300V / 300I Duo"),
            ("NVIDIA", "RTX 独立显卡", "Jetson AGX Orin"),
        ],
        126,
        x=64,
        span=1312,
        accent=TEAL,
    )
    c.arrow([(720, 1113), (720, 1051)], TEAL)
    c.label(743, 1082, "视频流与设备数据", 21, TEAL, True)
    c.row(
        1113,
        [
            ("摄像机 / NVR", "RTSP · ONVIF · GB28181"),
            ("消费级摄像机", "P2P 桥接至 RTSP"),
            ("无人机与机场", "航拍视频与飞行状态"),
            ("PLC / 仪表 / 传感器", "Modbus · OPC UA · MQTT"),
        ],
        104,
    )
    c.heading(1262, "平台基础设施", "按部署规格启用")
    c.row(
        1294,
        [
            ("注册与消息", "Nacos · EMQX · Kafka"),
            ("业务数据与检索", "PostgreSQL · Redis", "TDengine · Milvus"),
            ("媒体与文件", "SRS · ZLMediaKit", "RustFS · NFS"),
            ("开发与交付", "SITE · COMPILE", "安装包与交付工具"),
        ],
        122,
    )
    c.save("easyaiot-platform-architecture.png", 1416)


def delivery():
    c = Chart(
        1100,
        "多芯片模型交付架构",
        "编译环境按目标独立部署，模型记录保留原始权重与各目标产物。",
        "MODEL DELIVERY",
    )
    c.row(
        162,
        [
            ("WEB 选择模型", "已登记的 PT / ONNX", "指定导出目标与类别"),
            ("AI 编排导出", "校验参数与校准数据", "提交异步转换任务"),
            ("MODEL-CONVERTER", "加载目标 SDK", "按型号生成模型文件"),
            ("AI 登记产物", "保存原模型与目标的关联", "记录状态和失败原因"),
        ],
        140,
        True,
    )
    c.heading(353, "模型编译与导出", "同一后缀可对应多个编译目标")
    c.table(
        389,
        [268, 505, 285, 294],
        ["工具链", "目标芯片 / 平台", "导出产物", "部署约束"],
        [
            ("ONNX / OpenVINO", "通用主机 · x86_64 / ARM", ".onnx / IR 压缩包", "按推理后端选择格式"),
            ("RKNN Toolkit2", "RK3568 / RK3576 / RK3588", "INT8  .rknn", "按板型转换与校准"),
            ("TPU-MLIR", "BM1684 / BM1688（CV186X）", ".bmodel", "BM1688 单核编译"),
            ("CANN / ATC", "310B1 / 310B4 / 310P", ".om", "匹配目标 SoC"),
            ("CANN / ATC", "Atlas 300V · Ascend310P4", ".om", "按 ascend300v 登记"),
            ("CANN / ATC", "Atlas 300I Duo · 双 Ascend310P3", ".om", "按 ascend300iduo 登记"),
            ("TensorRT / CUDA", "NVIDIA RTX / Jetson AGX Orin", ".engine", "在目标设备构建"),
        ],
        60,
        2,
    )
    c.heading(909, "从模型记录到执行节点")
    c.row(
        944,
        [
            ("AI 模型库", "按原模型与目标登记"),
            ("VIDEO 解析权重", "读取目标产物与类别"),
            ("部署前校验", "核对执行位置和文件"),
            ("RUNTIME 加载", "启动对应芯片的推理任务"),
        ],
        108,
        True,
        accent=TEAL,
    )
    c.save("easyaiot-model-delivery-architecture.png", 1052)


def deployment():
    c = Chart(1140, "云边部署与任务调度", "根据部署规格、任务类型与运行时能力选择执行位置。", "DEPLOYMENT")
    c.heading(175, "部署规格")
    c.row(
        209,
        [
            ("edge", "本机视频接入与推理", "本地告警、录像与回放"),
            ("mini", "站点视频分析与管理", "EMQX 与 iot-sink 汇聚"),
            ("standard", "中心业务与算力调度", "iot-node 与 SENTINEL"),
            ("full", "完整业务与外部流转", "可视化与多端应用"),
        ],
        134,
    )
    c.heading(394, "中心调度与节点执行", "standard / full")
    for y, left, right, direction, caption in [
        (
            430,
            ("DEVICE / iot-node", "纳管节点，汇总可用资源"),
            ("SENTINEL", "探测算力、驱动与运行时"),
            -1,
            "节点就绪与能力",
        ),
        (
            565,
            ("WEB / VIDEO / AI", "选择摄像头、运行时与模型"),
            ("节点工作负载", "读取任务配置，校验目标模型"),
            1,
            "任务与配置下发",
        ),
        (
            700,
            ("VIDEO / iot-sink", "汇聚任务状态、告警与证据索引"),
            ("通用或专用 RUNTIME", "在目标节点拉流、推理并生成事件"),
            -1,
            "心跳与业务事件",
        ),
    ]:
        c.card(X, y, 486, 106, *left)
        c.card(910, y, 486, 106, *right, accent=TEAL)
        ends = [(540, y + 65), (900, y + 65)]
        c.arrow(ends if direction == 1 else ends[::-1], BLUE if direction == 1 else TEAL)
        c.label(720, y + 34, caption, 21, INK, True, center=True)
    c.arrow([(1153, 671), (1153, 700)], TEAL)
    c.heading(855, "执行位置与存储边界")
    c.row(
        892,
        [
            ("通用主机", "通用 RUNTIME 可按策略", "自动调度或指定节点"),
            ("专用设备", "按运行时支持选择本机或指定节点", "RTX 与 Jetson 由本机 VIDEO 编排"),
            ("录像与模型", "录像和抓拍可写本地目录或 NFS", "模型文件按导出记录存入对象存储"),
        ],
        137,
        accent=TEAL,
    )
    c.save("easyaiot-edge-deployment-architecture.png", 1029)


def rockchip():
    c = Chart(
        1000,
        "瑞芯微 RK3568 / RK3576 / RK3588 推理架构",
        "视频帧经 MPP 和 RGA 处理后，交给各板型匹配的 RKNN 运行时执行。",
        "ROCKCHIP",
    )
    c.heading(175, "片上视频处理与推理")
    c.row(
        211,
        [
            ("FFmpeg 解复用", "RTSP / H.264 / H.265", "分离压缩视频码流"),
            ("MPP 硬件解码", "生成 NV12 帧", "复用 DMA-BUF 缓冲区"),
            ("RGA 图像预处理", "等比缩放与色彩转换", "写入模型输入缓冲区"),
            ("RKNN 推理", "NPU 执行目标检测", "解码输出并筛选检测框"),
        ],
        142,
        True,
    )
    c.heading(402, "按芯片分配推理任务", "每个运行时使用匹配板型的 .rknn")
    c.table(
        440,
        [217, 314, 282, 539],
        ["目标芯片", "运行时", "NPU 执行单元", "帧调度方式"],
        [
            ("RK3568", "RUNTIME-RK3568", "单核  ·  Core 0", "单个工作实例按队列顺序处理视频帧"),
            ("RK3576", "RUNTIME-RK3576", "双核  ·  Core 0 / 1", "每模型可配置 1 或 2 个推理工作线程"),
            ("RK3588", "RUNTIME-RK3588", "三核  ·  Core 0 / 1 / 2", "每核独立队列，优先投递到最短队列"),
        ],
        68,
        2,
    )
    c.heading(745, "本地处理与可选的平台接入", "INT8 .rknn  ·  独立任务清单")
    c.row(
        784,
        [
            ("本地运行", "按视频流监管任务进程", "读取本机清单与模型"),
            ("带框视频", "按需启用硬件编码", "通过 RTMP 输出检测画面"),
            ("设备纳管", "MQTT → EMQX → iot-sink", "汇聚设备温度、负载与状态"),
        ],
        134,
        accent=TEAL,
    )
    c.save("rk3588/rk3588-architecture.jpg", 918)


def sophon():
    c = Chart(
        1000,
        "算能 BM1684 与 BM1688 推理架构",
        "VPU 硬解后在设备侧预处理，BMRuntime 加载目标芯片的 BModel。",
        "SOPHON",
    )
    c.heading(175, "视频帧处理链路")
    c.row(
        210,
        [
            ("RTSP 视频流", "H.264 / H.265", "Sophon OpenCV"),
            ("Sophon VPU", "硬解输出设备帧", "保留 YUV 图像"),
            ("图像预处理", "等比缩放与填充", "色彩转换与输入量化"),
            ("BMRuntime", "在 TPU 上执行推理", "汇聚多模型检测结果"),
        ],
        136,
        True,
    )
    c.heading(394, "芯片与模型约束", "按目标分别编译 .bmodel")
    c.row(
        430,
        [
            ("RUNTIME-BM1684", "BM1684 · SoC 或 PCIe 主机", "BMCV 预处理，校验芯片 ID 与模型输入"),
            ("RUNTIME-BM1688", "BM1688 / CV186X · 双核 TPU", "VPSS / BMCV 预处理，每核加载一份单核模型"),
        ],
        134,
    )
    c.heading(613, "BM1688 双核分帧", "固定容量队列在拥塞时丢弃旧帧")
    split(
        c,
        650,
        ("解码队列", "缓存设备帧", "按帧分发任务"),
        [("TPU Core 0", "独立推理队列与模型实例"), ("TPU Core 1", "独立推理队列与模型实例")],
        ("结果队列", "合并推理输出", "按任务发布检测结果"),
    )
    c.band(878, "事件出口", "集群通过 MQTT 将告警送入 iot-sink，edge 单体可通过 HTTP 将告警直接交给 VIDEO。")
    c.save("bm1688/bm1688-architecture.png", 952)


def ascend():
    c = Chart(
        1120,
        "昇腾与 Atlas 视频推理架构",
        "按产品目标选择运行时与 OM 模型，每路视频独立绑定进程和解码通道。",
        "ASCEND",
    )
    c.row(
        164,
        [
            ("FFmpeg", "解复用 RTSP 码流", "H.264 / H.265"),
            ("DVPP VDEC", "设备端视频解码", "输出 NV12 图像"),
            ("VPC / AIPP", "等比缩放与填充", "色彩转换与归一化"),
            ("AscendCL", "加载 .om 并异步推理", "CPU 映射检测框"),
        ],
        134,
        True,
    )
    c.heading(347, "目标路由与模型匹配", "310P 与 300V 共用模块，按独立目标选择模型")
    c.table(
        383,
        [288, 236, 395, 433],
        ["设备", "VIDEO 目标", "运行时模块", "模型与设备绑定"],
        [
            ("昇腾 310B1 / 310B4", "ascend310b", "RUNTIME-ASCEND-310B", "按实际 310B 型号编译 OM"),
            ("昇腾 310P", "ascend310p", "RUNTIME-ASCEND-310P", "按目标 SoC 加载一个或多个 OM"),
            ("Atlas 300V", "ascend300v", "RUNTIME-ASCEND-310P", "Ascend310P4 专用 OM"),
            ("Atlas 300I Duo", "ascend300iduo", "RUNTIME-ASCEND-300I-DUO", "两颗 Ascend310P3 · 复用 P3 OM"),
        ],
        61,
        1,
    )
    c.heading(731, "Atlas 300I Duo 双芯片任务分配", "VIDEO 默认按视频流轮询，每个进程绑定一颗芯片")
    split(
        c,
        770,
        ("VIDEO 任务编排", "示例为四路视频输入", "每路启动独立进程"),
        [("device_id = 0", "视频流 A、C  ·  Ascend310P3"), ("device_id = 1", "视频流 B、D  ·  Ascend310P3")],
        ("结果回传", "HTTP 告警与心跳", "本机健康检查与指标"),
    )
    c.band(
        999,
        "解码策略",
        "自动模式优先探测 VDEC，硬解不可用时回退到 FFmpeg 软解。后续图像预处理和推理仍在设备上执行。",
    )
    c.save("ascend/ascend-310b-architecture.png", 1073)


def nvidia():
    c = Chart(
        1040,
        "NVIDIA RTX 与 Jetson 推理架构",
        "两类设备共用 RUNTIME-NVIDIA，按实际硬件选择解码与显存访问方式。",
        "NVIDIA",
    )
    c.heading(174, "独立显卡主机", "RTX 2080 Ti / 3090 / 4090 D / 5060 Ti")
    c.row(
        212,
        [
            ("FFmpeg", "RTSP 解复用", "压缩视频包"),
            ("NVDEC", "硬件视频解码", "生成 NV12 surface"),
            ("CUDA 预处理", "缩放、填充与归一化", "直接写入输入张量"),
            ("TensorRT", "独立 CUDA Stream", "静态引擎用 CUDA Graph"),
        ],
        132,
        True,
    )
    c.heading(394, "Jetson AGX Orin", "ARM64 / JetPack")
    c.row(
        432,
        [
            ("GStreamer", "nvv4l2decoder 硬解", "输出 NVMM 设备帧"),
            ("nvvidconv / VIC", "调整 NV12 内存布局", "保持帧在设备侧"),
            ("EGL / CUDA", "映射 Y 与 UV 平面", "执行融合预处理"),
            ("TensorRT", "加载盒端构建的引擎", "在本机 GPU 完成推理"),
        ],
        132,
        True,
        accent=TEAL,
    )
    c.heading(615, "引擎构建与任务启动", "每台设备独立构建和验收")
    c.row(
        651,
        [
            ("ONNX 与类别文件", "确认输入尺寸和类别顺序"),
            ("目标 GPU 构建", "匹配 GPU 架构与 TensorRT"),
            ("本机 VIDEO 或独立任务", "指定 .engine 与类别文件"),
            ("结果与监控", "告警、心跳与运行指标"),
        ],
        110,
        True,
    )
    c.band(
        796,
        "推理与内存",
        "启动时预分配显存，帧队列与结果队列容量固定。每条推理流使用独立的 TensorRT 执行上下文。",
    )
    c.band(
        887,
        "多站点部署",
        "各站点由本机 VIDEO 启动任务，中心汇聚告警与状态。原始视频可保留在现场。",
        BLUE,
        SKY,
    )
    c.save("nvidia/nvidia-architecture.png", 961)


def split(c, y, source, branches, sink):
    """Fan out to two independent execution lanes and merge their outputs."""
    c.card(X, y, 338, 204, *source)
    c.card(1058, y, 338, 204, *sink, accent=TEAL)
    for i, branch in enumerate(branches):
        mid = y + 46 + 112 * i
        c.card(476, mid - 46, 488, 92, *branch, accent=TEAL)
        c.arrow([(382, y + 102), (429, y + 102), (429, mid), (471, mid)])
        c.line([(964, mid), (1011, mid), (1011, y + 102)], TEAL, 3)
    c.arrow([(1011, y + 102), (1053, y + 102)], TEAL)


def technology():
    c = Chart(1050, "技术架构与语言分工", "从业务接口、模型编译到原生推理和工业采集", "TECHNOLOGY")
    for i, (title, role, items) in enumerate(
        [
            (
                "Java",
                "平台服务与数据集成",
                [("DEVICE / iot-node", "设备模型、网关与节点调度"), ("TRANSFORM", "业务路由与外部系统投递")],
            ),
            (
                "Python",
                "模型生命周期与视频编排",
                [("AI / VIDEO", "标注、训练与算法任务编排"), ("MODEL-CONVERTER", "目标探测与厂商工具链调用")],
            ),
            (
                "C++",
                "原生视频处理与推理",
                [("RUNTIME", "通用主机 ONNX 推理"), ("芯片专用运行时", "硬件解码、图像处理与推理")],
            ),
            (
                "Go",
                "协议桥接与事件研判",
                [("RTC / POST", "摄像机桥接与场景规则处理"), ("TERMINAL", "多协议终端与远程运维")],
            ),
            (
                "TypeScript",
                "管控与可视化",
                [("WEB / APP / SITE", "管理台、移动端与官网"), ("VISUALIZE / TWIN", "可视化组态与数字孪生")],
            ),
            (
                "C#",
                "工业现场采集",
                [("EDGE", "采集器插件与本地任务调度"), ("协议接入", "Modbus、OPC UA 与 MQTT")],
            ),
        ]
    ):
        x, y = X + 456 * (i % 3), 164 + (i // 3) * 263
        c.box(x, y, 440, 245, WHITE, LINE, 12)
        c.box(x + 1, y + 1, 438, 62, SKY, radius=11)
        c.label(x + 17, y + 32, title, 27, BLUE, True)
        c.label(x + 421, y + 32, role, 20, INK, right=True)
        for k, (name, desc) in enumerate(items):
            c.label(x + 19, y + 93 + 84 * k, name, 22, INK, True)
            c.label(x + 19, y + 128 + 84 * k, desc, 21)
        c.line([(x + 18, y + 152), (x + 422, y + 152)])
    c.heading(718, "C++ 推理后端", "按目标硬件独立构建")
    c.row(
        752,
        [
            ("通用与瑞芯微", "x86_64 / ARM", "RK3568 / RK3576 / RK3588"),
            ("算能", "BM1684 / BM1688", "CV186X"),
            ("昇腾与 Atlas", "310B / 310P", "300V / 300I Duo"),
            ("NVIDIA", "RTX 独显", "Jetson AGX Orin"),
        ],
        130,
        accent=TEAL,
    )
    c.band(
        913,
        "工程与交付",
        "SENTINEL 管理节点，COMPILE 构建安装包，PANEL 负责运维，IDEA 与 HARNESS 提供开发工具。",
    )
    c.save("iframe2.jpg", 987)


def data_flow():
    c = Chart(1110, "模块数据流转", "控制指令、视频帧、设备遥测与算法事件沿各自的通道流转。", "DATA FLOW")
    lanes = [
        (
            "任务控制",
            "配置与启停",
            [
                ("WEB", "摄像机与算法任务", "模型、规则与策略"),
                ("DEVICE / Gateway", "统一 API 入口", "鉴权与转发"),
                ("VIDEO / AI", "编排视频任务", "按目标匹配模型"),
                ("RUNTIME", "本机或节点执行", "HTTP 心跳回 VIDEO"),
            ],
        ),
        (
            "视频媒体",
            "原画与检测流",
            [
                ("摄像机 / NVR", "RTSP / GB28181", "RTC 桥接与无人机"),
                ("VIDEO / RUNTIME", "接入与原画转发", "可选带框推流"),
                ("SRS / ZLMediaKit", "分发直播流", "SRS DVR 录像"),
                ("WEB / APP", "实时预览与分屏", "按索引回放录像"),
            ],
        ),
        (
            "设备遥测",
            "采集与上报",
            [
                ("现场设备", "PLC / 仪表 / 传感器", "Modbus / OPC UA"),
                ("EDGE", "采集与测点映射", "按物模型封装消息"),
                ("EMQX / iot-sink", "MQTT 消息接入", "归一化与入库"),
                ("DEVICE / WEB", "设备状态与历史值", "规则处理与展示"),
            ],
        ),
        (
            "算法事件",
            "检测与告警",
            [
                ("RUNTIME", "检测框、抓拍与告警", "携带设备和任务标识"),
                ("EMQX / iot-sink", "订阅算法总线", "归档与证据关联"),
                ("数据与媒体存储", "数据库保存索引", "文件系统保存媒体"),
                ("WEB / APP", "告警查询与回放", "确认与处置"),
            ],
        ),
    ]
    for i, (title, desc, steps) in enumerate(lanes):
        y = 165 + i * 183
        c.box(X, y, 185, 156, SKY if i % 2 == 0 else MINT, radius=11)
        color = BLUE if i % 2 == 0 else TEAL
        c.label(X + 19, y + 55, title, 25, color, True)
        c.label(X + 19, y + 100, desc, 20)
        c.row(y, steps, 156, True, x=248, span=1148, accent=color)
    c.band(
        899,
        "模型交付",
        "AI 调用 MODEL-CONVERTER 按芯片导出，VIDEO 选取目标权重，执行节点加载匹配的运行时。",
        BLUE,
        SKY,
    )
    c.band(991, "edge 单体", "WEB 直接访问 VIDEO，算法告警经 HTTP 在本机落库，录像与抓拍可在现场查阅。")
    c.save("iframe3.jpg", 1065)


def labeling():
    c = Chart(
        960, "零样本标注与小模型接力", "首批样本经人工抽检后训练 YOLO，再对剩余图片自动回标。", "LABELING"
    )
    c.heading(175, "生成候选标注", "按任务类型选择标注方式")
    split(
        c,
        210,
        ("WEB 数据集", "上传图片或视频抽帧", "选取首批未标注样本"),
        [("SAM3 视觉提示", "按目标词生成检测框或掩膜"), ("HARNESS 场景描述", "按动作、关系与条件生成候选框")],
        ("AI 保存候选结果", "记录识别率与类别", "写入待复核数据集"),
    )
    c.arrow([(1227, 414), (1227, 502)])
    c.label(1250, 458, "人工复核", 21, BLUE, True)
    c.heading(465, "抽检与训练")
    c.row(
        502,
        [
            ("AI 登记与绑定", "保存模型版本和权重", "绑定原始数据集"),
            ("YOLO 训练", "使用审核通过的样本", "跟踪任务与训练结果"),
            ("WEB 确认样本", "修正类别与标注框", "检查识别率和质量"),
        ],
        130,
        True,
        True,
    )
    c.arrow([(255, 632), (255, 717)], TEAL)
    c.label(278, 674, "启用接力", 21, TEAL, True)
    c.row(
        717,
        [
            ("小模型回标", "预测剩余图片", "按置信度筛选候选框"),
            ("人工复核与修订", "抽查难例和误检", "保存修订后的标注"),
            ("扩充数据集", "合并审核通过的样本", "用于下一轮训练"),
        ],
        136,
        True,
        accent=TEAL,
    )
    c.arrow([(1175, 717), (1175, 680), (720, 680), (720, 632)], TEAL)
    c.label(1194, 677, "再训练", 21, TEAL, True)
    c.save("iframe4.jpg", 853)


def evidence():
    c = Chart(
        1050, "告警与取证联动", "以设备、任务和时间关联检测事件、现场抓拍与录像片段。", "ALERTS & EVIDENCE"
    )
    c.heading(174, "告警事件", "启用 DEVICE 事件服务的部署")
    c.row(
        208,
        [
            ("RUNTIME", "实时、抓拍或巡检", "生成事件与证据引用"),
            ("MQTT / EMQX", "接收算法事件", "按主题分发消息"),
            ("iot-sink", "归档告警与关联证据", "写入数据库索引"),
            ("WEB / 通知", "查询告警并处置", "按配置发送消息"),
        ],
        134,
        True,
    )
    c.heading(395, "可选业务处理")
    c.row(
        432,
        [
            (
                "POST 场景研判",
                "standard / full 按任务订阅推理事件",
                "过滤或生成业务告警，结果经消息总线回到 iot-sink",
            ),
            (
                "TRANSFORM 业务投递",
                "full 按规则向 MES、ERP 或 WMS 发送业务事件",
                "保留交付记录，跟踪投递结果",
            ),
        ],
        136,
        accent=VIOLET,
    )
    c.heading(620, "媒体取证", "按任务与时间定位原始证据")
    c.row(
        655,
        [
            ("录像与抓拍", "SRS DVR 录像", "RUNTIME 抓拍告警画面"),
            ("现场媒体文件", "写入本地目录或共享 NFS", "按策略归档到对象存储"),
            ("媒体索引", "记录设备、任务与时间", "关联告警与媒体位置"),
            ("WEB 查询与回放", "查看告警图片", "定位相关录像片段"),
        ],
        134,
        True,
        accent=TEAL,
    )
    c.band(829, "edge 单体", "VIDEO 接收本机 HTTP 告警与录像回调，在现场完成告警查询和录像回放。")
    c.save("iframe1.jpg", 903)


def topology():
    c = Chart(
        1090, "云边端协同架构", "按现场设备的任务入口、管理协议与数据回传方式选择接入路径。", "EDGE TOPOLOGY"
    )
    c.heading(174, "中心平台", "按需启用节点调度、设备纳管和事件服务")
    c.row(
        212,
        [
            ("集群管理", "WEB / VIDEO / iot-node", "选择算力节点和任务策略"),
            ("边缘计算", "WEB / VIDEO / iot-sink", "设备状态、温度与推理管线"),
            ("业务汇聚", "VIDEO / DEVICE", "共享业务配置与告警查询"),
        ],
        141,
    )
    for i, (down, up) in enumerate(
        [("下发任务", "节点能力与心跳"), ("纳管配置", "MQTT 遥测"), ("业务配置", "告警与状态")]
    ):
        x = X + i * 456
        c.arrow([(x + 40, 353), (x + 40, 455)])
        c.label(x + 55, 404, down, 20, BLUE, True)
        c.arrow([(x + 400, 455), (x + 400, 353)], TEAL)
        c.label(x + 381, 404, up, 20, TEAL, True, right=True)
    c.row(
        455,
        [
            ("算力节点", "由中心发起任务", "SENTINEL 启动节点工作负载"),
            ("独立运行时盒子", "本地任务清单负责启动", "MQTT Agent 上报设备状态"),
            ("站点一体机", "本机 WEB 创建任务", "本机 VIDEO 编排视频与算法"),
        ],
        142,
        accent=TEAL,
    )
    c.row(
        614,
        [
            ("通用主机与指定节点", "通用 CPU 节点可自动调度", "昇腾按目标指定执行设备"),
            ("瑞芯微现场盒子", "RK3568 / RK3576 / RK3588", "可连接 mini 及以上中心"),
            ("本机专用运行时", "BM1688、RTX、Jetson AGX Orin", "权重按设备匹配或在本机构建"),
        ],
        140,
        accent=TEAL,
    )
    for x in (264, 720, 1176):
        c.arrow([(x, 829), (x, 754)], TEAL)
        c.label(x + 20, 790, "现场视频", 20, TEAL, True)
    c.row(
        829,
        [
            ("摄像机与 NVR", "按任务就近拉流"),
            ("门店与园区摄像机", "本地持续检测"),
            ("工业与移动摄像机", "本机解码、预处理与推理"),
        ],
        103,
    )
    c.band(
        963,
        "离线部署",
        "仅在现场运行时，可使用独立任务配置或 edge 单体。接入中心后，按部署方式回传告警、遥测或心跳。",
    )
    c.save("iframe5.png", 1037)


if __name__ == "__main__":
    runtime_dirs = {row[2] for row in CHIPS}
    available_dirs = {path.name for path in ROOT.glob("RUNTIME*") if path.is_dir()}
    if runtime_dirs != available_dirs:
        raise ValueError(f"Check runtime map against repository: {runtime_dirs ^ available_dirs}")
    platform()
    mapping()
    rockchip()
    sophon()
    ascend()
    nvidia()
    delivery()
    deployment()
    technology()
    data_flow()
    labeling()
    evidence()
    topology()
