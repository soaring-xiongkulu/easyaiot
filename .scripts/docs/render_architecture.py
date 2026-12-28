"""Render the platform and inference diagrams with Pillow and Noto Sans CJK SC.

Run python3 .scripts/docs/render_architecture.py from the repository root.
The three original workflow illustrations (iframe1/3/4) are static assets.
"""

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".image"
FONT = Path("/usr/share/fonts/opentype/noto")
NAVY, TEXT, BLUE = "#172C50", "#334D72", "#1C5292"
BORDER, WHITE, PAPER = "#A6BEDF", "#FFFFFF", "#F4F8FC"
HEAD, BODY, LIGHT = "#DCE9FA", "#E8F0FB", "#CFE2FC"
PURPLE, GREEN = "#6738A3", "#006B66"
S = 2


@lru_cache(None)
def font(size, bold):
    weight = "Bold" if bold else "Regular"
    return ImageFont.truetype(str(FONT / f"NotoSansCJK-{weight}.ttc"), size * S, index=2)


class Diagram:
    def __init__(self, height, title, subtitle, width=1800, hardware=""):
        self.width = width
        self.image = Image.new("RGB", (width * S, height * S), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.rect(0, 0, width, 130, NAVY)
        self.rect(0, 128, width, 2, "#3177C4")
        if hardware:
            for i in range(1120, width + 130, 72):
                self.line([(i, 0), (i - 56, 127)], "#254165", 1)
            for y in range(28, 128, 32):
                self.line([(1070, y), (width, y)], "#254165", 1)
            self.text(50, 47, title, 49, WHITE, True, 1240)
            self.text(50, 98, subtitle, 23, LIGHT, True, 1330)
            self.text(width - 50, 64, hardware, 31, WHITE, True, 425, "right")
        else:
            self.rect(44, 33, 6, 49, "#89BFF6")
            self.text(64, 52, title, 45, WHITE, True, 1350)
            self.text(64, 103, subtitle, 23, LIGHT, limit=1600)

    def text(self, x, y, value, size=21, color=TEXT, bold=False, limit=None, align="left"):
        f = font(size, bold)
        left, top, right, bottom = f.getbbox(value)
        width = (right - left) / S
        if limit and width > limit:
            raise ValueError(f"{value} requires {width}px, available {limit}px")
        start = x - {"left": 0, "right": width, "center": width / 2}[align]
        if start < 0 or start + width > self.width or y + (bottom - top) / (2 * S) > self.image.height / S:
            raise ValueError(f"{value} outside diagram at {x},{y}")
        self.draw.text((round(start * S - left), round(y * S - (top + bottom) / 2)), value, color, font=f)

    def rect(self, x, y, w, h, fill=WHITE, border=None, radius=0):
        self.draw.rounded_rectangle(
            (x * S, y * S, (x + w) * S - 1, (y + h) * S - 1), radius * S, fill, border, S
        )

    def line(self, points, color=BORDER, weight=2):
        self.draw.line([(x * S, y * S) for x, y in points], color, weight * S, joint="curve")

    def arrow(self, points, color=BLUE, dashed=False):
        x, y = points[-1]
        a, b = points[-2]
        dx, dy = (x > a) - (x < a), (y > b) - (y < b)
        if dashed:
            for d in range(0, abs(x - a) + abs(y - b) - 10, 13):
                self.line([(a + d * dx, b + d * dy), (a + (d + 7) * dx, b + (d + 7) * dy)], color, 2)
        else:
            self.line(points[:-1] + [(x - dx * 8, y - dy * 8)], color, 2)
        wings = [(x - 10 * dx + k * dy, y - 10 * dy + k * dx) for k in (-5, 5)]
        self.draw.polygon([(a * S, b * S) for a, b in [(x, y)] + wings], color)

    def legend(self):
        for x, title, dashed in [(self.width - 435, "指令下发", False), (self.width - 222, "数据回传", True)]:
            self.arrow([(x, 66), (x + 68, 66)], LIGHT, dashed)
            self.text(x + 82, 66, title, 20, LIGHT)

    def panel(self, x, y, w, h, title, hint="", fill=BODY):
        self.rect(x, y, w, h, fill, BORDER)
        self.rect(x + 1, y + 1, w - 2, 49, HEAD)
        self.line([(x, y + 50), (x + w, y + 50)], BORDER, 1)
        self.text(x + 18, y + 25, title, 25, NAVY, True, w - 34)
        if hint:
            self.text(x + w - 18, y + 25, hint, 20, TEXT, False, w - 40, "right")

    def node(self, x, y, w, h, title, *lines, fill=WHITE):
        self.rect(x, y, w, h, fill, BORDER)
        title_y = y + (h - 29 * len(lines)) / 2 - 2
        self.text(x + 15, title_y, title, 25, NAVY, True, w - 28)
        for i, value in enumerate(lines):
            self.text(x + 15, title_y + 35 + 28 * i, value, 21, TEXT, limit=w - 28)

    def strip(self, x, y, w, h, items, fill=WHITE):
        self.rect(x, y, w, h, fill, BORDER)
        for i, (name, sub) in enumerate(items):
            start = x + i * w // len(items)
            width = x + (i + 1) * w // len(items) - start
            if i:
                self.line([(start, y + 12), (start, y + h - 12)], BORDER, 1)
            self.text(start + 14, y + h / 2 - 16, name, 24, NAVY, True, width - 24)
            self.text(start + 14, y + h / 2 + 18, sub, 20, TEXT, limit=width - 24)

    def grid(self, x, y, widths, headers, rows, heights, focus=0):
        rows = [headers] + list(rows)
        assert len(heights) == len(rows)
        for i, (row, h) in enumerate(zip(rows, heights)):
            assert len(row) == len(widths)
            left = x
            self.rect(x, y, sum(widths), h, HEAD if i == 0 else WHITE if i % 2 else BODY)
            for j, (value, w) in enumerate(zip(row, widths)):
                self.line([(left, y), (left, y + h)], BORDER, 1)
                emphasis = i == 0 or j == focus
                self.text(
                    left + 13,
                    y + h / 2,
                    value,
                    21,
                    NAVY if not i else BLUE if emphasis else TEXT,
                    emphasis,
                    w - 22,
                )
                left += w
            self.line([(left, y), (left, y + h)], BORDER, 1)
            self.line([(x, y), (left, y)], BORDER, 1)
            y += h
        self.line([(x, y), (left, y)], BORDER, 1)

    def footer(self, y, caption):
        self.line([(44, y), (self.width - 44, y)], BORDER, 1)
        self.text(44, y + 29, caption, 21, TEXT, limit=self.width - 88)

    def save(self, filename):
        path = OUT / filename
        if path.suffix == ".jpg":
            self.image.save(path, quality=94, subsampling=0, optimize=True)
        else:
            self.image.save(path, optimize=True)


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
    ("Atlas 300I Duo", "ascend300iduo", "RUNTIME-ASCEND-300I-DUO", ".om", "双 Ascend310P3 · 按路轮询"),
    ("NVIDIA RTX", "nvidia", "RUNTIME-NVIDIA", ".engine", "NVDEC → CUDA → TensorRT"),
    ("Jetson AGX Orin", "nvidia", "RUNTIME-NVIDIA", ".engine", "NVMM → VIC → EGL"),
]


def platform():
    c = Diagram(1723, "EasyAIoT 总体架构", "从平台入口到现场设备，沿箭头查看控制、模型交付与数据回传", 1960)
    c.legend()
    c.rect(44, 150, 1420, 126, WHITE, BORDER)
    c.text(64, 177, "客户端与业务应用", 25, NAVY, True)
    c.strip(
        53,
        197,
        1402,
        76,
        [
            ("WEB", "平台管控台"),
            ("APP", "Android / iOS / HarmonyOS"),
            ("VISUALIZE", "可视化大屏与组态"),
            ("TWIN", "三维数字孪生"),
        ],
    )
    c.arrow([(445, 276), (445, 325)])
    c.text(461, 300, "平台 API", 20, BLUE)
    c.rect(44, 325, 1420, 558, BODY, BORDER)
    c.text(66, 355, "平台控制面", 27, NAVY, True)
    c.rect(65, 383, 1378, 50, HEAD, BORDER)
    c.text(80, 408, "DEVICE / iot-gateway", 23, NAVY, True)
    c.text(1426, 408, "API 接入、身份认证与系统管理", 21, TEXT, align="right")
    modules = [
        (65, 291, "DEVICE", "设备、物模型与规则", "iot-node · 算力调度"),
        (421, 308, "VIDEO", "视频接入与流媒体管理", "算法任务编排与模型选用"),
        (790, 319, "AI", "数据标注与模型训练", "模型登记与导出"),
        (1131, 312, "POST", "场景规则研判", "生成业务事件"),
    ]
    for x, w, name, a, b in modules:
        c.arrow([(x + w // 2, 433), (x + w // 2, 464)])
        c.node(x, 464, w, 130, name, a, b)
    c.arrow([(421, 542), (356, 542)])
    c.text(388, 520, "调度", 19, BLUE, align="center")
    c.arrow([(729, 542), (790, 542)])
    c.text(760, 520, "模型", 19, BLUE, align="center")
    c.arrow([(575, 594), (575, 623), (1287, 623), (1287, 594)])
    c.text(922, 608, "编排后处理任务", 19, BLUE, align="center")
    c.rect(65, 640, 1378, 143, WHITE, BORDER)
    c.text(80, 667, "MODEL-CONVERTER  模型转换与导出", 24, NAVY, True)
    c.text(1425, 667, "AI 按型号登记产物，VIDEO 按任务目标取用", 20, TEXT, align="right")
    for i, (name, model) in enumerate(
        [
            ("瑞芯微 RK35 系列", "RKNN Toolkit2 · .rknn"),
            ("算能 BM1684 / BM1688", "TPU-MLIR · .bmodel"),
            ("昇腾 / Atlas", "CANN / ATC · .om"),
            ("NVIDIA / Jetson", "TensorRT · .engine"),
            ("通用主机", "ONNX / OpenVINO IR"),
        ]
    ):
        x = 65 + i * 276
        c.rect(x, 690, 274, 39, HEAD)
        c.text(x + 12, 710, name, 21, NAVY, True, 252)
        c.text(x + 12, 755, model, 19, BLUE, limit=252)
        if i:
            c.line([(x, 689), (x, 782)], BORDER, 1)
    c.node(65, 797, 677, 70, "HARNESS  ·  平台智能助手与大模型辅助标注")
    c.node(763, 797, 680, 70, "TRANSFORM  ·  业务数据路由与外部系统联动")
    for y, section, entries in [
        (
            150,
            "平台基础组件",
            [
                ("服务发现与配置", "Nacos"),
                ("消息与事件", "EMQX / Kafka", "iot-sink / iot-message"),
                ("数据与检索", "PostgreSQL / Redis", "TDengine / Milvus"),
                ("媒体与存储", "SRS / ZLMediaKit", "RustFS / NFS"),
            ],
        ),
        (
            538,
            "交付、开发与运维",
            [
                ("SITE", "官网、选型与下载"),
                ("PANEL", "交付与现场值守"),
                ("TERMINAL", "多协议运维终端"),
                ("IDEA", "在线开发与共创"),
                ("COMPILE", "构建与安装包"),
            ],
        ),
    ]:
        c.panel(1490, y, 426, 365 if y == 150 else 345, section)
        h = 77 if y == 150 else 57
        for i, (title, *lines) in enumerate(entries):
            top = y + 50 + i * h
            c.text(1506, top + 30, title, 20, NAVY, True, 165)
            for j, line in enumerate(lines):
                c.text(1683, top + 27 + j * 28, line, 19, TEXT, limit=224)
            if i:
                c.line([(1506, top), (1899, top)], BORDER, 1)
    c.arrow([(205, 883), (205, 987)])
    c.text(228, 923, "任务、模型与配置下发", 24, BLUE, True)
    c.text(228, 958, "集群由 iot-node 与 SENTINEL 协同执行", 20)
    c.arrow([(940, 987), (940, 883)], dashed=True)
    c.text(965, 923, "视频、遥测、检测结果与告警回传", 24, BLUE, True)
    c.text(965, 958, "媒体流 → SRS    HTTP → VIDEO    MQTT → iot-sink", 20)
    c.rect(44, 987, 1872, 458, BODY, BORDER)
    c.text(65, 1017, "边缘执行与设备接入", 27, NAVY, True)
    for i, node in enumerate(
        [
            ("SENTINEL", "节点能力探测、工作负载部署与启停"),
            ("RTC", "消费级摄像头桥接  ·  go2rtc / P2P 转 RTSP"),
            ("EDGE", "工业采集  ·  Modbus / OPC UA / MQTT"),
        ]
    ):
        c.node(65 + 615 * i, 1049, 600, 90, *node)
    c.panel(65, 1157, 1830, 266, "RUNTIME  原生视频执行", "按任务目标加载匹配的运行时和权重")
    c.grid(
        66,
        1208,
        [275, 460, 373, 396, 324],
        ["算力平台", "执行设备", "推理后端", "运行时模块", "模型与目标"],
        [
            ("通用主机", "x86_64 / ARM", "ONNX Runtime", "RUNTIME", ".onnx · CPU / CUDA"),
            (
                "瑞芯微",
                "RK3568 / RK3576 / RK3588",
                "MPP / RGA / RKNN",
                "RUNTIME-RK3568 / 3576 / 3588",
                ".rknn · 按板型编译",
            ),
            (
                "算能",
                "BM1684 / BM1688（CV186X）",
                "VPU / BMCV / BMRuntime",
                "RUNTIME-BM1684 / BM1688",
                ".bmodel · 按芯片编译",
            ),
            (
                "昇腾 / Atlas",
                "310B / 310P / 300V / 300I Duo",
                "DVPP / AscendCL",
                "310B / 310P / 300I-DUO 模块",
                ".om · 300V 用 310P4",
            ),
            (
                "NVIDIA",
                "RTX 系列 / Jetson AGX Orin",
                "NVDEC / CUDA / TensorRT",
                "RUNTIME-NVIDIA",
                ".engine · 目标机构建",
            ),
        ],
        [34, 36, 36, 36, 36, 36],
    )
    c.arrow([(341, 1496), (341, 1445)], dashed=True)
    c.text(360, 1471, "现场视频与设备数据", 20, BLUE)
    c.panel(44, 1496, 1872, 131, "现场设备与外部系统")
    c.strip(
        45,
        1547,
        1870,
        79,
        [
            ("IPC / NVR", "GB28181 / ONVIF / RTSP"),
            ("消费级摄像头", "摄像机、门铃与 P2P 接入"),
            ("无人机 / 机场", "空中视频与飞行状态"),
            ("PLC / 仪表 / 传感器", "工业协议与 MQTT"),
            ("MES / ERP / CRM / WMS", "TRANSFORM 业务联动"),
        ],
    )
    c.footer(
        1650,
        "部署形态      edge  单机分析       /       mini  站点管理       /       standard  中心调度       /       full  完整业务与外部联动",
    )
    c.save("easyaiot-platform-architecture.png")


def delivery():
    c = Diagram(1010, "多芯片模型交付架构", "从一次导出到按目标登记权重，再由 VIDEO 匹配执行节点")
    c.panel(44, 151, 398, 756, "平台导出入口")
    c.panel(488, 151, 715, 756, "按目标独立部署的编译环境")
    c.panel(1249, 151, 507, 756, "产物登记与任务部署")
    c.node(62, 223, 362, 145, "WEB / 已登记模型", "选择 PT 或 ONNX 与类别文件", "指定芯片和校准样本")
    c.arrow([(243, 368), (243, 427)])
    c.node(
        62,
        427,
        362,
        168,
        "AI 导出编排",
        "检查目标环境，提交异步任务",
        "硬件导出按需生成静态 ONNX",
        "通用 ONNX 由 AI 直接导出",
    )
    c.arrow([(243, 595), (243, 710)], dashed=True)
    c.text(258, 652, "进度与错误", 20, BLUE)
    c.node(62, 710, 362, 143, "导出记录", "查看任务状态与失败原因", "按记录下载已生成的模型")
    c.arrow([(424, 508), (505, 508)])
    c.text(508, 233, "MODEL-CONVERTER", 29, NAVY, True)
    c.text(508, 278, "按目标加载 SDK，在 AI 宿主机或独立容器内运行。", 22)
    c.grid(
        506,
        313,
        [330, 195, 156],
        ["目标平台", "编译工具链", "导出产物"],
        [
            ("RK3568 / RK3576 / RK3588", "RKNN Toolkit2", "INT8 .rknn"),
            ("BM1684", "TPU-MLIR", ".bmodel"),
            ("BM1688 / CV186X", "TPU-MLIR", "单核 .bmodel"),
            ("昇腾 310B1 / 310B4", "CANN / ATC", ".om"),
            ("昇腾 310P", "CANN / ATC", ".om"),
            ("Atlas 300V · Ascend310P4", "CANN / ATC", ".om"),
            ("Atlas 300I Duo · 双 310P3", "CANN / ATC", ".om"),
            ("RTX / Jetson AGX Orin", "TensorRT", ".engine"),
            ("OpenVINO", "OpenVINO", "IR 压缩包"),
        ],
        [49] + [55] * 9,
    )
    c.arrow([(1203, 296), (1267, 296)])
    c.node(
        1267, 223, 471, 145, "AI 模型与导出记录", "以原模型和芯片目标登记产物", "保存文件位置、类别与模型版本"
    )
    c.arrow([(1502, 368), (1502, 460)])
    c.text(1517, 413, "读取目标产物", 21, BLUE)
    c.node(1267, 460, 471, 145, "VIDEO 算法任务", "按运行时目标解析权重与类别", "检查节点能力和产物是否可用")
    c.arrow([(1502, 605), (1502, 710)])
    c.text(1517, 656, "任务配置与权重", 21, BLUE)
    c.node(
        1267, 710, 471, 143, "目标节点 RUNTIME", "加载匹配芯片的模型并启动推理", "结果、心跳和告警回传平台"
    )
    c.footer(
        933,
        "同为 .om 文件，Atlas 300V 按 ascend300v 登记，300I Duo 按 ascend300iduo 登记。TensorRT 引擎在目标设备上构建。",
    )
    c.save("easyaiot-model-delivery-architecture.png")


def mapping():
    table_bottom = 412 + 53 + 54 * len(CHIPS)
    c = Diagram(
        table_bottom + 118,
        "视频任务与异构运行时映射",
        "按任务目标选择可执行模块，再核对模型格式和设备侧推理路径",
    )
    c.panel(44, 151, 1712, 194, "VIDEO 任务准备")
    for i, node in enumerate(
        [
            ("任务与设备", "选择视频流、执行位置和芯片目标"),
            ("节点可用性", "检查驱动、SDK 与运行时程序"),
            ("目标权重", "按芯片查找已登记产物和类别文件"),
            ("执行进程", "启动视频任务，加载对应权重"),
        ]
    ):
        x = 62 + 430 * i
        c.node(x, 220, 386, 107, *node)
        if i:
            c.arrow([(x - 44, 274), (x, 274)])
    c.arrow([(255, 345), (255, 412)])
    c.text(273, 377, "按运行时目标选择下方对应行", 21, BLUE)
    c.grid(
        44,
        412,
        [325, 251, 475, 252, 409],
        ["执行设备", "VIDEO 目标", "运行时目录", "权重格式", "硬件路径与约束"],
        CHIPS,
        [53] + [54] * len(CHIPS),
        1,
    )
    c.footer(
        table_bottom + 32,
        "Atlas 300V 与 310P 共用运行时模块，模型单独登记。RTX 与 Jetson 使用同一执行模块，各自在目标设备上构建 TensorRT 引擎。",
    )
    c.save("easyaiot-runtime-architecture.png")


# Each stage describes its input processing and the buffer passed to the next stage.
def pipeline(filename, title, subtitle, badge, device, stages, variants, model, output):
    c = Diagram(836, title, subtitle, hardware=badge)
    c.rect(371, 158, 1058, 336, BODY, BORDER, 20)
    c.text(48, 191, "主机 CPU  ·  视频接入", 25, BLUE, True, 305)
    c.text(391, 191, device, 25, BLUE, True, 1010)
    c.text(1441, 191, "主机 CPU  ·  检测后处理", 25, BLUE, True, 326)
    colors = [BLUE, "#175FB1", GREEN, PURPLE, BLUE]
    fills = [BODY, "#DEECFF", "#D9F4EF", "#EFE7FA", BODY]
    if len(stages) != 5:
        raise ValueError("The inference pipeline expects five stages")
    for i, (name, action, first, second, result) in enumerate(stages):
        x = 48 + i * 348
        c.rect(x + 3, 235, 310, 236, "#D6E2EF", radius=17)
        c.rect(x, 230, 310, 236, WHITE, BORDER, 17)
        c.rect(x + 13, 243, 284, 62, fills[i], radius=12)
        c.text(x + 155, 274, name, 28, colors[i], True, 276, "center")
        c.text(x + 19, 334, action, 23, NAVY, True, 275)
        c.text(x + 19, 370, first, 20, TEXT, limit=275)
        c.text(x + 19, 400, second, 20, TEXT, limit=275)
        c.line([(x + 18, 421), (x + 292, 421)], BORDER, 1)
        c.text(x + 19, 442, result, 20, colors[i], True, 275)
        if i:
            c.arrow([(x - 36, 347), (x - 2, 347)], "#4B77AC")
    c.arrow([(1147, 545), (1147, 470)], PURPLE, True)
    c.arrow([(1595, 470), (1595, 545)], BLUE)
    c.rect(48, 545, 1006, 239, WHITE, BORDER, 18)
    for i, (name, *lines) in enumerate(variants):
        x = 48 + 1006 * i // len(variants)
        width = 1006 // len(variants)
        if i:
            c.line([(x, 565), (x, 765)], BORDER)
        c.text(x + 21, 586, name, 24, NAVY, True, width - 38)
        for j, value in enumerate(lines):
            c.text(x + 21, 636 + j * 36, value, 21, TEXT, limit=width - 36)
    for x, (name, *lines), accent, fill, stroke in [
        (1092, model, PURPLE, "#F4EFFB", "#CDB9EA"),
        (1440, output, NAVY, WHITE, BORDER),
    ]:
        c.rect(x, 545, 310, 239, fill, stroke, 18)
        c.text(x + 20, 586, name, 25, accent, True, 273)
        for i, value in enumerate(lines):
            c.text(x + 20, 636 + i * 36, value, 20, TEXT, limit=273)
    c.save(filename)


def silicon():
    pipeline(
        "rk3588/rk3588-architecture.jpg",
        "RK3568 / RK3576 / RK3588 边缘 AI 推理架构",
        "RUNTIME-RK3568  /  RUNTIME-RK3576  /  RUNTIME-RK3588    ·    按板型独立构建",
        "Rockchip NPU",
        "瑞芯微  ·  片上视频与推理通路",
        [
            ("FFmpeg", "RTSP 或本地视频", "解复用 H.264 / H.265", "将压缩包送入 MPP", "压缩视频包"),
            ("Rockchip MPP", "视频硬件解码", "复用固定容量帧池", "输出 NV12 设备帧", "NV12 DMA-BUF"),
            ("RGA", "图像预处理", "等比缩放与色彩转换", "写入 RKNN 输入缓冲", "预分配模型输入"),
            ("RKNN Runtime", "NPU 推理", "按板型和核数调度", "运行 INT8 检测模型", "量化输出张量"),
            ("YOLO + NMS", "检测后处理", "解析检测框与类别", "还原到原始画面坐标", "检测结果"),
        ],
        [
            (
                "RK3568  ·  单核",
                "单个推理工作线程",
                "固定 npu_workers=1",
                "读取本机任务清单",
                "按视频流监管进程",
            ),
            (
                "RK3576  ·  双核",
                "每模型默认两个线程",
                "分别绑定 Core 0 / 1",
                "可设置 1 或 2 个线程",
                "多路视频并行分析",
            ),
            (
                "RK3588  ·  三核",
                "每核独立任务队列",
                "优先分配至最短队列",
                "RGA 绘制检测框",
                "可选硬件编码推流",
            ),
        ],
        ("RKNN 模型", "按芯片转换 .rknn", "使用样本做 INT8 校准", "按板型加载权重", "核对输入尺寸与类别"),
        ("告警与观测", "本地告警与抓拍", "可选 RTMP 带框视频", "MQTT 上报设备状态", "/health 健康检查"),
    )
    pipeline(
        "bm1688/bm1688-architecture.png",
        "BM1684 / BM1688 边缘 AI 推理架构",
        "RUNTIME-BM1684  /  RUNTIME-BM1688    ·    两种芯片分别构建、编译模型与部署",
        "SOPHONSDK",
        "算能 BM1684 / BM1688（CV186X）  ·  设备侧硬件通路",
        [
            ("Sophon OpenCV", "RTSP 视频接入", "Sophon FFmpeg 拉流", "交给硬件解码后端", "压缩视频流"),
            ("Sophon VPU", "视频硬件解码", "解码 H.264 / H.265", "保留设备侧图像引用", "设备侧 YUV 帧"),
            ("BMCV / VPP", "设备侧预处理", "等比缩放、填充与转色", "按模型要求转换输入", "模型输入张量"),
            ("BMRuntime", "TPU 推理", "按目标加载静态 BModel", "复用模型输入输出缓冲", "检测输出张量"),
            ("YOLO 后处理", "解析检测结果", "按输出格式执行 NMS", "将坐标映射回原图", "原图坐标检测框"),
        ],
        [
            (
                "RUNTIME-BM1684",
                "SoC / PCIe 设备，单推理通道",
                "BMCV 缩放与预处理",
                "按 BM1684 校验芯片 ID",
                "加载为 BM1684 编译的 BModel",
            ),
            (
                "RUNTIME-BM1688",
                "BM1688 / CV186X  ·  双核 TPU",
                "VPSS / BMCV 处理设备帧",
                "按帧分发到 Core 0 / Core 1",
                "每核独立队列与模型实例",
            ),
        ],
        (
            "BModel 模型",
            "按型号编译 .bmodel",
            "BM1688 单核编译",
            "每个 TPU 核各载入一份",
            "每路可挂载多个模型",
        ),
        (
            "告警与观测",
            "MQTT 告警 → iot-sink",
            "HTTP 回调 → VIDEO",
            "/health  ·  /metrics",
            "可选 H.264 推流",
        ),
    )
    pipeline(
        "ascend/ascend-310b-architecture.png",
        "昇腾 310B / 310P 与 Atlas 300V / 300I Duo 推理架构",
        "RUNTIME-ASCEND-310B  /  RUNTIME-ASCEND-310P  /  RUNTIME-ASCEND-300I-DUO",
        "CANN / ATC",
        "昇腾设备侧硬件通路   ·   每路视频独立进程，按目标加载 OM",
        [
            ("FFmpeg", "RTSP 或本地视频", "解复用 H.264 / H.265", "处理 Annex B 码流", "压缩视频包"),
            ("DVPP VDEC", "视频硬件解码", "提交压缩帧并管理通道", "自动模式支持软解回退", "NV12 视频帧"),
            ("DVPP VPC", "设备侧预处理", "等比缩放与填充", "按对齐要求写入缓冲", "NV12 模型输入"),
            ("AscendCL", "NPU 异步推理", "AIPP 转色与归一化", "复用输入与输出缓冲", "FP32 输出张量"),
            ("YOLO + NMS", "检测后处理", "按置信度筛选检测框", "去除填充并还原坐标", "原图坐标检测框"),
        ],
        [
            (
                "昇腾 310B / 310P",
                "310B1 / 310B4 独立编译",
                "310B 解码通道 0–127",
                "310P 解码通道 0–255",
                "按实际 SoC 选用 OM",
            ),
            ("Atlas 300V", "Ascend310P4", "共用 310P 运行时模块", "独立目标 ascend300v", "按 310P4 编译 OM"),
            (
                "Atlas 300I Duo",
                "两颗 Ascend310P3",
                "VIDEO 按视频流轮询",
                "一进程绑定一颗芯片",
                "device_id = 0 或 1",
            ),
        ],
        ("离线模型转换", "ONNX → ATC → .om", "按目标 SoC 编译", "内嵌静态 AIPP", "按产品目标登记权重"),
        ("HTTP 接口", "/health  ·  /metrics", "任务心跳与告警", "通过 HTTP 上报 VIDEO", "盒端可查询运行状态"),
    )
    pipeline(
        "nvidia/nvidia-architecture.png",
        "NVIDIA RTX / Jetson AGX Orin 边缘 AI 推理架构",
        "RUNTIME-NVIDIA    ·    RTX 2080 Ti / 3090 / 4090 D / 5060 Ti    ·    Jetson AGX Orin",
        "TensorRT 10+",
        "NVIDIA GPU  ·  帧保留在设备内存中，主机读取推理结果",
        [
            (
                "RTSP 视频接入",
                "按主机选择后端",
                "RTX 使用 FFmpeg",
                "Jetson 使用 GStreamer",
                "H.264 / H.265 码流",
            ),
            ("NVDEC", "硬件视频解码", "RTX 生成 CUDA surface", "Jetson 输出 NVMM 帧", "设备侧 NV12 图像"),
            ("CUDA", "融合图像预处理", "缩放、填充和归一化", "直接写入输入张量", "TensorRT 输入张量"),
            ("TensorRT", "多流并发推理", "每条流独立执行上下文", "静态引擎用 CUDA Graph", "检测输出张量"),
            ("YOLO + NMS", "检测后处理", "从显存读取推理结果", "还原原图坐标", "检测结果"),
        ],
        [
            (
                "RTX 独立显卡",
                "FFmpeg 解复用，NVDEC 硬解",
                "解码队列传递显存帧引用",
                "推理结束后释放解码帧",
                "固定容量队列隔离告警延迟",
            ),
            (
                "Jetson AGX Orin  ·  ARM64 / JetPack",
                "nvv4l2decoder 硬解至 NVMM",
                "nvvidconv 调用 VIC 转换帧布局",
                "EGL 映射 Y 与 UV 平面给 CUDA",
                "本机 VIDEO 编排，推理留在盒端",
            ),
        ],
        (
            "TensorRT 模型",
            "ONNX → .engine / .plan",
            "按实际 GPU 架构构建",
            "匹配 TensorRT 版本",
            "在各自目标设备验收",
        ),
        (
            "告警与观测",
            "MQTT 告警 → iot-sink",
            "HTTP 回调 → VIDEO",
            "任务心跳与告警结果",
            "/health  ·  /metrics",
        ),
    )


def technology():
    c = Diagram(1055, "EasyAIoT 技术架构", "六种主要语言按职责分工，芯片适配集中在 C++ 视频执行层")
    groups = [
        (
            "Java",
            "平台业务与数据集成",
            [
                ("DEVICE", "统一网关、设备管理"),
                ("iot-node", "集群节点与任务调度"),
                ("TRANSFORM", "业务路由与外部系统对接"),
            ],
        ),
        (
            "Python",
            "AI 与视频任务编排",
            [
                ("AI", "模型训练、登记与导出编排"),
                ("VIDEO", "视频接入与算法任务编排"),
                ("MODEL-CONVERTER", "按目标探测和加载厂商 SDK"),
            ],
        ),
        (
            "C++",
            "原生视频与推理执行",
            [
                ("RUNTIME", "通用主机 · ONNX Runtime"),
                ("芯片专用运行时", "RK35 系列、算能、昇腾、NVIDIA"),
                ("帧级执行", "硬件解码、推理与推流"),
            ],
        ),
        (
            "Go",
            "协议桥接与事件处理",
            [
                ("RTC", "go2rtc 摄像头桥接"),
                ("POST", "推理结果研判与业务事件"),
                ("TERMINAL", "多协议终端与远程运维"),
            ],
        ),
        (
            "TypeScript",
            "管控与可视化",
            [
                ("WEB / APP", "Web 管控台与移动端"),
                ("VISUALIZE / TWIN", "可视化组态与数字孪生"),
                ("SITE", "官网、硬件选型与下载"),
            ],
        ),
        (
            "C#",
            "工业设备采集",
            [
                ("EDGE", ".NET 边缘采集与本地调度"),
                ("采集插件", "Modbus RTU / TCP · OPC UA"),
                ("云边接入", "MQTT 数据上报"),
            ],
        ),
    ]
    for i, (title, subtitle, rows) in enumerate(groups):
        x, y = 44 + i % 3 * 578, 154 + i // 3 * 256
        c.panel(x, y, 556, 232, title, subtitle, WHITE)
        for j, (module, duty) in enumerate(rows):
            top = y + 50 + 60 * j
            if j:
                c.line([(x + 16, top), (x + 540, top)], BORDER, 1)
            c.text(x + 16, top + 30, module, 21, NAVY, True, 219)
            c.text(x + 234, top + 30, duty, 20, TEXT, limit=316)
    c.panel(44, 666, 1712, 154, "专用运行时的硬件分工", "按实际执行设备选择模块")
    c.strip(
        45,
        717,
        1710,
        102,
        [
            ("瑞芯微 RK35 系列", "RK3568 / RK3576 / RK3588"),
            ("算能", "BM1684 / BM1688 / CV186X"),
            ("昇腾", "310B / 310P"),
            ("Atlas", "300V / 300I Duo"),
            ("NVIDIA", "RTX 系列 / Jetson AGX Orin"),
        ],
    )
    c.panel(44, 844, 1712, 155, "交付、开发与运维")
    c.strip(
        45,
        895,
        1710,
        103,
        [
            ("SENTINEL", "节点就绪检查与工作负载"),
            ("COMPILE", "构建与安装包"),
            ("PANEL", "现场交付与值守"),
            ("IDEA", "在线开发与共创"),
            ("HARNESS", "平台助手与标注"),
        ],
    )
    c.save("iframe2.jpg")


def deployment():
    c = Diagram(985, "云边部署与任务调度", "从节点能力上报到任务下发与结果回传，按运行时支持选择执行位置")
    c.legend()
    c.panel(44, 150, 1712, 195, "部署形态")
    for i, item in enumerate(
        [
            ("edge", "单体运行 WEB / VIDEO / RUNTIME", "集群模式作为算力节点接入中心"),
            ("mini", "站点管理与本地推理", "Gateway / iot-sink / EMQX 汇聚"),
            ("standard", "业务主干、任务调度与研判", "iot-node / SENTINEL / POST"),
            ("full", "中心调度与完整业务能力", "增加可视化、多端与对外流转"),
        ]
    ):
        c.node(61 + 425 * i, 218, 403, 108, *item)
    c.panel(44, 372, 759, 383, "中心平台", "standard / full")
    c.panel(1026, 372, 730, 383, "纳管的算力节点")
    for i, (control, edge, label) in enumerate(
        [
            (
                ("DEVICE / iot-node", "纳管节点，记录硬件能力、负载与就绪状态"),
                ("SENTINEL", "探测算力、驱动与运行时，定期上报节点资源"),
                "就绪与能力上报",
            ),
            (
                ("WEB / VIDEO / AI", "选择摄像头、模型与调度策略，核对芯片权重"),
                ("工作负载", "接收部署指令、配置和权重，启动本机运行时"),
                "任务部署与启停",
            ),
            (
                ("VIDEO / iot-sink", "接收任务心跳、检测事件、告警与录像索引"),
                ("通用 / 芯片专用 RUNTIME", "拉流、解码和推理，按任务策略回传结果"),
                "心跳与业务回传",
            ),
        ]
    ):
        y = 437 + 103 * i
        c.node(62, y, 723, 85, *control)
        c.node(1044, y, 694, 85, *edge)
        ends = [(804, y + 53), (1025, y + 53)]
        c.arrow(ends if i == 1 else ends[::-1], dashed=i != 1)
        c.text(914, y + 30, label, 20, BLUE, align="center")
    c.panel(44, 779, 1712, 111, "存储边界")
    c.text(
        63,
        857,
        "录像和抓拍可写入本地目录或共享 NFS。平台对象存储保存模型产物与归档文件，站点可按需独立规划存储节点。",
        22,
    )
    c.footer(
        917,
        "通用 RUNTIME 支持自动调度。芯片任务按运行时能力选择本机或指定节点，BM1688、RTX 与 Jetson 由本机 VIDEO 编排。",
    )
    c.save("easyaiot-edge-deployment-architecture.png")


def topology():
    c = Diagram(978, "云边端协同架构", "从上到下看任务由谁启动，从下到上看哪些数据回到中心")
    c.legend()
    c.panel(44, 152, 1712, 178, "中心平台", "三种接入方式可在不同站点并存")
    c.panel(44, 426, 1712, 309, "现场执行", "视频解码、预处理和推理在任务所在节点完成")
    c.panel(44, 809, 1712, 115, "现场视频源")
    for i, (center, down, up, edge, example, source) in enumerate(
        [
            (
                ("集群管理  ·  standard / full", "WEB / VIDEO / iot-node", "选择算力节点和调度策略"),
                "部署与启停",
                "就绪与心跳",
                ("中心调度的算力节点", "SENTINEL 接收任务并拉起 RUNTIME", "按任务目标校验模块、模型和驱动"),
                ("通用主机与专用节点", "CPU 节点可自动调度，昇腾按目标指定节点"),
                ("摄像机 / NVR", "RTSP、ONVIF 或 GB28181"),
            ),
            (
                ("边缘计算  ·  mini 及以上", "EMQX / iot-sink / VIDEO", "查看设备温度、负载和推理状态"),
                "纳管配置",
                "MQTT 遥测",
                ("独立运行时盒子", "本机清单配置视频流和模型", "本地服务管理进程，Agent 上报遥测"),
                ("瑞芯微盒子", "RK3568 / RK3576 / RK3588"),
                ("门店与园区摄像机", "本地持续检测，按需回传结果"),
            ),
            (
                ("中心业务服务  ·  standard / full", "VIDEO / DEVICE", "集中查询站点状态与业务告警"),
                "业务配置",
                "告警与状态",
                ("本机编排的站点一体机", "在站点 WEB 创建任务", "本机 VIDEO 启动芯片专用运行时"),
                ("BM1688 / RTX / Jetson AGX Orin", "绑定本机设备和对应的模型文件"),
                ("工业与移动摄像机", "靠近视频源完成检测与抓拍"),
            ),
        ]
    ):
        x = 62 + i * 566
        c.node(x, 215, 542, 101, *center)
        c.arrow([(x + 80, 330), (x + 80, 426)])
        c.text(x + 96, 378, down, 21, BLUE, True)
        c.arrow([(x + 462, 426), (x + 462, 330)], dashed=True)
        c.text(x + 446, 378, up, 21, BLUE, True, align="right")
        c.node(x, 493, 542, 118, *edge)
        c.arrow([(x + 271, 611), (x + 271, 636)])
        c.node(x, 636, 542, 82, *example)
        c.arrow([(x + 130, 809), (x + 130, 735)], dashed=True)
        c.text(x + 148, 773, "现场视频", 20, BLUE)
        c.text(x + 9, 891, source[0] + "  ·  " + source[1], 20, TEXT, limit=532)
        if i:
            c.line([(x - 12, 867), (x - 12, 914)], BORDER, 1)
    c.save("iframe5.png")


if __name__ == "__main__":
    runtime_dirs = {item[2] for item in CHIPS}
    available_dirs = {p.name for p in ROOT.glob("RUNTIME*") if p.is_dir()}
    if runtime_dirs != available_dirs:
        raise ValueError(f"Check runtime map against repository: {runtime_dirs ^ available_dirs}")
    platform()
    mapping()
    silicon()
    delivery()
    deployment()
    technology()
    topology()
