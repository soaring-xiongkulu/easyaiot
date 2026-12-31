"""Render the platform and inference diagrams with Pillow and WenQuanYi Micro Hei.

Run python3 .scripts/docs/render_architecture.py from the repository root.
All diagrams use the same hardware inventory. The overview, mapping and delivery tables
include it directly. Other views carry a compact list of supported platforms.
"""

from functools import lru_cache
from itertools import groupby
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".image"
FONT = Path("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc")
INK, BLUE = "#1D3042", "#185799"
BORDER, WHITE, PAPER = "#B0C5D4", "#FFFFFF", "#F4F7FA"
HEAD, BODY = "#DCE8F3", "#EDF3F8"
PURPLE, GREEN = "#644594", "#006F67"
MODEL_FILL = "#F3EFF9"
S = 2


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT), size * S, index=0)


class Diagram:
    def __init__(self, height, title, subtitle, width=1800, hardware=""):
        self.width = width
        self.labels = []
        self.image = Image.new("RGB", (width * S, height * S), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.rect(0, 0, width, 130, "#E4EEF6")
        self.rect(0, 126, width, 4, BLUE)
        self.rect(44, 26, 6, 48, BLUE)
        self.text(66, 49, title, 45, True, 1350)
        self.text(66, 101, subtitle, 23, limit=1610)
        if hardware:
            self.text(width - 44, 51, hardware, 30, True, 340, "right")

    def text(self, x, y, value, size=21, bold=False, limit=None, align="left"):
        f = font(size)
        self.labels.append(value)
        # The TTC has only a regular face. Apply the same stroke to every bold label.
        stroke = max(1, size * S // 38) if bold else 0
        left, top, right, bottom = f.getbbox(value, stroke_width=stroke)
        width = (right - left) / S
        if limit and width > limit:
            raise ValueError(f"{value} requires {width}px, available {limit}px")
        start = x - {"left": 0, "right": width, "center": width / 2}[align]
        if start < 0 or start + width > self.width or y + (bottom - top) / (2 * S) > self.image.height / S:
            raise ValueError(f"{value} outside diagram at {x},{y}")
        self.draw.text(
            (round(start * S - left), round(y * S - (top + bottom) / 2)),
            value,
            INK,
            font=f,
            stroke_width=stroke,
            stroke_fill=INK,
        )

    def rect(self, x, y, w, h, fill=WHITE, border=None, radius=0):
        self.draw.rounded_rectangle(
            (x * S, y * S, (x + w) * S - 1, (y + h) * S - 1), radius * S, fill, border, S
        )

    def line(self, points, color=BORDER, weight=2):
        self.draw.line([(x * S, y * S) for x, y in points], color, weight * S, joint="curve")

    def arrow(self, points, color=None, dashed=False):
        color = color or (GREEN if dashed else BLUE)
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
            self.arrow([(x, 66), (x + 68, 66)], dashed=dashed)
            self.text(x + 82, 66, title, 20)

    def panel(self, x, y, w, h, title, hint="", fill=BODY):
        self.rect(x, y, w, h, fill, BORDER)
        self.rect(x + 1, y + 1, w - 2, 49, HEAD)
        self.rect(x, y, 5, 50, BLUE)
        self.line([(x, y + 50), (x + w, y + 50)], BORDER, 1)
        self.text(x + 18, y + 25, title, 25, True, w - 34)
        if hint:
            self.text(x + w - 18, y + 25, hint, 20, False, w - 40, "right")

    def node(self, x, y, w, h, title, *lines, fill=WHITE):
        self.rect(x, y, w, h, fill, BORDER)
        title_y = y + (h - 29 * len(lines)) / 2 - 2
        self.text(x + 15, title_y, title, 25, True, w - 28)
        for i, value in enumerate(lines):
            self.text(x + 15, title_y + 35 + 28 * i, value, 21, limit=w - 28)

    def strip(self, x, y, w, h, items, fill=WHITE):
        self.rect(x, y, w, h, fill, BORDER)
        for i, (name, sub) in enumerate(items):
            start = x + i * w // len(items)
            width = x + (i + 1) * w // len(items) - start
            if i:
                self.line([(start, y + 12), (start, y + h - 12)], BORDER, 1)
            self.text(start + 14, y + h / 2 - 16, name, 24, True, width - 24)
            self.text(start + 14, y + h / 2 + 18, sub, 20, limit=width - 24)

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
                    emphasis,
                    w - 22,
                )
                left += w
            self.line([(left, y), (left, y + h)], BORDER, 1)
            self.line([(x, y), (left, y)], BORDER, 1)
            y += h
        self.line([(x, y), (left, y)], BORDER, 1)

    def device_grid(self, x, y, widths, headers, rows, header_height, row_height, focus=1):
        """One family label spans all its equipment rows, including product-specific targets."""
        family_width, *columns = widths
        groups = [(family, sum(1 for _ in group)) for family, group in groupby(rows, key=lambda row: row[0])]
        self.grid(
            x,
            y,
            [family_width],
            headers[:1],
            [(name,) for name, _ in groups],
            [header_height] + [count * row_height for _, count in groups],
        )
        self.grid(
            x + family_width,
            y,
            columns,
            headers[1:],
            [row[1:] for row in rows],
            [header_height] + [row_height] * len(rows),
            focus - 1,
        )

    def footer(self, y, caption):
        self.line([(44, y), (self.width - 44, y)], BORDER, 1)
        self.text(44, y + 29, caption, 21, limit=self.width - 88)

    def hardware_key(self):
        """Keep the platform list readable at the same scale as the process labels."""
        y = self.image.height // S - 10
        rows = [
            ([290, 380, 380, 505], [CPU, "  ·  ".join(ROCKCHIP), SOPHON, ASCEND_B]),
            ([226, 282, 459, 588], [ASCEND_P + " 系列", ASCEND_P1, ATLAS_V, ATLAS_DUO]),
            ([1100, 455], ["NVIDIA GPU    " + "  ·  ".join(RTX), JETSON]),
            ([690, 865], [X5, "海思   ·   " + "   /   ".join(HISI)]),
            ([1040, 515], ["AMD GPU   ·   " + RYZEN + "   ·   " + RADEON, AMD_NPU]),
        ]
        height = 50 * len(rows)
        self.image = self.image.crop((0, 0, self.width * S, (y + height + 34) * S))
        self.draw = ImageDraw.Draw(self.image)
        self.rect(0, y, self.width, height + 34, PAPER)
        self.rect(44, y, self.width - 88, height, WHITE, BORDER)
        self.rect(44, y, 157, height, HEAD, BORDER)
        self.rect(44, y, 5, height, BLUE)
        self.text(122, y + height // 2 - 22, "EasyAIoT", 22, True, 141, "center")
        self.text(122, y + height // 2 + 22, "推理平台", 23, True, 141, "center")
        for row_index, (widths, items) in enumerate(rows):
            offset = 25 + 50 * row_index
            if row_index:
                self.line([(201, y + offset - 25), (self.width - 44, y + offset - 25)], BORDER, 1)
            if items[0] == ASCEND_P + " 系列":
                self.rect(201, y + offset - 24, widths[0], 48, HEAD)
            x = 201
            for i, (width, label) in enumerate(zip(widths, items)):
                if i:
                    self.line([(x, y + offset - 16), (x, y + offset + 16)], BORDER, 1)
                self.text(x + width / 2, y + offset, label, 21, True, width - 18, "center")
                x += width

    def save(self, filename, *, integrated=False):
        if not integrated:
            self.hardware_key()
        content = " ".join(self.labels)
        required = [
            CPU,
            *ROCKCHIP,
            X5,
            *HISI,
            "AMD GPU",
            RYZEN,
            RADEON,
            AMD_NPU,
            "BM1684",
            "BM1688",
            "CV186X",
            "昇腾 310B",
            "310B1",
            "310B4",
            ASCEND_P,
            ASCEND_P1,
            ATLAS_V,
            ATLAS_DUO,
            "NVIDIA GPU",
            *RTX,
            JETSON,
        ]
        missing = [name for name in required if name not in content]
        if missing:
            raise ValueError(f"{filename} missing devices: {missing}")

        path = OUT / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix == ".jpg":
            self.image.save(path, quality=94, subsampling=0, optimize=True)
        else:
            self.image.save(path, optimize=True)


CPU = "通用 x86/ARM 处理器"
ROCKCHIP = ("RK3568", "RK3576", "RK3588")
X5 = "地瓜机器人 RDK X5（Sunrise 5）"
HISI = ("Hi3519DV500", "Hi3516DV500")
RYZEN = "Ryzen AI Max+ 395 / Max 395 / Max 385"
RADEON = "Radeon 8060S / 8050S"
AMD_NPU = "AMD Ryzen AI NPU（XDNA2）"
SOPHON = "BM1684  ·  BM1688（CV186X）"
ASCEND_B = "昇腾 310B（310B1 / 310B4）"
ASCEND_P = "昇腾 310P"
ASCEND_P1 = "Ascend310P1"
ATLAS_V = "Atlas 300V · Ascend310P4"
ATLAS_DUO = "Atlas 300I DUO · 双 Ascend310P3"
RTX = ("RTX 2080 Ti", "RTX 3090", "RTX 4090 D", "RTX 5060 Ti")
JETSON = "NVIDIA Jetson AGX Orin"

# The same family/product order is used for execution, export and deployment.
# Family, device, VIDEO target, binary directory, registered model, execution path.

CHIPS = [
    ("通用主机", CPU, "generic", "RUNTIME", "ONNX / OpenVINO", "CPU · ONNX Runtime"),
    ("瑞芯微", ROCKCHIP[0], "rk3568", "RUNTIME-RK3568", ".rknn", "MPP → RGA → 单核 NPU"),
    ("瑞芯微", ROCKCHIP[1], "rk3576", "RUNTIME-RK3576", ".rknn", "MPP → RGA → 双核 NPU"),
    ("瑞芯微", ROCKCHIP[2], "rk3588", "RUNTIME-RK3588", ".rknn", "MPP → RGA → 三核 NPU"),
    ("地瓜机器人", X5, "sunrise5", "RUNTIME-SUNRISE5", ".bin", "VPU → NV12 → BPU · libdnn"),
    ("算能", "BM1684", "bm1684", "RUNTIME-BM1684", ".bmodel", "VPU → BMCV → BMRuntime"),
    ("算能", "BM1688（CV186X）", "bm1688", "RUNTIME-BM1688", ".bmodel", "VPSS / BMCV → 双核 TPU"),
    ("昇腾 310B", "310B1 / 310B4", "ascend310b", "RUNTIME-ASCEND-310B", ".om", "DVPP → VPC → AscendCL"),
    (ASCEND_P, ASCEND_P1, "ascend310p", "RUNTIME-ASCEND-310P", ".om", "按 Ascend310P1 编译 OM"),
    (ASCEND_P, ATLAS_V, "ascend300v", "RUNTIME-ASCEND-310P", ".om", "复用 310P 模块 · 独立 OM"),
    (ASCEND_P, ATLAS_DUO, "ascend300iduo", "RUNTIME-ASCEND-300I-DUO", ".om", "按视频流轮询 device_id 0 / 1"),
    *(("海思", name, name.lower(), "RUNTIME-" + name.upper(), ".om", "MPP → VPSS → SVP ACL") for name in HISI),
    *(("NVIDIA GPU", name, "nvidia", "RUNTIME-NVIDIA", ".engine", "NVDEC → CUDA → TensorRT") for name in RTX),
    ("NVIDIA Jetson", JETSON, "nvidia", "RUNTIME-NVIDIA", ".engine", "NVMM → VIC → EGL"),
    ("AMD GPU", RADEON, "amd", "RUNTIME-AMD-GPU", ".onnx", "VAAPI → HIP → MIGraphX"),
    ("AMD NPU", AMD_NPU, "amd-npu", "RUNTIME-AMD-NPU", ".onnx", "VAAPI → HIP → VitisAI"),
]


# Device labels and VIDEO targets remain identical across the export and deployment views.
ASCEND_ROWS = [row for row in CHIPS if row[0] in ("昇腾 310B", ASCEND_P)]


def platform():
    runtime_rows = [
        ("通用主机", CPU, "ONNX Runtime", "RUNTIME", ".onnx · CPU / CUDA"),
        (
            "瑞芯微",
            " / ".join(ROCKCHIP),
            "MPP / RGA / RKNN",
            "RUNTIME-RK3568 / RK3576 / RK3588",
            ".rknn · 按板型编译",
        ),
        ("地瓜机器人", X5, "VPU / BPU / libdnn", "RUNTIME-SUNRISE5", ".bin · NV12 输入"),
        (
            "算能",
            SOPHON,
            "VPU / BMCV / BMRuntime",
            "RUNTIME-BM1684 / RUNTIME-BM1688",
            ".bmodel · 按芯片编译",
        ),
        ("昇腾 310B", "310B1 / 310B4", "DVPP / AscendCL", "RUNTIME-ASCEND-310B", ".om · 按 SoC 编译"),
        (ASCEND_P, ASCEND_P1, "DVPP / AscendCL", "RUNTIME-ASCEND-310P", ".om · ascend310p"),
        (ASCEND_P, ATLAS_V, "DVPP / AscendCL", "RUNTIME-ASCEND-310P", ".om · ascend300v"),
        (ASCEND_P, ATLAS_DUO, "双芯片按视频流轮询", "RUNTIME-ASCEND-300I-DUO", ".om · ascend300iduo"),
        *(("海思", name, "MPP / VPSS / SVP ACL", "RUNTIME-" + name.upper(), ".om · 按型号编译") for name in HISI),
        (
            "NVIDIA GPU",
            " / ".join(RTX),
            "NVDEC / CUDA / TensorRT",
            "RUNTIME-NVIDIA",
            ".engine · 目标机构建",
        ),
        ("NVIDIA Jetson", JETSON, "NVMM / VIC / EGL / CUDA", "RUNTIME-NVIDIA", ".engine · 盒端构建"),
        ("AMD GPU", RYZEN + " · " + RADEON, "VAAPI / HIP / MIGraphX", "RUNTIME-AMD-GPU", ".onnx · GPU 推理"),
        ("AMD NPU", AMD_NPU, "VAAPI / HIP / VitisAI", "RUNTIME-AMD-NPU", ".onnx · 静态输入"),
    ]
    row_height = 36
    edge_bottom = 1208 + 40 + row_height * len(runtime_rows) + 26
    c = Diagram(edge_bottom + 278, "EasyAIoT 总体架构", "设备按芯片选择运行时和模型。算力服务器可由中心调度，边缘盒子可在现场独立运行。", 1960)
    c.legend()
    c.rect(44, 150, 1420, 126, WHITE, BORDER)
    c.text(64, 177, "客户端与业务应用", 25, True)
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
    c.text(461, 300, "平台 API", 20)
    c.rect(44, 325, 1420, 558, BODY, BORDER)
    c.text(66, 355, "平台控制面", 27, True)
    c.rect(65, 383, 1378, 50, HEAD, BORDER)
    c.text(80, 408, "DEVICE / iot-gateway", 23, True)
    c.text(1426, 408, "API 接入、身份认证与系统管理", 21, align="right")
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
    c.text(388, 520, "调度", 19, align="center")
    c.arrow([(729, 542), (790, 542)])
    c.text(760, 520, "模型", 19, align="center")
    c.arrow([(575, 594), (575, 623), (1287, 623), (1287, 594)])
    c.text(922, 608, "编排后处理任务", 19, align="center")
    c.rect(65, 640, 1378, 143, WHITE, BORDER)
    c.text(80, 667, "MODEL-CONVERTER  模型转换与导出", 24, True)
    c.text(1425, 667, "AI 按型号登记产物，VIDEO 按目标取用。AMD GPU 与 NPU 均使用 ONNX", 20, align="right")
    converters = [
        ("瑞芯微", "RKNN Toolkit2 · .rknn"),
        ("算能", "TPU-MLIR · .bmodel"),
        ("昇腾 310B / 310P", "CANN / ATC · .om"),
        ("NVIDIA / Jetson", "TensorRT · .engine"),
        ("地瓜 RDK X5", "hb_mapper · .bin"),
        ("海思", "SVP ATC · .om"),
        ("通用处理器", "ONNX / OpenVINO IR"),
    ]
    for i, (name, model) in enumerate(converters):
        x = 65 + i * 1378 // len(converters)
        width = 65 + (i + 1) * 1378 // len(converters) - x
        c.rect(x, 690, width - 1, 39, HEAD)
        c.text(x + 9, 710, name, 21, True, width - 18)
        c.text(x + 9, 755, model, 19, limit=width - 14)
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
            c.text(1506, top + 30, title, 20, True, 165)
            for j, line in enumerate(lines):
                c.text(1683, top + 27 + j * 28, line, 19, limit=224)
            if i:
                c.line([(1506, top), (1899, top)], BORDER, 1)
    for x, upstream, title, detail in [
        (210, False, "任务、模型与配置下发", "中心统一调度算力服务器"),
        (655, True, "推理结果与告警回传", "独立盒子本地运行，按需上报"),
        (1100, True, "视频与设备数据", "媒体流 → SRS    遥测 → EMQX"),
    ]:
        platform_edge = [(x, 883), (x, 987)]
        c.arrow(platform_edge[::-1] if upstream else platform_edge, dashed=upstream)
        c.text(x + 24, 917, title, 24, True, 330)
        c.text(x + 24, 954, detail, 20, limit=330)
    c.rect(44, 987, 1872, edge_bottom - 987, BODY, BORDER)
    c.text(65, 1017, "边缘执行与设备接入", 27, True)
    for i, node in enumerate(
        [
            ("SENTINEL", "节点能力探测、工作负载部署与启停"),
            ("RTC", "消费级摄像头桥接  ·  go2rtc / P2P 转 RTSP"),
            ("EDGE", "工业采集  ·  Modbus / OPC UA / MQTT"),
        ]
    ):
        c.node(65 + 615 * i, 1049, 600, 90, *node)
    c.panel(65, 1157, 1830, edge_bottom - 1180, "RUNTIME  原生视频执行", "每台设备只安装与本机芯片匹配的模块和模型")
    c.device_grid(
        66,
        1208,
        [171, 630, 322, 422, 283],
        ["芯片系列", "执行设备 / SoC", "推理后端", "运行时模块", "模型与约束"],
        runtime_rows,
        40,
        row_height,
        focus=0,
    )
    c.arrow([(341, edge_bottom + 51), (341, edge_bottom)], dashed=True)
    c.text(360, edge_bottom + 26, "现场视频与设备数据", 20)
    c.panel(44, edge_bottom + 51, 1872, 131, "现场设备与外部系统")
    c.strip(
        45,
        edge_bottom + 102,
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
        edge_bottom + 205,
        "部署形态      edge  单机分析       /       mini  站点管理       /       standard  中心调度       /       full  完整业务与外部联动",
    )
    c.save("easyaiot-platform-architecture.png", integrated=True)


def delivery():
    c = Diagram(1326, "多芯片模型交付架构", "从一次导出到按目标登记权重，再由 VIDEO 匹配执行节点")
    c.panel(44, 151, 398, 1072, "平台导出入口")
    c.panel(488, 151, 775, 1072, "模型工具链与交付格式")
    c.panel(1309, 151, 447, 1072, "产物登记与任务部署")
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
    c.text(258, 652, "进度与错误", 20)
    c.node(62, 710, 362, 143, "导出记录", "查看任务状态与失败原因", "按记录下载已生成的模型")
    c.arrow([(424, 508), (488, 508)])
    c.text(508, 233, "MODEL-CONVERTER 与 AI 导出", 29, True)
    c.text(508, 278, "瑞芯微按板型做 INT8 校准，BM1688 按单核目标编译。", 22)
    c.device_grid(
        506,
        313,
        [140, 338, 159, 104],
        ["芯片系列", "产品 / 编译目标", "工具链", "产物"],
        [
            ("瑞芯微", " / ".join(ROCKCHIP), "RKNN Toolkit2", ".rknn"),
            ("地瓜机器人", X5, "hb_mapper", ".bin"),
            ("算能", "BM1684", "TPU-MLIR", ".bmodel"),
            ("算能", "BM1688（CV186X）", "TPU-MLIR", ".bmodel"),
            *((family, device, "CANN / ATC", suffix) for family, device, _, _, suffix, _ in ASCEND_ROWS),
            *(("海思", name, "SVP ATC", ".om") for name in HISI),
            *(("NVIDIA GPU", name, "TensorRT", ".engine") for name in RTX),
            ("Jetson", JETSON, "TensorRT", ".engine"),
            ("AMD GPU", RADEON, "ONNX", ".onnx"),
            ("AMD NPU", AMD_NPU, "ONNX", ".onnx"),
            ("通用主机", CPU, "ONNX", ".onnx"),
            ("通用主机", CPU, "OpenVINO", "IR 包"),
        ],
        49,
        44,
    )
    c.arrow([(1263, 296), (1309, 296)])
    c.node(
        1327, 223, 411, 145, "AI 模型与导出记录", "以原模型和芯片目标登记产物", "保存文件位置、类别与模型版本"
    )
    c.arrow([(1562, 368), (1562, 460)])
    c.text(1577, 413, "读取目标产物", 21)
    c.node(1327, 460, 411, 145, "VIDEO 算法任务", "按运行时目标解析权重与类别", "检查节点能力和产物是否可用")
    c.arrow([(1562, 605), (1562, 710)])
    c.text(1577, 656, "任务配置与权重", 21)
    c.node(
        1327, 710, 411, 143, "目标节点 RUNTIME", "加载匹配芯片的模型并启动推理", "结果、心跳和告警回传平台"
    )
    c.node(
        62, 898, 362, 138, "INT8 校准", "RDK X5 与海思使用现场样本校准", "为每个目标 SoC 单独生成模型"
    )
    c.node(
        62, 1054, 362, 140, "TensorRT 引擎", "按 GPU 和 TensorRT 版本匹配", "可在目标节点构建并登记引擎"
    )
    c.node(1327, 898, 411, 138, "amd  ·  Radeon GPU", RYZEN, "ONNX Runtime 加载 MIGraphX EP")
    c.node(1327, 1054, 411, 140, "amd-npu  ·  Ryzen AI NPU", "VitisAI EP 加载静态 ONNX", "首次编译后缓存结果")
    c.footer(
        1249,
        "昇腾 310P 系列按设备分别登记 OM。Ascend310P1 对应 ascend310p，Atlas 300V 对应 ascend300v，Atlas 300I DUO 对应 ascend300iduo。",
    )
    c.save("easyaiot-model-delivery-architecture.png", integrated=True)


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
    c.text(273, 377, "按运行时目标选择下方对应行", 21)
    c.device_grid(
        44,
        412,
        [161, 352, 208, 368, 228, 395],
        ["芯片系列", "执行设备 / SoC", "VIDEO 目标", "运行时目录", "权重格式", "硬件路径与约束"],
        CHIPS,
        53,
        54,
        focus=2,
    )
    c.footer(
        table_bottom + 32,
        "Atlas 300V 复用 310P 模块，300I DUO 使用独立模块。海思按 SoC 匹配 OM。NVIDIA 在目标机构建引擎。AMD GPU 覆盖 " + RYZEN + "。",
    )
    c.save("easyaiot-runtime-architecture.png", integrated=True)


# Each stage describes its input processing and the buffer passed to the next stage.
def pipeline(filename, title, subtitle, badge, device, stages, variants, model, output, *, note=""):
    c = Diagram(830 + (65 if note else 0), title, subtitle, hardware=badge)
    c.rect(371, 158, 1058, 336, BODY, BORDER, 12)
    c.text(48, 191, "主机 CPU  ·  视频接入", 25, True, 305)
    c.text(391, 191, device, 25, True, 1010)
    c.text(1441, 191, "主机 CPU  ·  检测后处理", 25, True, 326)
    fills = [BODY, HEAD, HEAD, MODEL_FILL, BODY]
    if len(stages) != 5:
        raise ValueError("The inference pipeline expects five stages")
    for i, (name, action, first, second, result) in enumerate(stages):
        x = 48 + i * 348
        c.rect(x, 230, 310, 236, WHITE, BORDER, 10)
        c.rect(x + 13, 243, 284, 62, fills[i], radius=6)
        c.text(x + 155, 274, name, 28, True, 276, "center")
        c.text(x + 19, 334, action, 23, True, 275)
        c.text(x + 19, 370, first, 20, limit=275)
        c.text(x + 19, 400, second, 20, limit=275)
        c.line([(x + 18, 421), (x + 292, 421)], BORDER, 1)
        c.text(x + 19, 442, result, 20, True, 275)
        if i:
            c.arrow([(x - 36, 347), (x - 2, 347)])
    c.arrow([(1147, 545), (1147, 470)], PURPLE, True)
    c.arrow([(1595, 470), (1595, 545)], BLUE)
    if callable(variants):
        variants(c)
    else:
        variant_columns(c, variants)
    for x, (name, *lines), fill, stroke in [
        (1092, model, MODEL_FILL, "#CDBDE4"),
        (1440, output, WHITE, BORDER),
    ]:
        c.rect(x, 545, 310, 239, fill, stroke, 10)
        c.text(x + 20, 586, name, 25, True, 273)
        for i, value in enumerate(lines):
            c.text(x + 20, 636 + i * 36, value, 20, limit=273)
    if note:
        c.footer(806, note)
    c.save(filename)


def variant_columns(c, variants):
    c.rect(48, 545, 1006, 239, WHITE, BORDER, 10)
    for i, (name, *lines) in enumerate(variants):
        x = 48 + 1006 * i // len(variants)
        width = 1006 // len(variants)
        if i:
            c.line([(x, 565), (x, 765)], BORDER)
        c.text(x + 21, 586, name, 24, True, width - 38)
        for j, value in enumerate(lines):
            c.text(x + 21, 636 + j * 36, value, 21, limit=width - 36)


def ascend_devices(c):
    details = {
        "ascend310b": "VDEC 通道 0–127",
        "ascend310p": "VDEC 通道 0–255",
        "ascend300v": "复用 310P 模块，独立 OM",
        "ascend300iduo": "默认按路轮询 device_id 0 / 1",
    }
    c.device_grid(
        48,
        545,
        [145, 336, 220, 305],
        ["芯片系列", "设备 / SoC", "VIDEO 目标", "部署与解码通道"],
        [(family, device, target, details[target]) for family, device, target, *_ in ASCEND_ROWS],
        47,
        48,
    )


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
        "BM1684 / BM1688（CV186X）边缘 AI 推理架构",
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
                "BM1688（CV186X） · 双核 TPU",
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
        "昇腾 310B 与 310P 系列视频推理架构",
        "昇腾 310P 系列涵盖 Ascend310P1、Atlas 300V（Ascend310P4）和 Atlas 300I DUO（双 Ascend310P3）。每路视频由独立进程处理。",
        "CANN / ATC",
        "昇腾设备侧硬件通路   ·   Atlas 300I DUO 每个进程绑定一颗芯片",
        [
            ("FFmpeg", "RTSP 或本地视频", "解复用 H.264 / H.265", "处理 Annex B 码流", "压缩视频包"),
            ("DVPP VDEC", "视频硬件解码", "提交压缩帧并管理通道", "自动模式支持软解回退", "NV12 视频帧"),
            ("DVPP VPC", "设备侧预处理", "等比缩放与填充", "按对齐要求写入缓冲", "NV12 模型输入"),
            ("AscendCL", "NPU 异步推理", "AIPP 转色与归一化", "复用输入与输出缓冲", "FP32 输出张量"),
            ("YOLO + NMS", "检测后处理", "按置信度筛选检测框", "去除填充并还原坐标", "原图坐标检测框"),
        ],
        ascend_devices,
        ("离线模型转换", "ONNX → ATC → .om", "按目标 SoC 编译", "内嵌静态 AIPP", "按产品目标登记权重"),
        ("HTTP 接口", "/health  ·  /metrics", "任务心跳与告警", "通过 HTTP 上报 VIDEO", "盒端可查询运行状态"),
    )
    pipeline(
        "sunrise5/sunrise5-architecture.png",
        "地瓜机器人 RDK X5 视频推理架构",
        "RUNTIME-SUNRISE5    ·    VIDEO 目标 sunrise5    ·    Sunrise 5 在现场完成解码、检测与视频编码",
        "Sunrise 5",
        "RDK X5  ·  VPU 硬件解码，CPU 运行 OpenCV 预处理，BPU 执行检测模型",
        [
            ("FFmpeg", "接入 RTSP 视频", "解复用 H.264 / H.265", "整理 Annex B 码流", "压缩视频包"),
            ("VPU 解码", "硬件视频解码", "分配解码缓冲区", "按行跨度读取图像", "NV12 视频帧"),
            ("OpenCV", "等比缩放与填充", "将 NV12 转为 BGR", "缩放后重排为 NV12", "方形 NV12 输入"),
            ("BPU", "加载 X5 的 .bin", "libdnn 执行推理", "输出三组分类与回归头", "6 个 NHWC 张量"),
            ("YOLO + NMS", "解析多尺度检测头", "解码边框并过滤重叠框", "还原原图坐标", "检测框与类别"),
        ],
        [
            ("模型转换", "静态 ONNX 检测图", "提供校准图片", "hb_mapper 编译", "目标架构 bayes-e"),
            ("现场部署", "运行时与模型部署在 X5", "加载类别文件", "检查 VPU 与 BPU", "用空帧验证模型"),
            ("带框视频", "叠加检测结果", "VPU 硬编 H.264", "封装为 FLV", "经 RTMP 推流"),
        ],
        ("INT8 模型", "按 sunrise5 登记 .bin", "单输入 NV12", "边长为 32 的倍数", "三尺度分类与框回归"),
        ("告警与观测", "HTTP 告警与心跳", "JPEG 抓拍取证", "/health 健康检查", "按需开启视频推流"),
    )
    pipeline(
        "hisi/hisi-architecture.png",
        "海思 Hi3519DV500 / Hi3516DV500 视频推理架构",
        "RUNTIME-HI3519DV500  /  RUNTIME-HI3516DV500    ·    共用 SVP ATC 工具链，按目标 SoC 分别生成 OM",
        "海思 SVP",
        "海思 MPP  ·  VPSS 通道 1 供推理，通道 0 供编码",
        [
            ("FFmpeg", "接入 RTSP 视频", "解复用 H.264 / H.265", "送入 MPP 解码通道", "压缩视频包"),
            ("MPP VDEC", "硬件视频解码", "绑定 VPSS 处理组", "传递解码帧", "YUV 视频帧"),
            ("VPSS", "通道 1 等比缩放", "居中填充至 640 × 640", "模型内置 AIPP 转色", "NV12 模型输入"),
            ("SVP ACL", "加载目标芯片 OM", "在 SVP NPU 上推理", "按任务设置置信度阈值", "检测输出张量"),
            ("检测后处理", "解析类别与检测框", "按类别执行 NMS", "坐标映射回原图", "检测结果与告警"),
        ],
        [
            (name, "VIDEO 目标 " + name.lower(), "RUNTIME-" + name.upper(), "按 " + name + " 编译", "加载本型号的 SVP 模型")
            for name in HISI
        ],
        ("SVP INT8 模型", "ONNX → SVP ATC → .om", "使用校准图片量化", "YUV420SP 输入", "AIPP 转色与归一化"),
        ("推流与告警", "VPSS 通道 0 叠加框", "MPP VENC 编码 H.264", "RTMP 视频推流", "HTTP / MQTT 告警"),
    )
    pipeline(
        "amd/amd-architecture.png",
        "AMD Radeon GPU 与 Ryzen AI NPU 视频推理架构",
        "RUNTIME-AMD-GPU  /  RUNTIME-AMD-NPU    ·    " + RYZEN + "    ·    " + RADEON,
        "AMD Ryzen AI",
        "AMD  ·  VAAPI 解码，HIP 预处理，按任务选择 GPU 或 NPU 推理",
        [
            ("RTSP 视频", "接入摄像机视频", "解复用压缩码流", "送入硬件解码器", "压缩视频包"),
            ("VAAPI", "硬件视频解码", "保留 VAAPI 硬件帧", "交给 GPU 预处理", "NV12 视频帧"),
            ("HIP", "GPU 预处理", "等比缩放与填充", "转换为模型输入布局", "ONNX 输入张量"),
            ("ONNX Runtime", "选择执行后端", "GPU 使用 MIGraphX EP", "NPU 使用 VitisAI EP", "检测输出张量"),
            ("YOLO + NMS", "CPU 解析检测框", "过滤重叠目标", "还原原画面坐标", "检测框与类别"),
        ],
        [
            ("AMD GPU  ·  amd", "RUNTIME-AMD-GPU", RADEON, "MIGraphX 在 GPU 上推理", "推理与硬件编码串行执行"),
            ("AMD Ryzen AI NPU  ·  amd-npu", "RUNTIME-AMD-NPU", "XDNA2  ·  VitisAI EP", "首次编译后缓存模型", "核显保留视频处理任务"),
        ],
        ("ONNX 模型", "按任务选择运行时", "NPU 要求静态输入", "输入维度 [1, 3, H, W]", "类别文件与模型配套"),
        ("视频与告警", "叠加检测框", "VAAPI 硬编 H.264", "RTMP 推流与告警", "/health 检查推理后端"),
    )
    pipeline(
        "nvidia/nvidia-architecture.png",
        "NVIDIA GPU 与 Jetson AGX Orin 推理架构",
        "RUNTIME-NVIDIA    ·    " + " / ".join(RTX) + "    ·    " + JETSON,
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
        note="Jetson Orin Nano（JetPack 5.x）可单独启用 gpu_pipeline，使用节点本地 TensorRT 引擎。该管线独立于 RUNTIME-NVIDIA。",
    )


def technology():
    c = Diagram(1157, "EasyAIoT 技术架构", "六种主要语言按职责分工，芯片适配集中在 C++ 视频执行层")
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
                ("RUNTIME", "x86/ARM 处理器 · ONNX Runtime"),
                ("芯片专用运行时", "按目标芯片分别构建"),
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
            c.text(x + 16, top + 30, module, 21, True, 219)
            c.text(x + 234, top + 30, duty, 20, limit=316)
    c.panel(44, 666, 1712, 256, "专用运行时的硬件分工", "按设备侧 SDK 选择推理后端")
    c.strip(
        45,
        717,
        1710,
        102,
        [
            ("瑞芯微", "MPP → RGA → RKNN"),
            ("算能", "VPU → BMCV → BMRuntime"),
            ("昇腾 310B / 310P", "DVPP → VPC → AscendCL"),
            ("NVIDIA GPU", "NVDEC → CUDA → TensorRT"),
            ("NVIDIA Jetson", "NVMM → VIC → EGL → CUDA"),
        ],
    )
    c.strip(
        45,
        819,
        1710,
        102,
        [
            ("地瓜 RDK X5", "VPU → NV12 → BPU"),
            ("海思 " + " / ".join(HISI), "MPP → VPSS → SVP ACL"),
            ("AMD GPU", "VAAPI → HIP → MIGraphX"),
            ("AMD Ryzen AI NPU", "VAAPI → HIP → VitisAI"),
        ],
    )
    c.panel(44, 946, 1712, 155, "交付、开发与运维")
    c.strip(
        45,
        997,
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
    c = Diagram(1365, "云边部署与任务调度", "按芯片选择运行时与模型，按现场需要决定由中心还是本机管理任务")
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
    c.panel(44, 372, 1712, 383, "任务由谁管理", "同一平台可同时接入算力服务器和独立盒子")
    c.node(62, 438, 705, 133, "中心调度  ·  standard / full",
           "WEB 创建任务，VIDEO 选择模型和执行节点",
           "iot-node 调用节点 Agent，管理任务启停")
    c.node(1033, 438, 705, 133, "算力服务器  ·  例如 NVIDIA GPU",
           "SENTINEL 上报资源，按调度指令启动 RUNTIME",
           "专用模块和匹配的 TensorRT 引擎需提前就绪")
    c.text(900, 458, "配置与启停", 20, align="center")
    c.arrow([(786, 481), (1014, 481)])
    c.text(900, 516, "能力、心跳与告警", 20, align="center")
    c.arrow([(1014, 539), (786, 539)], dashed=True)
    c.node(62, 597, 705, 133, "中心按需接收上报",
           "VIDEO 按 task_id 更新已有任务的心跳",
           "告警按模块配置走 HTTP 或 MQTT")
    c.node(1033, 597, 705, 133, "边缘独立运行  ·  例如 RK3588、RDK X5 或 Jetson",
           "在盒子上配置摄像头与模型，由本地服务启停任务",
           "只装对应的 RUNTIME 即可在现场推理")
    c.text(900, 641, "按需上报", 20, align="center")
    c.arrow([(1014, 673), (786, 673)], dashed=True)
    c.panel(44, 779, 1712, 169, "昇腾 310P 系列的任务分配", "VIDEO 先选设备目标，再匹配 OM 权重")
    details = {
        "ascend310p": "按 Ascend310P1 编译 OM。",
        "ascend300v": "复用 310P 模块，按 Ascend310P4 编译 OM。",
        "ascend300iduo": "视频流轮询 device_id 0 / 1，每个进程绑定一颗芯片。",
    }
    devices = [row for row in ASCEND_ROWS if row[0] == ASCEND_P]
    for i, (_, device, target, module, _, _) in enumerate(devices):
        c.node(57 + 566 * i, 839, 552, 98, device, f"{target}  ·  {module}", details[target])
    c.panel(44, 969, 1712, 169, "边缘节点的模型选择", "按 VIDEO 目标匹配运行时和模型文件")
    c.node(57, 1029, 552, 98, "RDK X5  ·  sunrise5", "RUNTIME-SUNRISE5 加载 X5 的 .bin", "模型使用 NV12 输入，推理由 BPU 执行")
    c.node(623, 1029, 552, 98, "海思  ·  " + " / ".join(HISI), "hi3519dv500 与 hi3516dv500 分别部署", "按目标 SoC 选用对应的 SVP .om")
    c.node(1189, 1029, 552, 98, "AMD  ·  GPU 与 NPU", "amd 加载 ONNX，使用 MIGraphX EP", "amd-npu 使用 VitisAI EP，首次编译后缓存")
    c.panel(44, 1159, 1712, 111, "存储边界")
    c.text(
        63,
        1237,
        "录像和抓拍可写入本地目录或共享 NFS。平台对象存储保存模型产物与归档文件，站点可按需独立规划存储节点。",
        22,
    )
    c.footer(
        1297,
        "自动调度使用通用 RUNTIME，GPU 优先影响节点选择。远程使用芯片专用运行时，请选择指定节点和对应芯片。",
    )
    c.save("easyaiot-edge-deployment-architecture.png")


def topology():
    c = Diagram(978, "云边端协同架构", "中心调度、本地独立执行与站点 VIDEO 编排可按现场需要组合")
    c.legend()
    c.panel(44, 152, 1712, 178, "中心平台", "独立盒子可自行运行，按需接入中心")
    c.panel(44, 426, 1712, 309, "现场执行", "视频解码、预处理和推理在任务所在节点完成")
    c.panel(44, 809, 1712, 115, "现场视频源")
    for i, (center, down, up, edge, example, source) in enumerate(
        [
            (
                ("集群管理  ·  standard / full", "WEB / VIDEO / iot-node", "选择算力节点和调度策略"),
                "部署与启停",
                "就绪与心跳",
                ("中心调度的算力节点", "SENTINEL 接收任务并拉起 RUNTIME", "按任务目标校验模块、模型和驱动"),
                ("通用主机与 GPU 服务器", "通用任务可自动调度，专用运行时指定节点"),
                ("摄像机 / NVR", "RTSP、ONVIF 或 GB28181"),
            ),
            (
                ("可选的中心服务", "VIDEO 接收已有任务的 HTTP 心跳", "按模块配置 HTTP 或 MQTT 告警"),
                None,
                "按需上报心跳与告警",
                ("独立边缘盒子", "本机配置视频流和模型，本地服务启停任务", "只需对应的 RUNTIME 即可独立推理"),
                ("现场推理设备", "RK3568 / RK3576 / RK3588、RDK X5 或 Jetson"),
                ("门店与园区摄像机", "本地持续检测，按需回传结果"),
            ),
            (
                ("中心业务服务  ·  standard / full", "VIDEO / DEVICE", "集中查询站点状态与业务告警"),
                "业务配置",
                "告警与状态",
                ("本机编排的站点一体机", "在站点 WEB 创建任务", "本机 VIDEO 启动芯片专用运行时"),
                ("本机专用推理设备", "海思按型号加载 OM，AMD GPU 与 NPU 加载 ONNX"),
                ("工业与移动摄像机", "靠近视频源完成检测与抓拍"),
            ),
        ]
    ):
        x = 62 + i * 566
        c.node(x, 215, 542, 101, *center)
        if down:
            c.arrow([(x + 80, 330), (x + 80, 426)])
            c.text(x + 96, 378, down, 21, True)
        c.arrow([(x + 462, 426), (x + 462, 330)], dashed=True)
        c.text(x + 446, 378, up, 21, True, align="right")
        c.node(x, 493, 542, 118, *edge)
        c.arrow([(x + 271, 611), (x + 271, 636)])
        c.node(x, 636, 542, 82, *example)
        c.arrow([(x + 130, 809), (x + 130, 735)], dashed=True)
        c.text(x + 148, 773, "现场视频", 20)
        c.text(x + 9, 891, source[0] + "  ·  " + source[1], 20, limit=532)
        if i:
            c.line([(x - 12, 867), (x - 12, 914)], BORDER, 1)
    c.save("iframe5.png")


def workflow(c, y, nodes, gap=56):
    """Fit a directed workflow inside a full-width group."""
    width = (1676 - gap * (len(nodes) - 1)) // len(nodes)
    for i, node in enumerate(nodes):
        x = 62 + i * (width + gap)
        c.node(x, y, width, 110, *node)
        if i:
            c.arrow([(x - gap, y + 55), (x, y + 55)])


def evidence():
    c = Diagram(816, "云边端告警与取证联动", "用设备、任务和时间关联告警记录、现场抓拍与录像片段")
    c.panel(44, 151, 1712, 203, "告警事件链路", "适用于部署 DEVICE 事件服务的站点")
    workflow(
        c,
        222,
        [
            ("RUNTIME", "实时、抓拍或巡检检测", "携带任务、设备和证据引用"),
            ("MQTT / EMQX", "接收算法事件", "消费与过滤按任务配置"),
            ("iot-sink", "告警归档与数据库索引", "处理研判结果与证据关联"),
            ("WEB / 通知", "告警查询、值守和后续处置", "iot-message 按配置下发通知"),
        ],
    )
    c.panel(44, 377, 838, 139, "按任务启用的研判", "standard / full")
    c.panel(918, 377, 838, 139, "对外业务流转", "full 按业务配置启用")
    c.text(62, 454, "POST 订阅推理事件，按场景规则过滤或生成业务告警。", 22)
    c.text(62, 490, "研判结果通过事件通道返回 iot-sink。", 21)
    c.text(936, 454, "TRANSFORM 按场景配置接收业务事件，投递到 MES / ERP / WMS。", 22)
    c.text(936, 490, "交付记录用于追踪投递结果。", 21)
    c.panel(44, 540, 1712, 195, "媒体取证链路", "按设备与时间定位原始证据")
    workflow(
        c,
        606,
        [
            ("现场视频与抓拍", "SRS DVR 或 RUNTIME 抓拍", "可按录像策略在节点保留"),
            ("媒体文件", "本地媒体目录或共享 NFS", "按部署策略归档到对象存储"),
            ("媒体索引", "登记任务、设备、时间和位置", "关联告警与原始证据"),
            ("WEB 播放与取证", "查找告警抓拍与相关录像", "按资产位置获取或回放"),
        ],
    )
    c.footer(749, "edge 单体由 VIDEO 接收 HTTP 告警和录像回调，在本机完成查询与回放。")
    c.save("iframe1.jpg")


def data_flow():
    c = Diagram(838, "模块数据流转", "按任务控制、视频媒体、设备遥测和算法事件追踪数据的来源与去向")
    lanes = [
        (
            "任务控制",
            "控制台下发",
            [
                ("WEB", "算法任务、模型与规则配置", "任务启停与运行状态"),
                ("DEVICE / Gateway", "统一平台 API", "身份与权限管理"),
                ("VIDEO", "编排算法任务", "向 AI 查询模型与芯片产物"),
                ("RUNTIME", "在本机或选定节点执行", "通过 HTTP 向 VIDEO 上报心跳"),
            ],
        ),
        (
            "视频媒体",
            "原画与检测画面",
            [
                ("摄像头 / NVR", "RTSP · ONVIF · GB28181", "RTC 桥接与无人机视频"),
                ("VIDEO / RUNTIME", "设备接入、拉流与推理", "原画转发或带框推流"),
                ("SRS / ZLMediaKit", "直播流分发", "SRS DVR 录制"),
                ("WEB / APP", "实时预览与分屏", "通过媒体资产索引回放"),
            ],
        ),
        (
            "设备遥测",
            "现场数据上报",
            [
                ("工业设备", "PLC、仪表与传感器", "Modbus RTU/TCP · OPC UA"),
                ("EDGE / 网关", "现场轮询与测点映射", "按物模型经 MQTT 上报"),
                ("EMQX / iot-sink", "消息接入与协议归一化", "上报数据进入设备业务"),
                ("DEVICE / WEB", "设备状态与属性", "历史数据与规则处理"),
            ],
        ),
        (
            "算法事件",
            "检测与告警汇聚",
            [
                ("RUNTIME", "检测事件、告警或抓拍", "携带任务与设备标识"),
                ("EMQX / iot-sink", "订阅 MQTT 算法总线", "归档告警与证据"),
                ("数据库 / 对象存储", "PostgreSQL 保存告警与索引", "RustFS 保存归档证据"),
                ("WEB", "告警列表、关联图像与录像", "通知按部署形态启用"),
            ],
        ),
    ]
    for i, (name, desc, nodes) in enumerate(lanes):
        y = 151 + 153 * i
        c.rect(44, y, 1712, 134, BODY, BORDER)
        c.rect(44, y, 183, 134, HEAD, BORDER)
        c.text(60, y + 44, name, 26, True)
        c.text(60, y + 88, desc, 20, limit=157)
        for j, node in enumerate(nodes):
            x = 245 + 379 * j
            c.node(x, y + 13, 352, 108, *node)
            if j:
                c.arrow([(x - 26, y + 67), (x, y + 67)])
    c.footer(
        771, "edge 单体由 WEB 直连 VIDEO，算法告警经 HTTP 在本机落库。接入 MQTT 后，设备配置可下发到 EDGE。"
    )
    c.save("iframe3.jpg")


def labeling():
    c = Diagram(822, "零样本标注与小模型接力", "首批图片生成候选标注，人工抽检后训练项目专用 YOLO 模型")
    c.panel(44, 151, 1712, 282, "数据集与候选标注")
    c.node(62, 253, 280, 110, "WEB 数据集", "上传图片或视频抽帧", "选取首批未标注图片")
    c.node(408, 212, 419, 90, "SAM3 智能标注", "按目标词生成检测框或掩膜")
    c.node(408, 327, 419, 90, "HARNESS 大模型智能标注", "按场景描述返回候选框")
    c.node(893, 253, 350, 110, "AI 标注结果", "首批候选标注写入数据集", "记录识别率与候选结果")
    c.node(1309, 253, 429, 110, "WEB 人工抽检", "修正类别或标注框", "核对识别率并确认标注质量")
    for middle in (257, 372):
        c.arrow([(342, 308), (371, 308), (371, middle), (408, middle)])
        c.line([(827, middle), (856, middle), (856, 308)], BLUE)
    c.arrow([(856, 308), (893, 308)])
    c.arrow([(1243, 308), (1309, 308)])
    c.panel(44, 479, 1712, 219, "训练、发布与批量回标")
    c.arrow([(1523, 363), (1523, 551)])
    c.text(1542, 453, "审核通过后启动训练", 20)
    bottom = [
        (62, 350, ("扩充数据集", "保存批量标注结果", "复核样本用于后续训练")),
        (478, 350, ("小模型自动回标", "处理剩余图片", "按置信度阈值筛选预测")),
        (893, 350, ("模型发布与绑定", "登记模型版本与权重", "把新模型绑定到数据集")),
        (1309, 429, ("AI 训练 YOLO 小模型", "用审核后的标注训练", "跟踪训练任务与结果")),
    ]
    for i, (x, w, node) in enumerate(bottom):
        c.node(x, 551, w, 115, *node)
        if i:
            prev, width, _ = bottom[i - 1]
            c.arrow([(x, 608), (prev + width, 608)])
    c.footer(743, "SAM3 依据视觉目标定位。HARNESS 视觉模型可按动作、关系、条件与排除项描述业务场景。")
    c.save("iframe4.jpg")


if __name__ == "__main__":
    runtime_dirs = {item[3] for item in CHIPS}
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
    data_flow()
    evidence()
    labeling()
