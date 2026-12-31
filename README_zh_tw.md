<div align="center">
    <img src=".image/logo.png" width="30%" height="30%" alt="EasyAIoT">
</div>

<h1 align="center">EasyAIoT（雲邊端一體化智能算法應用平臺）</h1>

<p align="center" style="font-size: 16px; line-height: 1.8; color: #555; font-weight: 400; margin: 20px 0; text-align: center;">
我希望全世界都能使用這個系統，實現AI的真正0門檻，人人都能體驗到AI帶來的好處，而並不只是掌握在少數人手裡。
</p>

<h4 align="center" style="display: flex; justify-content: center; gap: 20px; flex-wrap: wrap; padding: 20px; font-weight: bold;">
  <a href="./README.md">English</a>
  <span style="display: flex; align-items: center; color: #666; font-weight: bold;">|</span>
  <a href="./README_zh.md">简体中文</a>
  <span style="display: flex; align-items: center; color: #666; font-weight: bold;">|</span>
  <a href="./README_zh_tw.md">繁體中文</a>
  <span style="display: flex; align-items: center; color: #666; font-weight: bold;">|</span>
  <a href="./README_ru.md">Русский</a>
  <span style="display: flex; align-items: center; color: #666; font-weight: bold;">|</span>
  <a href="./README_fr.md">Français</a>
  <span style="display: flex; align-items: center; color: #666; font-weight: bold;">|</span>
  <a href="./README_ko.md">한국어</a>
</h4>

<div align="center" style="text-align: center; margin: 12px 0;">

[![Gitee star](https://gitee.com/volara/easyaiot/badge/star.svg?theme=gvp)](https://gitee.com/soaring-xiongkulu/easyaiot/stargazers)
[![Gitee fork](https://gitee.com/volara/easyaiot/badge/fork.svg?theme=gvp)](https://gitee.com/soaring-xiongkulu/easyaiot/members)
[![GitHub stars](https://img.shields.io/github/stars/soaring-xiongkulu/easyaiot?style=social)](https://github.com/soaring-xiongkulu/easyaiot)
[![GitHub forks](https://img.shields.io/github/forks/soaring-xiongkulu/easyaiot?style=social)](https://github.com/soaring-xiongkulu/easyaiot/forks)

</div>

<p align="center" style="text-align: center; margin: 16px 0;">
    <a href="https://atomgit.com/volara/easyaiot"><img src="https://atomgit.com/volara/easyaiot/star/new_badge.svg" alt="AtomGit G-STAR"></a>
</p>

## 🌐 官方網站

EasyAIoT 官方網站：[http://36.111.47.113:8090/](http://36.111.47.113:8090/)

提供產品介紹、特性說明、四檔硬體選型、安裝包下載與文件入口，便於快速了解平臺價值並開始落地。

## 🏗️ 平臺架構

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
<strong>一個 EasyAIoT 平臺，統一納管多晶片算力。</strong> 各晶片使用相符的執行環境與模型權重，裝置、模型、演算法任務和告警由同一套平臺管理。
EasyAIoT 以統一數據與事件底座貫通現場設備、邊緣執行、平臺智能與業務應用：模型、任務、配置和控制統一下發，視頻、遙測、推理結果與告警集中回傳，形成從感知、推理、研判到告警聯動的完整閉環。
</p>

<div align="center">
    <a href=".image/easyaiot-platform-architecture.png"><img src=".image/easyaiot-platform-architecture.png" width="100%" alt="EasyAIoT 多晶片統一平臺總體架構"></a>
</div>

## 📖 項目介紹

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
<strong>EasyAIoT</strong>（Easy AI Internet of Things）是一款<strong>雲邊端一體化的智能算法應用平臺</strong>，專注於將人工智能與物聯網深度融合，讓攝像頭、傳感器與邊緣算力在現場即可協同運轉——從設備接入、數據採集，到即時視覺分析、智能研判與告警聯動，全鏈路在一套軟體中貫通完成。
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
許多智能物聯網項目落地時面臨同一困境：視頻系統、設備平臺、算法服務各自爲政，集成成本高、運維割裂、擴容困難。<strong>EasyAIoT 用一套平臺化解這一矛盾</strong>——同一套軟體既可部署在 <strong>2 GB</strong> 邊緣單機（edge）上先跑通智能閉環，也可落在 4～8 GB 邊緣盒子（mini）實現單點智能，還可搭載於 AI 一體攝像頭完成樓面級覆蓋，或裝進企業級全棧一體機，一箱配齊 IoT 納管、海量視頻接入與 AI 分析研判，不必維護多套版本、不必反覆對接異構系統。
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
平臺由 <strong>WEB、APP、DEVICE、EDGE、SENTINEL、VIDEO、RTC、AI、MODEL-CONVERTER、RUNTIME、POST、VISUALIZE、TWIN、TRANSFORM、PANEL、IDEA、HARNESS、SITE、TERMINAL</strong> 等核心模組組成，並以 <strong>COMPILE</strong> 承接多平臺打包交付（含 Ubuntu / CentOS·RHEL <strong>7～9</strong>（x86 + <strong>CentOS ARM</strong>，按 el7/el8/el9 分包） / <strong>麒麟(Kylin) / 歐拉(openEuler)</strong> / Windows / macOS / ARM）。在能力側，平臺覆蓋 GB28181 / ONVIF 多協議攝像頭接入、<strong>RTC 消費級攝像頭 P2P 橋接</strong>（基於 go2rtc，覆蓋 <strong>Tapo、Tuya、Ring、Nest、小米、Wyze、DoorBird、GoPro、Roborock</strong> 九大品牌——門店 Tapo 補盲、塗鴉白牌納管、海外 Ring/Nest 門鈴、米家存量利舊、Wyze 低成本擴點、DoorBird 門口對講、GoPro 機動機位、石頭掃地機移動視角等場景，Web 一鍵接入並納入統一視頻與 AI 研判閉環）、<strong>大疆機場與無人機空中視角接入</strong>、即時 / 抓拍 / 巡檢算法任務、<strong>RUNTIME 原生高速執行層</strong>（編譯型二進制承接拉流解碼、YOLO 推理、帶框推流與多路原畫轉發——相對解釋型鏈路更低 CPU/內存、更穩時延。通用 RUNTIME 支援即時、抓拍、巡檢與轉送）、YOLO 目標檢測與 SAM 零樣本自動標註、人臉/車牌識別、<strong>POST 定製研判</strong>（檢出之後按現場規則過濾、複合判斷再告警，改規則不必重訓模型）、聯邦算力集羣調度、<strong>SENTINEL 集羣節點哨兵</strong>（按業務摸清節點就緒與可調度能力，缺件可自助補齊，任務按真能力下發），以及 <strong>無限聯邦邊緣集羣模式</strong>（普通開發板可即開即用、現場智能就地決策、告警與證據自動匯聚上雲，算力隨業務任意鋪開），還有 MQTT / TCP / HTTP / Modbus-TCP / Modbus-RTU / OPC UA 物聯網設備全生命週期管理，並由 <strong>EDGE C# 邊緣採集運行時</strong>在現場以插件化採集器承接 Modbus RTU/TCP、OPC UA 等工業協議採集、本地調度與 MQTT 云邊對接，以及<strong>可視化大屏與 Web 工藝組態</strong>，讓設備數據既能展成指揮態勢、也能落回工藝畫面；並新增 <strong>POST 定製研判服務</strong>，把檢測結果鍛造成可貼現場的業務事件，誤報少、規則可配、上線可先試跑；配套 <strong>TRANSFORM 多向數據流轉引擎</strong>，把平臺側業務事件按約定投遞到 MES / ERP / CRM / WMS 等外部系統，多方對接可配、可追、可複用；配套 <strong>PANEL 交付與值守入口</strong>，讓一體機到場當天可裝可驗，值守與排障不必事事等開發遠程敲命令；另以 <strong>SITE 官方網站</strong>對外呈現產品價值、四檔硬體選型與安裝包入口，讓訪客先看懂再下載、先選型再落地；並以 <strong>IDEA 社區貢獻在線 IDE</strong> 讓貢獻者瀏覽器即可打開全倉、用 GitHub Copilot 共創、按改動發佈到本機並提交 PR，把開源共建從「先配環境」變成「打開即改」；另以 <strong>TERMINAL 終端模組</strong>（基於開源 uniTerm 整合改名）提供 SSH / RDP / VNC / SFTP / 資料庫 / Kubernetes 等 30 餘種協議的一站式終端與遠端維運入口。在體驗側，Web 管控臺與移動 App / 小程序能力對齊，讓指揮中心與現場巡檢同一套業務邏輯、隨時隨地處置；並新增 <strong>ANDROID / IOS / HARMONYOS 三端殼打包工程</strong>，把這一移動體驗以 APK / IPA / HAP 安裝包形態覆蓋到主流手機系統，一套前端、一鍵出包、版本統一管理。
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>一句話概括：</strong>EasyAIoT = AI + IoT，讓萬物互聯的同時實現萬物智視、萬物智控。
</p>

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
📄 如需更完整的圖文介紹，請參閱 <a href=".doc/项目介绍/EasyAIoT项目介绍 V3.0.pptx" style="color: #3498db; text-decoration: none; font-weight: 600;">EasyAIoT項目介紹 V3.0（PPT）</a>，以及 <a href=".doc/项目介绍/AI视频监控分析平台.pdf" style="color: #3498db; text-decoration: none; font-weight: 600;">AI視頻監控分析平臺（PDF）</a>。部署完成後的業務操作見平臺操作手冊。
</p>

### 🧠 全主流晶片適配與業務價值

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>同一套 EasyAIoT 平臺涵蓋從低成本邊緣盒子到中心推理卡的完整算力譜系。</strong>平臺統一負責設備接入、模型轉換、任務編排、告警與運維；晶片專用執行環境負責把解碼、預處理和推論壓到各自硬體上。使用者不必為不同晶片維護多套業務系統，可按點位算力、功耗、網路條件和國產化要求選型，並隨業務成長從單機平滑擴展到叢集。
</p>

| 晶片 / 平臺 | 執行環境與模型 | 核心能力 | 業務價值與典型場景 |
| :-- | :-- | :-- | :-- |
| **通用主機**（x86_64 / 通用 ARM） | `RUNTIME`；ONNX / OpenVINO | CPU 推論、通用視頻接入與告警閉環 | 低門檻試點、既有伺服器利舊，以及中心平臺和通用算力節點 |
| **瑞芯微 RK3568** | `RUNTIME-RK3568`；INT8 `.rknn` | 單核 NPU、MPP 硬解、RGA 預處理，本機清單獨立執行 | 低成本、低功耗大量佈點；門店、社區、倉庫等斷網仍可本地告警 |
| **瑞芯微 RK3576** | `RUNTIME-RK3576`；INT8 `.rknn` | 雙核 NPU、MPP 硬解、RGA 預處理，支援雙核並行推論 | 效能與功耗平衡，單盒多路分析；零售、園區、產線邊緣升級 |
| **瑞芯微 RK3588** | `RUNTIME-RK3588`；INT8 `.rknn` | 6 TOPS 三核 NPU、8K 編解碼、雙網口與蜂巢式網路擴充 | 高效能邊緣一體機；園區、工業、交通和移動點位，視頻本地閉環 |
| **地瓜機器人 RDK X5**（Sunrise 5） | `RUNTIME-SUNRISE5`；INT8 `.bin` | VPU 硬解（H.264/H.265）、BPU 推論（`libdnn`，NV12 YOLOv8）、VPU H.264 硬編、RTMP 推流 | 地瓜 RDK X5 邊緣盒子本地即時檢測；機器人、教育與小型低功耗視覺場景，已通過實機驗證 |
| **算能 BM1684** | `RUNTIME-BM1684`；`.bmodel` | Sophon VPU 硬解、BMCV 預處理、BMRuntime 推論 | 既有 BM1684 設備利舊，機房/園區多路高吞吐即時分析 |
| **算能 BM1688 / CV186X** | `RUNTIME-BM1688`；單核編譯 `.bmodel` | VPU + VPSS/BMCV + 雙核 TPU，零拷貝優先、有界記憶體、多模型 | 低功耗高密度邊緣盒子；門店、工業、能源等長期無人值守場景 |
| **昇騰 310B**（310B1 / 310B4） | `RUNTIME-ASCEND-310B`；`.om` | DVPP 硬解、VPC/AIPP 預處理、AscendCL 推論，每路可掛多模型 | 國產化低功耗邊緣節點；智慧視頻分析、社區/園區，兼顧成本與可控 |
| **昇騰 310P1** | `RUNTIME-ASCEND-310P`；`.om` | DVPP 硬解、VDEC 探測與 FFmpeg 軟解回退，每路支援多 OM | 國產化推理卡/邊緣伺服器；園區、製造多路即時分析 |
| **Atlas 300V**（Ascend310P4） | `RUNTIME-ASCEND-310P`；`ascend300v` 獨立目標 + `.om` | 適配飛騰 D2000 / 銀河麒麟 V10 ARM64，支援單機執行環境、單盒平臺與叢集 | 信創與國產化剛需場景；政企、能源、工業、隔離網路點位，實機驗證 984 幀零錯誤 |
| **Atlas 300I Duo**（雙 Ascend310P3） | `RUNTIME-ASCEND-300I-DUO`；`.om` | 單卡雙晶片輪詢分配、每晶片獨立行程、複用 310P3 OM | 充分利用單卡雙芯算力；園區、工廠、門店、加油站等高密度部署 |
| **海思 Hi3519DV500** | `RUNTIME-HI3519DV500`；SVP INT8 `.om` | MPP 硬解（H.264/H.265）、VPSS 等比縮放 + AIPP、SVP NPU 推論、MPP VENC H.264 硬編、RTMP 推流 | 國產海思邊緣視頻分析；安防與行業 IPC/NVR 點位，實機驗證解碼、推論、編碼、推流零錯誤 |
| **海思 Hi3516DV500** | `RUNTIME-HI3516DV500`；SVP INT8 `.om` | MPP 硬解（H.264/H.265）、VPSS 等比縮放 + AIPP、SVP NPU 推論、MPP VENC H.264 硬編、RTMP 推流 | 成本敏感的海思國產化邊緣視覺盒子；與 Hi3519DV500 共用工具鏈與轉換鏈路，實機驗證零錯誤 |
| **NVIDIA GPU**（RTX 2080 Ti / 3090 / 4090 D / 5060 Ti） | `RUNTIME-NVIDIA`；TensorRT `.engine` | NVDEC 硬解、CUDA 融合預處理、TensorRT + CUDA Graph | 既有 GPU 伺服器/工作站升級；高算力、高精度多路推論與私有化部署 |
| **NVIDIA Jetson AGX Orin** | ARM64 / JetPack；盒端建置 TensorRT `.engine` | `nvv4l2decoder → NVMM → nvvidconv/VIC → EGL` 本機管線 | 機器人、無人機、移動巡檢與弱網現場；資料不出盒、低延遲、耐斷網 |
| **AMD GPU**（Radeon / Ryzen AI iGPU） | `RUNTIME-AMD-GPU`；ONNX（MIGraphX EP） | VAAPI 硬解、HIP GPU 預處理、MIGraphX GPU 推論、VAAPI 硬編、RTMP 推流 | 利用 AMD iGPU/GPU 存量算力做本地即時視頻分析；銳龍 AI 工作站與 AMD GPU 邊緣節點 |
| **AMD Ryzen AI NPU**（XDNA） | `RUNTIME-AMD-NPU`；ONNX（VitisAI NPU EP） | VAAPI 硬解、HIP GPU 預處理、VitisAI NPU 推論、VAAPI 硬編、RTMP 推流，NPU 編譯結果本地快取 | 高能效邊緣即時分析；銳龍 AI 裝置將推論卸載到 NPU，iGPU 負責解碼/預處理/編碼 |

<details>
<summary>地瓜 RDK X5、海思與 AMD GPU / NPU 推論架構圖</summary>

![RDK X5 · Sunrise 5](.image/sunrise5/sunrise5-architecture.png)

![HiSilicon Hi3519DV500 / Hi3516DV500](.image/hisi/hisi-architecture.png)

![AMD Radeon GPU / Ryzen AI NPU](.image/amd/amd-architecture.png)

</details>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
<strong>平臺級業務價值：</strong>一套 WEB/VIDEO/DEVICE 業務底座 + 一套模型匯出與任務編排流程，屏蔽不同晶片的 SDK、解碼與推論差異；新點位可按成本、功耗、算力和合規要求選晶片，後續擴容或替換硬體時無需重做業務系統。模型一次匯出、按目標晶片轉換，任務統一排程，告警統一匯聚，顯著降低多晶片混合部署的整合、運維與遷移成本。
</p>

### 🏆 資質證書

| | | |
|:---:|:---:|:---:|
| <img src=".image/certificates/openatom-contest-4th-2026-2nd-prize.jpg" width="200" alt="第四屆開放原子大賽 2026 開源行業解決方案創新賽 · 開源智慧硬體解決方案賽道 二等獎"> | <img src=".image/certificates/shanghai-oss-innovation-2026-2nd-prize.jpg" width="200" alt="2026 上海開源軟體應用創新大賽 · AI+工業軟體賽道 二等獎"> | <img src=".image/certificates/gitee-oss-award-2025-top1.jpg" width="200" alt="Gitee 2025 年度開源專案 · 工業軟體賽道 Top1"> |
| <img src=".image/certificates/gitee-2000-stars.jpg" width="200" alt="Gitee 2000+ Stars"> | <img src=".image/certificates/gitee-gvp-2025.jpg" width="200" alt="Gitee GVP 2025 · 最有價值開源專案"> | <img src=".image/certificates/csdn-blog-expert.jpg" width="200" alt="CSDN 部落格專家"> |

## 🚀 快速開始

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
打開 README 心裏嘀咕：「我這破機器……裝得動嗎？」——<strong>能。先別慫。</strong>
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
最輕一檔，容器總佔用大約就 <strong>1 GB</strong>。攝像頭接入、即時分析、智能告警，小機器也能閉環——舊筆記本先爽一把，上癮了再升檔也不遲。
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>三步上車（Linux 示例）：</strong>
</p>

```bash
git clone https://gitee.com/volara/easyaiot.git
cd easyaiot

# 方式 A（推薦；環境變量要寫在 sudo 之後才會傳給腳本）
sudo EASYAIOT_DEPLOY_PROFILE=edge bash .scripts/docker/install_linux.sh install

# 方式 B
# sudo bash .scripts/docker/install_linux.sh edge install
```

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
裝完瀏覽器打開 <code>https://&lt;伺服器IP&gt;:8888</code>，預設帳號 <code>admin</code> / <code>admin123</code>。驗證一把：
</p>

```bash
.scripts/docker/install_linux.sh verify
# 可選：再瞄一眼記憶體是否還在規格內
.scripts/docker/install_linux.sh resources
```

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
綠燈齊了就收工——比你想的輕鬆，今天可以提前喝杯咖啡了。
</p>

### 🧩 edge：單體 / 集群 × 通用主機 / RK3568 / RK3576 / RK3588 / 地瓜 RDK X5（Sunrise 5）/ BM1684 / BM1688（CV186X）/ 昇騰 310B / 310P1 / Atlas 300V / Atlas 300I DUO / 海思 Hi3519DV500 / Hi3516DV500 / NVIDIA / NVIDIA Jetson / AMD GPU / AMD Ryzen AI NPU

![雲邊端協同架構與任務管理方式](.image/iframe5.png)

盒子接入中心後，仍可使用本機清單管理任務。下文的叢集範例涵蓋中心排程、裝置監測和站點本機編排，請先確認由誰啟動任務。

**① 通用主機 · 單體模式**（即上面三步）

```bash
# 部署（裝完已自動啟動）
sudo EASYAIOT_DEPLOY_PROFILE=edge bash .scripts/docker/install_linux.sh install
# 啟動 / 停止 / 重啟 / 狀態
bash .scripts/docker/install_linux.sh start
bash .scripts/docker/install_linux.sh stop
bash .scripts/docker/install_linux.sh restart
bash .scripts/docker/install_linux.sh status
```

**② 通用主機 · 集群模式**（中心 + 若干算力節點）

```bash
# 中心平台：standard / full 任選一檔（mini 不部署 iot-node，不能向算力節點下發任務）
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # 啟動（install 後已自動啟動）；stop | restart | status 同理

# 每台算力節點：克隆本倉庫後執行；只裝通用 RUNTIME，指向中心 VIDEO（默認 6000 端口）
sudo VIDEO_BASE_URL=http://<中心IP>:6000 EASYAIOT_RUNTIME_BUILD_MODE=docker bash .scripts/docker/install_linux.sh runtime
bash RUNTIME/install_linux.sh status               # 驗收：二進制與節點配置已就位

# 納管節點：中心 WEB「集群管理 → 服務器節點」新建節點並填 SSH，平台自動裝好 Agent
# 啟動任務：算力節點不是常駐服務，任務在中心 WEB 發起，由 VIDEO + Agent 下發拉起
# 算法任務 → 新建「高性能」→ 調度策略選「指定節點」或「自動調度節點」→ 啟動
```

**算力節點的前置條件**：操作系統須在 RUNTIME 支持矩陣內（Ubuntu 24 / 26、RHEL 系 7 / 8 / 9、openEuler 22 / 24；麒麟 arm64 需先配專用鏡像）。節點上沒有離線包時，`runtime` 會在本機編譯 RUNTIME：需要外網、Docker（缺失時腳本會嘗試自動安裝）和 Miniconda（裝在 `/opt/miniconda3` 最穩，`sudo` 下按系統路徑查找 conda）。不想在節點上編譯，就先在中心導出離線包：`bash .scripts/docker/install_linux.sh export-runtime-cpp ubuntu24`（參數換成節點的 os_family，如 `ubuntu24`、`el9`）。有了離線包，既可以拷到節點倉庫的 `RUNTIME/.bundle-runtime/<os_family>/<arch>/` 再執行 `runtime`，也可以納管後在中心 WEB「集群管理 → 服務器節點」→「業務運行時分發」→「分發 RUNTIME」一鍵遠程安裝。

**③ RK3568 · 單體模式**

```bash
cp RUNTIME-RK3568/config/standalone.tasks.example.json ./rk3568.tasks.json
# 已內置 RK3568 YOLOv8n INT8 模型；只需改 RTSP 地址、任務 ID 和控制端口
bash .scripts/docker/install_linux.sh rk3568 config-check ./rk3568.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3568 install ./rk3568.tasks.json
# 啟動 / 停止 / 重啟 / 狀態 / 驗收（install 後已自動啟動；可跟任務 ID 只操作一路）
bash .scripts/docker/install_linux.sh rk3568 start
bash .scripts/docker/install_linux.sh rk3568 stop
bash .scripts/docker/install_linux.sh rk3568 restart
bash .scripts/docker/install_linux.sh rk3568 status
bash .scripts/docker/install_linux.sh rk3568 verify
```

**④ RK3568 · 集群模式**

```bash
# 中心平台：mini / standard / full 任選一檔（盒子經 EMQX + iot-sink 上報，edge 檔不帶）
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # 啟動（install 後已自動啟動）；stop | restart | status 同理

# 盒子：在清單中打開 control_plane.enabled 並指向中心；已裝過的盒子改完清單用 update
sudo bash .scripts/docker/install_linux.sh rk3568 install ./rk3568.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3568 update ./rk3568.tasks.json
bash .scripts/docker/install_linux.sh rk3568 start      # 啟動；stop | restart | status 同理（status 會顯示「MQTT 平台納管」是否在線）
```

清單裡的 `control_plane` 段這樣填（示例檔案默認關閉，集群部署時打開）：

```json
"control_plane": {
  "enabled": true,
  "url": "http://<中心IP>:48080/admin-api/video/edge",
  "join_token": "<中心 EDGE_ENROLL_TOKEN；中心未設置則留空>",
  "node_name": "園區北區-RK3568-01"
}
```

**業務價值**：RK3568 是低成本、低功耗的單核 NPU 邊緣盒子。單體模式把 FFmpeg 解復用、MPP 硬解、RGA 預處理和 RKNN INT8 推理放在攝像頭旁邊，原始視頻不必回傳中心，減少回傳帶寬和中心算力佔用、降低告警時延，斷網時也能獨立持續檢測；集群模式在同一運行時上增加輕量 MQTT Agent，把多台 RK3568 盒子統一接入中心 WEB「邊緣計算」，集中查看設備健康、溫度、NPU、推理管線和納管狀態，單台盒子或單路故障不影響其他點位，適合門店、園區、倉庫等成本敏感、需要大規模布點的場景。

**⑤ RK3588 · 單體模式**

```bash
cp RUNTIME-RK3588/config/standalone.tasks.example.json ./rk3588.tasks.json
# 已內置 RK3588 INT8 模型；只需改 RTSP 地址，接入中心時再開啟 control_plane.enabled
bash .scripts/docker/install_linux.sh rk3588 config-check ./rk3588.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3588 install ./rk3588.tasks.json
# 啟動 / 停止 / 重啟 / 狀態（install 後已自動啟動；可跟任務 ID 只操作一路）
bash .scripts/docker/install_linux.sh rk3588 start
bash .scripts/docker/install_linux.sh rk3588 stop
bash .scripts/docker/install_linux.sh rk3588 restart
bash .scripts/docker/install_linux.sh rk3588 status
```

**⑥ RK3588 · 集群模式**

```bash
# 中心平台：mini / standard / full 任選一檔（盒子經 EMQX + iot-sink 上報，edge 檔不帶）
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # 啟動（install 後已自動啟動）；stop | restart | status 同理

# 盒子：清單的 control_plane 指向中心後安裝；已裝過的盒子改完清單用 update
sudo bash .scripts/docker/install_linux.sh rk3588 install ./rk3588.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3588 update ./rk3588.tasks.json
bash .scripts/docker/install_linux.sh rk3588 start      # 啟動；stop | restart | status 同理（status 會顯示「MQTT 平台納管」是否在線）
```

清單裡的 `control_plane` 段這樣填（示例檔案已默認打開 `enabled`，改掉地址、口令和節點名即可）：

```json
"control_plane": {
  "enabled": true,
  "url": "http://<中心IP>:48080/admin-api/video/edge",
  "join_token": "<中心 EDGE_ENROLL_TOKEN；中心未設置則留空>",
"node_name": "園區北區-RK3588-01"
}
```

**RK3576 · 單體模式**

```bash
cp RUNTIME-RK3576/config/standalone.tasks.example.json ./rk3576.tasks.json
# 示例已內建 RK3576 YOLOv8n INT8 模型（雙核 NPU）；修改 RTSP 位址，保持 control_plane.enabled=false 即為純本機執行
bash .scripts/docker/install_linux.sh rk3576 config-check ./rk3576.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3576 install ./rk3576.tasks.json
# 啟動 / 停止 / 重啟 / 狀態 / 驗收（install 後已自動啟動；可跟任務 ID 只操作一路）
bash .scripts/docker/install_linux.sh rk3576 start
bash .scripts/docker/install_linux.sh rk3576 stop
bash .scripts/docker/install_linux.sh rk3576 restart
bash .scripts/docker/install_linux.sh rk3576 status
bash .scripts/docker/install_linux.sh rk3576 verify
```

也可在 `RUNTIME-RK3576/` 目錄直接執行同一套命令（腳本名 `install_linux.sh`）。

**RK3576 · 集群模式**

```bash
# 中心平臺：mini / standard / full 任選一檔（盒子經 EMQX + iot-sink 上報，edge 檔不帶；告警通知需 standard / full）
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # 啟動（install 後已自動啟動）；stop | restart | status 同理

# 盒子：把 ./rk3576.tasks.json 的 control_plane.enabled 設為 true，填寫中心 URL、EDGE_ENROLL_TOKEN、node_name
sudo bash .scripts/docker/install_linux.sh rk3576 config-check ./rk3576.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3576 install ./rk3576.tasks.json
# 已安裝過的盒子修改清單後執行 update（無需重裝）
sudo bash .scripts/docker/install_linux.sh rk3576 update ./rk3576.tasks.json
bash .scripts/docker/install_linux.sh rk3576 status   # 會顯示「MQTT 平臺納管」是否在線
```

`control_plane` 欄位與上方 RK3588 示例一致，將 `node_name` 改為如 `園區北區-RK3576-01` 即可。

**業務價值**：RK3576 定位介於單核 RK3568 與三核 RK3588 之間，以雙核 NPU 在硬體成本與功耗可控的前提下提供更強並行推論能力；實機雙路 RTSP 每路約 15 FPS，YOLOv8n INT8 雙核基準約 93.9 FPS。

- **單體模式**：盒子獨立完成 RTSP 硬解、RGA 前處理與 RKNN 推論，不依賴中心平臺或 Docker，無需公網或中心在線即可執行，推論資料留在現場，部署與維運最輕；適合單門店、單工地、單條產線的快速交付與低成本複製。
- **集群模式**：範例透過 MQTT Agent 彙整 RK3576 盒子的健康狀態，並可選用 FRP 遠端維運。攝影機與模型由本機清單指定，推論服務在現場啟停。

**BM1684 · 獨立執行環境**

在裝置上安裝相符的 SOPHONSDK，並準備為 BM1684 編譯的 `.bmodel`。

```bash
cp RUNTIME-BM1684/config/config.example.ini ./bm1684-gate-a.ini
# 在 bm1684-gate-a.ini 填入 RTSP、模型與告警接收端。
sudo bash .scripts/docker/install_linux.sh bm1684 install ./bm1684-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh bm1684 status gate-a
```

若要在本機 WEB 建立和管理演算法任務，在 BM1684 主機上安裝 edge 模式。

```bash
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=bm1684 bash .scripts/docker/install_linux.sh install
```

**⑦ BM1688 / CV186X · 單體模式（只裝專用運行時）**

```bash
cp RUNTIME-BM1688/config/config.example.ini ./bm1688-gate-a.ini
# 填好 RTSP、.bmodel 與告警出口後安裝；install 完成即自動啟動
sudo bash .scripts/docker/install_linux.sh bm1688 install ./bm1688-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh bm1688 status gate-a
```

**⑧ BM1688 / CV186X · 集群模式（中心平臺 + 盒子本機 VIDEO 編排）**

```bash
# 中心平臺：負責統一業務與告警匯聚
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install

# BM1688 盒子：部署輕量本機管控面，並把算法任務固定到 RUNTIME-BM1688
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=bm1688 bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

BM1688 當前不接受中心 iot-node 把通用運行時遠程下發到芯片盒子；算法任務在盒子本機 WEB 建立，由本機 VIDEO 選擇 **BM1688 · VPU + VPSS/BMCV + 雙核 TPU**。只需要無人值守的純運行時盒子時使用⑦。

**⑨ NVIDIA · 單體模式（只裝專用運行時）**

TensorRT engine 與目標顯卡架構、TensorRT 版本嚴格綁定，必須在實際顯卡上構建。先確認顯卡型號與 Compute Capability：

```bash
nvidia-smi --query-gpu=name,compute_cap --format=csv,noheader
# RTX 2080 Ti -> 7.5；RTX 3090 -> 8.6；RTX 4090 D -> 8.9；RTX 5060 Ti -> 12.0
```

**RTX 2080 Ti（Turing · SM 7.5）· 單體模式**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-2080ti-gate-a.ini
# 將 rtsp_url、model_path（<倉庫路徑>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine）與 classes_path 改為絕對路徑
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-2080ti-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

**RTX 3090（Ampere · SM 8.6）· 單體模式**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-3090-gate-a.ini
# 將 rtsp_url、model_path（<倉庫路徑>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine）與 classes_path 改為絕對路徑
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-3090-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

**RTX 4090 D（Ada Lovelace · SM 8.9）· 單體模式**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-4090d-gate-a.ini
# 將 rtsp_url、model_path（<倉庫路徑>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine）與 classes_path 改為絕對路徑
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-4090d-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

**RTX 5060 Ti（Blackwell · SM 12.0）· 單體模式**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-5060ti-gate-a.ini
# 將 rtsp_url、model_path（<倉庫路徑>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine）與 classes_path 改為絕對路徑
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-5060ti-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

RTX 5060 Ti 採用 Blackwell（SM 12.0），需驅動、CUDA 與 TensorRT 10+ 支援該架構；不滿足時預檢或 engine 構建會直接失敗，不會回退 CPU 或軟體解碼。多卡主機用 `CUDA_VISIBLE_DEVICES` 選擇構建卡，並在設定 `[nvidia]` 的 `cuda_device` 指定執行卡。

**業務價值**

- **RTX 2080 Ti**：利舊既有或庫存顯卡（11 GB 顯存）；實測雙路 720p H.264 + 480p H.265 推論無佇列丟幀與執行錯誤，適合預算敏感的存量點位改造，不必一次性換新卡。
- **RTX 3090**：Ampere 旗艦 24 GB 顯存；實測雙路 1080p30 RTSP（H.264 + H.265）並發 30 秒解碼 1,835 幀、推論 1,834 幀，零佇列丟幀與執行錯誤，適合多路高清分析並以一台設備替代多台中階設備。
- **RTX 4090 D**：Ada 架構高算力密度；實測單路 10 FPS RTSP 60 秒完成 600 幀 YOLOv8n 推論、零丟幀零錯誤，適合高解析度、多路並發或低時延的園區與產線分析，用一台設備替代多台低階設備。
- **RTX 5060 Ti**：新一代主流卡，兼顧功耗與採購成本；實測單路 640×480、10 FPS 65 秒完成 624 幀解碼與推論且無丟幀或錯誤，適合新專案批量複製和多點位鋪開。
- **單體模式**：RTSP 接入、NVDEC 硬解、CUDA 預處理、TensorRT 推論與告警回調在一台機器閉環，原始視頻不出場；不依賴中心平臺，適合單門店、單工地、單產線快速交付。

**⑩ NVIDIA · 中心指定 GPU 伺服器或節點本機 VIDEO 編排**

```bash
# 中心平臺：standard / full 均可；統一管理攝影機、任務、模型與告警彙聚
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
```

**中心指定節點**。在目標 GPU 上執行下方各組指令中的預檢、引擎建置與編譯步驟。準備好專用模組和模型後，由節點 Agent 依中心指令啟動程序。詳見[中心指派與獨立回報](#architecture-deployment)。

**YOLOv8n**

- `/opt/easyaiot/RUNTIME-NVIDIA/bin/RUNTIME`
- `/opt/easyaiot/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine`
- `/opt/easyaiot/RUNTIME-NVIDIA/models/coco.names`

**站點本機編排**。需要在站點 WEB 建立任務時，再執行下方各組指令中的 `edge` 安裝與狀態檢查。

**RTX 2080 Ti 節點**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**RTX 3090 節點**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**RTX 4090 D 節點**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**RTX 5060 Ti 節點**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

在節點本機 WEB 建立任務，由本機 VIDEO 選擇 **NVIDIA · NVDEC + CUDA Graph + TensorRT**。只需執行本機設定的任務時可用⑨。

**業務價值**

- **異構卡統一納管**：一套中心把 2080 Ti、3090、4090 D、5060 Ti 節點納入同一視頻與算法任務體系；2080 Ti 承接存量或低碼流點位，3090 承接多路高清分析，4090 D 承接高價值高密度視頻，5060 Ti 承接新擴容，按卡型分工並保護既有投資。
- **頻寬與算力就地消化**：解碼、預處理和推論留在 GPU 節點本地，只把告警、心跳與狀態彙聚中心，減少原始視頻上行和中心轉碼、推論壓力。
- **橫向擴容與統一運維**：新增節點執行同一套命令即可接入；每台節點構建與自身 GPU 匹配的 engine，避免跨卡複製 engine 導致啟動失敗；攝影機、模型、任務與告警策略在中心統一配置。

**NVIDIA Jetson（AGX Orin）· 單體模式**

Jetson 為 ARM64 + JetPack，`install_linux_arm.sh` 沒有 `nvidia` 子命令，因此純執行環境單機直接在盒子上執行 `RUNTIME-NVIDIA/install_linux.sh`。建置腳本識別 `nvidia,tegra` 裝置樹並啟用 `nvv4l2decoder → NVMM → nvvidconv/VIC → EGL` 後端；已實機驗證的基準為 L4T R36.4.3 / CUDA 12.6 / TensorRT 10.3 / SM 8.7。

```bash
sudo apt-get install cmake g++ pkg-config libcurl4-openssl-dev libjsoncpp-dev \
  libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev gstreamer1.0-tools \
  gstreamer1.0-plugins-good gstreamer1.0-plugins-bad
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./install_linux.sh build
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
cp config/config.example.ini ./jetson-gate-a.ini
# 填寫 rtsp_url；model_path 指向上面建置的 .engine 絕對路徑，classes_path 使用絕對路徑；保持 enable_rtmp=false
sudo ./install_linux.sh install ./jetson-gate-a.ini gate-a
./install_linux.sh status gate-a
curl -fsS http://127.0.0.1:8001/metrics   # decode_ep=jetson-nvv4l2decoder-nvmm-egl、compute_capability=8.7、errors=0
```

單機一體機（同一台 Jetson 上部署 WEB + VIDEO + `RUNTIME-NVIDIA`，仍需先按上面命令在本機建置 engine）：

```bash
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia \
  bash .scripts/docker/install_linux_arm.sh install
bash .scripts/docker/install_linux_arm.sh status
```

**NVIDIA Jetson（AGX Orin）· 集群模式（中心平台 + 盒子本機 VIDEO 編排）**

先在每台 Jetson 上按上面單體模式完成執行環境編譯和 TensorRT engine 建置，再執行：

```bash
# 中心平台：standard / full 均可；ARM 中心把腳本換成 install_linux_arm.sh
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install

# Jetson 盒子：本機輕量管控面 + VIDEO 編排，固定 NVIDIA 執行環境
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia \
  bash .scripts/docker/install_linux_arm.sh install
bash .scripts/docker/install_linux_arm.sh status
```

**業務價值**：Jetson 盒子把 NVDEC 硬解、CUDA 預處理和 TensorRT FP16/INT8 推論全部留在本機 GPU，原始影片不必回傳，影格資料留在現場，適合工廠、園區、門店、工地等對隱私合規、上行頻寬和告警時延敏感的現場。已實機驗證的 AGX Orin 盒子在 30 秒內並發處理兩路 1080p 30 FPS RTSP（H.264 + H.265，各 907 影格），佇列丟幀和錯誤均為 0；實際容量以目標盒子的 `/metrics` 為準。單體模式一台盒子即可交付——既可只跑純執行環境，也可本機閉環 WEB + VIDEO，不依賴中心平台，部署與複製成本最低。集群模式保留每台盒子的本機 VIDEO 編排與就近推論，由中心平台承載共享業務服務；按點位增加 Jetson 盒子即可橫向擴容並隔離單點故障，不放大中心 GPU 負載。TensorRT engine 與盒子 GPU 架構和 TensorRT 版本強綁定，必須在每台 Jetson 上建置並驗收；缺少 NVDEC、CUDA、TensorRT 或 GStreamer 外掛時會直接失敗，不回退 CPU 或軟體解碼。獨立顯卡主機使用⑨。

交互式等價寫法：`sudo bash .scripts/docker/install_linux.sh install` → 選 `0) edge` → 再選 `1) standalone` 或 `2) integrated`。算力節點安裝時若提示 Gateway URL 或 MQTT broker，直接回車即可（MQTT broker 可留空，正式任務的告警總線地址由中心下發時自動改寫）。①② 的命令在 ARM 主機上把腳本換成 `install_linux_arm.sh`，麒麟換成 `install_linux_kylin.sh`，子命令一致。

## 🌟 關於項目的一些思考

### 📍 項目定位

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT是一個雲邊端一體化的智能物聯網平臺，專注於AI與IoT的深度融合。平臺通過算法任務管理、即時流分析、模型服務集羣推理等核心能力，實現從設備接入到數據採集、AI分析、智能決策的全鏈路閉環，真正實現萬物互聯、萬物智控。
</p>

### 🔧 RK3588 邊緣 AI 硬體模組

`RUNTIME-RK3588` 是 EasyAIoT 面向 Rockchip RK3588 的獨立推理執行環境，與通用 `RUNTIME` 分開維護。視頻處理固定在晶片的硬體單元上：FFmpeg 只做解複用，MPP 解碼，RGA 完成縮放與色彩轉換，三核 NPU 並行推理，MPP 以 `h264_rkmpp` 編碼輸出。影格以 DMA-BUF 在硬體單元之間傳遞；只有畫框、取證和推流等需要 CPU 存取的情境才生成 BGR 影像。

- **資料通路**：MPP 輸出 NV12 DMA-BUF 緩衝組，數量由 `mpp_buffer_count` 限制；RGA 直接寫入 RKNN 預分配的輸入記憶體，不逐幀拷貝或重建張量。
- **三核並行**：三個 NPU 核各綁定一個 worker，分別持有獨立的任務環與完成環，模型權重共用；排程器優先投遞到最短 lane，結果由獨立執行緒彙聚。隨模組提供的基準以指定 YOLOv8n INT8 模型的三核聚合 150 FPS 作為驗收目標。
- **有界資源**：影格池、每核任務環、完成環和結果環容量固定，緩衝區與張量在啟動時一次性分配；過載時丟棄最舊影格並計數，延遲和記憶體佔用不隨運行時長增長。
- **失敗即停**：啟動時校驗 RK3588、RKNPU、RGA、MPP、DRM 與 `h264_rkmpp`，任一缺失即拒絕啟動；不提供 ONNX、CPU 推理、軟體解碼或 `libx264` 回退，避免出現「能運行但延遲與 CPU 佔用不可用」的部署。
- **部署形態**：本地推理只回傳檢測結果、告警與取證圖，原始視頻留在現場，降低上行頻寬與回應時延；雙網口配合 Wi-Fi、4G/5G 與 SIM，可覆蓋隔離網路、移動點位和備份鏈路。

**RK3568 / RK3576 / RK3588 系統架構**

![RK3568 / RK3576 / RK3588 系統架構圖](.image/rk3588/rk3588-architecture.jpg)

上述硬體通路運行於下方 RK3588 盒子，實拍依次為前面板與無線擴展、整機、接口面板。

<div align="center">
  <img src=".image/rk3588/rk3588-front-wireless.jpg" width="32%" alt="RK3588 前面板與無線擴展">
  <img src=".image/rk3588/rk3588-box.jpg" width="32%" alt="RK3588 邊緣 AI 盒子">
  <img src=".image/rk3588/rk3588-io-panel.jpg" width="32%" alt="RK3588 接口面板">
</div>

RK3588 模組決定設備能否在本地即時推理並長期穩定運行；緊隨其後的 PANEL 決定設備能否在現場完成安裝、驗收與維運。兩者共同構成邊緣 AI 的可交付方案。

任務清單沿用 `RUNTIME` 的約定：`models` 是可重用的 RKNN 模型庫，`tasks` 中每一項就是一路 RTSP，並可自由綁定一個或多個模型；十路影片對應十個任務，不存在「只能一路、只能一個模型」的限制。安裝器會統一校驗路徑、模型引用與控制埠，為每路生成獨立配置與受監管程序，並透過 `/health` 驗收 MPP、RGA、RKNN 硬體鏈路。單體與集群命令已統一放在上方 edge 部署章節。

接入中心後，盒子會出現在 WEB 獨立一級選單「邊緣計算」中，晶片/NPU、推理管線、負載、溫度與可選服務/SSH 入口集中呈現。遙測固定走 `RK3588 → EMQX → iot-sink → VIDEO / WEB`，不經 Kafka 或 NODE；FRP 只是獨立可選的人工存取通道。

### ⚡ BM1688 雙核 TPU 邊緣 AI 模組

`RUNTIME-BM1688` 不是把通用程式重新編譯成 ARM，而是按算豐 BM1688 / CV186X 重排整條影片 AI 熱路徑：Sophon VPU 在晶片內硬解 RTSP，擴充 YUV 影格由 `cv::bmcv::toBMI` 直接交給 BMCV/VPSS，縮放、填充、色彩與量化留在裝置側，再由 BMRuntime 明確投到 core 0 / core 1。CPU 不再負責軟解與整幀搬運，可以留給設備接入與業務服務。

- **雙核持續工作**：解碼、分發、逐核推理、結果發布分階段並行；batch、影像池、輸出張量與神經網路計算記憶體啟動時預先配置。
- **記憶體有硬邊界**：裝置影格優先零拷貝，各階段使用固定容量環狀佇列；壅塞時丟最舊影格保即時性，不會因斷流或下游抖動無限增長。
- **只跑 BM1688 硬體鏈路**：僅接受 `.bmodel`，強制校驗 BMRuntime、BMCV、`h264_bm` / `hevc_bm` 與雙核資訊；缺一即停，不回退 ONNX、CPU 或軟體編解碼。
- **統一且可獨立**：VIDEO 可直接選擇 BM1688 即時任務，告警按 MQTT → iot-sink 統一落庫；也能完全不啟動平台其他模組而獨立交付。
- **效能可驗證**：`/health` 與 `/metrics` 顯示真實幀數、耗時、錯誤及佇列丟幀；吞吐以實際盒子、BModel、batch、解析度與 SDK 實測為準。

**BM1684 / BM1688 (CV186X) 系統架構**

![BM1684 與 BM1688 (CV186X) 邊緣 AI 推論架構圖](.image/bm1688/bm1688-architecture.png)

每一路攝影機對應一個受監管任務；同一配置可用 `model_path_1`、`model_path_2` 綁定多個 BModel。BM1688 的單體與集群命令已集中在上方 edge 部署章節。

### 🧠 昇騰 310B 與 310P 系列邊緣 AI 執行環境

`RUNTIME-ASCEND-310B` 適用於 **Atlas 200I/500 A2（昇騰 310B）**，`RUNTIME-ASCEND-310P` 適用於 **昇騰 310P1 與 Atlas 300V（SoC `Ascend310P4`）**，`RUNTIME-ASCEND-300I-DUO` 適用於 **Atlas 300I Duo（SoC `Ascend310P3`，雙晶片）**。Atlas 300V 與 310P1 共用執行環境，模型分別以 `ascend300v` 和 `ascend310p` 登記。310B 與 310P 即時影像執行環境採用 CANN 8.5.0，300V 與 300I DUO 使用目標機匹配的 CANN Toolkit。FFmpeg 將 RTSP 或本機影片解多工，輸出 H.264/H.265 Annex B 位元流。DVPP VDEC 在裝置上解碼成 NV12 影格，DVPP VPC 等比例縮放並填補邊緣，再直接寫入 OM 模型輸入。靜態 AIPP 完成色彩轉換與正規化後，AscendCL 在 NPU 上非同步推論，CPU 執行 YOLO 後處理並將偵測框映射回原始畫面。

- 在 **310P1 / Atlas 300V / Atlas 300I DUO** 上，NV12 每列步幅向上對齊至 16 位元組，VPC 貼上區域的寬度和左偏移按 16 像素對齊。偵測框依實際處理區域映射回原始畫面。310P 模型的靜態 AIPP 輸入寬度須為 16 的倍數。
- 每路影片使用獨立程序和 `ascend.vdec_channel`。310B 的解碼通道編號範圍為 0–127，310P1、Atlas 300V 與 Atlas 300I DUO 為 0–255。每個程序可載入多個 `.om` 模型，並重複使用各模型的輸入與輸出緩衝區。300I DUO 的兩顆晶片分別對應 `device_id=0` 和 `1`；每個程序綁定一顆晶片，VIDEO 對多路影片預設按 0/1 輪詢分配以同時使用雙晶片，可用 `RUNTIME_ASCEND_300I_DUO_DEVICE_ID` 固定晶片。
- 本機透過 `/health`、`/metrics` 和 `/detections` 查看執行狀態、指標與偵測結果。連接 VIDEO 時可透過 HTTP 回報告警和任務心跳。

**昇騰 310B 與 310P 系列系統架構**

![昇騰 310P 系列包含 Ascend310P1、Atlas 300V（Ascend310P4）和 Atlas 300I DUO（雙 Ascend310P3）](.image/ascend/ascend-310b-architecture.png)

建置前安裝與晶片相符的 CANN Toolkit 和驅動程式。四個模組各自包含原始碼、建置指令碼、任務設定和 systemd 服務。請在儲存庫根目錄執行對應晶片的命令。先用 `npu-smi info` 確認實際 SoC，再準備為該型號編譯的 `.om`。

**昇騰 310B4（Orange Pi AIpro）· 單機部署**

```bash
# 準備：安裝與目標 SoC 匹配的 CANN Toolkit、驅動與算子套件；平台單機另需 Docker 與 Huawei Ascend Docker Runtime
bash RUNTIME-ASCEND-310B/install_linux.sh build
bash RUNTIME-ASCEND-310B/install_linux.sh preflight
# 預期輸出：ASCEND_PREFLIGHT_OK Ascend310B4 VDEC_OK；若 VDEC 不可用可設 [ascend] decoder=ffmpeg

# 為目標 SoC 轉換 OM（ATC 需要帶 numpy 的 Python；模型可用 YOLOv8n ONNX）
export PATH=/usr/local/miniconda3/bin:$PATH
bash RUNTIME-ASCEND-310B/scripts/convert_om.sh model.onnx RUNTIME-ASCEND-310B/models/yolov8n.om Ascend310B4 images 640 640

# 方式 A：單盒只裝 310B4 執行環境，本機 systemd 拉起任務並驗收
cp RUNTIME-ASCEND-310B/config/config.example.ini RUNTIME-ASCEND-310B/config/gate-a.ini
# 在 gate-a.ini 填入 RTSP、model_path 與告警/心跳接收端。
sudo bash RUNTIME-ASCEND-310B/install_linux.sh install RUNTIME-ASCEND-310B/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310B/install_linux.sh verify gate-a 8200

# 方式 B：單盒平台閉環（WEB + VIDEO + 310B 執行環境；同機完成接入、分析、告警）
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend310b bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**昇騰 310B4 · 叢集部署（中心平台 + 多台 310B4 算力節點）**

```bash
# 中心平台：standard / full 任選一檔，統一業務、任務編排與告警彙整
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# 每台 310B4 算力節點：安裝 CANN/驅動，建置並安裝執行環境就位（不重複部署整套中心平台）
bash RUNTIME-ASCEND-310B/install_linux.sh build
sudo install -Dm0755 RUNTIME-ASCEND-310B/build/RUNTIME /opt/easyaiot/RUNTIME-ASCEND-310B/bin/RUNTIME
sudo install -Dm0644 RUNTIME-ASCEND-310B/scripts/cann_env.sh /opt/easyaiot/RUNTIME-ASCEND-310B/bin/cann_env.sh
bash RUNTIME-ASCEND-310B/install_linux.sh preflight   # 節點側確認 ASCEND_PREFLIGHT_OK Ascend310B4 VDEC_OK

# 中心 WEB「叢集管理 → 伺服器節點」新增節點並填 SSH，平台自動安裝 Agent 並納管
# 中心 WEB「演算法任務」新增「即時影像分析（低延遲）」→ 執行環境選「昇騰 310B · DVPP + AscendCL」
#   → 選目標 SoC 的 OM → 排程策略選「指定節點」並選中 310B4 節點 → 啟動
# 告警與任務心跳由節點透過 HTTP 回傳中心 VIDEO，N 台盒子按節點橫向擴展並行分析路數
```

**業務價值**：單機部署把 DVPP 硬解、AscendCL 推論和本機告警閉環放在一台 Orange Pi AIpro 上，適合門店、工地等單點場景低成本快速試點，實測 1080p H.264 平均單幀約 13.9 ms；叢集部署由中心平台統一納管任務、模型和告警，多台 310B4 節點橫向擴展並行分析路數，原始影像留在邊緣、僅回傳告警與心跳，降低上行頻寬和中心算力壓力。兩種形態共用同一套 RUNTIME、OM 與設定資產，可從單機試點平滑升級到多節點叢集，避免重複適配和版本分叉。

**昇騰 310P1 · 獨立部署**

```bash
bash RUNTIME-ASCEND-310P/install_linux.sh build
cp RUNTIME-ASCEND-310P/config/config.example.ini RUNTIME-ASCEND-310P/config/gate-a.ini
# 在 gate-a.ini 填入 RTSP、模型與告警接收端。
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install RUNTIME-ASCEND-310P/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310P/install_linux.sh verify gate-a 8200
```

**昇騰 300V（Atlas 300V / Ascend310P4）· 單機部署**

```bash
# 準備：安裝與 Ascend310P4 匹配的 CANN Toolkit、驅動與算子套件；平台單機另需 Docker 與 Huawei Ascend Docker Runtime
bash RUNTIME-ASCEND-310P/install_linux.sh build
bash RUNTIME-ASCEND-310P/install_linux.sh preflight
# 預期輸出：ASCEND_PREFLIGHT_OK Ascend310P4 VDEC_OK；decoder=auto 優先 DVPP VDEC，不可用時自動回退 FFmpeg 軟解

# 為 Ascend310P4 轉換 OM（ATC 需要帶 numpy 的 Python；AIPP 輸入寬度須為 16 的倍數）
export PATH=/usr/local/miniconda3/bin:$PATH
bash RUNTIME-ASCEND-310P/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-310P/models/yolov8n.om Ascend310P4 images 640 640

# 方式 A：單盒只裝 300V 執行環境，本機 systemd 拉起任務並驗收
cp RUNTIME-ASCEND-310P/config/config.example.ini RUNTIME-ASCEND-310P/config/gate-a.ini
# 在 gate-a.ini 填入 RTSP、model_path、classes_path 與告警/心跳接收端（target 可寫 ascend300v 或 ascend310p）
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install RUNTIME-ASCEND-310P/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310P/install_linux.sh verify gate-a 8200

# 方式 B：單盒平台閉環（WEB + VIDEO + 300V 執行環境；同機完成接入、分析、告警）
# 銀河麒麟 ARM64 用 .scripts/docker/install_linux_kylin.sh，其他 ARM 主機用 install_linux_arm.sh
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend300v bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**昇騰 300V · 叢集部署（中心平台 + 多台 300V 算力節點）**

```bash
# 中心平台：standard / full 任選一檔，統一業務、任務編排與告警彙整
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# 每台 300V 算力節點：安裝 CANN/驅動，建置並發布執行環境到 /opt/easyaiot/RUNTIME-ASCEND-310P（不重複部署整套中心平台）
bash RUNTIME-ASCEND-310P/install_linux.sh build
bash RUNTIME-ASCEND-310P/install_linux.sh preflight   # 節點側確認 ASCEND_PREFLIGHT_OK Ascend310P4 VDEC_OK
bash RUNTIME-ASCEND-310P/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-310P/models/yolov8n.om Ascend310P4 images 640 640
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install-runtime

# 中心 WEB「叢集管理 → 伺服器節點」新增節點並填 SSH，平台自動安裝 Agent 並納管
# 中心 WEB「演算法任務」新增「即時影像分析（低延遲）」→ 執行環境選「昇騰 300V · DVPP + AscendCL」
#   → 選 Ascend310P4 的 OM → 排程策略選「指定節點」並選中 300V 節點 → 啟動
# 告警與任務心跳由節點透過 HTTP 回傳中心 VIDEO，N 台盒子按節點橫向擴展並行分析路數
```

**業務價值**：Atlas 300V（飛騰 D2000、銀河麒麟 V10 ARM64、Ascend310P4）與昇騰 310P1 共用 `RUNTIME-ASCEND-310P` 及 DVPP VDEC / VPC / AIPP + AscendCL 工具鏈。單機部署把 RTSP 拉流、硬解、預處理、推論和本機告警閉環放在一台盒子上，僅裝執行環境即可脫離 Docker 與中心平台獨立運行，適合隔離網路和無人值守點位；單盒平台版增加 WEB/VIDEO 攝影機接入、任務與模型管理、告警展示，適合門店、產線等單點快速試點。叢集部署由一台中心平台（standard/full）統一管理多台 300V 節點的任務、模型與告警；影片在邊緣解碼分析，僅回傳告警、心跳與證據，降低上行頻寬和中心算力佔用，並滿足資料本地化要求。`ascend300v` 產品目標與 `ascend310p` 保持獨立，任務與 OM 模型按產品精準路由，同時共用一套執行環境原始碼，避免 310P1/300V 版本分叉。實機 300V（飛騰 D2000、銀河麒麟 V10 ARM64）已驗證 YOLOv8n OM 轉換、984 幀完整解碼推論零錯誤，以及 VDEC 探測與 FFmpeg 軟解回退。

**昇騰 300I DUO · 單機部署**

```bash
# 準備：安裝與目標 SoC 匹配的 CANN Toolkit、驅動與算子套件；平台單機另需 Docker 與 Huawei Ascend Docker Runtime
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh build
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh preflight
# 預期輸出：ASCEND_PREFLIGHT_OK Ascend310P3 VDEC_OK；若 VDEC 不可用可設 [ascend] decoder=ffmpeg

# 為目標 SoC 轉換 OM（ATC 需要帶 numpy 的 Python；模型可用 YOLOv8n ONNX）
bash RUNTIME-ASCEND-300I-DUO/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-300I-DUO/models/yolov8n.om Ascend310P3 images 640 640

# 方式 A：單盒只裝 300I DUO 執行環境，本機 systemd 拉起任務並驗收
cp RUNTIME-ASCEND-300I-DUO/config/config.example.ini RUNTIME-ASCEND-300I-DUO/config/gate-a.ini
# 在 gate-a.ini 填入 RTSP、model_path 與告警/心跳接收端。
sudo bash RUNTIME-ASCEND-300I-DUO/install_linux.sh install RUNTIME-ASCEND-300I-DUO/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh verify gate-a 8200

# 方式 B：單盒平台閉環（WEB + VIDEO + 300I DUO 執行環境；同機完成接入、分析、告警）
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend300iduo bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**昇騰 300I DUO · 叢集部署（中心平台 + 多台 300I DUO 算力節點）**

```bash
# 中心平台：standard / full 任選一檔，統一業務、任務編排與告警彙整
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# 每台 300I DUO 算力節點：安裝 CANN/驅動，建置並檢查算力卡（不重複部署整套中心平台）
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh build
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh preflight   # 節點側確認 ASCEND_PREFLIGHT_OK Ascend310P3 VDEC_OK

# 將執行環境安裝到 /opt/easyaiot/RUNTIME-ASCEND-300I-DUO；可選先轉換內建 YOLOv8n OM，install-runtime 會一併複製既有 models/*.om 和 *.names
bash RUNTIME-ASCEND-300I-DUO/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-300I-DUO/models/yolov8n.om Ascend310P3 images 640 640
sudo bash RUNTIME-ASCEND-300I-DUO/install_linux.sh install-runtime

# 中心 WEB「叢集管理 → 伺服器節點」新增節點並填 SSH，平台自動安裝 Agent 並納管
# 中心 WEB「演算法任務」新增「即時影像分析（低延遲）」→ 執行環境選「昇騰 300I DUO · DVPP + AscendCL」
#   → 選目標 SoC 的 OM → 排程策略選「指定節點」並選中 300I DUO 節點 → 啟動
# 節點上多路影片預設按 device_id=0/1 輪詢分配雙晶片；告警與任務心跳由節點透過 HTTP 回傳中心 VIDEO
```

**業務價值**：Atlas 300I Duo 單卡整合兩顆 `Ascend310P3` 晶片，本執行環境把解多工、DVPP 硬解、VPC 前處理和 AscendCL 推論全部留在卡上；VIDEO 對多路影片預設按 `device_id=0/1` 輪詢分配，讓兩顆晶片並行分析而不是閒置一顆。原始影像留在現場，僅回傳偵測結果、告警和心跳，降低上行頻寬、CPU 佔用和回應延遲。每路影片使用獨立程序，可載入最多 16 個 `.om` 模型；`vdec_channel=auto` 自動選取空閒 VDEC 通道，`decoder=auto` 在 VDEC 不可用時回退 FFmpeg 軟解，軟解畫面仍經過 DVPP VPC 和 AscendCL 推論。`/health` 回傳 `device_id`、`device_count`、`decode_ep` 和幀計數，`/metrics` 暴露吞吐與錯誤，`/stop` 支援優雅停止。在 `core` 提供的 Atlas 300I Duo 實機上，兩顆晶片各完成 984 幀硬解和推論，解碼/推論錯誤皆為 0，preflight 兩顆晶片均輸出 `VDEC_OK`。單機與叢集部署共用同一套 RUNTIME、OM 模型和設定資產，可從單機試點平滑擴展到多節點叢集，避免重複適配。

**接入本機 VIDEO**

在目標主機安裝 CANN 和華為 Ascend Docker Runtime，再執行對應晶片的 VIDEO 安裝命令。在 WEB 建立「即時影像分析（低延遲）」任務，選擇對應的昇騰執行環境、本機部署及相符的 OM 模型。

**310B**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend310b bash VIDEO/install_linux.sh install
```

**310P1**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend310p bash VIDEO/install_linux.sh install
```

**300V（共用 `RUNTIME-ASCEND-310P`）**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend300v bash VIDEO/install_linux.sh install
```

**300I DUO**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend300iduo bash VIDEO/install_linux.sh install
```

### 🚀 NVIDIA GPU 邊緣 AI 模組

`RUNTIME-NVIDIA` 讓影片 AI 熱路徑留在 GPU：NVDEC 產生 CUDA/NV12 surface，單一融合 CUDA kernel 將色彩轉換、letterbox 與正規化直接寫入 TensorRT 輸入；engine 只載入一次，每條非預設 CUDA stream 使用獨立 `IExecutionContext`，靜態模型還可把 `enqueueV3` 捕獲為 CUDA Graph。

- 影格不往返主記憶體，推理完成即釋放 NVDEC surface。
- TensorRT I/O 啟動時預先配置，環狀佇列容量固定；「零記憶體」是零主機影格複製與零無界增長，不是完全不佔 RAM/VRAM。
- 只接受在目標盒子建立的靜態 `.engine` / `.plan`；不回退 ONNX Runtime、CPU 或軟體解碼。
- VIDEO 明確提供 NVIDIA 本機即時目標，`/health` 與 `/metrics` 顯示 GPU、延遲、stream、預分配位元組與丟幀實測。

**NVIDIA RTX / Jetson AGX Orin 系統架構**

![NVIDIA RTX / Jetson AGX Orin 邊緣 AI 模組架構圖](.image/nvidia/nvidia-architecture.png)

TensorRT engine 必須依目標 GPU 架構與 TensorRT 版本在實際盒子上固化；每一路攝影機對應一個受監管任務，同一路可用 `model_path_1`、`model_path_2` 綁定多個 engine。RTX 2080 Ti、RTX 3090、RTX 4090 D、RTX 5060 Ti 的單體與集群部署命令及業務價值已集中在上方 edge 部署章節。

### 🎛️ PANEL：一體機到場當天可裝可驗，值守不必等開發遠程

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
智能物聯網項目最容易卡在「最後一公里」：機器到了現場，卻<strong>裝不起來、驗不出去、出了故障只能等開發遠程敲命令</strong>，駐場成本與驗收週期都被人拖住。PANEL 是面向集成商與現場運維的<strong>獨立交付與值守入口</strong>——按檔位一鍵裝機、看清整機健康與依賴、啓停服務與查日誌當場辦完；<strong>業務管控臺尚未就緒時，也能先把整機拉起來、守住、交出去</strong>，把「機器到場 → 平臺可用 → 可驗收」從等人變成當天可閉環。
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>縮短驗收週期</strong>：到場按 edge / mini / standard / full 選一檔即可裝機，進度與結果當場可見，少因命令記不全、步驟漏一步導致「裝一半不知卡在哪」，PoC 與正式交付都能更快過驗收</li>
  <li><strong>降低駐場與遠程成本</strong>：容器是否在跑、資源是否吃緊、日誌卡在哪一目了然，重啓、清緩存、拉鏡像不必先翻文檔再等開發支援，值守人員可自助處置常見故障</li>
  <li><strong>多項目一套口徑</strong>：同一套裝機與運維入口可複用到多臺一體機、多處機房，交付、值守、交接口徑一致，避免「每臺現場各一套口口相傳」</li>
</ul>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
📦 <strong>安裝包下載</strong>：Ubuntu / Debian、CentOS / RHEL <strong>7～9</strong>（x86 + <strong>CentOS ARM</strong>，對應 el7/el8/el9 RPM）、Windows、macOS 及 ARM / <strong>麒麟(Kylin) / 歐拉(openEuler)</strong>等目標安裝包見 <a href="https://gitee.com/volara/easyaiot/releases" style="color: #3498db; text-decoration: none; font-weight: 600;">Gitee Releases</a>。
</p>

| | | |
|:---:|:---:|:---:|
| ![系統概覽](.image/banner/panel/panel_1000.png) | ![容器管理](.image/banner/panel/panel_1001.png) | ![容器日誌](.image/banner/panel/panel_1002.png) |
| ![一鍵部署](.image/banner/panel/panel_1003.png) | ![鏡像就緒](.image/banner/panel/panel_1004.png) | ![鏡像拉取](.image/banner/panel/panel_1005.png) |
| ![系統診斷](.image/banner/panel/panel_1006.png) | ![系統維護](.image/banner/panel/panel_1007.png) | ![服務拓撲](.image/banner/panel/panel_1008.png) |

### ⌨️ TERMINAL：30+ 協議收進一個入口，值守排障不必再裝一排工具

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
現場排障最耗時的往往不是故障本身，而是工具的拼湊：SSH 一個客戶端、資料庫另裝 Navicat、Redis 再開一個、傳檔案另起 SFTP、看容器還要登伺服器敲命令——帳號、隧道、跳板各配一套，換台機器再配一遍。TERMINAL 基於開源 uniTerm 整合改名，以 <strong>30 餘種協議</strong>覆蓋遠端終端、遠端桌面、檔案傳輸、資料庫、容器五大維運場景，EasyAIoT 全套中介軟體左欄即點即連；以 Wails v3（Go + Vue 3）打成 Windows / macOS / Linux 單體應用、亦可 server 模式純 HTTP 執行，把「裝一排工具、配一堆客戶端」變成「開一個入口、連所有現場」。
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>遠端終端與桌面</strong>：SSH / Telnet / Mosh 遠端終端與本地、串口終端，密碼 / 密鑰認證 + <strong>SSH 隧道端口轉發</strong>直達內網；RDP / VNC / SPICE / X11 遠端桌面，Windows 機器不必另裝遠控也能直接進入</li>
  <li><strong>檔案傳輸</strong>：SFTP / SCP / FTP / SMB / WebDAV / S3 雙欄瀏覽，支援 <code>rz</code>/<code>sz</code> 與拖曳上傳，日誌包、取證檔案當場拉回本地</li>
  <li><strong>資料庫客戶端</strong>：MySQL / PostgreSQL / Oracle / SQL Server / Redis / MongoDB 開箱即用，庫表結構、SQL 查詢、結果集編輯、Redis 鍵值視覺化一站完成，不必另裝 Navicat / RDM</li>
  <li><strong>容器與監控</strong>：Kubernetes / Docker / Podman / nerdctl 容器終端、日誌、啟停一屏辦完，配合 CPU / 記憶體 / 磁碟 / 網路 / 行程<strong>即時監控</strong>定位資源瓶頸</li>
</ul>

| | | |
|:---:|:---:|:---:|
| ![SSH 終端](.image/banner/terminal/terminal_1002.png) | ![容器管理](.image/banner/terminal/terminal_1000.png) | ![容器日誌](.image/banner/terminal/terminal_1001.png) |
| ![服務日誌](.image/banner/terminal/terminal_1008.png) | ![資料庫表結構](.image/banner/terminal/terminal_1003.png) | ![多庫管理](.image/banner/terminal/terminal_1005.png) |
| ![SQL 查詢](.image/banner/terminal/terminal_1004.png) | ![S3 檔案瀏覽](.image/banner/terminal/terminal_1007.png) | ![Redis 管理](.image/banner/terminal/terminal_1006.png) |

### 📡 RTC：消費級攝像頭 P2P 橋接，讓「沒有 RTSP」的設備也能進平臺

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
家庭、門店與輕量安防場景裡，大量已在用的設備來自 <strong>Tapo、塗鴉、Ring、Nest、小米、Wyze、DoorBird、GoPro、Roborock</strong> 等品牌——它們普遍走廠商私有 P2P 協議，<strong>原生不提供標準 RTSP</strong>，傳統視頻監控平臺往往只能勸用戶另搭 Micam、Home Assistant 等中間件，接入鏈路長、運維割裂、AI 研判接不進來。EasyAIoT 新增獨立 <strong>RTC 模組</strong>，基於開源項目 <a href="https://github.com/AlexxIT/go2rtc" style="color: #3498db; text-decoration: none; font-weight: 600;">go2rtc</a>，<strong>一次打通上述九大品牌的取流與對講能力</strong>，把 P2P 橋接與平臺編排收成一體——消費級設備也能像國標/ONVIF 攝像頭一樣，<strong>註冊、預覽、推流轉發、掛 AI 任務、告警聯動</strong>全鏈路打通。
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
<strong>已覆蓋品牌與典型價值場景：</strong>
</p>

<table style="width: 100%; border-collapse: collapse; margin: 12px 0 20px; font-size: 14px;">
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50; width: 14%;">品牌</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50; width: 18%;">廠商 / 生態</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50; width: 28%;">典型設備</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50;">落地價值</td>
</tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Tapo</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;">TP-Link</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;">家用 IPC、室內/室外槍機、球機</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">門店、出租屋、小微店鋪<strong>低成本補盲</strong>；雲密碼直連，支持<strong>雙向對講</strong></td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Tuya</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;">塗鴉智能</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;">塗鴉生態 IPC、門鈴、室內機</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;"><strong>海量白牌/OEM 攝像頭</strong>一次納管；出海與國內塗鴉系設備統一接入</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Ring</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;">Amazon</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;">門鈴、室外機、Spotlight Cam</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">海外社區、跨境電商倉<strong>門鈴監控入平臺</strong>；帳號綁定後本地 P2P 取流，支持<strong>遠程對講</strong></td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Nest</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;">Google</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;">Nest Cam、Doorbell</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">高端住宅、涉外項目<strong>Google 生態門鈴/攝像頭</strong>納入統一值守</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>小米</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;">米家 / Mi Home</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;">米家攝像機、智能門鈴、室外機</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">國內家庭與連鎖門店<strong>存量米家設備利舊</strong>；免 Micam 中間件，直連平臺掛 AI 分析</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Wyze</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;">Wyze</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;">Wyze Cam v3/v4、門鈴、室外機</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;"><strong>極致性價比攝像頭</strong>批量入平臺；本地 P2P、支持<strong>雙向對講</strong></td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>DoorBird</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;">DoorBird</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;">智能門鈴、門口機</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">別墅、高端社區<strong>門口可視對講</strong>與平臺告警聯動</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>GoPro</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;">GoPro</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;">HERO9–12（USB / Wi-Fi）</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">巡檢、應急、運動視角<strong>機動機位</strong>；臨時機位快速入流</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Roborock</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top;">石頭科技</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;">S6/S7/Qrevo MaxV 等帶攝像頭掃地機</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;"><strong>移動視角補盲</strong>——家具底部、床底等固定攝像頭看不到的區域</td></tr>
</table>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Web 一鍵接入</strong>：管控臺「接入 RTC 攝像頭」入口，按品牌動態表單填參；Ring / Nest / 小米 / Wyze / Roborock 等 OAuth 類平臺經 go2rtc WebUI 完成帳號綁定後，複製源流 URL 即可登記</li>
  <li><strong>全鏈路已打通</strong>：WEB 註冊 → VIDEO <code>/register/device/rtc-live</code> → RTC 管理 API → go2rtc P2P 取流 → 標準 RTSP 輸出 → SRS 推流轉發 → Jessibuca 播放與 AI 分析，<strong>九大品牌同一套流程</strong></li>
  <li><strong>雙向對講</strong>：Tapo、Tuya、Ring、Wyze、DoorBird、Roborock 支持 go2rtc 雙向音頻，門鈴對講、遠程喊話與告警聯動可擴展</li>
  <li><strong>生命週期聯動</strong>：設備刪除時自動清理 go2rtc 流配置；與設備目錄、地圖布點、算法任務體系無縫銜接</li>
  <li><strong>Docker 一體化</strong>：<code>bash RTC/install_linux.sh start</code> 同時運行 go2rtc 核心與 Python 管理服務，host 網路適配 P2P 局域網直連</li>
</ul>

### 🏷️ 大模型智能標註：用業務語言定義場景，把現場知識訓練成專屬小模型

傳統自動標註通常只能輸入「人、車、安全帽」等類別詞，卻難以準確表達客戶真正關心的現場規則。EasyAIoT 新增基於 <strong>HARNESS 大模型底座</strong>的獨立大模型智能標註流程：使用者以完整自然語言描述場景，大模型理解物件、動作、關係、條件與排除項並產生結構化標註；人工審核後，平臺自動完成 YOLO 小模型訓練、發佈、綁定與批量回標。

- <strong>更貼近真實需求</strong>：不只表達「是什麼」，還能描述位置、動作、關係、成立條件及例外。
- <strong>定製化冷啟動</strong>：無需成熟模型或大量人工樣本，描述場景並審核首批結果即可開始訓練。
- <strong>理解力與效率兼得</strong>：大模型理解少量樣本的複雜語義，小模型承擔低成本、高速、邊緣化推理。
- <strong>完整可追溯閉環</strong>：場景描述 → 候選標註 → 人工審核 → 小模型訓練 → 自動發佈綁定 → 批量回標。

<strong>與 SAM3 的區別：</strong>SAM3 使用簡短視覺提示詞，擅長定位或分割「像這個目標的物體」；大模型接收完整業務描述，判斷「什麼條件下的哪個目標才是真正需要標註的」。通用目標快速提取優先使用 SAM3；涉及動作、關係、條件、例外或行業語義時優先使用大模型智能標註。

### 🔌 EDGE：C# 邊緣採集運行時，讓工業現場「採得準、上得去」

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
工控與樓宇現場常見「PLC、電錶、傳感器掛在 RS-485 或以太網側，雲平臺卻要另配一套數採軟體、協議各寫各的、配置改一次要派人到現場」——接入鏈路長、運維割裂、云邊對不上口徑。EasyAIoT 新增獨立 <strong>EDGE 模組</strong>（C#），作為<strong>可獨立部署的邊緣採集運行時</strong>：多協議採集器插件、本地調度、配置驅動解析、MQTT 對接 EasyAIoT 雲平臺，把 Modbus RTU/TCP、OPC UA 等現場測點收成統一物模型上行，雲端配置下發與屬性寫值也能直達邊緣執行。
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
<strong>與設備管理「網關」的區別：</strong>設備管理裡的網關是雲上的產品/設備類型（GATEWAY + 子設備 SUBSET 拓撲），負責建檔、影子、綁定與下發；EDGE 沒有單獨設備頁面，而是現場去<strong>當這台網關</strong>的採集進程——採上來的數落在同一套設備管理裡。另有一條路徑是 iot-sink <strong>在雲端直接輪詢</strong> Modbus/OPC UA（平臺須能訪問現場設備）；EDGE 則在現場採完只走 MQTT 上雲，適合 OT 隔離與 RS-485。當前已對齊網關屬性上下行、子設備屬性代報與配置下發，可作為現場工業網關使用；拓撲主動申報、子設備事件/服務透傳、OTA 等完整網關協議面仍在演進。
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
<strong>為何選用 C# 做邊緣物聯網採集？</strong>
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>工業現場親和</strong>：C# 在工控、SCADA、上位機領域生態成熟，Modbus、OPC UA、串口通信等協議庫與工程實踐豐富，集成商與自動化工程師上手成本低</li>
  <li><strong>強類型 + 結構化工程</strong>：測點映射、寄存器解析、配置校驗在編譯期即可發現錯誤，長期維護多協議採集器時比腳本語言更穩、更可測</li>
  <li><strong>異步併發不阻塞</strong>：<code>async/await</code> 天然適合多設備輪詢、串口/網路 I/O 併發——同一網關可同時調度數十路子設備採集，避免 Python GIL 等解釋型鏈路在高頻輪詢下的吞吐瓶頸</li>
  <li><strong>長駐服務穩定</strong>：.NET 運行時適合邊緣網關 7×24 常駐進程，記憶體與 GC 行為可預期，配合依賴注入與插件化架構，採集器熱插拔、版本迭代不必重啟整站</li>
  <li><strong>跨平臺可交付</strong>：同一套 C# 源碼可發佈至 Linux x86_64 / ARM64 工控機與邊緣盒子，單文件/自包含部署，現場裝機不必再配 Python 虛擬環境或 JVM</li>
  <li><strong>與雲平臺分工清晰</strong>：邊緣側專注「採、解、發」，DEVICE 側專注物模型與設備生命週期——C# 不承擔平臺重業務與 AI 推理，資源佔用更輕，適合掛在 RS-485 總線側或弱算力網關上獨立運行</li>
</ul>

<table style="width: 100%; border-collapse: collapse; margin: 12px 0 20px; font-size: 14px;">
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50; width: 18%;">採集器</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50;">協議 / 場景</td>
</tr>
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;"><code>modbus-rtu</code></td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">Modbus RTU（RS485/串口）——電錶、儀表、PLC 等總線側設備</td>
</tr>
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;"><code>modbus-tcp</code></td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">Modbus TCP——以太網側工控設備、變頻器、網關</td>
</tr>
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;"><code>opc-ua</code></td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">OPC UA——現代化工控與上位系統互聯</td>
</tr>
</table>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>插件化採集架構</strong>：實現 <code>ICollector</code> 即可擴展新協議；Host 統一註冊、調度與結果上報，採集邏輯與運行時解耦</li>
  <li><strong>配置雙通道</strong>：本地 <code>device-jobs.json</code> 可離線運行；雲端 MQTT <code>config/downstream/push</code> 可遠程覆蓋採集任務，現場改配置不必再派人</li>
  <li><strong>MQTT 云邊一體</strong>：以平臺 GATEWAY 身份接入——網關屬性上報、子設備屬性代報、雲端屬性寫值下行，經 EMQX 對接 DEVICE/<strong>iot-sink</strong>，子設備自動創建與影子入庫，數據在「設備管理」展現</li>
  <li><strong>獨立打包交付</strong>：<code>pack_linux.sh</code> 產出 x86_64 / ARM64 Linux 部署包，可裝於工控機、邊緣網關，與平臺主棧解耦部署</li>
  <li><strong>E2E 聯調開箱即用</strong>：<code>bash EDGE/demo/run_e2e.sh</code> 一鍵驗證採集 → MQTT 上行 → 雲端入庫全鏈路</li>
</ul>

### 🛰️ SENTINEL：集羣節點哨兵，讓「納管即就緒、調度按真能力」

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
聯邦擴容最怕「機器加進來了，卻不知道能不能接活」——視頻分析、推流轉發、模型訓練各要不同就緒條件，任務派下去才發現環境缺件，現場反覆登機裝依賴，驗收卡在「裝完跑不起來」。EasyAIoT 新增獨立 <strong>SENTINEL 模組</strong>，作為跟著每臺調度節點走的<strong>業務就緒哨兵</strong>：按勾選業務持續摸清本機是否真正可接活，把可調度能力匯聚到管控臺；缺件時可自動請求環境補齊，讓運維少登機、任務少踩坑、擴容交付當天就能驗收。
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>按業務認能力</strong>：視頻分析、推流轉發、直播接入、模型訓練、大模型、智能標註等——勾什麼業務，就盯什麼就緒度，不再按角色猜「這臺機器大概能干啥」</li>
  <li><strong>納管即監測</strong>：節點納入平臺後自動拉起哨兵巡檢，擴容當天就能看見「能不能接活」，縮短「加機器—等聯調—才發現不能用」的空窗</li>
  <li><strong>真能力驅動調度</strong>：只有環境真正就緒的節點進入可調度池，減少「派了跑不起來」的返工與客訴</li>
  <li><strong>缺件自助補齊</strong>：期望環境缺失時可自動請求平臺補齊，把現場手工裝機壓縮成平臺側閉環，值守少登伺服器</li>
  <li><strong>斷網也能擴</strong>：無公網或受限網絡現場可離線納管與環境同步，邊端擴容不被外網卡住</li>
  <li><strong>管控臺一眼可驗</strong>：組件健康與可調度功能同屏可見，驗收與排障少猜、少翻機器，交付口徑統一</li>
</ul>


### 🧭 POST：定製研判，讓「檢出」變成可運營的業務事件

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
視覺項目最容易卡在「模型已經框出人/車/物，告警卻用不起來」——區域外路過也報、正常作業也報、客戶要的是越線、滯留、人數超限，卻只能反覆改模型、停任務、等開發改代碼。EasyAIoT 新增獨立 <strong>POST 定製研判服務</strong>，把<strong>畫面感知</strong>與<strong>業務判斷</strong>拆開：檢測繼續專心「看見」，研判按任務編排「該不該報、報什麼」——規則改了不必重訓模型，分析畫面也不必跟着停，讓告警真正貼工地、園區、交通與廠區的管理口徑。
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>按任務編排研判</strong>：每個算法任務可獨立配置後處理步驟，默認先按檢測區域過濾、再進入標準告警；也可插入業務腳本或行業插件，把人數統計、越線通行、停留超時、區域滯留、多條件複合告警配成可貼現場的規則鏈，同類場景一次配好、多任務複用</li>
  <li><strong>只報業務關心的範圍</strong>：與設備「區域檢測」聯動，區域外目標自動濾掉、不會刷屏；未劃區域時不擋告警，避免「沒配區域就全啞火」。值守精力打在禁區、通道、工位等真正要管的地方，誤報與人工複核成本明顯下降</li>
  <li><strong>業務腳本與規則鏈可並存</strong>：基礎配置裏的業務腳本負責「用現場語言寫判斷」；規則頁負責過濾與步驟順序。兩條能力相互獨立、可同時啓用，交付時不必在「寫腳本」和「配步驟」裏二選一，複雜現場也能把口徑一次說清</li>
  <li><strong>行業邏輯可插拔</strong>：園區、工地、交通等差異化研判不必改平臺內核。集成商與方案商可登記、啓停自己的研判能力，並按任務掛上——同一套檢測模型服務多個客戶項目，把「每個現場改一版分析程序」變成「配規則、掛能力、驗收口徑」</li>
  <li><strong>上線前可試跑</strong>：用樣例或真實檢測事件在線回放當前規則，逐步看清「通過還是丟棄、會不會產生告警」，聯調與驗收能回答「這條規則到底攔了什麼」，少靠上線後再靠客訴調參</li>
  <li><strong>改規則即時生效</strong>：運行中的任務保存規則即可跟上新口徑，不必停分析、不必重推畫面。現場臨時改禁區、加一道判斷，值守當天就能按新標準管，縮短「等窗口停機—再改—再驗」的空窗</li>
  <li><strong>感知與研判互不拖垮</strong>：監控畫面繼續流暢分析，業務判斷按需擴展；研判失敗可選擇「本步跳過繼續告警」或「寧可不報以免錯告」，在漏報與誤報之間按現場風險偏好取值。樓面級（standard）與全棧一體機（full）默認具備該能力，輕量單機仍可先跑通檢測告警，需要深度運營時再升檔</li>
  <li><strong>四類內置研判插件（免登記）</strong>：<strong><code>line_cross</code></strong>（越線檢測，配合 <code>line</code> 檢測線與追蹤）、<strong><code>region_enter_exit</code></strong>（區域進出）、<strong><code>dwell_timer</code></strong>（停留/滯留超時）、<strong><code>headcount_gate</code></strong>（人數閾值）——可與區域閘門、放行、業務腳本及行業插件編排成貼現場的規則鏈</li>
</ul>

### 📱 ANDROID / IOS / HARMONYOS：一套前端三端殼，人手一部手機都能用

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
移動端交付常卡在「平臺覆蓋」上：只支持一個系統的 App，把現場人員鎖死在單位配發的手機上；而每多維護一套原生代碼，成本翻倍、功能還容易漂移。EasyAIoT 的移動端是 <strong>一套 uni-app 前端 + 三套原生殼工程</strong>：同一套 <strong>APP</strong> 頁面分別編譯成 <strong>ANDROID</strong>（DCloud 離線運行時 + Gradle → APK）、<strong>IOS</strong>（WKWebView 殼 + xcodebuild → .app / .ipa）、<strong>HARMONYOS</strong>（ArkWeb 殼 + hvigor → HAP）三端可安裝應用——一套業務邏輯，主流手機系統全部有原生安裝包，不必維護三套代碼。
</p>

<table style="width: 100%; border-collapse: collapse; margin: 12px 0 20px; font-size: 14px;">
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 14%;">平臺</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 34%;">殼技術</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 30%;">打包產物</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600;">一鍵腳本</td>
</tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>ANDROID</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">DCloud uni-app 離線運行時 + Gradle</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>easyaiot-&lt;版本&gt;-&lt;環境&gt;-android.apk</code></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>ANDROID/make-apk.sh</code> / <code>make-apk.bat</code></td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>IOS</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">WKWebView 殼 + xcodebuild（需 Xcode 16+）</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>.app</code>（模擬器免簽名）/ <code>.ipa</code>（真機分發）</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>IOS/make-ipa.sh</code></td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>HARMONYOS</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">ArkWeb 殼 + hvigor（DevEco Studio）</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>easyaiot-&lt;版本&gt;-&lt;環境&gt;-harmonyos.hap</code></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>HARMONYOS/make-hap.sh</code></td></tr>
</table>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>一套代碼，零分叉</strong>：三端殼共用同一套 APP 頁面與 admin-api——設備管理、即時預覽、推流轉發、算法任務、告警中心、模型推理/訓練，在 Android、iOS、鴻蒙三端與 PC 管控臺能力對齊；前端原生能力差異全部由條件編譯隔離，一處改動三端生效</li>
  <li><strong>每端都用系統原生渲染</strong>：Android 跑 uni-app 離線運行時，獲得原生 App 體驗；iOS 通過自定義協議 <code>easyiot://</code> 加載 H5 產物，頁面以「正常網頁」身份運行（ES Module、localStorage、對 admin-api 的跨域請求都與真實站點部署一致）；鴻蒙把 rawfile 資源映射為 <code>http://appassets.local/</code> 虛擬主機交給 ArkWeb——無第三方引擎、無 file:// 各種限制、無行為分叉</li>
  <li><strong>每端一條命令出包</strong>：<code>make-apk.sh</code> / <code>make-ipa.sh</code>（模擬器 .app 或真機 .ipa）/ <code>make-hap.sh</code> 依次完成版本一致性校驗 → 前端構建 → 資源同步 → 原生打包 → 命名成品；prod / test / dev 多環境各自出包互不覆蓋</li>
  <li><strong>統一管理入口</strong>：倉庫<code>.scripts/docker/mobile.sh</code> 一入口管三端——<code>status</code>（三端版本一致性 / 工具鏈就緒度 / 已有成品）、<code>build android|ios|harmonyos|all</code>、<code>bump</code>、<code>artifacts</code>、<code>clean</code>，日常操作不必分別進入各模組</li>
  <li><strong>一條命令改齊五處版本號</strong>：APP manifest + Android build.gradle + <code>dcloud_control.xml</code> + iOS pbxproj（Debug/Release）+ 鴻蒙 <code>app.json5</code>——<code>.scripts/docker/mobile.sh bump 1.0.1 101</code> 一次改齊並回讀校驗；各端打包腳本在五處不一致時直接拒絕出包，寧可不出包也不出錯包</li>
  <li><strong>成品命名即規範</strong>：全小寫 kebab-case <code>easyaiot-&lt;版本&gt;-&lt;環境&gt;-&lt;平臺&gt;.&lt;格式&gt;</code>，排序穩定便於歸檔，對對象存儲 / CDN 與 CI 製品歸集最友好；<code>mobile.sh artifacts/clean/status</code> 同時兼容新舊兩種命名</li>
  <li><strong>CI 友好的流水線拆分</strong>：任何 Linux runner 都能先跑 <code>--skip-native</code> 完成前端構建與資源同步，再把同步好的工程交給 macOS runner（iOS）或自託管 DevEco runner（鴻蒙）做最後原生編譯——一條流水線三端出包，不必每台機器都裝平臺工具鏈</li>
  <li><strong>簽名與分發齊備</strong>：Android 用內置 <code>iot.jks</code> 簽名（DCloud AppKey 已登記）；iOS 模擬器包免帳號，真機 / App Store 包自動簽名 + Team ID；鴻蒙 DevEco 內可自動生成調試簽名，發行簽名走 AppGallery Connect</li>
  <li><strong>每端文檔與排查齊全</strong>：各模組自帶 README，覆蓋環境準備（JDK / Xcode 16+ / DevEco）、版本管理、簽名與 FAQ 排查表；三端統一指南見 <a href="MOBILE.md" style="color: #3498db; text-decoration: none; font-weight: 600;">MOBILE.md</a></li>
</ul>

### 🎯 四檔硬體，一套平臺

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
很多智能物聯網項目走到落地時都會卡住：<strong>功能做全了，小機器裝不下；爲了裝得下，又得砍能力、拆版本、維護多套部署包。</strong> EasyAIoT 用同一套平臺化解這一矛盾——從 <strong>edge 極簡單機合裝</strong>，到 <strong>邊緣盒子點上智能、AI 一體攝像頭上牆即分析、AIoT 智能全棧一體機一箱配齊全鏈路</strong>，四類最常見的現場硬體各選一檔即可，同一套軟體貫穿從「先跑起來」到單點試點、樓面覆蓋再到全棧交付，不必拆版本。
</p>

| 選型 | 典型硬體（舉例） | 推薦記憶體 | 你能做到什麼 | 實測驗證 |
| :-- | :-- | :--: | :-- | :--: |
| **edge** 邊緣單機版 | <strong>輕量邊緣單機</strong>（2 GB 工控機、舊筆記本、雲上最小機型、門店試裝機） | ≥ 2 GB | <strong>一台機器閉環先跑通</strong>（單體模式）：WEB + VIDEO + RUNTIME；攝像頭接入、即時分析、智能告警；零 DEVICE，登入由 VIDEO 主導；選集群模式則只裝算力、接入中心 | 約 **1.02 GB**，餘量近 1 GB |
| **mini** 邊緣精簡版 | <strong>邊緣盒子</strong>（8 GB 工控機、門店安防一體機、工地現場網關） | ≥ 8 GB | <strong>一個點位裝上就有智能</strong>：攝像頭接入、即時分析、智能告警、模型推理；事件面與 standard/full 一致（Gateway + iot-sink + EMQX） | 約 4–6 GB，餘量充足 |
| **standard** 標準版 | <strong>AI 一體攝像頭</strong>（智能攝像終端、帶算力 AI 監控攝像頭、多目 AI 分析一體機） | ≥ 16 GB | <strong>每路攝像頭即智能節點</strong>：多路攝像頭上牆即可樓面/園區級覆蓋，設備、規則、算力統一編排，多場景並行運營；<strong>POST 定製研判</strong>讓告警貼現場口徑 | 約 10 GB，運行平穩有餘量 |
| **full** 完整版（預設） | <strong>AIoT 智能全棧一體機</strong>（企業級全棧智控一體機、行業物聯網全棧主機、雲邊端一體智能平臺一體機） | ≥ 20 GB | <strong>一箱配齊 IoT + 視頻 + AI</strong>：設備納管、海量接入、智能分析、指揮研判一體化，全量能力長期穩跑；含 <strong>POST 定製研判</strong>與對外業務流轉 | 約 14 GB，全能力開啓仍留足餘量 |

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
<strong>edge 部署入口</strong>請見上方 edge 部署章節和各執行環境章節，其中列出單體及集群部署命令。
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>安裝選型與資源符合性（實測）：</strong>
</p>

| | |
|:---:|:---:|
| ![邊緣單機 edge](.image/deploy-profile-edge.png) | ![邊緣盒子 mini](.image/deploy-profile-mini.png) |
| ![AI 一體攝像頭 standard](.image/deploy-profile-standard.png) | ![全棧一體機 full](.image/deploy-profile-full.png) |

#### 🧠 AI能力

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>RUNTIME 高速執行層</strong>：把「看圖、算圖、推圖」從解釋型語言鏈路裏抽出來，用 <strong>原生二進制</strong>貫通<strong>拉流 → 解碼 → 推理 → 告警回傳 → 帶框推流</strong>。相對 Python 執行路徑，避開 GIL 與多進程編排開銷，同等硬件上<strong>同機路數更高、端到端時延更低、CPU/內存更省</strong>；即時 / 抓拍 / 巡檢與多路原畫轉發共用同一套執行能力，默認 <code>executor=cpp</code>。業務上可做到：園區 NVR 數十路先保證「看得清、不卡頓」，再按需只對重點通道開 AI；原畫預覽與帶框研判同屏切換、互不拖垮；平臺（VIDEO/WEB）繼續管設備編排、告警歸檔與權限，執行層專注吞吐與時延——擴路、加場景不必先換整機</li>
  <li><strong>高性能推流轉發</strong>：面向「要先把畫面鋪滿大屏 / 分屏，不必每路都開算法」的真實交付——NVR 批量通道、樓宇多點位可一鍵建轉發任務，默認走 <strong>RUNTIME</strong> 高性能路徑（亦可切兼容模式），讓多路原畫以更低資源開銷穩定上牆。原畫觀看與 AI 研判可同設備並行：值守既能看未標註實況，也能切到帶框結果；算法啓停後轉發策略自動跟進，少一次手工改配置、少一輪聯調返工。配套並排預覽能力，驗收時直接對比延時與標註效果，縮短「裝完還要對半天畫面」的週期</li>
  <li><strong>平臺名稱與 Logo 全觸點自定義</strong>：同一套 EasyAIoT 部署到現場後，用戶看到的應是「自己的平臺」，而不是通用產品名。監控大屏內置可視化「平臺標識設置」，管理員在界面中即可完成品牌替換——管理後臺可改平臺名稱與 Logo（同步側邊欄、瀏覽器標題）；監控大屏可獨立設置指揮標題；登入頁可自定義名稱、Logo、表單標題及淺色/深色背景圖，三處視覺統一、即時生效，並支持保存與一鍵重置。
    <ul style="margin: 5px 0; padding-left: 20px;">
      <li><strong>對系統集成商與方案商</strong>：省去前端改膚、二次開發與發版成本；PoC 演示與正式交付可快速切換爲客戶品牌，同一套代碼支撐多客戶項目，縮短回款週期、提高方案複用率</li>
      <li><strong>對政府、園區、醫院等行業終端用戶</strong>：登入頁、指揮大屏與日常管理後臺均呈現本單位名稱與標識，領導視察與對內推廣更有歸屬感與公信力，符合機關、事業單位及大型企業的資訊化品牌展示要求</li>
      <li><strong>對私有化部署與運維團隊</strong>：現場安裝後當場配置即可驗收，無需等待開發排期；多客戶演示或階段性試點結束後可一鍵恢復初始設置，降低運維切換與重複部署成本</li>
    </ul>
  </li>
  <li><strong>YOLO26 新一代目標檢測能力</strong>：平臺內置最新一代目標檢測能力，開箱即可用於即時畫面分析與抓拍識別，在相同硬體條件下可接入更多路攝像頭、響應更快、誤報更少。支持從數據採集、標註、訓練到上線推理的完整閉環，幫助用戶以更低成本持續迭代專屬檢測模型，快速覆蓋安全帽佩戴、人員闖入、煙火隱患等各類常見安防與工業場景，讓「看得準、算得快、擴得動」成爲預設可用能力</li>
  <li><strong>YOLO26 人體姿態分析</strong>：在目標檢測能力之上新增人體關鍵點與骨架姿態分析，開箱即用，支持圖片、視頻與攝像頭即時流三種輸入方式。圖片模式可同步輸出骨架標註與人數統計；視頻模式支持進度跟蹤與結果下載；攝像頭模式可對接 RTSP/RTMP 即時取流，將姿態識別結果疊加推流回顯，便於遠程盯防與行爲研判。模型推理頁提供「姿態分析」與「目標檢測」一鍵切換，適用於工地作業規範、健身動作評估、人羣聚集態勢感知等需要「看清人體結構與動作形態」的場景，讓平臺從「框出目標」進一步走向「理解姿態」</li>
  <li><strong>多協議攝像頭接入支持</strong>：全面支持 GB28181 和 ONVIF 兩大主流視頻監控協議，實現標準化設備接入與管理。GB28181 作爲中國國家標準，完美適配國內主流監控設備；ONVIF 作爲國際通用標準，廣泛兼容全球主流品牌攝像頭。通過雙協議支持，平臺能夠無縫對接現有監控系統，實現設備的即插即用、自動發現與統一管理，大幅降低設備接入門檻，提升系統兼容性與擴展性，爲大規模攝像頭部署提供堅實的技術基礎。此外，新增 NVR 同網段/跨網段批量掃描、註冊與統一管控能力，覆蓋海康、大華、華爲、螢石、小米等主流品牌，支持基於設備原生協議的網段發現、一鍵登記及通道批量導入；對於米家等原生不支持 RTSP 的消費級攝像頭，可通過 <strong>RTC 模組（go2rtc 橋接）</strong>納入同一平臺，進一步降低大規模監控設備的接入與運維成本</li>
  <li><strong>大疆機場 / 無人機空中視角接入</strong>：突破固定攝像頭「只能看地面、難覆蓋廣域」的布控侷限，將大疆司空體系下的機場與無人機高空畫面納入平臺統一視頻與 AI 研判閉環。流媒體模組提供「接入大疆直播」能力：支持<strong>司空 API 開啓直播</strong>與<strong>手動直播源</strong>兩種接入方式——API 模式一鍵拉起廠家直播流並自動登記設備；手動模式則支持直接填入 RTSP / RTMP / HTTP-FLV / HLS 等直播源。接入後空中畫面可與國標/ONVIF 固定點位同屏共管，管理者可像管理固定攝像頭一樣調閱機場與飛行器實況，並進一步掛接即時 AI 分析、告警聯動與證據留存，快速覆蓋廣域巡查、應急勘察、周界補盲等傳統固定點位難以觸及的場景，顯著縮短「發現異常—鎖定現場—聯動處置」的響應鏈條，讓智慧安防從平面布控升級到天地一體協同感知</li>
  <li><strong>RTC 消費級攝像頭 P2P 橋接</strong>：一次打通 <strong>Tapo（TP-Link 家用/門店 IPC）、Tuya（塗鴉系白牌海量設備）、Ring / Nest（海外門鈴生態）、小米米家（國內家庭存量利舊）、Wyze（高性價比補點）、DoorBird（高端門口對講）、GoPro（機動巡檢機位）、Roborock（掃地機移動視角）</strong> 九大品牌——它們原生均不支持標準 RTSP，RTC 模組基於 go2rtc 提供 P2P 橋接與統一管理 API。Web 管控臺「接入 RTC 攝像頭」按品牌動態引導填參或 OAuth 綁定，一鍵完成 go2rtc 流註冊、VIDEO 設備登記與 SRS 推流轉發；橋接後與國標/ONVIF 專業攝像機<strong>同屏共管、同掛 AI 任務、同走告警聯動</strong>，把「家裡/門店已在用的攝像頭」和「項目裡的專業攝像機」納入同一套視頻研判體系</li>
  <li><strong>即時對講與雲臺遠控</strong>：打破「只能看、不能管」的傳統監控侷限，值守人員在即時預覽同屏即可完成語音喊話與雲臺操控——無需切換系統、不必親臨現場，即可遠程溝通、引導疏散或制止違規行爲，把響應從「派人到場」壓縮到「開口即達」。雲臺操控讓攝像頭隨心轉向、變焦聚焦，突發情況可迅速對準事發區域、放大細節，形成「看得清、指得準、喊得到」的一體化現場處置閉環。全面兼容 GB28181 與 ONVIF 設備，利舊現有監控資產，無需額外購置對講主機或第三方軟體，讓存量攝像頭即刻具備遠程溝通與靈活調度能力，顯著降低系統孤島與值守成本</li>
  <li><strong>POST 定製研判（可編排後處理）</strong>：突破「只能檢出、難以研判」的能力瓶頸，由獨立 <strong>POST</strong> 服務承接業務研判層，將畫面感知結果轉化爲可運營、可追責、可統計的業務事件。算法任務內即可編排規則鏈：默認按檢測區域過濾後再告警，並可疊加業務腳本與行業插件，靈活定義人數統計、越線通行、停留超時、區域滯留、多條件複合告警等場景，無需反覆調整模型即可適配工地安監、園區安防、交通管控等差異化需求。上線前可用樣例事件試跑規則、看清攔什麼、會不會告警；運行中改規則即時生效，不必停分析。感知與研判彼此獨立、並行運轉——畫面持續流暢分析，業務邏輯按需擴展，研判結果自動沉澱並驅動精準告警，顯著降低誤報漏報與人工複核成本。業務人員專注規則表達，集成商可插拔行業能力，平臺負責分發執行與規模承載，讓「看得見」真正走向「判得清、管得住、用得起來」</li>
  <li><strong>多中心節點 × 多工作節點聯邦集羣</strong>：面向跨區域、多機房與雲邊協同部署，平臺採用「N 箇中心節點 + N 個工作節點」聯邦架構——中心節點統一編排，工作節點承載算力與媒體執行，可橫向擴展。每個中心節點納管本域工作節點，支持流媒體、音視頻轉碼、視頻分析、模型推理與訓練等能力的遠程分發與一鍵部署；多中心可互聯同步，集羣泳道視圖直觀呈現「中心—工作」拓撲與資源水位。算法任務、自動標註流水線、推流轉發等工作負載按節點角色與 GPU 能力智能調度，讓海量路數接入、高併發推理與分佈式訓練在同一集羣中協同運轉，真正做到「納得進、分得清、擴得開、管得全」</li>
  <li><strong>SENTINEL 集羣節點哨兵</strong>：面向聯邦擴容與跨機房算力池，解決「機器加進來了、卻不知道能不能接活」的交付痛點——按業務功能持續摸清每臺節點的就緒度與可調度能力，任務只派到真正就緒的機器；缺件時可自動請求環境補齊，無公網現場也能離線納管擴容，讓集羣真正做到「納得進、認得清、派得準、少登機」</li>

  <li><strong>SAM 零啓動自動標註編排流水線</strong>：面向「尚無標註樣本、尚無可用檢測模型」的冷啓動場景，平臺集成 SAM 開放詞彙分割能力，提供一鍵無人值守標註流水線。系統按策略自動串聯攝像頭抽幀採集、文本提示首批標註、達標後自動觸發 YOLO 微調訓練、量產階段以 YOLO 高速推理爲主並對漏檢樣本智能切換 SAM 回補、按進度週期性迭代訓練及數據集自動打包導出，完整貫通「採—標—訓—導」閉環。支持任務暫停恢復與本地/集羣算力彈性調度，配合可視化策略配置與運行日誌，幫助用戶從零樣本、零模型起步快速沉澱專屬檢測能力，讓「開口定義類別、坐等模型成型」成爲數據集建設的預設可用路徑</li>
  <li><strong>萬級彈性算力集羣與橫向擴容池</strong>：面向超大規模 AI 與視頻業務，構建雲邊端一體的分佈式算力底座，將算法任務、推流轉發、算法服務、模型訓練與推理統一納入橫向負載均衡與彈性伸縮體系。新增伺服器一鍵納管入網即可成爲可調度算力單元，調度中樞按資源水位與業務壓力自動分發任務、平衡負載，實現從百路到萬路攝像頭、從單機到萬級節點的線性擴容——無需重複部署與手工調參，讓海量路數接入、高併發推理與分佈式訓練在同一算力池中協同運行，真正做到「擴得動、跑得穩、管得住」</li>
  <li><strong>分佈式存儲驅動（計算 + 存儲雙集羣解耦）</strong>：突破傳統「每台節點本地目錄掛載、路徑寫死、擴容必改配置」的存儲瓶頸，平臺以<strong>集羣事件驅動</strong>替代原始本地目錄驅動——Export 就緒、客戶端掛載、主從切換、多集羣橋接等存儲狀態變更以事件自動感知與聯動，抓拍、錄像、告警證據與模型資產統一寫入分佈式 NFS 集羣，業務層無需關心底層掛載細節。計算與存儲<strong>雙集羣分離解耦</strong>：算力側全面擁抱 <strong>C++ RUNTIME</strong> 高速執行鏈路，存儲側獨立構建可橫向無限擴容的 NFS 集羣池，算力擴容與存儲擴容互不綁死、各按水位獨立伸縮。配套集羣泳道、拓撲視圖與多集羣橋接同步能力，新增節點一鍵納管即可加入存儲域，讓海量路數接入下的「算得動」與「存得下」同步成立，真正做到「算存分離、各自擴容、事件聯動、管得齊、擴得開」</li>
  <li><strong>天地圖空間可視化與以圖研判</strong>：接入國家天地圖，將攝像頭、告警與人車識別能力匯聚到一張地圖，讓監控從「看畫面」升級爲「看全局」。流媒體與告警模組均提供「地圖分佈」視圖，配合設備目錄樹按區域聚焦，一眼掌握卡口布局與在線狀態；支持地圖點選、地點搜索與批量導入座標，國標通道、NVR 通道與直連攝像頭均可快速完成布點，讓每路畫面都有清晰的空間歸屬。告警事件自動關聯攝像頭座標上圖展示，可按時間、事件類型、任務與業務標籤篩選，選中即可查看抓拍與錄像，幫助值守人員從「哪裏出事」快速切入處置。結合人臉庫與車牌庫識別能力，可將同一目標在多個點位上的命中記錄串聯成空間脈絡——<strong>以人尋跡</strong>，還原重點人員在布控範圍內的出現路線與活動範圍；<strong>以車尋跡</strong>，串聯過車記錄，快速定位車輛行經路徑與停留區域，爲尋人找車、巡防布控與事後覆盤提供直觀線索。移動類設備還支持軌跡回放，按時間軸重現巡邏與行進路線；矢量地圖與衛星影像隨心切換，自動適應視野，讓管理者以地圖爲綱、以圖爲媒，更快發現異常、鎖定目標、指揮調度</li>
  <li><strong>Qwen / DeepSeek 多卡部署</strong>：支持將 Qwen、DeepSeek 等大語言模型以多卡並行方式部署上線，可按集羣靈活調度 GPU 算力，實現模型實例的彈性擴縮與負載均衡，滿足高併發推理與長上下文場景下的穩定服務能力</li>
  <li><strong>視覺大模型智能理解</strong>：集成QwenVL3視覺大模型，支持對即時視頻畫面進行深度視覺推理與語義理解，能夠對畫面內容進行智能分析與場景理解，提供更豐富的視覺認知能力，實現從像素級感知到語義級理解的跨越</li>
  <li><strong>攝像頭即時畫面 AI 分析</strong>：面向 RTSP/RTMP 即時視頻流提供從拉流、解碼、模型推理到結構化出數與告警聯動的全鏈路分析能力；默認可由 <strong>RUNTIME</strong> 承接（與抓拍、巡檢共用同一執行器體系），以毫秒級響應將畫面變化即時轉化爲可檢索、可研判的結構化檢測事件，並<strong>默認推送帶框檢測流</strong>供值守切換研判。觀看（原畫）與算法（檢測畫）鏈路相互獨立，兼顧預覽清晰度與高路數併發吞吐；分析結果可無縫銜接檢測區域、佈防時段、人臉/車牌識別及可編排後處理規則，將傳統「人盯屏、事後翻」的值守模式升級爲「機器全時盯、異常秒推送、證據自動留」，讓即時視頻從被動觀看真正變爲主動感知與智能研判的基礎設施</li>
  <li><strong>攝像頭智能巡檢</strong>：面向路數多、值守人力有限的監控場景，提供分屏巡檢與設備目錄批量巡檢能力，對大規模攝像頭進行輪巡式 AI 分析。支持輪詢、連接池、混合三種調度模式——可按設定間隔自動抓拍、運行檢測模型並聯動告警與人臉/車牌識別；混合模式下焦點路常駐盯防、背景路輪巡，兼顧重點布控與全域覆蓋。巡檢進度即時可見，抓拍自動留存，支持從分屏畫面或設備目錄一鍵拉起數百路巡檢，以「少連接、廣覆蓋、快發現」的方式，將傳統人工逐屏翻看的值守模式升級爲智能化自動巡檢</li>
  <li><strong>雲邊端一體算法預警監控大屏</strong>：提供統一的雲邊端一體化算法預警監控大屏，即時展示設備狀態、算法任務運行情況、告警事件統計、視頻流分析結果等關鍵資訊，支持多維度數據可視化展示，實現雲端、邊緣端、設備端的統一監控與管理，爲決策者提供全局視角的智能監控指揮中心</li>
  <li><strong>人臉識別與人臉庫管理能力</strong>：支持在攝像頭任務中靈活開啓人臉識別能力，提供人臉庫與人臉特徵管理體系，支持樣本/特徵的新增、查詢、更新、刪除與高效檢索。支持對抓拍畫面進行人臉比對與身份檢索，完整記錄匹配結果、抓拍圖片、攝像頭位置資訊與設備上下文，便於後續人員軌跡追溯、安防取證與多維度統計分析</li>
  <li><strong>車牌識別與車牌庫管理能力</strong>：支持在監控任務中一鍵啓用車牌識別，自動從過車畫面中識別車牌資訊，並與自建車牌庫即時比對。可靈活維護白名單、黑名單及業務標籤，車輛命中規則時即時告警聯動，幫助實現出入口通行管控、重點車輛布控、訪客與固定車輛分類管理等需求。支持自動收錄新出現車牌、完整留存抓拍與匹配記錄，便於事後查車、軌跡覈對與證據留存；識別過程與原有視頻分析並行運行，不影響監控與告警主流程的穩定性和即時性</li>
  <li><strong>設備檢測區域繪製</strong>：提供可視化的設備檢測區域繪製工具，支持在設備抓拍圖片上繪製四邊形和多邊形檢測區域，支持區域與算法模型靈活關聯配置，支持區域的可視化管理、編輯、刪除等操作，支持快捷鍵操作提升繪製效率，實現精準的區域檢測配置，爲算法任務提供精確的檢測範圍定義</li>
  <li><strong>智能聯動告警機制</strong>：支持檢測區域、佈防時段和事件告警的三重聯動機制，系統會智能判斷檢測到的事件是否同時滿足指定的檢測區域範圍、處於佈防時段內且匹配告警事件類型，只有同時滿足這三個條件時纔會觸發告警，實現精準的時空條件過濾，大幅降低誤報率，提升告警系統的準確性和實用性</li>
  <li><strong>告警工單（AI 告警責任閉環）</strong>：讓「AI 報出告警」真正落到「有人負責、有流程跟進、有結果可查」。告警落庫後按<strong>路由規則</strong>自動匹配（告警對象/事件/任務/設備/邊緣節點多條件組合），命中即自動生成<strong>告警工單</strong>併發起處理流程——無需人工盯屏派單，責任直接到人。工單依託平台內置的<strong>流程編排能力</strong>（可視化流程設計器：審批、會簽、抄送、條件分支、並行分支、超時提醒等節點自由組合），支持通過/拒絕/退回/委派/轉辦/加簽等審批動作與站內信/APP 待辦提醒（deepLink 一鍵直達審批詳情），每條告警的處置狀態、當前責任人、耗時全程留痕，形成「告警—工單—處置—覆核」完整閉環；存量告警也可手動補發起工單兜底，避免漏處置</li>
  <li><strong>大規模攝像頭管理</strong>：支持百級攝像頭接入，提供採集、標註、訓練、推理、導出、分析、告警、錄像、存儲、部署等全流程服務</li>
  <li><strong>算法任務管理</strong>：支持創建和管理即時、抓拍、巡檢等類型的算法任務，每個算法任務可靈活綁定抽幀器和排序器，實現精準的視頻幀提取與結果排序
    <ul style="margin: 5px 0; padding-left: 20px;">
      <li><strong>即時算法任務</strong>：用於即時畫面分析，支持 RTSP/RTMP 流處理；執行後端默認 <code>executor=cpp</code>（拉起 <strong>RUNTIME</strong>，默認推帶框 AI 流並回傳告警/心跳），亦可選 <code>python</code> 兼容路徑</li>
      <li><strong>抓拍算法任務</strong>：用於抓拍圖像分析；默認亦可走 <code>executor=cpp</code>（RUNTIME SnapScheduler / Cron），對抓拍畫面智能識別</li>
      <li><strong>巡檢算法任務</strong>：面向多路輪巡與連接池調度；默認亦可走 <code>executor=cpp</code>（RUNTIME PatrolScheduler），以「少連接、廣覆蓋」完成批量 AI 巡檢</li>
    </ul>
  </li>
  <li><strong>數據集標註與多格式數據集管理</strong>：內置可視化圖像標註工作臺，支持矩形框、多邊形等標註形態，以及標註類別管理與進度跟蹤；全面兼容 YOLO、COCO、ImageFolder 等主流數據集格式的靈活導入與導出，並打通雲平臺數據集通道，支持雲端數據集的一鍵導入與同步導出，貫通「數據採集—人工標註—模型訓練—部署推理」全流程閉環</li>
  <li><strong>多卡訓練、斷點續訓與節點側部署</strong>：突破「有卡用不上、任務控不住、中斷成果丟」的訓練瓶頸，打通多卡算力利用、任務可控調度與節點側部署，讓現場 GPU 真正用得上、訓練任務真正控得住。平臺可自動識別並調度伺服器全部 GPU，用戶可在訓練頁按需選擇單卡或多卡；兼容多種常見數據集格式，支持大容量本地數據集上傳，訓練失敗後仍可保留原始數據快速重試。訓練進度全程可見，任務可停可續，本地與遠程訓練失敗時也能及時回退並給出清晰反饋，讓「訓練—發佈—使用」閉環更順暢可靠</li>
  <li><strong>推流轉發</strong>：支持在不啓算法的情況下直接觀看攝像頭即時畫面；多路批量推送、NVR 通道自動建任務開箱可用。默認走 <strong>RUNTIME</strong> 高性能路徑，多路原畫更省資源、更易上牆，適合「大屏先鋪滿、重點通道再開 AI」；特殊環境可切 Python/FFmpeg 兼容模式</li>
  <li><strong>GPU 探測、負載分配與多卡協同</strong>：平臺具備 GPU 資源探測與智能分配能力，可自動識別可用 GPU 數量，並依據各卡即時負載將視頻編解碼與算法推理任務動態調度到多卡並行執行，在保障穩定性的前提下提升多路流處理吞吐與算力利用率，實現多卡場景下的畫面編解碼與模型推理協同</li>
  <li><strong>智能傳輸協議與拉流高可靠</strong>：在 RTSP 等拉流鏈路上，系統可按場景自動選擇合適的傳輸方式以兼顧時延與穩定性。當出現灰屏、解碼異常或畫面停滯時，自動觸發重連與鏈路恢復，降低長時間花屏、卡死對業務的影響</li>
  <li><strong>觀看與研判雙通路</strong>：把「大屏/分屏看原畫」與「算法看結果」拆開調度——值守側優先保證畫面清晰、流暢；研判側獨立輸出帶框結果，兩邊互不搶路、互不拖垮。同一攝像頭可同時保留實況與分析畫面，值班切換更自然，擴路時也不必在「看得清」和「算得動」之間二選一</li>
  <li><strong>模型服務集羣推理</strong>：支持分佈式模型推理服務集羣，實現智能負載均衡、故障自動切換與高可用保障，大幅提升推理吞吐量與系統穩定性</li>
  <li><strong>佈防時段管理</strong>：支持全防模式和半防模式兩種佈防策略，可靈活配置不同時段的佈防規則，實現精準的時段化智能監控與告警</li>
  <li><strong>OCR與語音識別</strong>：提供高精度文字識別與語音轉文本能力，支持多語言識別</li>
  <li><strong>多模態視覺大模型</strong>：支持物體識別、文字識別等多種視覺任務，提供強大的圖像理解與場景分析能力</li>
  <li><strong>LLM大語言模型</strong>：支持RTSP流、視頻、圖像、語音、文本等多種輸入格式的智能分析與理解，實現多模態內容理解</li>
  <li><strong>模型部署與版本管理</strong>：支持AI模型的快速部署與版本管理，實現模型一鍵上線、版本回滾與灰度發佈</li>
  <li><strong>多實例管理</strong>：支持多個模型實例的併發運行與資源調度，提高系統利用率與資源利用效率</li>
  <li><strong>攝像頭抓拍</strong>：支持攝像頭即時抓拍功能，可配置抓拍規則與觸發條件，實現智能抓拍與事件記錄</li>
  <li><strong>抓拍空間管理</strong>：提供抓拍圖片的存儲空間管理，支持空間配額與清理策略，確保存儲資源合理利用</li>
  <li><strong>錄像空間管理</strong>：提供錄像文件的存儲空間管理，支持自動清理與歸檔，實現存儲資源的智能管理</li>
  <li><strong>抓拍圖片管理</strong>：支持抓拍圖片的查看、檢索、下載、刪除等全生命週期管理，提供便捷的圖片管理功能</li>
  <li><strong>設備目錄管理</strong>：提供設備樹形目錄管理，支持設備分組、層級管理與權限控制，實現設備的有序組織與精細化管理</li>
  <li><strong>告警錄像</strong>：支持告警事件自動觸發錄像功能，當檢測到異常事件時自動錄製相關視頻片段，提供完整的告警證據鏈，支持告警錄像的查看、下載和管理</li>
  <li><strong>告警事件</strong>：提供完整的告警事件管理功能，支持告警事件的即時推送、歷史查詢、統計分析、事件處理與狀態跟蹤，實現告警全生命週期管理</li>
  <li><strong>錄像回放</strong>：支持歷史錄像的快速檢索與回放功能，提供時間軸定位、倍速播放、關鍵幀跳轉等便捷操作，支持多路視頻同步回放，滿足事件回溯與分析需求</li>
  <li><strong>告警回查與抓拍圖庫 AI 分析</strong>：啟用盒子定時抓拍後，值班人員可依攝影機和時間回查告警前後的照片，了解人員從哪裡來、車輛往哪裡走，並匯出關鍵畫面存證。懷疑有事件漏報時，可依裝置和時間範圍篩選圖庫圖片，交由 AI 批次分析，減少人工逐張查看的工作量。</li>
</ul>

#### 🌐 IoT能力

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
許多項目把 IoT 做成「設備臺賬 + 報文中轉」，結果是：能連上，卻管不住；能上報，卻推不動；能告警，卻看不清現場；有數了，卻展不成屏、對不上工藝。EasyAIoT 把 IoT 定位爲<strong>感知—理解—決策—執行</strong>閉環裏的執行神經：傳感器與執行器提供「數」，攝像頭與 AI 提供「圖」，可視化大屏與工藝組態把「數」變成可指揮的態勢，規則與影子把兩者擰成可運營的業務動作——讓平臺不只「看得見」，更能「展得成屏、看得懂工藝、管得住、控得準、擴得開」。
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>可視化管理</strong>：設備測點、告警與業務指標若只停在列表與報文裏，領導看不全、值班看不清、彙報還得另做 PPT——數據價值卡在「能採不能展」。平臺將可視化項目、模板中心、素材庫、數據源與服務部署收攏爲一套能力：把物聯網數據拖拽拼成園區態勢、產線 KPI、設備運行等可運營大屏，草稿可改、成熟可發、發佈可投——讓 IoT 從「後臺有數」升級爲「前臺有屏」，指揮研判與對外展示不必再外掛一套大屏工具</li>
  <li><strong>可視化項目全生命週期</strong>：大屏工程若散落在個人電腦與臨時連結裏，交接必亂、版本必丟、上線必扯皮。平臺統一管理大屏項目的創建、編輯、預覽、發佈與下線，表格/卡片雙視圖隨手盤點，已發佈與未發佈一眼可分——誰在做、做到哪、能不能投屏，項目狀態可盤、可交、可驗收，把「做一張屏」變成可運營的交付資產</li>
  <li><strong>可視化模板中心</strong>：每個項目都從空白畫布重做，交付週期必然被設計與聯調拖長。成熟的園區總覽、工廠態勢、設備看板等模板可沉澱複用，新建項目一鍵套用再微調——同類場景少從零畫起，PoC 與多項目複製更快、口徑更統一，把「會做一次」沉澱成「能交付多次」</li>
  <li><strong>可視化素材與數據源治理</strong>：圖標、背景、視頻素材各項目私藏一份，數據接口各屏各寫一套，後期必出現風格打架、字段對不上。素材庫集中歸檔可複用視覺資產，數據源統一掛接設備與業務接口——同一套素材風格、同一套數據口徑服務多張大屏，改一處多處受益，少重複建設、少口徑扯皮</li>
  <li><strong>可視化發佈與服務部署</strong>：大屏做好卻投不出去，等於白做。項目確認發佈後可關聯服務部署，按場景投放到指揮中心、值班室或對外展示入口，預覽與正式投放同一套工程——從「編輯態」到「值班態」有明確出口，驗收與日常值守不再靠臨時連結與口頭約定</li>
  <li><strong>組態管理</strong>：工業與樓宇現場最怕「錶盤一堆、工藝看不懂」——電錶、閥門、罐體液位有讀數，值班卻對不上管線與工序，異常只能口頭對圖、靠經驗猜。平臺提供 Web 組態能力，將設備測點綁定到水廠工藝總貌、產線運行看板、廠區管網拓撲、配電室電力監視等工藝畫面，編輯與預覽同入口、發佈即可值班——讓「數」落回「圖」，工藝狀態一目瞭然，值守從翻表猜事變爲對着工藝圖研判與處置</li>
  <li><strong>組態畫面即時監視與有限控制</strong>：純列表監控「看得見點位卻看不見流程」，異常定位慢、跨班交接難、現場培訓靠師傅帶。組態運行態把關鍵測點動畫到罐體、閥組、電機與開關上，趨勢與狀態同屏刷新，必要時可在畫面側完成啓停、復位等有限操作——新人也能對着圖上手，班組交接看同一套畫面，異常從「找點位」壓縮到「看工藝」，把工控現場真正納入可值守、可交代、可擴展的日常運營</li>
  <li><strong>產品模型管理</strong>：物聯網落地最貴的往往不是買設備，而是每接一類設備就重配一遍檔案。平臺以產品爲同類設備模板，支持創建、啓停、檢索與表格/卡片雙視圖，應用場景、廠商、型號一次配好——後續擴容直接套用產品模板，不用再逐臺從零填寫，同類設備一次建檔、多臺複用，把「設備接入成本」從線性增長壓成可複製資產</li>
  <li><strong>多類型產品建模</strong>：現場同時存在直連終端、邊緣網關、網關子設備與視頻設備時，若用同一套接入路徑硬套，拓撲必亂、協議必錯。平臺按直連、網關、網關子設備、視頻四類形態分開建產品，邊緣匯聚、直連終端與視頻設備各走各的接入路徑——拓撲不會混、協議不會配錯，爲後續規模化納管打好正確的產品骨架</li>
  <li><strong>產品接入協議與認證配置</strong>：每臺設備單獨約定協議與鑑權，是聯調返工的重災區。平臺在產品級一次定稿接入協議（MQTT / TCP / HTTP / Modbus-TCP / Modbus-RTU / OPC UA）、數據格式、認證方式與加解密策略，下屬設備自動繼承同一套規範——聯調時不再逐臺約定鑑權與報文格式，接入規範從「人口口相傳」變成「產品級可繼承契約」</li>
  <li><strong>Modbus-TCP 工業以太網接入</strong>：面向電錶、PLC、變頻器等以太網側工控設備，平臺內置 Modbus-TCP 主站採集能力，按產品/設備配置接入參數與測點即可上線——讀數自動匯入設備影子與在線狀態，寫值與屬性下發貫通，讓工業測點與物聯網物模型、規則引擎、告警聯動同一套閉環，不必再外掛獨立數採軟體</li>
  <li><strong>Modbus-RTU 串口現場接入</strong>：大量現場儀表仍掛在 RS-485 總線，若只能走 TCP 網關轉換，接入成本與故障點都會翻倍。平臺支持 Modbus-RTU 串口主站採集，適配虛擬串口與真實串口場景——總線側設備同樣納入統一納管與上下行控制，補齊「以太網進不了、串口又管不住」的現場空白</li>
  <li><strong>OPC UA 工業互聯接入</strong>：面向現代化工控與上位系統互聯場景，平臺支持 OPC UA 客戶端接入，完成訂閱/讀寫配置——複雜設備模型可映射爲平臺物模型屬性，上行採集與下行寫點與現有設備影子、規則鏈、消息推送無縫銜接，讓 OPC UA 現場資產真正進入「看得見、控得住、可聯動」的 AIoT 運營體系</li>
  <li><strong>EDGE C# 邊緣採集運行時</strong>：面向工控現場可獨立部署的邊緣採集模組——以 C# 插件化採集器承接 Modbus RTU、Modbus TCP、OPC UA 等協議，本地調度採集、配置驅動解析，經 MQTT 與 DEVICE/<strong>iot-sink</strong> 雲平臺對接。它對應設備管理中的 GATEWAY 角色（而非另開一套設備頁）：現場匯聚、雲上納管；已覆蓋網關/子設備屬性上下行與配置下發，拓撲與子設備事件/服務透傳等仍在演進。可打包發佈至 x86_64 / ARM64 Linux 工控機與邊緣網關，實現「現場採得準、雲端管得住」的云邊協同閉環</li>
  <li><strong>物模型屬性定義</strong>：大屏、規則、告警若各寫一套測點名，後期必然互相聽不懂。平臺先把設備能上報、能讀寫的測點定清楚，支持標準模板與自定義，草稿改完再發布——大屏、規則、告警從此認同一套字段，「能看哪些量」有統一語義，測點名各說各話的返工從根上被掐掉</li>
  <li><strong>物模型服務定義</strong>：遠程啓停、復位若每做一個動作就寫一次性接口，控制面必然碎片化。平臺把設備可被遠程調用的服務及入參出參寫成契約，草稿編輯、發佈後生效——「能遠程做什麼」按契約填參即可，不必再爲每個動作堆一次性接口，控制能力可複用、可審計</li>
  <li><strong>物模型事件定義</strong>：設備會上報哪些業務事件若不事先約定，告警口徑必然前後打架。平臺先約定事件類型，草稿發佈後統一生效——事件日誌與規則觸發共用同一語義，「會發生哪些事」有統一口徑，告警不會各說各話</li>
  <li><strong>物模型發佈管控</strong>：模型改動若直接打到在線設備，一次誤操作就可能衝擊整批終端。平臺讓模型改動先落草稿，確認發佈才推到設備側——改模型有緩衝，未驗證改動不會直接打中現場在線設備，顯著降低誤操作風險</li>
  <li><strong>協議腳本適配</strong>：現場最難啃的不是標準 MQTT，而是各廠傢俬有報文與「只能本地工具調試」的黑盒設備。標準報文開箱即用；遇私有協議，可在平臺編寫上下行編解碼，支持模板套用、校驗、即時調試與保存熱加載——對接從「改設備固件、等廠家排期」變爲「配腳本、熱生效」，異廠家存量設備不用改固件就能納入統一物模型</li>
  <li><strong>產品接入指引</strong>：新人聯調若全靠駐場專家口頭傳，交付節奏必然卡在人身上。產品詳情內置聯調參數、鑑權、報文與驗收說明，按頁操作即可把設備驗過——按產品交付時自帶標準聯調手冊，少依賴駐場專家口述，PoC 與驗收節奏更快、更穩</li>
  <li><strong>產品關聯設備一覽</strong>：運維與驗收常因「這批設備到底覆蓋了多少、在線率怎樣」扯皮。打開產品即可看到旗下設備清單與在線狀態——在線率、覆蓋規模一眼盤清，運維與驗收各管一段、責任邊界清楚</li>
  <li><strong>設備檔案納管</strong>：散落在表格、聊天記錄與現場記憶裏的設備，盤點與移交必然失控。平臺提供設備增刪改查、按產品/標識/在線狀態檢索，表格與卡片雙視圖隨手切換——散落終端收成可檢索臺賬，盤點、移交、擴容都從一個入口進</li>
  <li><strong>設備在線與激活狀態</strong>：問題機埋在「全部設備」裏，值班只能盲翻。列表與詳情直接亮出連接狀態、激活狀態、激活時間與最後上線時間——離線機、未激活機優先浮出，運維精力先打在真正異常的設備上</li>
  <li><strong>按產品登記設備</strong>：擴容時每臺重選協議、重填鑑權，是規模化上線最大的摩擦。新建設備時綁定所屬產品，協議與場景一併繼承——登記即掛上正確產品模板，擴容複製產品即可，少了反覆選協議、填鑑權的步驟</li>
  <li><strong>工業採集接入配置</strong>：電錶、傳感等測點若還要另開數採工具配置，現場必然雙系統並行。登記工業採集類設備時可順帶配好主機、測點與採集週期——現場測點一次落檔，不必再切到別的數採工具，工業採集與平臺納管一體完成</li>
  <li><strong>設備基礎資訊檔案</strong>：換機、追責、對賬時若靠口頭確認「這是誰」，責任鏈必然斷。名稱、標識、SN、產品、版本、IP 等一機一檔沉下來——打開檔案即可確認設備身份，減少口頭確認與現場翻找</li>
  <li><strong>設備接入指引</strong>：現場聯調若仍靠翻厚文件、問專家，上線週期必然被拉長。按設備類型給出推薦命令、聯調參數、鑑權、報文與驗收說明，參數改完命令可直接複製——聯調從翻文件變成抄命令驗收，上線與 PoC 節奏更緊</li>
  <li><strong>運行狀態即時查看</strong>：值班若每次都要登設備、啃原始報文才能判斷測點是否正常，值守成本必然居高不下。按物模型把當前屬性實況攤開，表格/卡片可切換、可刷新——不登設備、不看原始報文，也能一眼判斷關鍵測點此刻正不正常</li>
  <li><strong>傳感器浮點數據預測</strong>：關鍵測點若只能事後翻歷史曲線，異常往往等「已經越界」才被看見。平臺對傳感器浮點屬性提供趨勢預測，把歷史讀數推演爲可前瞻的走勢——運維從「事後看數」升級爲「事前洞察」，爲處置爭取窗口</li>
  <li><strong>運行狀態屬性閾值配置</strong>：健康邊界若寫死在代碼或口頭約定裏，換型號、換場景就要返工。可按物模型爲運行狀態屬性配置上下閾值，邊界可定義、可複用、可精細化——設備「正常區間」成爲可治理資產，而不是散落各處的經驗值</li>
  <li><strong>閾值告警與閾值規則</strong>：超限若無人知、知了卻無法聯動，閾值配置只是擺設。測點越界自動告警，並可納入規則聯動處置——「越界即知、知則能管」，把健康邊界真正落到可運營閉環</li>
  <li><strong>中心設備關聯子設備一屏掌控</strong>：下屬設備健康態勢若要逐臺翻看，巡檢與異常響應必然慢半拍。中心設備視角一屏縱覽關聯子設備運行狀態——不用逐臺切換，現場巡檢與異常定位效率顯著提升，讓設備側真正具備「看得見數、管得住界、告得出警、看得清全局」的能力閉環</li>
  <li><strong>設備影子對照</strong>：傳統排障最痛苦的是分不清「想讓它怎樣」和「實際怎樣」。上報態、期望態與差異同屏對照，完整 JSON 可留底——排障從猜測變成對照，期望與實況是否一致一目瞭然</li>
  <li><strong>屬性期望下發</strong>：爲改一個參數專程出車，是規模化運維的典型浪費。可寫屬性批量改期望值後一鍵下發，處理中/成功/失敗全程可跟——遠程調參有回執，不必再爲改參數派人到場，少無效出車</li>
  <li><strong>物模型服務調用</strong>：啓停、復位若下達後無法確認是否執行到位，處置只能靠口頭對賬。按已發佈服務填參發起調用，指令回執可跟蹤——動作下達後能確認是否執行到位，處置過程可審計，把「口頭說控過了」升級爲「有回執的閉環」</li>
  <li><strong>離線指令排隊</strong>：弱網或短暫離線時指令直接丟，回來還得重做一遍。設備暫時離線時，指令先寫入期望影子，上線後按協議自動拉取或接收——弱網抖動不丟控制意圖，回來即補齊，少做一遍重複操作</li>
  <li><strong>子設備網關代理控制</strong>：邊緣大量終端若都要求直連平臺，接入複雜度與證書管理成本會指數上升。子設備控制經所屬網關代理下發——邊緣終端不必直連平臺也能被統一遙控，降低終端接入複雜度，讓網關真正成爲可運營的匯聚面</li>
  <li><strong>關聯攝像頭</strong>：傳感器告警若看不到現場，值守只能「聽數猜事」。物聯設備可綁定設備目錄中的攝像頭，測點與畫面點位掛上對應關係——異常一出就知道該翻哪路視頻，把「報個數」升級爲「找得到畫面」</li>
  <li><strong>分屏監控與 AI 聯動</strong>：這是 EasyAIoT 相對純 IoT 平臺的關鍵差異——純物聯「看得見數卻看不見場」，純視頻「看得見場卻控不住設備」。功能調用頁可切 1/4/9 分屏預覽關聯攝像頭，並可順手拉起 AI 分析——改參數、下指令的同時盯着現場，「數」與「圖」在同一屏裏覈實與處置，少切系統、少漏判，真正體現 AI + IoT 融合價值</li>
  <li><strong>事件日誌</strong>：告警彈窗一閃而過，事後覆盤只能靠記憶與扯皮。設備上報的資訊/警告/錯誤事件集中匯聚，可按類型、名稱、時間篩選——覆盤翻的是原始事件流，回答「現場發生過什麼」有據可依，不只靠瞬時彈窗</li>
  <li><strong>指令日誌</strong>：聯調排障最怕雙方各執一詞：指令到底下沒下到、設備認沒認。屬性設置與服務調用的處理中/成功/失敗全程留痕——聯調與排障告別口頭對賬，指令鏈路可覈對、可追責</li>
  <li><strong>設備日誌</strong>：定位固件與業務異常若還要登設備翻本地文件，排障效率必然被現場網路與權限卡住。設備側多級別日誌匯到雲端，關鍵字與時間可檢索——雲端即可定位異常，不必再登設備翻本地日誌</li>
  <li><strong>網關子設備綁定</strong>：工業與樓宇現場常見「一臺網關掛幾十上百子設備」，拓撲若靠口口相傳，擴點與故障隔離必然失控。網關可批量綁定/解綁子設備——誰掛誰一清二楚，擴點、換網關、故障隔離時責任邊界不會糊</li>
  <li><strong>Topic 能力清單</strong>：研發與集成若各拿一份通道約定，聯調必因不一致返工。按設備列出配置、影子、屬性、服務、事件、OTA、時鐘同步等上下行通道說明——對着同一份目錄對接，通道約定不一致的返工少了</li>
  <li><strong>OTA 升級包管理</strong>：補丁與固件若靠 U 盤逐臺拷貝，規模化升級幾乎不可能。軟體包/固件包統一上傳歸檔，版本號、下載、編輯、刪除與雙視圖齊全——補丁與固件放在一處可複用，不用再逐臺拷貝介質，固件成爲可管控的交付資產</li>
  <li><strong>OTA 升級策略</strong>：漏升有安全漏洞，亂升有兼容風險，是規模化設備運維的兩難。關鍵版本可打標記，升級方式可選強制或非強制——緊急修復能推到位，日常版本也不亂升，漏升與兼容風險可控</li>
  <li><strong>規則鏈管理</strong>：業務聯動規則散落各處、無法集中啓停，誤觸發與閒置鏈路必然增多。規則新增、啓停、批量刪除與列表/卡片管理齊全——業務聯動鏈路集中開關，閒置規則隨時關掉，誤觸發少一截</li>
  <li><strong>規則鏈可視化編排</strong>：現場業務天天在變——閾值要調、聯動要加——若每次都等開發寫死，響應永遠慢半拍。鏈式畫布上按意圖串聯數據流轉、條件判斷與下游動作——場景改動拖拽即可落地，不必再等開發排期，把「設備數據進來之後怎麼辦」交給業務人員配置</li>
  <li><strong>規則導入導出</strong>：成熟規則若不能帶走，每個項目都要從零重寫。規則支持導入導出——跨環境遷移、多項目複用直接帶走，成熟規則沉澱爲可複製的交付資產</li>
  <li><strong>消息配置</strong>：換通知通道、改帳號若還要動業務代碼，運維必然被開發卡住。通知通道與消息基礎設置集中維護——換通道、改帳號只動配置，不動業務代碼</li>
  <li><strong>消息模板</strong>：告警話術臨時拼寫，既易出錯也難統一口徑。郵件、短信、企業微信、釘釘、飛書、Webhook 等渠道各自維護模板——文案一次定稿多處複用，告警話術統一，少臨時拼文案出錯</li>
  <li><strong>消息推送</strong>：再準的檢測、再完整的設備事件，若堵在系統裏等人翻，價值等於零。按渠道創建推送任務，可先測試再正式啓動——告警與業務事件直接落到責任人日常辦公入口，不堵在系統裏</li>
  <li><strong>推送歷史</strong>：通知是否發出、是否觸達若無記錄，審計與優化只能靠猜。各渠道推送記錄可回看——發出沒有、觸達沒有有據可查，審計與觸達策略優化都有底</li>
  <li><strong>通知用戶與分組</strong>：關鍵告警全員刷屏會造成告警疲勞，該到的人收不到又會漏報。維護通知用戶與分組，按角色、班次精準觸達——該到的人收得到，全員刷屏的告警疲勞也少了，讓「感知—研判—通知—處置」真正閉環到人</li>
  <li><strong>TRANSFORM 多向業務流轉</strong>：平臺側告警、設備事件與業務結果若只能停在 EasyAIoT 內部，對接 MES / ERP / CRM / WMS 等系統仍要按項目定制接口，交付週期與返工成本都會被放大。TRANSFORM 把「轉給誰、按什麼規則轉、字段怎麼對上、投沒投到」收成可配置能力：數據目的、轉發規則與映射模板一次配好即可複用，投遞過程可監控、可回看——多方系統對接從「每家寫一次定制接口」變成「按約定配通、按軌跡驗收」，讓平臺數據真正進入客戶既有業務閉環</li>
</ul>

#### 📱 移動端APP

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>跨端覆蓋</strong>：手機、小程序與 App 多端可用，運維與管理不必綁在工位前，現場也能即時查看與處置</li>
  <li><strong>能力對齊</strong>：移動端與 PC 管控臺業務能力一致，換端不換功，管控體驗無縫銜接</li>
  <li><strong>設備管理</strong>：多種接入方式統一納管，列表與通道一目瞭然，點開即可即時看圖，外出巡檢同樣心中有數</li>
  <li><strong>推流轉發</strong>：隨時創建與啓停轉發任務，掌握節點與各路畫面狀態；多路原畫可高效上屏，外出也能調度視頻資源</li>
  <li><strong>算法任務</strong>：即時與抓拍算法任務隨手啓停，檢測成效隨時掌握，異常發現不必等回辦公室</li>
  <li><strong>告警中心</strong>：告警隨手檢索，抓拍與錄像即點即看，移動值守也能快速覈實與跟進</li>
  <li><strong>模型管理</strong>：模型上線狀態一眼可查，部署進展心中有數</li>
  <li><strong>模型推理</strong>：現場傳圖即得識別結果，臨時覈驗與抽檢不必回 PC</li>
  <li><strong>模型訓練</strong>：訓練進度隨時盯，必要時遠程一鍵叫停，避免無效算力空轉</li>
  <li><strong>個人中心</strong>：帳號、租戶與應用偏好集中管理，多端使用各得其便</li>
  <li><strong>流暢觀看</strong>：即時畫面與告警錄像在移動端流暢回放，低延時、不卡頓，移動值守體驗不打折</li>
  <li><strong>持續在線</strong>：登入狀態自動保持，少被打斷、少重複登入，讓「雲邊端智能管控」真正觸達手機與小程序</li>
</ul>

#### 💻 IDEA 在線 IDE

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>瀏覽器即開發</strong>：基於 code-server 提供 VS Code 風格在線 IDE，默認 clone 完整 EasyAIoT 倉庫，貢獻者不必先配本機環境即可改代碼、跑模組級驗證、提交 PR</li>
  <li><strong>獨立門戶與多人在線</strong>：操作臺獨立運行於 <code>:9300</code>，與 WEB 管控臺解耦；一人一 Docker 工作區，端口池 13338–13437 支持多人同時在線；管控臺懸浮球一鍵跳轉門戶</li>
  <li><strong>六語言工具鏈對齊本機</strong>：預裝 <strong>JDK 21</strong>、Node 22、Python、Go、CMake/C++、.NET 8，覆蓋 WEB / DEVICE / AI / RUNTIME / EDGE 的閱讀、輕改與模組級驗證</li>
  <li><strong>AI 共創</strong>：預裝 GitHub Copilot（用自己的 GitHub 帳號登入，平臺不代持密鑰）；無 Copilot 訂閱時可自備 OpenAI 兼容 API Key，經 Continue 輔助改代碼；工具欄可分屏打開 HARNESS AI 助手，拖文件自動 <code>@</code> 引用，邊改邊問</li>
  <li><strong>本機發佈</strong>：按工作區改動路徑建議待發模組，一鍵執行構建並替換本機正在跑的同名容器，刷新現網即可驗收，縮短「改完—看到效果」的閉環</li>
  <li><strong>OAuth 與閒置回收</strong>：支持 Gitee / GitHub 登入（可強制），一人一區綁定帳號；閒置默認 8 小時自動停機，心跳與打開 IDE 會刷新活躍時間，避免算力空轉</li>
  <li><strong>貢獻閉環</strong>：綁定個人 fork → 開分支改代碼 → 推送到 fork → 向官方倉提交 PR</li>
</ul>

### 🔌 LLM 統一閘道 — 一套協定，接入全部主流大模型廠商

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
平台將各大廠商大模型統一收斂到一套 OpenAI 相容協定（<code>/v1/chat/completions</code>）。同一時刻僅啟用 1 個大模型，頁面內全部 AI 能力（圖像/影片理解、自動標註、對話）一鍵切換；新增廠商零程式碼——模板註冊表加一條即可。首次部署自動播種預置模板資料（佔位金鑰 <code>sk-placeholder-*</code>、未啟用），編輯中填入真實 API 金鑰即可啟用，全流程有介面引導。
</p>

| 廠商 | 模板識別 | 模型識別（建議清單） | 說明 |
| :-- | :-- | :-- | :-- |
| DeepSeek | `deepseek` | deepseek-v4-flash、deepseek-v4-pro、deepseek-v4-flash-vision-exp | 100 萬上下文，官方 API |
| 阿里雲百煉 | `dashscope` | qwen3.8-max、qwen3.7-max/plus/flash、qwen3.6-plus/flash、qwen3.5-plus/flash、qwen3.5-omni-plus/flash、qwen3-vl-plus/flash、qwen-vl-max | OpenAI 相容模式端點 |
| 智譜 GLM | `zhipu` | glm-5.3、glm-5.2、glm-5.1、glm-5-turbo、glm-5、glm-4.7、glm-4.7-flash、glm-4.5-flash、glm-4-plus/flash/air、glm-4v-plus/flash、glm-ocr | v4 端點 |
| OpenAI | `openai` | gpt-5.6-sol、gpt-5.6、gpt-5.6-sol-pro、gpt-5.6-terra、gpt-5.6-luna、gpt-5.5、gpt-5.4-mini、gpt-4.1-mini | 自動相容 max_completion_tokens |
| Kimi（月之暗面） | `kimi` | kimi-k2.6、kimi-k2.7-code | K2 系列強制 temperature=1 |
| Claude（Anthropic） | `claude` | claude-opus-4-7/4-6/4-5、claude-sonnet-4-6/4-5、claude-haiku-4-5 | 官方為 Messages 協定，經 OpenAI 相容轉發/閘道接入 |
| Anthropic 相容 | `anthropic` | — | 自填 OpenAI 相容轉發端點 |
| 自訂 | `custom` | — | 任意 OpenAI 相容端點 |

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>預置模板資料</strong>：全新部署自動播種 6 條模板（DeepSeek / 百煉 / GLM / OpenAI / Kimi / Claude）；佔位金鑰未替換前，啟用與連線測試均被攔截引導，不會出現無效 401</li>
  <li><strong>其他服務直接使用</strong>：平台將當前啟用模型暴露為 OpenAI 相容端點（<code>POST /v1/chat/completions</code>、<code>GET /v1/models</code>），任何 OpenAI SDK 憑 Bearer Token 即可呼叫</li>
  <li><strong>呼叫韌性</strong>：順序參數降級（temperature → max_completion_tokens）、SSE 串流、依廠商獨立逾時</li>
</ul>

### 🤖 RAG 知識庫與智能體

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
在 LLM 統一閘道之上，平台將業務文件轉化為<strong>可問答的知識資產</strong>，並封裝為可對話的<strong>智能體</strong>——從知識沉澱、檢索回答到頁面內與 IDE 內的智能助手，一條鏈路打通。
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>知識文件 → 片段 → 知識集</strong>：上傳 TXT / Markdown / CSV / JSON / LOG 檔案（UTF-8、≤10MB），自動切片寫入 Milvus 向量索引；片段可編輯、可獨立啟停檢索，跨文件組合成為可複用的知識集</li>
  <li><strong>RAG 專家（智能體）</strong>：組合多個知識集、設定角色指令與歡迎語即可開聊——回答引用<code>【資料 N】</code>，資料不足不編造，模型不可達時自動降級為純檢索</li>
  <li><strong>混合檢索</strong>：Milvus 向量檢索與關鍵字（類 BM25）打分融合；內建 <code>local-hash</code> 離線 Embedding，無外部 Key 也能跑通全鏈路</li>
  <li><strong>AI 助手</strong>：業務頁懸浮助手即問即查；HARNESS 對話式助手嵌入 IDEA 在線 IDE，拖檔自動 <code>@</code>、分屏共創，並經 MCP + Cursor Skill 複用到 Cursor 等開發環境</li>
</ul>

### 🧠 大模型告警後處理（LLM 研判）— 讓「檢出」變成「可信」

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
傳統視覺演算法解決了「看見」，卻把「信不信」留給了人——安全帽、越線、明火、睡崗的偵測框每天刷屏，值守要逐條點開圖片人工複核，誤報淹沒真警情，真警情又怕漏掉。EasyAIoT 把<strong>大模型語意理解接入告警鏈路</strong>：演算法任務可配置<strong>大模型後處理規則</strong>，命中規則的告警自動進入獨立研判佇列，由多模態大模型逐條查看現場圖片（或短影片），給出<strong>「確認成立 / 判定誤報」的結論、信心度與理由</strong>並回寫告警——值守從「逐圖盯幀」變成「只看結論」，把高頻誤報擋在通知之外。
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>獨立非同步研判佇列</strong>：規則匹配後經 Kafka 投遞、非同步執行，研判慢、模型抖動都不阻塞告警落庫與通知鏈路；研判失敗只記日誌，絕不拖垮主流程</li>
  <li><strong>抽檢與限流控成本</strong>：命中規則的告警按<strong>抽檢比例</strong>（如 10% = 每 10 條抽 1 條）進入大模型佇列，疊加<strong>同任務最小研判間隔</strong>防止高頻事件重複呼叫；未命中抽檢或被限流的告警自動標記「未抽檢 / 限流跳過」，大模型費用與告警量脫鉤，量再大成本也可控</li>
  <li><strong>圖片 / 影片雙研判</strong>：預設看圖研判，可切換短影片研判並設定事件前後視窗與切片最大時長；錄影缺失時自動回退圖片研判，鏈路不斷</li>
  <li><strong>門控通知（二次判斷）</strong>：對誤報敏感的任務開啟後，<strong>大模型確認事件成立才發送通知，判定誤報則直接抑制</strong>——把「告警風暴」收斂成「精準提醒」，值班手機不再被誤報轟炸</li>
  <li><strong>失敗策略按現場取值</strong>：模型呼叫失敗時可選 <code>skip</code>（不改動原結果）/ <code>confirm</code>（放行通知）/ <code>reject</code>（抑制通知），在漏報與誤報之間按現場風險偏好取值，寧缺毋濫還是寧濫毋缺由你定</li>
  <li><strong>可綁定智能體與模型</strong>：研判可掛載 RAG 專家（攜帶知識庫上下文作答），也可單獨指定大模型、覆蓋研判提示詞、強制 JSON 結構化輸出，與 LLM 統一閘道一鍵切換廠商</li>
  <li><strong>結論完整回寫與展示</strong>：研判狀態（確認成立 / 誤報 / 研判中 / 研判失敗 / 未抽檢等）、信心度、理由與結構化屬性全部回寫告警；WEB 與 APP 告警列表帶狀態標籤、可按「已抽檢 / 未抽檢 / 各結論」篩選，研判詳情彈窗一屏查看圖片、結論、理由與執行資訊</li>
</ul>

### 📦 內置 AI 模型

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
平臺開箱即用，內置多種面向安防監控、工業現場、智慧交通等場景的預訓練模型，可在算法任務中直接選用，快速完成部署與推理，無需從零訓練即可覆蓋常見視覺檢測需求。
</p>

| 模型名稱 | 推理格式 | 基礎模型 | 能力說明 |
| :-- | :--: | :--: | :-- |
| 安全帽模型 | ONNX | YOLOv8 | 檢測作業人員是否佩戴安全帽 |
| 睡崗模型 | PyTorch | YOLOv8 | 識別崗位人員睡崗、脫崗等異常行爲 |
| 人模型 | PyTorch | YOLOv8 | 通用人體檢測，用於畫面中人員的識別與定位 |
| 車牌模型 | ONNX | YOLOv8 | 識別車輛號牌資訊 |
| 反光衣模型 | PyTorch | YOLOv8 | 檢測作業人員是否穿着反光衣 |
| 火焰模型 | PyTorch | YOLOv8 | 識別明火、火焰等火災隱患 |
| 吸菸模型 | PyTorch | YOLOv8 | 識別人員吸菸行爲 |
| 打電話模型 | ONNX | YOLOv8 | 識別人員打電話、使用手機等行爲 |
| 道路積水模型 | ONNX | YOLOv8 | 識別道路積水、路面積水等異常狀況 |
| 口罩模型 | ONNX | YOLOv8 | 檢測人員是否正確佩戴口罩 |
| 跌倒檢測模型 | ONNX | YOLOv8 | 識別人員跌倒等異常姿態 |
| 人臉檢測模型 | ONNX | YOLOv8 | 檢測畫面中人臉位置，支撐人臉識別鏈路 |

### 💡 技術理念

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
我們認爲沒有任何一個編程語言能夠擅長所有事情。EasyAIoT 用六種編程語言混編，按場景分工：Java 負責平臺架構、Python 負責 AI 算法與模型轉換、C++ 負責視頻執行、Go 負責協議網關、TypeScript 負責管控界面、C# 負責邊緣工業數採，云管、算法、執行、協議、界面與現場採集各歸其位，構成完整的云邊端技術閉環。
</p>

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
Java擅長構建穩定可靠的平臺架構，卻不適合網路編程與AI開發；Python擅長網路編程與AI算法，卻在高路數、低時延的幀級執行上容易碰到 GIL 與進程開銷瓶頸；C++擅長高性能任務執行，卻不宜承擔平臺架構與算法編排；Go擅長高併發網路編程與協議實現，卻不宜承擔平臺管控與AI算法；TypeScript擅長複雜前端交互與類型安全的工程化界面，卻不宜承擔後端高性能計算與AI推理；C#擅長工業協議採集與邊緣運行時編排，強類型保障測點映射與協議解析可靠，<code>async/await</code> 支撐多設備併發輪詢，.NET 跨平臺發佈適配 x86/ARM 工控現場，工控/SCADA 生態成熟、集成商上手快，卻不適合承擔雲平臺核心業務與AI算法。六種語言各司其職、揚長避短，實現頗具挑戰，使用卻極其便捷。
</p>

![EasyAIoT 技術架構與語言分工](.image/iframe2.jpg)

<a name="architecture-data-flow"></a>

### 🔄 模組數據流轉

![模組資料流轉](.image/iframe3.jpg)

<a name="architecture-labeling"></a>

### 🤖 零樣本標註技術

SAM3 依目標詞為首批影像產生候選框或遮罩。HARNESS 接收自然語言的場景描述，由視覺模型依動作、關係和條件產生候選框。抽檢人員修正標註並確認通過後，可啟動 YOLO 小模型訓練並綁定資料集。啟用接力後，小模型會依信心分數門檻批次標註其餘影像。

![零樣本標註與小模型接力](.image/iframe4.jpg)

<a name="architecture-model-delivery"></a>

### 📦 多晶片模型交付

AI 非同步執行匯出任務，將成功產生的晶片產物依原模型與目標型號登記。各編譯環境可獨立部署，VIDEO 在準備演算法任務時，依選定的執行環境取得權重與類別。

![多晶片模型交付](.image/easyaiot-model-delivery-architecture.png)

[晶片、執行環境目標與模型產物對照](.image/easyaiot-runtime-architecture.png)

<a name="architecture-deployment"></a>

### 🏗️ 項目架構特點

edge 單體在同一台主機上完成視訊接入、推論、告警與回放。mini 提供站點級的輕量平臺。standard 與 full 由 iot-node 根據 SENTINEL 回報的能力管理算力節點，VIDEO 依任務檢查執行環境與權重產物。錄影和擷取影像可使用獨立規劃的共享 NFS。

**中心指派 GPU 伺服器**。中心使用 `standard` 或 `full`，加入伺服器並確認 SENTINEL 在線。先在目標機準備 `RUNTIME-NVIDIA`，並在該機建置與 GPU 和 TensorRT 版本相符的引擎。

在中心 WEB 建立即時 C++ 分析任務，選擇 **指定節點** 和 **NVIDIA**，確認執行環境及模型就緒後啟動。自動排程使用通用 `RUNTIME`，GPU 優先設定影響節點選擇。查看 [`/metrics`](RUNTIME-NVIDIA/README.md)，確認 `inferred` 持續增加且 `errors` 為 0。

**獨立盒子按需回報**。在本機設定視訊來源和模型，並由本機服務管理任務。以 [NVIDIA 設定範例](RUNTIME-NVIDIA/config/config.example.ini) 為例，將 `heartbeat_url` 設為 `<中心 VIDEO 位址>/video/algorithm/heartbeat/realtime`，將 `[task]` 的 `id` 設為 [VIDEO 既有任務 ID](VIDEO/app/blueprints/algorithm_task.py#L329)，讓中心依 `task_id` 關聯心跳。依模組選用 HTTP 或 MQTT 告警，帶框視訊可推至 SRS。瑞芯微的 MQTT Agent 可另行回報溫度與負載。

![雲邊部署與任務排程](.image/easyaiot-edge-deployment-architecture.png)

<div style="margin: 30px 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white;">

<p style="font-size: 16px; line-height: 1.8; margin: 0; font-weight: 500;">
🌟 真開源不易，如果這個項目對您有幫助，請您點亮一顆Star再離開，這將是對我最大的支持！<br>
<small style="font-size: 14px; opacity: 0.9;">（在這個假開源橫行的時代，這個項目就是一個異類，純靠愛來發電）</small>
</p>

</div>

### 🌍 在地化支持

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT積極響應在地化戰略，全面支持在地化硬體和作業系統，爲用戶提供安全可控的AIoT解決方案。已覆蓋 <strong>麒麟(Kylin) / 歐拉(openEuler)</strong> 等國產作業系統的部署與 PANEL 安裝包交付。
</p>

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0;">

<div style="padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🖥️ 伺服器端支持</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>完美兼容海光（Hygon）x86架構處理器</li>
  <li>支持在地化伺服器硬體平臺</li>
  <li>提供針對性的性能優化方案</li>
  <li>確保企業級應用的穩定運行</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">📱 邊緣端支持</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>普通開發板也可就地承擔智能值守</li>
  <li><strong>EDGE</strong> C# 邊緣採集可獨立部署於工控機與 RS485 現場</li>
  <li>現場輕裝上陣，無需爲每處網點堆疊重存儲</li>
  <li>開箱即可智能化，縮短邊緣上線週期</li>
  <li>算力隨點位鋪開，告警與證據自動匯聚上雲</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🖱️ 作業系統支持</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>兼容<strong>麒麟(Kylin) / 歐拉(openEuler)</strong></li>
  <li>支持方德（Founder）等在地化Linux發行版</li>
  <li>適配統信UOS等主流在地化作業系統</li>
  <li>提供完整的在地化部署方案</li>
</ul>
</div>

</div>

## 🎯 適用場景

<img src=".image/适用场景.png" alt="适用场景" style="max-width: 100%; height: auto; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">

## 🧩 項目結構

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT 由 WEB、APP、DEVICE、EDGE、SENTINEL、VIDEO、RTC、AI、MODEL-CONVERTER、RUNTIME、POST、VISUALIZE、TWIN、TRANSFORM、PANEL、IDEA、HARNESS、SITE、TERMINAL 等核心模組組成，並配套 COMPILE 多平臺打包交付能力：
</p>

<table style="width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 14px;">
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50; width: 20%;">模組</td>
<td style="padding: 15px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50;">描述</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>SITE模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>官方價值入口</strong>：面向訪客、集成商與終端客戶的獨立官方網站，把「雲邊端一體化」講清楚——先理解價值，再進入下載與部署</li>
    <li><strong>縮短認知路徑</strong>：產品特性、四檔硬體選型、安裝包入口與文件導覽同站完成，減少「翻倉庫、問人、找包」的溝通成本</li>
    <li><strong>支撐選型決策</strong>：按 edge / mini / standard / full 呈現輕量單機、邊緣盒子、AI 一體攝像頭與全棧一體機適用場景，幫助現場按硬體能力一次選對檔位</li>
    <li><strong>引流到落地</strong>：官網與演示環境、開源倉庫、Releases 安裝包形成閉環，讓「看懂 → 試用 → 下載 → 裝機」可連續完成</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>WEB模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>統一管控界面</strong>：前端管理界面，提供統一的用戶交互體驗</li>
    <li><strong>多協議設備接入嚮導</strong>：IPC / NVR / 國標 / RTC 平台分 Tab 引導，支持 ONVIF 掃描、跨網段掃描、手動 RTSP、大疆直播與消費級攝像頭 P2P 接入</li>
    <li><strong>RTC 平台接入</strong>：「接入 RTC 攝像頭」快捷入口，按 <strong>Tapo / Tuya / Ring / Nest / 小米 / Wyze / DoorBird / GoPro / Roborock</strong> 九大品牌動態表單填參，OAuth 平台引導至 go2rtc WebUI 完成綁定</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>APP模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>跨端覆蓋</strong>：一套建設、多端觸達，手機、小程序與 App 均可使用</li>
    <li><strong>能力對齊</strong>：與 PC 管控臺業務能力一致，支持多租戶切換</li>
    <li><strong>設備管理</strong>：直連攝像頭、GB28181、NVR、RTC 消費級攝像頭等多協議統一納管，在線狀態與通道瀏覽，設備詳情內一鍵即時預覽</li>
    <li><strong>推流轉發</strong>：推流任務創建、啓停、節點狀態與多路畫面查看；支持高性能 / 兼容模式按現場切換</li>
    <li><strong>算法任務</strong>：即時/抓拍算法任務列表、啓停控制與檢測/幀數統計</li>
    <li><strong>告警中心</strong>：告警事件檢索、抓拍圖預覽、告警錄像點播回放</li>
    <li><strong>模型與 AI</strong>：模型列表與部署狀態、移動端圖片推理工作臺、訓練任務進度監控與停止</li>
    <li><strong>個人中心</strong>：個人資料、帳號安全、常見問題、意見反饋與應用設置</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>ANDROID / IOS / HARMONYOS模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>一套前端三端殼</strong>：APP uni-app 頁面分別打成 Android（DCloud 離線運行時 + Gradle → APK）、iOS（WKWebView 殼 + xcodebuild → .app / .ipa）、鴻蒙（ArkWeb 殼 + hvigor → HAP）可安裝應用，主流手機系統同一套業務邏輯</li>
    <li><strong>一鍵出包</strong>：<code>make-apk.sh</code> / <code>make-ipa.sh</code> / <code>make-hap.sh</code> 帶版本一致性校驗；prod / test / dev 多環境各自出包</li>
    <li><strong>統一管理</strong>：<code>.scripts/docker/mobile.sh</code> 承擔 status / build / bump / artifacts / clean；<code>bump</code> 一次改齊五處版本號，版本不一致拒絕打包</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>DEVICE模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>設備管理</strong>：設備註冊、認證、狀態監控、生命週期管理</li>
    <li><strong>產品管理</strong>：產品定義、物模型管理、產品配置</li>
    <li><strong>協議支持</strong>：MQTT、TCP、HTTP、Modbus-TCP、Modbus-RTU、OPC UA 等多種物聯網與工業協議</li>
    <li><strong>設備認證</strong>：設備動態註冊、身份認證、安全接入</li>
    <li><strong>規則引擎</strong>：數據流轉規則、消息路由、數據轉換</li>
    <li><strong>數據採集</strong>：設備數據採集、存儲、查詢與分析</li>
    <li><strong>節點編排</strong>：計算/媒體節點納管、連通檢測、工作負載調度與媒體節點池分配</li>
    <li><strong>可視化後臺</strong>：統一管理大屏/組態項目、模板、素材、數據源與服務部署，為可視化編輯器與工藝組態提供工程管理與發佈能力</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>EDGE模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>為何選用 C#</strong>：強類型測點映射、異步多設備併發輪詢、7×24 長駐穩定、Linux x86/ARM 跨平臺自包含發佈，工控生態成熟、集成商上手快</li>
    <li><strong>C# 邊緣採集運行時</strong>：獨立部署的邊緣側採集服務，插件化採集器 + 本地調度 + 配置驅動解析</li>
    <li><strong>多協議採集器</strong>：內置 Modbus RTU（RS485/串口）、Modbus TCP、OPC UA 採集器，可按任務擴展 <code>ICollector</code> 插件</li>
    <li><strong>MQTT 云邊對接</strong>：以設備管理 GATEWAY 身份接入，屬性上報、子設備屬性代報、雲端配置下發（<code>config/downstream/push</code>）與屬性寫值下行，對接 DEVICE/<strong>iot-sink</strong>；數據在同一套設備管理展現，與雲端工業輪詢（平臺直連現場設備）互補——EDGE 適合 OT 隔離與 RS-485 現場</li>
    <li><strong>配置雙通道</strong>：本地 <code>device-jobs.json</code> 與雲端 MQTT 配置推送均可驅動採集任務</li>
    <li><strong>Linux 打包發佈</strong>：<code>pack_linux.sh</code> 產出 x86_64 / ARM64 獨立部署包，適配工控機與邊緣網關</li>
    <li><strong>聯調開箱</strong>：內置 E2E Demo，一鍵驗證採集 → MQTT 上行 → 雲端入庫；配套雲平臺對接能力</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>SENTINEL模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>業務就緒哨兵</strong>：跟著每臺調度節點走，按勾選業務持續摸清本機是否真正可接活</li>
    <li><strong>納管即監測</strong>：節點納入平臺後自動開始巡檢，擴容當天即可驗收就緒度</li>
    <li><strong>可調度能力匯聚</strong>：把「能不能跑某類業務」匯總到管控臺，調度按真能力下發</li>
    <li><strong>缺件自助補齊</strong>：期望環境缺失時可自動請求平臺補齊，減少現場登機裝機</li>
    <li><strong>斷網友好擴容</strong>：無公網或受限網絡現場可離線納管與環境同步</li>
    <li><strong>交付口徑統一</strong>：組件健康與可調度功能同屏可見，驗收與排障少猜</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>VIDEO模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>流媒體處理</strong>：支持 RTSP/RTMP 流即時處理與傳輸</li>
    <li><strong>多協議攝像頭接入</strong>：GB28181、ONVIF、NVR 批量掃描、大疆司空直播與 RTC 消費級攝像頭統一納管</li>
    <li><strong>RTC 聯動 API</strong>：<code>/register/device/rtc-live</code> 一鍵完成 go2rtc 流註冊與設備入庫，刪除設備時自動清理 RTC 流</li>
    <li><strong>算法任務管理</strong>：支持即時 / 抓拍 / 巡檢；默認可走高性能執行路徑並輸出帶框研判畫面，亦可按現場切兼容模式</li>
    <li><strong>推流轉發編排</strong>：多路原畫批量上屏默認高性能；特殊環境可切兼容模式；任務啓停與策略變更可自動跟進，減少手工返工</li>
    <li><strong>抽幀器與排序器</strong>：支持靈活的抽幀策略與結果排序機制，每個算法任務可綁定獨立的抽幀器和排序器</li>
    <li><strong>佈防時段</strong>：支持全防模式和半防模式的時段化配置</li>
    <li><strong>編排與執行分工</strong>：VIDEO 管設備編排、原畫預覽、告警歸檔與啓停；重活交給 <strong>RUNTIME</strong>（推理與高性能轉發）——「管得住」與「跑得動」分開，路數與時延不再被 Python 編排拖住</li>
    <li><strong>與 POST 研判銜接</strong>：算法任務可配置後處理規則，檢測結果經定製研判後再進入標準告警，改規則不必停分析</li>
    <li><strong>驗收預覽</strong>：支持原畫與研判畫面並排對照，便於現場快速驗收延時與標註效果</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>RTC模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>go2rtc</strong>：基於 <a href="https://github.com/AlexxIT/go2rtc">go2rtc</a> 源碼，vendor 隨 install 腳本拉取</li>
    <li><strong>九大品牌 P2P 橋接</strong>：Tapo、Tuya、Ring、Nest、小米、Wyze、DoorBird、GoPro、Roborock</li>
    <li><strong>統一管理 API</strong>：平台註冊表、流 URL 構建、go2rtc REST 代理，默認端口 6100（管理）/ 1984（WebUI）/ 8554（RTSP）</li>
    <li><strong>與 VIDEO 全鏈路打通</strong>：P2P 取流 → 標準 RTSP → SRS 推流 → Web 播放與 AI 分析</li>
    <li><strong>Docker 一體化</strong>：單容器運行 go2rtc 核心 + Python 管理服務，host 網路適配 P2P 局域網直連</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>AI模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>智能分析</strong>：負責視頻分析和AI算法執行</li>
    <li><strong>模型服務集羣</strong>：支持分佈式模型推理服務，實現負載均衡與高可用</li>
    <li><strong>即時推理</strong>：提供毫秒級響應的即時智能分析能力</li>
    <li><strong>模型管理</strong>：支持模型部署、版本管理與多實例調度</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>MODEL-CONVERTER 模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  AI 依匯出目標呼叫獨立工具鏈，涵蓋 RK3588、地瓜 RDK X5（Sunrise 5）、BM1684、BM1688、昇騰 310B / 310P1 / Atlas 300V / Atlas 300I DUO、海思 Hi3519DV500 / Hi3516DV500、NVIDIA 與 OpenVINO。VIDEO 依晶片執行環境選用相符的已登記權重。
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>RUNTIME模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>高性能原生執行</strong>：單二進制貫通拉流、解碼、ONNX 推理、告警/心跳回傳與帶框推流；默認 <code>executor=cpp</code>，相對 Python 路徑同機路數更高、時延更低、資源更省</li>
    <li><strong>四類現場形態</strong>：即時盯防、定時抓拍、輪巡巡檢、純原畫轉發——按業務選形態，不必爲「只想看圖」也付滿額算力成本</li>
    <li><strong>原畫與研判雙畫面</strong>：即時任務默認同步輸出帶框檢測流，與 VIDEO 原畫預覽分離呈現，互不搶路</li>
    <li><strong>多路原畫省資源上牆</strong>：推流轉發默認走高性能路徑，NVR 多通道場景下「多路看原畫、少路跑 AI」同時成立</li>
    <li><strong>告警與狀態回傳中心</strong>：分析與轉發過程的告警、運行狀態匯聚回 VIDEO 統一落庫與通知，節點本地不堆業務數據</li>
    <li><strong>過載時保即時</strong>：算力吃緊時優先保障當前畫面與告警時效，避免「越忙越卡、越卡越漏」</li>
    <li><strong>GPU 優先、失敗可續跑</strong>：有加速卡則優先用，不可用時自動降級繼續跑，任務不中斷</li>
    <li><strong>一鍵分發</strong>：WEB「業務運行時分發」或安裝腳本批量下發；中心機隨 VIDEO 安裝自動掛載本機執行器</li>
    <li><strong>事件面 MQTT</strong>：告警/抓拍/後處理發往 EMQX 算法總線，由 <strong>iot-sink</strong> 落庫、歸檔與通知 enrichment</li>
    <li><strong>管理面 HTTP 心跳</strong>：任務存活回 VIDEO，啓停與任務表由 VIDEO 管理</li>
    <li><strong>NFS 媒體根</strong>：告警圖、SRS 錄像統一寫入 <strong>NFS 共享媒體根</strong>（`EASYAIOT_MEDIA_ROOT`，默認 `/mnt/easyaiot-media`；無 sudo 時 fallback 至 `$HOME/easyaiot/media`）；MQTT 只帶路徑，由 <strong>iot-sink</strong> 讀盤歸檔 RustFS</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>POST模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>定製研判</strong>：在目標檢測之上獨立做業務判斷，把「框出目標」變成「該不該告警、按什麼口徑告警」</li>
    <li><strong>按任務配規則</strong>：區域過濾、放行、業務腳本與行業插件可編排成規則鏈，貼工地、園區、交通等現場管理抓手</li>
    <li><strong>少誤報、可驗收</strong>：區域外不刷屏；上線前可試跑規則，看清攔什麼、會不會產生告警</li>
    <li><strong>改口徑不停分析</strong>：運行中保存規則即時生效，不必爲改禁區或加判斷而停任務</li>
    <li><strong>感知與研判解耦</strong>：畫面分析繼續跑，業務邏輯按需擴展；行業能力可插拔，多項目複用同一套檢測</li>
    <li><strong>內置插件</strong>：<code>line_cross</code> 越線檢測、<code>region_enter_exit</code> 區域進出、<code>dwell_timer</code> 停留超時、<code>headcount_gate</code> 人數閾值——算法任務「後處理規則」中直接選用，無需登記；越線/進出/停留需開啓目標追蹤（<code>track_id</code>）</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>VISUALIZE模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>拖拽式大屏編輯器</strong>：高性能低代碼可視化編輯器，專注畫布編輯與預覽</li>
    <li><strong>與 WEB 一體聯動</strong>：項目創建、模板、素材、數據源、發佈與投放在管理後臺「可視化」菜單完成；點擊「打開編輯器」即可進入畫布</li>
    <li><strong>大屏交付能力</strong>：圖表、指標與佈局拖拽配置，組件可掛接平臺數據源與 IoT 測點，支撐園區態勢、產線 KPI、設備運維、能源能耗等指揮大屏快速成屏</li>
    <li><strong>與組態分工清晰</strong>：指揮大屏走本模組編輯；工藝組態走 Web 組態能力；工程元數據統一由 DEVICE 側可視化後臺管理</li>
    <li><strong>部署形態</strong>：與 APP 同屬 full 完整版能力，mini / standard 可按現場硬體跳過，降低邊緣精簡部署體積</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>TWIN模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;"><ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>多行業數位孪生</strong>：內建工業園區、智慧校園、智慧港口與零碳能源基地四套 Three.js 三維場景</li>
    <li><strong>三維漫遊與空間定位</strong>：支援旋轉、縮放、預設視角平滑切換，設備狀態與即時告警在場景中聯動高亮</li>
    <li><strong>樓棟樓層運維</strong>：可聚焦樓棟、切換樓層、隔離顯示本層設備，並統計在線、告警與未綁定數量</li>
    <li><strong>設備與資料綁定</strong>：編輯模式可將三維物件綁定至傳感器、攝影機、PLC / 邊緣網關，支援 MQTT、Modbus TCP、OPC UA、GB28181、ONVIF</li>
    <li><strong>可替換的模型與資料層</strong>：當前 MVP 使用程式化場景與模擬資料；穩定設備 ID 映射可後續換入 Blender / GLB 資產與 EasyAIoT API、MQTT over WebSocket 或後端 WebSocket</li>
  </ul></td>
</tr><tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>TRANSFORM模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>多向業務流轉</strong>：把平臺側告警、設備事件與業務結果按約定投遞到 MES / ERP / CRM / WMS 等外部系統，打通「平臺有數 → 業務系統用得上」的最後一公里</li>
    <li><strong>可配置對接</strong>：數據目的、轉發規則與字段映射一次配好即可複用，減少「每接一家客戶系統就定制一套接口」的交付成本</li>
    <li><strong>投遞可驗收</strong>：運行集羣與投遞軌跡可監控、可回看，聯調與驗收能回答「轉沒轉到、卡在哪一步」，少靠口頭對賬</li>
    <li><strong>橫向擴展</strong>：流量上來後可按業務約定擴容消費與投遞能力，支撐多產線、多工廠、多系統並行對接</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>PANEL模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>交付與值守入口</strong>：獨立於業務管控臺——到場可裝、可驗、可守，縮短驗收週期，降低駐場與遠程支援成本</li>
    <li><strong>當天可閉環</strong>：按檔位界面化裝機，進度與結果當場可見，業務管控臺未就緒也能先把整機拉起來並交出去</li>
    <li><strong>自助排障</strong>：容器健康、資源水位、任務日誌與鏡像就緒度一目了然，常見啓停、拉鏡像、清緩存不必等開發敲命令</li>
    <li><strong>多現場複用</strong>：同一套入口貫穿多臺一體機與多處機房，PoC 與量產交付口徑一致</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>IDEA模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>社區貢獻在線 IDE</strong>：瀏覽器打開 VS Code 風格工作區，默認 clone 全倉；一人一 Docker 區，支持本機發佈與閒置回收，把開源共建從「先配環境」變成「打開即改」</li>
    <li><strong>分屏 AI 助手</strong>：工具欄打開右側 HARNESS，拖文件自動 <code>@</code> 引用；支持 <code>?file=&harness=1</code> 深鏈定位</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>HARNESS模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>對話式助手</strong>：問健康、問架構、定位問題，縮短排障與 PoC，少依賴原廠</li>
    <li><strong>頁內懸浮抽屜</strong>：業務頁不跳轉即聊；<code>mini / standard / full</code> 默認自帶</li>
    <li><strong>IDEA 分屏聯動</strong>：編輯器右側嵌助手，拖入 <code>@</code>、深鏈定位與雙向跳轉</li>
    <li><strong>MCP / Skill</strong>：管控臺與 IDE 共用平臺語義，Skill 可跨項目復用</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>TERMINAL模組</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>一站式終端（終端 / Terminal）</strong>：基於開源 <code>uniTerm</code> 整合改名，覆蓋 SSH / Telnet / Mosh 遠端終端、本地與串口終端，密碼 / 密鑰認證，並支援 SSH 隧道端口轉發</li>
    <li><strong>多協議遠端維運</strong>：SFTP / SCP / FTP / SMB / WebDAV / S3 檔案傳輸（雙欄瀏覽與 <code>rz</code>/<code>sz</code>），RDP / VNC / SPICE / X11 遠端桌面，MySQL / PostgreSQL / Oracle / SQL Server / Redis / MongoDB 等資料庫客戶端</li>
    <li><strong>容器與監控</strong>：Kubernetes / Docker / Podman / nerdctl 容器接入，伺服器 CPU / 記憶體 / 磁碟 / 網路 / 行程即時監控</li>
    <li><strong>跨平臺桌面交付</strong>：Wails v3（Go + Vue 3）構建，產物覆蓋 Windows / macOS / Linux，亦可 <code>server</code> 模式純 HTTP 服務執行</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>COMPILE打包</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>多平臺交付物</strong>：把 PANEL 等能力打成 Ubuntu / Debian、CentOS / RHEL <strong>7～9</strong>（x86 + <strong>CentOS ARM</strong>，按 el7/el8/el9 分包）、Windows、macOS 及 ARM / <strong>麒麟(Kylin) / 歐拉(openEuler)</strong>等目標安裝包或可執行文件，方便給客戶裝機，不必現場從源碼編譯</li>
    <li><strong>縮短交付鏈路</strong>：集成商可按目標環境取對應安裝包完成部署與升級，安裝、啓停與卸載路徑統一，降低跨系統交付差異</li>
    <li><strong>與 PANEL 配套</strong>：打包產物可直接用於現場運維入口落地，讓「能打包出去」和「到場能裝能守」同一條交付鏈打通</li>
  </ul>
</td>
</tr>
</table>

## 🖥️ 跨平臺部署優勢

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT支持在Linux、Mac、Windows三大主流作業系統上部署，爲不同環境下的用戶提供靈活便捷的部署方案；配套 <strong>COMPILE</strong> 可按目標系統產出安裝包與可執行文件，配合 <strong>PANEL</strong> 完成到場裝機與日常值守：
</p>

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0;">

<div style="padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🐧 Linux部署優勢</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>適合生產環境，穩定可靠，資源佔用低</li>
  <li>支持Docker容器化部署，一鍵啓動所有服務</li>
  <li>完美適配伺服器、邊緣計算設備（如RK3588等ARM架構設備）</li>
  <li>提供完整的自動化安裝腳本，簡化部署流程</li>
  <li>覆蓋 Ubuntu、CentOS/RHEL <strong>7～9</strong>（含 <strong>CentOS ARM</strong>）、<strong>麒麟(Kylin) / 歐拉(openEuler)</strong>等主流伺服器發行版</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🍎 Mac部署優勢</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>適合開發測試環境，與macOS系統深度集成</li>
  <li>支持本地開發和調試，快速驗證功能</li>
  <li>提供便捷的安裝腳本，支持Homebrew等包管理器</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🪟 Windows部署優勢</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>適合Windows伺服器環境，降低學習成本</li>
  <li>支持PowerShell自動化腳本，簡化部署操作</li>
  <li>兼容Windows Server和桌面版Windows系統</li>
  <li>提供圖形化安裝嚮導，用戶友好</li>
</ul>
</div>

</div>


<p style="font-size: 14px; line-height: 1.8; color: #2c3e50; font-weight: 500; margin: 20px 0; padding: 15px; background-color: #e8f4f8; border-left: 4px solid #3498db; border-radius: 4px;">
<strong>統一體驗</strong>：無論選擇哪種作業系統，EasyAIoT都提供一致的安裝腳本和部署文件，確保跨平臺部署體驗的一致性。
</p>

## ☁️ EasyAIoT = AI + IoT = 雲邊端一體化解決方案

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
支持上千種垂直場景，支持AI模型定製化和AI算法定製化開發，深度融合。
</p>

<div style="background-color: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #3498db;">
<h3 style="color: #2c3e50; margin-top: 0;">賦能萬物智視：EasyAIoT</h3>
<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 10px 0;">
構築了物聯網設備（尤其是海量攝像頭）的高效接入與管控網路。我們深度融合流媒體即時傳輸技術與前沿人工智能（AI），打造一體化服務核心。這套方案不僅打通了異構設備的互聯互通，更將高清視頻流與強大的AI解析引擎深度集成，賦予監控系統"智能之眼"——精準實現人臉識別、異常行爲分析、風險人員布控及周界入侵檢測。
</p>
<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 10px 0;">
通用 RUNTIME 支援即時、抓拍與巡檢三類任務，預設使用<strong>RUNTIME 高速執行層</strong>（<code>executor=cpp</code>）——以原生二進制完成長連接拉流、解碼、YOLO 推理與結果回傳，即時任務<strong>默認推帶框 AI 檢測流</strong>；抓拍按 Cron 採幀識別；巡檢多路輪巡覆蓋；推流轉發亦可走同一高性能路徑把多路原畫省資源上牆。相對 Python 兼容後端，高性能路徑更吃得住高路數與低時延。告警與心跳統一回 VIDEO。通過算法任務管理實現靈活的抽幀與排序策略，結合模型服務集羣推理，確保毫秒級響應與高可用。同時提供全防 / 半防兩種佈防策略，按時段精準監控與告警。
</p>
<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 10px 0;">
在物聯網設備管理方面，EasyAIoT提供完整的設備生命週期管理能力，支持多種物聯網與工業協議（MQTT、TCP、HTTP、Modbus-TCP、Modbus-RTU、OPC UA）。設備管理中的網關是雲上的 GATEWAY / 子設備拓撲；<strong>EDGE</strong> C# 邊緣採集運行時在現場扮演該網關，承接工業協議採集與 MQTT 云邊對接，數據回落到同一套設備管理，實現設備的快速接入、安全認證、即時監控和智能控制。通過規則引擎實現設備數據的智能流轉與處理，結合AI能力對設備數據進行深度分析，實現從設備接入、數據採集、智能分析到決策執行的全流程自動化，真正實現萬物互聯、萬物智控。
</p>
</div>

<a name="architecture-alert-evidence"></a>

### 告警與取證聯動

![告警與取證聯動](.image/iframe1.jpg)

## ⚠️ 免責聲明

EasyAIoT是一個開源學習項目，與商業行爲無關。用戶在使用該項目時，應遵循法律法規，不得進行非法活動。如果EasyAIoT發現用戶有違法行爲，將會配合相關機關進行調查並向政府部門舉報。用戶因非法行爲造成的任何法律責任均由用戶自行承擔，如因用戶使用造成第三方損害的，用戶應當依法予以賠償。使用EasyAIoT所有相關資源均由用戶自行承擔風險.

## 📚 部署文件

- [平臺部署文件](.doc/部署文档/平台部署文档_zh_tw.md) — Linux（含 Ubuntu / CentOS·RHEL **7～9** / **CentOS ARM** / ARM / **麒麟(Kylin) / 歐拉(openEuler)**）/ Mac / Windows 分步部署指南
- [macOS 映像部署](.doc/部署文档/平台macOS部署文档_zh_tw.md) — Docker Desktop 一鍵拉取預建構映像
- [Windows 映像部署](.doc/部署文档/平台Windows部署文档_zh_tw.md) — `install_windows.ps1` 推薦入口
- [部署最佳實踐](.doc/部署文档/部署最佳实践_zh_tw.md) — 規格選型、環境要求、一鍵部署（含 CentOS **7～9** / **CentOS ARM** / **麒麟(Kylin) / 歐拉(openEuler)**）、運維排錯與生產環境建議

## 📘 操作手冊

面向交付、值守與業務操作：按**操作鏈**組織（目標 → 前置 → 步驟 → 驗收），預設平臺已部署可用。

- 平臺操作手冊（目錄） — 怎麼讀、最短閉環與文件索引
- [操作鏈總覽](.doc/操作手册/00-操作链总览.md) — 全局地圖、選單速查、PoC 當天驗收清單
- [登入與基礎準備](.doc/操作手册/01-登录与基础准备.md) — 帳號、組織、權限、通知渠道底座
- [視頻設備接入](.doc/操作手册/02-视频设备接入.md) — ONVIF / NVR / 國標 / RTC / 大疆 → 預覽與推流
- [AI 演算法任務閉環](.doc/操作手册/03-AI算法任务闭环.md) — 標註/模型 → 任務 → 告警
- [物聯網設備接入](.doc/操作手册/04-物联网设备接入.md) — 產品物模型 → 設備 → EDGE / 工業採集
- [告警通知與對外聯動](.doc/操作手册/05-告警通知与对外联动.md) — 告警處置、通知、TRANSFORM
- [可視化大屏](.doc/操作手册/06-可视化大屏.md) — 大屏/組態編輯、發佈與投放
- [APP 移動值守](.doc/操作手册/07-APP移动值守.md) — 移動端與 WEB 能力對照

## 🎮 演示環境

- 演示地址：http://36.111.47.113:8888/
- 帳號：admin
- 密碼：admin123

## 🎬 演示影片

- Bilibili：https://www.bilibili.com/video/BV1Kkaw6NE1B/?vd_source=2f810014df44025e0bcef187560a91c4

## ⚙️ 項目地址

- Gitee: https://gitee.com/soaring-xiongkulu/easyaiot
- Github: https://github.com/soaring-xiongkulu/easyaiot
- GitCode: <https://gitcode.com/soaring-xiongkulu/easyaiot>

## 📸 截圖

<div>
  <img src=".image/banner/banner-video1000.gif" alt="演示" width="49%" style="margin-right: 10px">
  <img src=".image/banner/banner-video1001.gif" alt="演示" width="49%">
</div>

#### 🖥️ 監控大屏

| | | |
|:---:|:---:|:---:|
| ![態勢](.image/banner/banner1001.png) | ![總覽](.image/banner/banner1076.jpg) | ![告警](.image/banner/banner1074.jpg) |
| ![看板](.image/banner/banner1075.jpg) | ![多維](.image/banner/banner1095.jpg) | ![綜合](.image/banner/banner1096.jpg) |
| ![監控](.image/banner/banner1078.jpg) | ![即時](.image/banner/banner1077.jpg) |  |

#### 📺 可視化組態

| | | |
|:---:|:---:|:---:|
| ![項目](.image/banner/banner1185.png) | ![組態](.image/banner/banner1186.png) | ![編輯](.image/banner/banner1187.png) |
| ![預覽](.image/banner/banner1188.png) | ![組件](.image/banner/banner1189.png) | ![數據源](.image/banner/banner1190.png) |
| ![發佈](.image/banner/banner1191.png) | ![運行](.image/banner/banner1192.png) | ![模板](.image/banner/banner1193.png) |
| ![資產](.image/banner/banner1194.png) | ![大屏](.image/banner/banner1195.png) | ![展示](.image/banner/banner1196.png) |
| ![數位孪生](.image/banner/banner1258.png) | ![爆炸視圖](.image/banner/banner1259.png) | ![樓層視圖](.image/banner/banner1260.png) |
| ![數位孪生](.image/banner/banner1261.png) | ![爆炸視圖](.image/banner/banner1262.png) | ![樓層視圖](.image/banner/banner1263.png) |
| ![數位孪生](.image/banner/banner1264.png) | ![爆炸視圖](.image/banner/banner1265.png) | ![樓層視圖](.image/banner/banner1266.png) |
| ![數位孪生](.image/banner/banner1267.png) | ![爆炸視圖](.image/banner/banner1268.png) | ![樓層視圖](.image/banner/banner1269.png) |

#### 📹 視頻監控

| | | |
|:---:|:---:|:---:|
| ![視頻監控](.image/banner/banner1255.png) | ![視頻監控](.image/banner/banner1256.png) | ![視頻監控](.image/banner/banner1257.png) |
| ![視頻監控](.image/banner/banner1237.png) | ![視頻監控](.image/banner/banner1238.png) | ![視頻監控](.image/banner/banner1239.png) |
| ![視頻監控](.image/banner/banner1225.png) | ![視頻監控](.image/banner/banner1226.png) | ![視頻監控](.image/banner/banner1227.png) |
| ![視頻監控](.image/banner/banner1228.png) | ![視頻監控](.image/banner/banner1229.png) | ![視頻監控](.image/banner/banner1230.png) |
| ![視頻監控](.image/banner/banner1219.png) | ![視頻監控](.image/banner/banner1220.png) | ![視頻監控](.image/banner/banner1221.png) |
| ![視頻監控](.image/banner/banner1222.png) | ![視頻監控](.image/banner/banner1223.png) | ![視頻監控](.image/banner/banner1224.png) |
| ![區域檢測](.image/banner/banner1213.png) | ![區域檢測](.image/banner/banner1214.png) | ![區域檢測](.image/banner/banner1218.png) |
| ![後處理規則鏈](.image/banner/banner1216.png) | ![後處理規則鏈](.image/banner/banner1217.png) | ![後處理規則鏈](.image/banner/banner1215.png) |
| ![直播](.image/banner/banner1145.jpg) | ![預覽](.image/banner/banner1146.jpg) | ![攝像頭](.image/banner/banner1051.jpg) |
| ![列表](.image/banner/banner1053.jpg) | ![推流](.image/banner/banner1083.jpg) | ![轉發](.image/banner/banner1084.jpg) |
| ![存儲](.image/banner/banner1121.png) | ![抓拍](.image/banner/banner1122.png) | ![錄像](.image/banner/banner1123.png) |
| ![配置](.image/banner/banner1124.png) | ![容量](.image/banner/banner1125.png) | ![回放](.image/banner/banner1126.png) |
| ![抓拍](.image/banner/banner1117.png) | ![文件](.image/banner/banner1118.png) | ![策略](.image/banner/banner1119.png) |
| ![配額](.image/banner/banner1120.png) | ![圖庫](.image/banner/banner1057.jpg) | ![歸檔](.image/banner/banner1058.jpg) |
| ![監控](.image/banner/banner1068.jpg) | ![統計](.image/banner/banner1069.jpg) | ![地圖](.image/banner/banner1113.png) |
| ![定位](.image/banner/banner1114.png) | ![分佈](.image/banner/banner1115.png) | ![點位](.image/banner/banner1116.png) |
| ![實況](.image/banner/banner1026.jpg) | ![多路](.image/banner/banner1028.jpg) | ![推流](.image/banner/banner1103.png) |
| ![預覽](.image/banner/banner1104.png) | ![接入](.image/banner/banner1105.png) | ![NVR](.image/banner/banner1106.png) |
| ![實況](.image/banner/banner1183.jpg) | ![地圖](.image/banner/banner1184.jpg) |  |

#### 🤖 RAG 知識庫與智能體

| | | |
|:---:|:---:|:---:|
| ![大模型閘道](.image/banner/banner1240.png) | ![大模型管理](.image/banner/banner1241.png) | ![大模型配置](.image/banner/banner1242.png) |
| ![模型模板](.image/banner/banner1243.png) | ![廠商接入](.image/banner/banner1244.png) | ![模型呼叫](.image/banner/banner1245.png) |
| ![知識庫](.image/banner/banner1246.png) | ![知識文件](.image/banner/banner1247.png) | ![知識片段](.image/banner/banner1248.png) |
| ![知識集](.image/banner/banner1249.png) | ![RAG專家](.image/banner/banner1250.png) | ![RAG問答](.image/banner/banner1251.png) |
| ![智能助手](.image/banner/banner1252.png) | ![智能體對話](.image/banner/banner1253.png) | ![智能體效果測試](.image/banner/banner1254.png) |
| ![IDEA登入](.image/banner/banner1203.png) | ![IDEA工作區](.image/banner/banner1204.png) | ![IDEA開發](.image/banner/banner1205.png) |
| ![AI助手對話](.image/banner/banner1210.png) | ![AI助手分析](.image/banner/banner1211.png) | ![AI助手協作](.image/banner/banner1212.png) |

#### 🧠 AI模型

| | | |
|:---:|:---:|:---:|
| ![多集群同步](.image/banner/banner1200.png) | ![NFS集群拓撲](.image/banner/banner1198.png) | ![NFS集群管理](.image/banner/banner1197.png) |
| ![節點管理](.image/banner/banner1199.png) | ![NFS文件目錄](.image/banner/banner1201.png) | ![NFS目錄瀏覽](.image/banner/banner1202.png) |
| ![Qwen](.image/banner/banner1093.jpg) | ![視覺模型](.image/banner/banner1094.jpg) | ![列表](.image/banner/banner1099.png) |
| ![配置](.image/banner/banner1100.png) | ![詳情](.image/banner/banner1101.png) | ![調用](.image/banner/banner1102.png) |
| ![訓練](.image/banner/banner1019.jpg) | ![任務](.image/banner/banner1020.jpg) | ![列表](.image/banner/banner1023.jpg) |
| ![進度](.image/banner/banner1024.jpg) | ![參數](.image/banner/banner1017.jpg) | ![評估](.image/banner/banner1018.jpg) |
| ![詳情](.image/banner/banner1021.png) | ![日誌](.image/banner/banner1022.jpg) | ![管理](.image/banner/banner1097.png) |
| ![倉庫](.image/banner/banner1098.png) | ![版本](.image/banner/banner1039.jpg) | ![資產](.image/banner/banner1061.jpg) |
| ![推理](.image/banner/banner1040.jpg) | ![配置](.image/banner/banner1042.jpg) | ![結果](.image/banner/banner1043.jpg) |
| ![在線](.image/banner/banner1044.jpg) | ![批量](.image/banner/banner1047.jpg) | ![監控](.image/banner/banner1048.jpg) |
| ![服務](.image/banner/banner1045.jpg) | ![部署](.image/banner/banner1046.jpg) | ![集羣](.image/banner/banner1049.jpg) |
| ![調用](.image/banner/banner1050.jpg) | ![權重](.image/banner/banner1111.png) | ![下載](.image/banner/banner1112.png) |
| ![姿態](.image/banner/banner1147.jpg) | ![識別](.image/banner/banner1148.jpg) | ![任務](.image/banner/banner1085.jpg) |
| ![配置](.image/banner/banner1086.jpg) | ![詳情](.image/banner/banner1087.jpg) | ![運行](.image/banner/banner1088.jpg) |
| ![區域](.image/banner/banner1079.jpg) | ![檢測框](.image/banner/banner1080.jpg) | ![佈防](.image/banner/banner1081.jpg) |
| ![預覽](.image/banner/banner1082.jpg) | ![算法](.image/banner/banner1062.jpg) | ![創建](.image/banner/banner1063.png) |
| ![畫面](.image/banner/banner1064.jpg) | ![分析](.image/banner/banner1065.jpg) | ![結果](.image/banner/banner1066.jpg) |
| ![回看](.image/banner/banner1067.jpg) | ![實況](.image/banner/banner1052.jpg) | ![智能](.image/banner/banner1054.jpg) |

#### 📦 數據集

| | | |
|:---:|:---:|:---:|
| ![管理](.image/banner/banner1015.png) | ![列表](.image/banner/banner1010.jpg) | ![標註](.image/banner/banner1027.png) |
| ![任務](.image/banner/banner1016.jpg) | ![工具](.image/banner/banner1059.jpg) | ![預覽](.image/banner/banner1060.jpg) |
| ![詳情](.image/banner/banner1107.png) | ![導入](.image/banner/banner1108.png) | ![項目](.image/banner/banner1109.png) |
| ![審覈](.image/banner/banner1110.png) | ![創建](.image/banner/banner1007.jpg) | ![樣本](.image/banner/banner1008.jpg) |

#### 🔌 物聯網

| | | |
|:---:|:---:|:---:|
| ![物模型](.image/banner/banner1149.jpg) | ![定義](.image/banner/banner1150.jpg) | ![產品](.image/banner/banner1151.jpg) |
| ![詳情](.image/banner/banner1152.jpg) | ![設備](.image/banner/banner1153.jpg) | ![詳情](.image/banner/banner1154.jpg) |
| ![狀態](.image/banner/banner1155.jpg) | ![屬性](.image/banner/banner1156.jpg) | ![服務](.image/banner/banner1157.jpg) |
| ![事件](.image/banner/banner1158.jpg) | ![影子](.image/banner/banner1159.jpg) | ![拓撲](.image/banner/banner1160.jpg) |
| ![子設備](.image/banner/banner1161.jpg) | ![分組](.image/banner/banner1162.jpg) | ![控制](.image/banner/banner1163.jpg) |
| ![遙測](.image/banner/banner1164.jpg) | ![歷史](.image/banner/banner1165.jpg) | ![協議](.image/banner/banner1166.jpg) |
| ![連接](.image/banner/banner1167.jpg) | ![認證](.image/banner/banner1168.jpg) | ![調試](.image/banner/banner1169.jpg) |
| ![功能](.image/banner/banner1170.jpg) | ![讀寫](.image/banner/banner1171.jpg) | ![服務](.image/banner/banner1172.jpg) |
| ![訂閱](.image/banner/banner1173.jpg) | ![日誌](.image/banner/banner1174.jpg) | ![在線](.image/banner/banner1175.jpg) |
| ![統計](.image/banner/banner1176.jpg) | ![總覽](.image/banner/banner1177.jpg) | ![看板](.image/banner/banner1178.jpg) |
| ![產品](.image/banner/banner1006.jpg) | ![設備](.image/banner/banner1009.jpg) | ![OTA](.image/banner/banner1179.jpg) |
| ![固件](.image/banner/banner1180.jpg) | ![任務](.image/banner/banner1181.jpg) | ![進度](.image/banner/banner1182.jpg) |
| ![規則](.image/banner/banner1013.jpg) | ![編排](.image/banner/banner1014.png) | ![轉發](.image/banner/banner1206.png) |
| ![運行](.image/banner/banner1209.png) | ![目的](.image/banner/banner1207.png) | ![投遞](.image/banner/banner1208.png) |

#### 🖥️ 集羣

| | | |
|:---:|:---:|:---:|
| ![概覽](.image/banner/banner1127.jpg) | ![算力](.image/banner/banner1128.jpg) | ![節點](.image/banner/banner1129.jpg) |
| ![詳情](.image/banner/banner1130.jpg) | ![監控](.image/banner/banner1131.jpg) | ![調度](.image/banner/banner1132.jpg) |
| ![列表](.image/banner/banner1133.jpg) | ![狀態](.image/banner/banner1134.jpg) | ![配置](.image/banner/banner1135.jpg) |
| ![分配](.image/banner/banner1136.jpg) |  |  |

#### 🔔 告警事件

| | | |
|:---:|:---:|:---:|
| ![事件](.image/banner/banner1089.jpg) | ![處理](.image/banner/banner1090.jpg) | ![通知](.image/banner/banner1029.jpg) |
| ![配置](.image/banner/banner1030.jpg) | ![列表](.image/banner/banner1072.jpg) | ![詳情](.image/banner/banner1031.jpg) |
| ![處置](.image/banner/banner1070.jpg) | ![統計](.image/banner/banner1071.jpg) |  |

#### 📋 告警工單

| | | |
|:---:|:---:|:---:|
| ![流程設計](.image/banner/banner1231.png) | ![節點配置](.image/banner/banner1232.png) | ![選擇審批人](.image/banner/banner1233.png) |
| ![條件分支](.image/banner/banner1234.png) | ![條件規則](.image/banner/banner1235.png) | ![並行分支](.image/banner/banner1236.png) |

#### ⚙️ 系統

| | | |
|:---:|:---:|:---:|
| ![標識](.image/banner/banner1143.jpg) | ![重置](.image/banner/banner1144.jpg) | ![用戶](.image/banner/banner1003.png) |
| ![權限](.image/banner/banner1004.png) | ![菜單](.image/banner/banner1005.png) | ![配置](.image/banner/banner1002.png) |

#### 📱 APP

| | | |
|:---:|:---:|:---:|
| ![APP截圖](.image/banner/app/app_1008.jpg) | ![APP截圖](.image/banner/app/app_1009.jpg) | ![APP截圖](.image/banner/app/app_1010.jpg) |
| ![APP截圖](.image/banner/app/app_1011.jpg) | ![APP截圖](.image/banner/app/app_1012.jpg) | ![APP截圖](.image/banner/app/app_1013.jpg) |
| ![APP截圖](.image/banner/app/app_2023.png) | ![APP截圖](.image/banner/app/app_2024.png) | ![APP截圖](.image/banner/app/app_2025.png) |
| ![APP截圖](.image/banner/app/app_2026.png) | ![APP截圖](.image/banner/app/app_2027.png) | ![APP截圖](.image/banner/app/app_2028.png) |
| ![APP截圖](.image/banner/app/app_1014.jpg) | ![APP截圖](.image/banner/app/app_1015.jpg) | ![APP截圖](.image/banner/app/app_1016.jpg) |
| ![APP截圖](.image/banner/app/app_1017.jpg) | ![APP截圖](.image/banner/app/app_1018.jpg) | ![APP截圖](.image/banner/app/app_1019.jpg) |
| ![APP截圖](.image/banner/app/app_1020.jpg) | ![APP截圖](.image/banner/app/app_1021.jpg) | ![APP截圖](.image/banner/app/app_1022.jpg) |
| ![APP截圖](.image/banner/app/app_2029.jpg) | ![APP截圖](.image/banner/app/app_2030.jpg) | ![APP截圖](.image/banner/app/app_2031.jpg) |

## 📞 聯絡方式

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
請先關注下方公衆號，再通過技術交流羣或微信號與我們聯絡。
</p>

## 👥 公衆號

<div>
  <img src=".image/公众号.jpg" alt="公众号" width="30%">
</div>

## 💬 技術交流羣

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
關注公衆號後，使用微信掃描下方二維碼加入 EasyAIoT 技術交流羣。
</p>

<div>
  <img src=".image/交流群3群.jpg" alt="EasyAIoT技术交流3群" width="30%">
</div>

## 💬 微信號聯絡

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
關注公衆號後，如需一對一溝通，可掃描下方二維碼添加微信好友。
</p>

<div>
  <img src=".image/微信联系方式.jpg" alt="微信号联系方式" width="200">
</div>

## 🪐 知識星球：

<p>
  <img src=".image/知识星球.jpg" alt="知识星球" width="30%">
</p>

## 💰 打賞讚助

<div>
    <img src=".image/微信支付.jpg" alt="微信支付" width="30%" height="30%">
    <img src=".image/支付宝支付.jpg" alt="支付宝支付" width="30%" height="10%">
</div>

## 🤝 貢獻指南

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
我們歡迎所有形式的貢獻！無論您是代碼開發者、文件編寫者，還是問題反饋者，您的貢獻都將幫助 EasyAIoT 變得更好。以下是幾種主要的貢獻方式：
</p>

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0;">

<div style="padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">💻 代碼貢獻</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Fork 項目到您的 GitHub/Gitee 帳號</li>
  <li>創建特性分支 (git checkout -b feature/AmazingFeature)</li>
  <li>提交更改 (git commit -m 'Add some AmazingFeature')</li>
  <li>推送到分支 (git push origin feature/AmazingFeature)</li>
  <li>提交 Pull Request</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">📚 文件貢獻</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>完善現有文件內容</li>
  <li>補充使用示例和最佳實踐</li>
  <li>提供多語言翻譯</li>
  <li>修正文件錯誤</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🌟 其他貢獻方式</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>報告並修復 Bug</li>
  <li>提出功能改進建議</li>
  <li>參與社區討論，幫助其他開發者</li>
  <li>分享使用經驗和案例</li>
</ul>
</div>

</div>

## 🌟 重大貢獻者

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
以下是對EasyAIoT項目做出重大貢獻的傑出貢獻者，他們的貢獻對項目的發展起到了關鍵推動作用，我們表示最誠摯的感謝！
</p>

<table style="width: 100%; table-layout: fixed; border-collapse: collapse; margin: 20px 0; font-size: 14px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
<thead>
<tr style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
<th style="padding: 15px; text-align: left; font-weight: 600; border: 1px solid #e0e0e0; width: 32%; min-width: 9rem;">貢獻者</th>
<th style="padding: 15px; text-align: left; font-weight: 600; border: 1px solid #e0e0e0;">貢獻內容</th>
</tr>
</thead>
<tbody>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>℡夏别</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動EasyAIoT項目貢獻Windows部署文件，爲Windows平臺用戶提供了完整的部署指南，大大降低了Windows環境下的部署難度，讓更多用戶能夠便捷地使用EasyAIoT平臺。</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>YiYaYiYaho</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動EasyAIoT項目貢獻Mac容器一鍵部署腳本，爲Mac平臺用戶提供了自動化部署解決方案，顯著簡化了Mac環境下的部署流程，提升了開發者和用戶的部署體驗。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>山寒</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動EasyAIoT項目貢獻Linux容器部署腳本，爲Linux平臺用戶提供了容器化部署方案，實現了快速、可靠的容器部署，爲生產環境的穩定運行提供了重要保障。</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>玖零。</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動EasyAIoT項目貢獻Linux容器部署腳本，進一步完善了Linux平臺的容器化部署方案，爲不同Linux發行版用戶提供了更多選擇，推動了項目的跨平臺部署能力。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>爱吃小柚子</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在「訓得動、訓得穩、訓得省心」方向的發展，系統性打通多卡訓練、斷點續訓與節點側部署能力，讓現場算力真正用得上、訓練任務真正控得住：支持自動識別並使用伺服器全部 GPU，用戶可在訓練頁按需選擇單卡或多卡，不再受限於只能看到一張卡；兼容多種常見數據集格式與目錄結構，支持大容量本地數據集上傳，訓練失敗後仍可保留原始數據快速重試，顯著降低數據準備與反覆折騰的成本；完善訓練進度可見、任務可停可續，避免中斷後成果丟失、點擊停止卻仍在後臺空轉等痛點，使本地與遠程訓練調度在失敗時也能及時回退、給出清晰反饋；同步優化前端訓練任務的 GPU 選擇、繼續訓練與停止狀態展示，並修復模型發佈誤判失敗、自定義預覽圖被覆蓋、按名稱/版本查不到模型以及數據集同步易超時、易衝突等問題，讓「訓練—發佈—使用」閉環更順暢可靠。此前亦主導國標 GB28181 與 AI 業務流程的端到端聯調驗證及畫面清晰度專項評估，爲國標接入可靠性與視頻觀感優化提供了重要依據。</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>Dark</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動EasyAIoT項目在國標視頻監控方向的發展，貢獻 GB28181 能力的端到端打通，實現視頻播放與雲臺控制，使國標設備接入具備可用的實況預覽與遠程操控能力。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>machh</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT-Edge 項目的發展，完成攝像頭接入與 AI 能力的端到端跑通，並實現功能串聯，使邊緣側「接入—智能分析」鏈路可用、可閉環。</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>遗忘的星空</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在設備直連接入方向的發展，貢獻多品牌 IP 攝像頭資產盤點與網段掃描能力，支持海康 IPC、NVR 等設備的批量發現與識別；完善直連設備在同網段、跨網段場景下的批量搜索與一鍵註冊流程，基於設備原生協議實現接入，可繞過海康 SDK、擺脫對海康平臺的強依賴，爲開放、可控的攝像頭規模化接入奠定了基礎。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>阿龙</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在地圖可視化與空間研判方向的發展，獨立貢獻天地圖空間可視化能力的完整代碼實現，涵蓋國家天地圖底圖接入、攝像頭與告警設備布點、地圖分佈視圖、地點搜索與座標批量導入、告警事件自動上圖、以人/以車尋跡及移動設備軌跡回放等核心鏈路，使平臺「天地圖空間可視化與以圖研判」能力從方案設計真正走向可落地、可使用的生產形態。在此基礎上，又前瞻貢獻「沿實際道路繪製追蹤軌跡」的參考代碼——直面軌跡研判中「抓拍點直連、直線穿越樓塊水域、與真實行動路線不符」的共性痛點，提出以相鄰抓拍點爲起訖、調用地圖路線規劃服務逐段匹配可通行道路（車輛按駕車策略、人員按步行策略）再疊加渲染的技術方案，並沉澱道路規劃結果解析、失敗分段降級等關鍵實現參考，把人員與車輛的移動軌跡從「兩點連線」升級爲「沿街還原」，使尋蹤問跡的研判結論更貼近真實行動路線，顯著提升了時空研判的可讀性、可信度與實戰價值；其無私分享的可複用參考實現，也爲社區同類能力建設掃清了技術障礙、大幅降低了復現門檻。</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>雨落流殇</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在超大規模流媒體承載方向的發展，貢獻異構流媒體伺服器集羣的部署與調度思路，提出多節點池協同、流媒體與業務層解耦及節點註冊調度等可擴展方案，爲平臺支撐萬級路攝像頭併發接入、穩定分發與彈性擴容奠定了重要的架構基礎。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>常康</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在智能交通與車輛管控方向的發展，獨立貢獻車牌識別算法與完整代碼實現，涵蓋車牌定位檢測、號碼與顏色識別、雙層牌拼接與傾斜透視校正、車牌庫管理與多庫順序匹配、算法任務一鍵聯動及異步比對等核心鏈路，全面支持藍/黃/綠/白牌及新能源車牌等主流類型，使平臺「車牌識別與車牌庫管理能力」從能力規劃真正走向可落地、可閉環的生產應用。</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>Li</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在青年開發者社羣與協作生態方向的發展，以卓越的組織領導力與感召力，帶領全校同學深度參與項目共建，匯聚青春才智、凝聚團隊合力，爲 EasyAIoT 注入了源源不斷、綿延不絕的發展動能；在項目傳播推廣、實踐落地與後續人才梯隊培育等方面，亦作出了舉足輕重、不可替代的重要貢獻。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>陈家林</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在物聯網設備互通、工業協議接入與空天視頻融合方向的發展，打通設備指令與狀態數據的上下行閉環，使平臺真正實現「下得去、看得見、控得住」；系統性貢獻 Modbus-TCP、Modbus-RTU、OPC UA 工業協議接入能力，完成以太網側與串口側工控設備及 OPC UA 節點的統一採集、測點讀寫與物模型映射，使電錶、傳感器、PLC、控制器等海量工業設備數據可被平臺統一匯聚、監測與聯動，補齊「看得見現場、也聽得到設備」的關鍵拼圖；同時貢獻大疆司空機場與無人機畫面接入能力，把空中巡檢視角納入統一視頻與告警體系，顯著拓展平臺在工控數採、產線智控、廣域巡查、應急勘察與天地一體協同感知中的落地價值。</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>空空</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在攝像頭直連「從能發現走向能落地」方向的發展，補齊直連接入在認證、通道同步、配置變更與多品牌出流等關鍵短板，使平臺在真實 NVR / 多廠商現場具備可交付的可用性：打通設備登入認證，讓直連設備真正「登得進、管得住」；完善 NVR 同步通道後的取流模型，讓批量同步出來的流可播、可用，顯著提升 NVR 規模化接入效率；保障接入參數可持續維護；同步建設國內常用監控品牌出流規則庫，並開放自定義品牌規則，使異廠商、異型號設備可一鍵出流，不必依賴人工試地址，把直連能力從「掃得到設備」推進到「登得進、同步準、改得了、多品牌都能出流」的生產可用形態，爲後續雲臺與變焦等操控能力完善奠定堅實基礎。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>狗娃</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在「物聯網數據可展成屏」方向的發展，前瞻提出可視化 Board（拖拽看板）模組的產品構想：傳統大屏往往每張屏、每個組件都要獨立手寫查詢，交付慢、改一次動全身、業務人員幾乎無法自助做屏。Board 方案把圖表、指標與佈局交給拖拽畫布配置，並把組件直接掛接平臺 IoT 物模型測點——即時值與歷史值從設備側一鍵取用；讓園區態勢、產線 KPI、設備運維等大屏從「開發寫查詢才能出屏」升級爲「選測點、拖組件即可成屏」，顯著縮短可視化交付週期，把 IoT「後臺有數」真正變成「前臺有屏」的可運營能力。此前亦貢獻傳感器浮點數據預測、運行狀態屬性上下閾值配置、閾值告警與規則聯動，以及中心設備關聯子設備運行狀態一屏展示，打通「預測—定界—告警—規則—一屏掌控」設備運行閉環，使平臺設備側具備「看得見數、管得住界、告得出警、看得清全局」的能力。</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>大老刘</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在對外宣介與方案表達方向的發展，貢獻《AI視頻監控分析平臺》圖文介紹材料，系統梳理平臺在 AI 視頻監控分析場景下的能力全貌與落地價值，讓更多用戶、集成商與合作伙伴能快速理解平臺定位與核心亮點，顯著提升項目對外傳播與商務溝通效率。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>劉兆中ᯤ⁵ᴳ</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在 macOS 一鍵部署方向的發展，率先貢獻部分 Mac 一鍵部署腳本，把映像拉取、容器編排與環境前置檢查等主幹路徑基本打通，使後續完善只需補齊「最後一公里」；其探索與實踐爲團隊釐清了 Mac 側部署鏈路的關鍵節點與風險點，顯著縮短了後續工程化收尾的路徑，是 macOS 部署能力從零到可用過程中不可或缺的奠基性貢獻。</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>添旺</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在雲邊協同視頻接入與智能研判方向的發展，獨立貢獻多項關鍵能力，直面邊緣落地中「接不進、調不準、跑不實、查不回」的核心痛點：其一，支援邊緣攝像頭接入與算法節點親和——IPC / NVR 可選擇在線邊緣節點作爲「接入節點」，設備發現、網段掃描、ONVIF 探測與 NVR 通道枚舉全部下沉至邊緣節點就近執行，源流經邊緣節點回推主節點媒體服務統一分發播放，使分支機構、跨網段/私網中的攝像頭無需與中心平臺網路直通即可納管出流；算法任務創建時按攝像頭登記的接入節點自動鎖定執行節點，從調度機制上杜絕任務被派往無法訪問攝像頭的節點而空轉失效，讓算力真正圍繞攝像頭就近編排。其二，定位並修復同攝像頭多任務及多模型僅單路生效的核心缺陷——以任務級流標識隔離各任務的推理鏈路，透過共享解碼復用單路取流支撐多任務並發分析，並讓告警與運行狀態全鏈路攜帶任務身份，使同一攝像頭可穩定並行承載多個算法任務與多模型檢測（如人臉+車輛同框識別），且以獨立取流服務與迴歸測試長期守護該行爲。其三，支援邊緣錄影分層存儲與統一事件回放——邊緣側錄影按層級就地留存，告警事件與錄影證據可在雲邊統一入口檢索回放，補齊「事件有據可查、證據可信可回放」的證據閉環。上述工作顯著增強了平臺在真實複雜網路環境下的交付確定性與智能分析結果的可信度。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>临海轩</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在邊緣盒子方案方向的發展，慷慨貢獻一台 RK3588 邊緣計算盒子，爲邊緣側方案驗證、性能評估與真實場景適配提供了關鍵硬體支撐，使邊緣盒子方案得以在旗艦級 NPU 算力底座上完成端到端驗證與性能摸底，讓「能不能跑、跑得如何、適配哪些場景」從設想變爲有據可依的工程結論，有效加速了方案從驗證走向可復制、可交付的落地進程，對項目邊緣能力體系的完善與推進具有重要價值；其以硬體馳援開源、以行動詮釋共享的開源精神尤爲可貴。特此緻謝！</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>松香接地走</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在 RK3588 邊緣側實機驗證與落地方向的發展，積極推動 RK3588 實機測試並持續反饋真實環境問題，深度參與真機部署驗證與故障排查，幫助打通從環境部署、視頻接入到推理運行的端到端實機鏈路，讓 RK3588 邊緣方案在真實設備上從「能跑起來」走向「穩定可用」，爲項目邊緣計算能力的工程化落地與持續完善提供了寶貴的一線實踐支撐。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>墨者</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在國產邊緣算力平臺方向的發展，先後提供 BM1684、昇騰 310B 與昇騰 310B1 實機測試環境並持續開展真機驗證：一方面深度參與 BM1684 模型轉換、推理運行與平臺部署全鏈路聯調，積極反饋真實環境問題並協助定位排查，幫助打通從環境部署、視頻接入到推理告警的端到端實機鏈路，推動 BM1684 邊緣方案從技術驗證走向真實業務場景落地；另一方面助力昇騰 310B 與 310B1 的 RUNTIME 在真機完成部署打通與安裝，兩路均跑通 DVPP 硬解 → NPU 推理 → HTTP 回調全鏈路，解碼與回調錯誤均爲 0，真機發出的告警與心跳亦通過 VIDEO 接口回放驗證，標誌着昇騰邊緣方案已在真實設備上穩定落地運行。其紮實的一線實測與持續反饋，讓項目在國產算力平臺上的邊緣智能從「能跑起來」走向「穩定可用」，爲 EasyAIoT 邊緣計算能力的工程化落地、行業場景適配與業務交付提供了寶貴實踐支撐。此外，還慷慨提供 NVIDIA GeForce RTX 3090 24 GB 實機測試環境，支持團隊完成 RUNTIME-NVIDIA 在 RTX 3090（Ampere · SM 8.6）上的端到端落地驗證：完成 CUDA 12.9、TensorRT 10.16 與 FFmpeg NVDEC 環境搭建、執行環境編譯與 FP16 engine 構建；單路 720p30 與雙路 1080p30（H.264 + H.265）並發 RTSP 實測均零佇列丟幀、零錯誤，雙路 30 秒完成 1,835 幀解碼與 1,834 幀推論，並打通 systemd 服務安裝及 /metrics、/stop 控制鏈路，使 RUNTIME-NVIDIA 在 Ampere 24 GB 桌面/伺服器級顯示卡上形成可重現、可交付的實機驗收基準。</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>Nukez</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在 BM1688 邊緣算力方向的發展，慷慨提供 BM1688 實機服務器作爲真機測試環境，以關鍵硬件支撐助力 BM1688 邊緣方案完成真機落地與端到端驗證：將 BM1688 RUNTIME 部署至真實設備並通過完整的視頻推理鏈路驗收，H.264 與 H.265 的 RTSP 輸入均順利完成 VPU 硬解與 BMCV 預處理，YOLOv8n 在 TPU 核 0 和核 1 上均穩定產出人員檢測結果，告警截圖與心跳回調均驗證通過，推流至 SRS 後可成功拉回並解碼 1080p H.264 視頻。上述實測打通了 BM1688 從視頻接入、硬解預處理、雙核 TPU 推理到告警回傳與視頻轉發的端到端鏈路，讓 BM1688 邊緣方案在真實設備上從「能跑起來」走向「穩定可用、可交付」，有效加速了國產邊緣算力方案從技術驗證走向真實業務場景落地與規模化交付的進程，對項目邊緣計算能力體系的完善具有重要價值。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>小满藏舟</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">爲推動 EasyAIoT 項目在昇騰 310B 邊緣算力方向穩定落地發展，提供 Orange Pi AIpro 20T 等昇騰 310B 實機環境並持續配合真機測試，助力項目完成多項關鍵穩定性改進：支持 VDEC 不可用時自動回退 FFmpeg 軟解碼（新增 decoder=auto|dvpp|ffmpeg，軟解碼後的 NV12 幀仍走 DVPP VPC 與 AscendCL NPU 推理，並在 preflight/--check-device 中增加 VDEC 探測與配置提示），解決部分鏡像內核拒絕 VDEC 固件內存映射導致 VDEC 硬解不可用的問題；修復 systemd 服務缺少 HOME 導致 aclrtSetDevice 初始化失敗（ACL_ERROR_RT_DEV_SETUP_ERROR）的問題，保障昇騰 310B 在真實設備上可穩定啓動、持續運行。上述真機驗證讓昇騰 310B 方案從「特定環境下能跑」走向「多環境穩定可用、可部署」，顯著降低現場部署與排障成本，爲項目在昇騰邊緣算力平臺的工程化落地、設備適配與業務交付提供了寶貴的一線實踐支撐。</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>子非渔</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">為 EasyAIoT 提供 NVIDIA GeForce RTX 5060 Ti 顯示卡，協助團隊在實機上驗證 RUNTIME-NVIDIA 從 RTSP 串流接收、NVDEC 硬體解碼、CUDA 前處理到 TensorRT 推論與 HTTP 告警回呼的完整流程。使用 YOLOv8n 回放單路 640×480、10 FPS 影片時，65 秒內解碼與推論各完成 624 幀，未記錄到掉幀或執行錯誤。交付團隊可在進場前重複測試，提早發現驅動程式與推論環境的相容性問題，依實測結果為客戶選配顯示卡、訂定驗收標準，減少現場除錯與返工。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>simon</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">為 EasyAIoT 提供 NVIDIA GeForce RTX 4090 D 顯示卡，協助團隊在多卡伺服器上僅獲分配一張顯示卡的容器中，完成 RUNTIME-NVIDIA 實機驗證。團隊藉此找出並解決了容器能辨識顯示卡、卻無法啟動 NVDEC 硬體解碼的問題。以單路 10 FPS 的 RTSP 測試串流驗證時，YOLOv8n 在 60 秒內完成 600 幀推論，全程零掉幀、零錯誤，本機 HTTP 服務收到 20 次警報與 22 次心跳訊息。交付團隊可在進場前複測客戶的容器設定，確認影片能順利解碼、目標能被偵測、警報能送達，縮短現場除錯時間並降低專案延誤風險。此外，simon 還提供了昇騰 310B4 實機盒子用於 RUNTIME-ASCEND-310B 適配測試，並提交多個 310B4 適配與驗證 commit：在 Ascend310B4（Orange Pi AIpro，CANN 7.0.0）上完成預檢（ASCEND_PREFLIGHT_OK Ascend310B4 VDEC_OK）、目標 SoC 的 YOLOv8n OM 轉換、DVPP VDEC 硬體解碼 → DVPP VPC/AIPP → AscendCL NPU 推論 → HTTP 控制端點全鏈路驗證；1080p H.264 影片 269 幀全部完成解碼與推論、解碼錯誤為 0，平均單幀耗時約 13.9 ms，成功識別車輛；同時驗證 VDEC 通道 127/auto、FFmpeg 軟體解碼回退和 systemd 安裝啟停流程，並修復 POST /stop 空請求體返回 400 的問題。這些實機驗證讓昇騰 310B4 從 SoC 識別、模型轉換到部署驗收形成可重現閉環，為交付前排查 310B4 專屬相容問題、減少現場除錯返工提供了實測依據。</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>core</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">為 EasyAIoT 提供了一臺 NVIDIA Jetson AGX Orin 邊緣運算盒，讓團隊得以在實機上完成 RUNTIME-NVIDIA 的 Jetson 適配。團隊使用這臺設備驗證了從 NVDEC 硬體解碼、CUDA 前處理到 TensorRT FP16 推論的完整流程。在 30 秒的雙路 RTSP 並行測試中，H.264 和 H.265 兩路 1080p 影片的輸入幀率皆為每秒 30 幀，執行期間各佇列的丟幀數與錯誤數皆為 0。另提供 NVIDIA GeForce RTX 2080 Ti 顯示卡，支援團隊在這張卡上建置 YOLOv8n FP16 引擎並驗證雙路 RTSP 並行推論。在 25 秒的回放測試中，H.264（1280×720）與 H.265（640×480）兩路影像的平均推論幀率分別為 29.96 FPS 和 10 FPS。兩路均未記錄到佇列丟幀或執行錯誤，本機 HTTP 測試服務共收到 25 則警報與 19 次心跳。另提供 Atlas 300V 盒子（飛騰 D2000、銀河麒麟 V10 ARM64，SoC 為 Ascend310P4），讓團隊得以在實機上打通 RUNTIME-ASCEND-310P 對 Atlas 300V 的共享相容支援。團隊在盒子上完成了執行環境編譯與契約測試，使用 ATC 將 YOLOv8n 轉換為 OM 模型，並驗證了 DVPP VDEC 硬體解碼、AscendCL 推論、systemd 服務託管與 /health 健康檢查。測試共解碼並推論 984 幀影片，解碼與推論錯誤均為 0，preflight 探測結果為 VDEC_OK。另提供 RK3576 邊緣 AI 盒子（HZ-RK3576B38-CM，Rockchip RK3576），讓團隊得以在實機上完成獨立模組 RUNTIME-RK3576 的適配與驗證。團隊驗證了 MPP 硬體解碼、RGA 前處理與雙核 RKNPU INT8 推論，雙路 RTSP 並行時每路穩定約 15 FPS，NPU 推論錯誤與佇列丟幀均為 0；YOLOv8n INT8 雙核基準吞吐達到 93.90 FPS。另提供 Atlas 300I Duo 盒子（海光 3350、銀河麒麟 V10 x86，雙 Ascend310P3 晶片），讓團隊得以在實機上建置並驗證獨立的 RUNTIME-ASCEND-300I-DUO 模組。團隊在盒子上完成了執行環境編譯與契約測試，使用 ATC 將 YOLOv8n 轉換為 OM 模型，並驗證了 DVPP VDEC 硬體解碼、AscendCL 推論、雙晶片並行運行、FFmpeg 軟解回退、/health 健康檢查與 /stop 停止介面。在雙晶片驗證測試中，兩顆晶片各自解碼並推論 984 幀影片，解碼與推論錯誤均為 0，兩顆晶片的 preflight 探測結果均為 VDEC_OK。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>智能化弱电-叶生</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">為推動 EasyAIoT 項目在 RK3568 邊緣算力平臺方向的發展，慷慨提供一臺 RK3568 邊緣計算盒子，作為獨立模組 RUNTIME-RK3568 的實機驗證環境。團隊在該盒子上完成 RKNN Runtime 2.3.2 與單核 RKNPU 的適配，打通 MPP 硬體解碼 → RGA 預處理 → RKNN INT8 推理全鏈路，並跑通雙路 640×360、15 FPS RTSP 即時任務的 systemd 託管與健康驗收：每路穩定約 15 FPS，NPU 推理錯誤為 0，YOLOv8n INT8 基準吞吐達到 24.8 FPS（目標 10 FPS）。這臺盒子為 RK3568 獨立運行時的端到端落地、效能評估與部署驗證提供了關鍵硬體支撐，使項目在國產中低端邊緣算力平臺上形成可復現、可交付的實機驗證閉環，對完善邊緣算力矩陣具有重要價值。</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>刘帅</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">為推動 EasyAIoT 項目在 AMD 硬體生態與異構算力適配方向的發展，從零貢獻 AMD GPU 與 Ryzen AI NPU 雙硬體推理運行時的完整代碼實現（獨立模組 RUNTIME-AMD-GPU 與 RUNTIME-AMD-NPU）：打通「RTSP 拉流 → VAAPI 硬解 → HIP GPU 預處理 → ONNX Runtime 推理 → VAAPI H.264 硬編 → RTMP 推流」全硬體加速視頻鏈路，GPU 側基於 MIGraphX EP、NPU 側基於 VitisAI NPU EP 完成推理落地，硬體鏈路缺失時快速失敗、不回退 CPU 軟體路徑，並以 GPU 推理與 VAAPI 編碼進程內互斥串行規避 MIGraphX 與 VAAPI 併發衝突；同步貢獻依賴準備、環境預檢、編譯安裝腳本與 systemd 服務，及 VIDEO 雲端運行時目標選擇與單模組部署回歸測試，並在 AMD Ryzen AI Max+ 395（Strix Halo）參考實機上完成 GPU 與 NPU 雙鏈路端到端驗證（NPU 單路 YOLO11n 25fps 全幀推理約 10.5ms、零錯誤），使平臺成為少有的同時覆蓋 AMD iGPU 與 XDNA NPU 的開源 AI 視頻方案，顯著拓展了項目的異構算力版圖。</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>哒宰~🐾</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">為推動 EasyAIoT 項目在國產海思晶片邊緣視頻分析方向的發展，從零貢獻海思 Hi3519DV500 / Hi3516DV500 SVP 雙運行時的完整代碼實現（獨立模組 RUNTIME-HI3519DV500 與 RUNTIME-HI3516DV500，隨 PR !117 合入，88 個文件、9300 餘行）：打通「RTSP 拉流 → MPP VDEC 硬解 → VPSS letterbox + AIPP → SVP ACL OM 推理 → MPP VENC H.264 硬編 → RTMP 推流」全硬體加速視頻鏈路，推理採用海思 ATC 工具鏈轉換的 .om 模型（YUV420SP AIPP 輸入，融合 DecBBox → Filter → Sort → NMS 自定義算子），嚴格模式下硬體鏈路缺失直接失敗、不回退 CPU 推理或軟體編碼；同步貢獻 MODEL-CONVERTER 兩個海思目標的模型轉換鏈路、VIDEO 雲端運行時目標識別與部署編排、WEB 任務配置與邊緣監控展示適配及部署回歸測試，並在 Hi3519DV500 與 Hi3516DV500 板端完成實機驗證（解碼、推理、編碼、RTMP 推流全鏈路正常、錯誤為 0），補齊了平臺在海思 SVP 算力路線上的空白，顯著拓展了國產化邊緣算力矩陣。此外，哒宰~🐾 還提供了地瓜 RDK X5（Sunrise 5）實機硬體用於專案適配與聯調，直接支撐 Sunrise 5 專用執行環境、模型轉換及 VIDEO/WEB/DEVICE 全鏈路打通與業務場景驗證落地，為平臺補齊國產邊緣 AI 算力產品矩陣、形成可實際交付的 RDK X5 業務方案作出了關鍵貢獻。</td>
</tr>
</tbody>
</table>

<p style="font-size: 14px; line-height: 1.8; color: #2c3e50; font-weight: 500; margin: 20px 0; padding: 15px; background-color: #e8f4f8; border-left: 4px solid #3498db; border-radius: 4px;">
<strong>特別緻謝</strong>：以上貢獻者在跨平臺部署文件與腳本、macOS 一鍵部署腳本奠基與鏈路探索、國標視頻能力落地與 AI 聯調驗證、多卡訓練與斷點續訓、多品牌攝像頭直連發現與批量接入、天地圖空間可視化、異構流媒體集羣部署與調度、車牌識別算法與完整代碼、EasyAIoT-Edge 邊緣側端到端串聯、校園開發者社羣組織與青年協作生態構建、物聯網設備上下行閉環與大疆司空空中視角接入、Modbus-TCP / Modbus-RTU / OPC UA 工業協議接入、攝像頭直連從發現到登入/同步/配置/多品牌出流的閉環、拖拽看板（Board）構想與 IoT 測點即時/歷史值直取集成、傳感器浮點數據預測與閾值告警規則及中心設備關聯子設備運行狀態一屏展示、AI 視頻監控分析平臺圖文介紹材料、邊緣攝像頭接入與算法節點親和調度、同攝像頭多任務及多模型僅單路生效的隔離修復、邊緣錄影分層存儲與統一事件回放、RK3588 實機測試與問題反饋及實機部署打通、BM1684 實機測試與業務場景落地驗證、BM1688 實機服務器關鍵硬件支撐與端到端落地驗證助力、昇騰 310B/310B1 實機部署與端到端驗證、昇騰 310B 實機環境支撐與穩定性改進驗證、RK3588 邊緣計算盒子關鍵硬體支撐、RTX 5060 Ti 與 RTX 4090 D 顯示卡支援及 RUNTIME-NVIDIA 端到端實機驗證、core 提供 Jetson AGX Orin 運算盒與 RTX 2080 Ti 顯示卡支援雙路影像硬體解碼與推論驗證、core 提供 Atlas 300V 盒子（飛騰 D2000、銀河麒麟 V10 ARM64、Ascend310P4）完成共享 310P 執行環境實機驗證、core 提供 RK3576 盒子完成獨立 RUNTIME-RK3576 執行環境實機驗證、core 提供 Atlas 300I Duo 盒子（海光 3350、銀河麒麟 V10 x86、雙 Ascend310P3）完成 300I DUO 雙晶片端到端實機驗證、simon 提供昇騰 310B4 實機盒子並提交多個 310B4 適配與實機驗證 commit、智能化弱电-叶生 提供 RK3568 邊緣計算盒子並完成 RUNTIME-RK3568 獨立模組雙路實機部署驗收、墨者 提供 NVIDIA GeForce RTX 3090 顯示卡與實機伺服器並完成 RUNTIME-NVIDIA 在 RTX 3090（SM 8.6）上的端到端實機驗證、刘帅 貢獻 AMD GPU 與 Ryzen AI NPU 雙硬體推理運行時完整實現並在 Strix Halo 參考實機完成 GPU/NPU 雙鏈路端到端驗證、哒宰~🐾 貢獻海思 Hi3519DV500/Hi3516DV500 SVP 雙硬體運行時完整實現並在兩塊板端完成端到端實機驗證、還提供 RDK X5（Sunrise 5）實機硬體支撐 Sunrise 5 全鏈路適配與業務落地驗收等不同方面推動了 EasyAIoT 的發展，他們的專業精神與無私奉獻值得我們學習與尊敬。再次向這些傑出的貢獻者表示最誠摯的感謝！🙏
</p>

## 💝 開源守望者

開源專案的持續推進，從來不只依賴程式碼與文件。在 EasyAIoT 算力資源最吃緊、專案幾近難以為繼的那些日子裡，正是以下各位以真金白銀的支持，為專案注入了最關鍵的續航——你們或許未曾提交一行程式碼，但每一份信任與托舉，都讓這個專案得以跨過最難的檻、繼續向前迭代。只要有人在用、有人在撐，開源生態便值得走得更遠；EasyAIoT 今日所能抵達的高度，離不開這些在關鍵時刻雪中送炭的同行者。我們向每一位給予援手的朋友致以最誠摯的敬意與感謝！以下排名不分先後：

<table>
  <tbody>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/lysss.jpg" width="80px;" alt="lysss"/><br /><sub><b>lysss</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Sean-宋阳.jpg" width="80px;" alt="Sean-宋阳"/><br /><sub><b>Sean-宋阳</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/XYZ.jpg" width="80px;" alt="XYZ"/><br /><sub><b>XYZ</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/大虚子民🎼.jpg" width="80px;" alt="大虚子民🎼"/><br /><sub><b>大虚子民🎼</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/哈兰葱.jpg" width="80px;" alt="哈兰葱"/><br /><sub><b>哈兰葱</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/曲超.jpg" width="80px;" alt="曲超"/><br /><sub><b>曲超</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/李雪汉.jpg" width="80px;" alt="李雪汉"/><br /><sub><b>李雪汉</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/梦影·清之韵.jpg" width="80px;" alt="梦影·清之韵"/><br /><sub><b>梦影·清之韵</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/dasic.png" width="80px;" alt="dasic"/><br /><sub><b>dasic</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/战刀.jpg" width="80px;" alt="战刀"/><br /><sub><b>战刀</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/禾一虫.jpg" width="80px;" alt="禾一虫"/><br /><sub><b>禾一虫</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/钟意月月🍹.jpg" width="80px;" alt="钟意月月🍹"/><br /><sub><b>钟意月月🍹</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/山人.jpg" width="80px;" alt="山人"/><br /><sub><b>山人</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/林大侠.jpg" width="80px;" alt="林大侠"/><br /><sub><b>林大侠</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/core.jpg" width="80px;" alt="core"/><br /><sub><b>core</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/王亚鹏.jpg" width="80px;" alt="王亚鹏"/><br /><sub><b>王亚鹏</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/今早好大雾.jpg" width="80px;" alt="今早好大雾"/><br /><sub><b>今早好大雾</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/头像飞鱼.jpg" width="80px;" alt="头像飞鱼"/><br /><sub><b>头像飞鱼</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/simon.jpg" width="80px;" alt="simon"/><br /><sub><b>simon</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/万博览.jpg" width="80px;" alt="万博览"/><br /><sub><b>万博览</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/董永乐.jpg" width="80px;" alt="董永乐"/><br /><sub><b>董永乐</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/℡夏别.jpg" width="80px;" alt="℡夏别"/><br /><sub><b>℡夏别</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/wangqiqi" target="_blank"><img src="./.image/open-source-guardian/周金旺.jpg" width="80px;" alt="周金旺"/><br /><sub><b>周金旺</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/无忧.jpg" width="80px;" alt="无忧"/><br /><sub><b>无忧</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/许多.jpg" width="80px;" alt="许多"/><br /><sub><b>许多</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/王军.jpg" width="80px;" alt="王军"/><br /><sub><b>王军</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/子非鱼.png" width="80px;" alt="子非鱼"/><br /><sub><b>子非鱼</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/苏州小朱.jpg" width="80px;" alt="苏州小朱"/><br /><sub><b>苏州小朱</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/空白.jpg" width="80px;" alt=""/><br /><sub><b></b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/HuaZy.jpg" width="80px;" alt="HuaZy"/><br /><sub><b>HuaZy</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/越南打印机网络监控电脑门禁何工.jpg" width="80px;" alt="越南打印机网络监控电脑门禁何工"/><br /><sub><b>越南打印机网络监控电脑门禁何工</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/熊勇辉.jpg" width="80px;" alt="熊勇辉"/><br /><sub><b>熊勇辉</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/旭.jpg" width="80px;" alt="旭"/><br /><sub><b>旭</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/心远.jpg" width="80px;" alt="心远"/><br /><sub><b>心远</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Mr.Peng.jpg" width="80px;" alt="Mr.Peng"/><br /><sub><b>Mr.Peng</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/舒韩春💭成都云速广告💭.jpg" width="80px;" alt="舒韩春💭成都云速广告💭"/><br /><sub><b>舒韩春💭成都云速广告💭</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/前进!.png" width="80px;" alt="前进!"/><br /><sub><b>前进!</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/永恒.png" width="80px;" alt="永恒"/><br /><sub><b>永恒</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Catwings.png" width="80px;" alt="Catwings"/><br /><sub><b>Catwings</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/刘振达.png" width="80px;" alt="刘振达"/><br /><sub><b>刘振达</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/雷沛奇.png" width="80px;" alt="雷沛奇"/><br /><sub><b>雷沛奇</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/CSL.png" width="80px;" alt="CSL"/><br /><sub><b>CSL</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/自胜.png" width="80px;" alt="自胜"/><br /><sub><b>自胜</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/朱江山.png" width="80px;" alt="朱江山"/><br /><sub><b>朱江山</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/安.png" width="80px;" alt="安"/><br /><sub><b>安</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/简单.png" width="80px;" alt="简单"/><br /><sub><b>简单</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/郝艳军.png" width="80px;" alt="郝艳军"/><br /><sub><b>郝艳军</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Star&Li.png" width="80px;" alt="Star&Li"/><br /><sub><b>Star&Li</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/工体东路.png" width="80px;" alt="工体东路"/><br /><sub><b>工体东路</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Sunder..png" width="80px;" alt="Sunder."/><br /><sub><b>Sunder.</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/程亮🌟.png" width="80px;" alt="程亮🌟"/><br /><sub><b>程亮🌟</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/should.png" width="80px;" alt="should"/><br /><sub><b>should</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/黄国洪.png" width="80px;" alt="黄国洪"/><br /><sub><b>黄国洪</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Holmesian.png" width="80px;" alt="Holmesian"/><br /><sub><b>Holmesian</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Issac.png" width="80px;" alt="Issac"/><br /><sub><b>Issac</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/习惯.png" width="80px;" alt="习惯"/><br /><sub><b>习惯</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/黄杰.png" width="80px;" alt="黄杰"/><br /><sub><b>黄杰</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/唐智灵.png" width="80px;" alt="唐智灵"/><br /><sub><b>唐智灵</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/巴波儿奔🇨🇳.png" width="80px;" alt="巴波儿奔🇨🇳"/><br /><sub><b>巴波儿奔🇨🇳</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/冯振华.png" width="80px;" alt="冯振华"/><br /><sub><b>冯振华</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/风清扬.png" width="80px;" alt="风清扬"/><br /><sub><b>风清扬</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/take your time or.png" width="80px;" alt="take your time or"/><br /><sub><b>take your time or</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Rising徐.png" width="80px;" alt="Rising徐"/><br /><sub><b>Rising徐</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Mr.G.png" width="80px;" alt="Mr.G"/><br /><sub><b>Mr.G</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/吴翕然.png" width="80px;" alt="吴翕然"/><br /><sub><b>吴翕然</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/蓝天白云.png" width="80px;" alt="蓝天白云"/><br /><sub><b>蓝天白云</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Charlie.png" width="80px;" alt="Charlie"/><br /><sub><b>Charlie</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/胖哥.png" width="80px;" alt="胖哥"/><br /><sub><b>胖哥</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/王宪芳.png" width="80px;" alt="王宪芳"/><br /><sub><b>王宪芳</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/lk.png" width="80px;" alt="lk"/><br /><sub><b>lk</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/阿旺.png" width="80px;" alt="阿旺*"/><br /><sub><b>阿旺*</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/🍃一笑奈何🍃.png" width="80px;" alt="🍃一笑奈何🍃"/><br /><sub><b>🍃一笑奈何🍃</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/刘召.png" width="80px;" alt="刘召"/><br /><sub><b>刘召</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/🍻Jamie.png" width="80px;" alt="🍻Jamie"/><br /><sub><b>🍻Jamie</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/薛磊.png" width="80px;" alt="薛磊"/><br /><sub><b>薛磊</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Jack.png" width="80px;" alt="Jack"/><br /><sub><b>Jack</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/啊这.png" width="80px;" alt="啊这"/><br /><sub><b>啊这</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/在希望德田野上.png" width="80px;" alt="在希望德田野上"/><br /><sub><b>在希望德田野上</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/莫建民.png" width="80px;" alt="莫建民"/><br /><sub><b>莫建民</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/马景祥.png" width="80px;" alt="马景祥"/><br /><sub><b>马景祥</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/谭远彪.png" width="80px;" alt="谭远彪"/><br /><sub><b>谭远彪</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/一杯陈豆浆🥲🥲.png" width="80px;" alt="一杯陈豆浆🥲🥲"/><br /><sub><b>一杯陈豆浆🥲🥲</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/chen.png" width="80px;" alt="chen"/><br /><sub><b>chen</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/xingzhedu2030.png" width="80px;" alt="xingzhedu2030"/><br /><sub><b>xingzhedu2030</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/machh.png" width="80px;" alt="machh"/><br /><sub><b>machh</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/开炫🍊🍊🍊.png" width="80px;" alt="开炫🍊🍊🍊"/><br /><sub><b>开炫🍊🍊🍊</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Dark.png" width="80px;" alt="Dark"/><br /><sub><b>Dark</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/A-Tree.png" width="80px;" alt="A-Tree"/><br /><sub><b>A-Tree</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/陈.png" width="80px;" alt="陈"/><br /><sub><b>陈</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/月半.png" width="80px;" alt="月半"/><br /><sub><b>月半</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/吴军.png" width="80px;" alt="吴军"/><br /><sub><b>吴军</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/青衫.png" width="80px;" alt="青衫"/><br /><sub><b>青衫</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/梓淇東來.png" width="80px;" alt="梓淇東來"/><br /><sub><b>梓淇東來</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/潇潇.png" width="80px;" alt="潇潇"/><br /><sub><b>潇潇</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/依依.png" width="80px;" alt="依依"/><br /><sub><b>依依</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/金·郁金香.png" width="80px;" alt="金·郁金香"/><br /><sub><b>金·郁金香</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/David.png" width="80px;" alt="David"/><br /><sub><b>David</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/榕德天锐-邱国城.png" width="80px;" alt="榕德天锐-邱国城"/><br /><sub><b>榕德天锐-邱国城</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Wzs.png" width="80px;" alt="Wzs"/><br /><sub><b>Wzs</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/张军伟.png" width="80px;" alt="张军伟"/><br /><sub><b>张军伟</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/菜rainbow狗.png" width="80px;" alt="菜rainbow狗"/><br /><sub><b>菜rainbow狗</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/闻达.png" width="80px;" alt="闻达"/><br /><sub><b>闻达</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/银之匙.png" width="80px;" alt="银之匙"/><br /><sub><b>银之匙</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/命中注定.png" width="80px;" alt="命中注定"/><br /><sub><b>命中注定</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/..png" width="80px;" alt="..."/><br /><sub><b>...</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/爱吃小柚子.png" width="80px;" alt="爱吃小柚子"/><br /><sub><b>爱吃小柚子</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/草原雄鹰.png" width="80px;" alt="草原雄鹰"/><br /><sub><b>草原雄鹰</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/顺流致远.png" width="80px;" alt="顺流致远"/><br /><sub><b>顺流致远</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/香草口味.png" width="80px;" alt="香草口味"/><br /><sub><b>香草口味</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/雨落流殇.png" width="80px;" alt="雨落流殇"/><br /><sub><b>雨落流殇</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/弱电安防.png" width="80px;" alt="弱电安防"/><br /><sub><b>弱电安防</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/山里人.png" width="80px;" alt="山里人"/><br /><sub><b>山里人</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/诗如画.png" width="80px;" alt="诗如画"/><br /><sub><b>诗如画</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/星空🌃.png" width="80px;" alt="星空🌃"/><br /><sub><b>星空🌃</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/楠哥.png" width="80px;" alt="楠哥"/><br /><sub><b>楠哥</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/蜗牛.png" width="80px;" alt="蜗牛"/><br /><sub><b>蜗牛</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/大周.png" width="80px;" alt="大周"/><br /><sub><b>大周</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/歌德de花烛.png" width="80px;" alt="歌德de花烛"/><br /><sub><b>歌德de花烛</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/noname.png" width="80px;" alt="noname"/><br /><sub><b>noname</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/兔子.png" width="80px;" alt="兔子"/><br /><sub><b>兔子</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/ThinkInStack.png" width="80px;" alt="ThinkInStack"/><br /><sub><b>ThinkInStack</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Louis.png" width="80px;" alt="Louis"/><br /><sub><b>Louis</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/胡首凡 梯控门禁五方对讲.png" width="80px;" alt="胡首凡 梯控门禁五方对讲"/><br /><sub><b>胡首凡 梯控门禁五方对讲</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/袁建华.png" width="80px;" alt="袁建华"/><br /><sub><b>袁建华</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/空空.png" width="80px;" alt="空空"/><br /><sub><b>空空</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/阿涛.png" width="80px;" alt="阿涛"/><br /><sub><b>阿涛</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/NULL.png" width="80px;" alt="NULL"/><br /><sub><b>NULL</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/一片天.png" width="80px;" alt="一片天"/><br /><sub><b>一片天</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/小满藏舟.png" width="80px;" alt="小满藏舟"/><br /><sub><b>小满藏舟</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/M.png" width="80px;" alt="M"/><br /><sub><b>M</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/舍得.png" width="80px;" alt="舍得"/><br /><sub><b>舍得</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/默者.png" width="80px;" alt="默者"/><br /><sub><b>默者</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/火车叨位去、.png" width="80px;" alt="火车叨位去、"/><br /><sub><b>火车叨位去、</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/payne.png" width="80px;" alt="payne"/><br /><sub><b>payne</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/滕虎.png" width="80px;" alt="滕虎"/><br /><sub><b>滕虎</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/天天.png" width="80px;" alt="天天"/><br /><sub><b>天天</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/王超.png" width="80px;" alt="王超"/><br /><sub><b>王超</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/南北.png" width="80px;" alt="南北"/><br /><sub><b>南北</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/最后的轻语.png" width="80px;" alt="最后的轻语"/><br /><sub><b>最后的轻语</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/西乡一粒沙.png" width="80px;" alt="西乡一粒沙"/><br /><sub><b>西乡一粒沙</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/yang.png" width="80px;" alt="yang"/><br /><sub><b>yang</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/何行者.png" width="80px;" alt="何行者"/><br /><sub><b>何行者</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/在路上.png" width="80px;" alt="在路上"/><br /><sub><b>在路上</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/ANDY.png" width="80px;" alt="ANDY"/><br /><sub><b>ANDY</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/冯.png" width="80px;" alt="冯"/><br /><sub><b>冯</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/忘记时间.png" width="80px;" alt="忘记时间"/><br /><sub><b>忘记时间</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/A许庆.png" width="80px;" alt="A许庆"/><br /><sub><b>A许庆</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/刘兆中📶⁵ᴳ.png" width="80px;" alt="刘兆中📶⁵ᴳ"/><br /><sub><b>刘兆中📶⁵ᴳ</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/莫斯克.png" width="80px;" alt="莫斯克"/><br /><sub><b>莫斯克</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/赵欢.png" width="80px;" alt="赵欢"/><br /><sub><b>赵欢</b></sub></a></td>
    </tr>
  </tbody>
</table>

## 🏆 最佳實踐者

他們是將 EasyAIoT 從「可用」推向「好用、用好」的先行者——以下各位已完成 EasyAIoT 專案部署或業務場景落地，其探索與成果為社群樹立了可複製、可參考的標竿，我們向這些卓越實踐者致以崇高敬意與衷心祝賀！以下排名不分先後：

<table>
  <tbody>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/℡夏别.jpg" width="80px;" alt="℡夏别"/><br /><sub><b>℡夏别</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/YiYaYiYaho.jpg" width="80px;" alt="YiYaYiYaho"/><br /><sub><b>YiYaYiYaho</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/冯.jpg" width="80px;" alt="冯"/><br /><sub><b>冯</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/在希望德田野上.jpg" width="80px;" alt="在希望德田野上"/><br /><sub><b>在希望德田野上</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/漠然.png" width="80px;" alt="漠然"/><br /><sub><b>漠然</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/爱吃小柚子.jpg" width="80px;" alt="爱吃小柚子"/><br /><sub><b>爱吃小柚子</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/Wzs.jpg" width="80px;" alt="Wzs"/><br /><sub><b>Wzs</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/Dark.jpg" width="80px;" alt="Dark"/><br /><sub><b>Dark</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/刘延波.jpg" width="80px;" alt="刘延波"/><br /><sub><b>刘延波</b></sub></a></td>
    </tr>
  </tbody>
</table>

## 🙏 致謝

感謝以下各位對本項目包括但不限於代碼貢獻、問題反饋、資金捐贈等各種方式的支持！以下排名不分先後：
<table>
  <tbody>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/默者.png" width="80px;" alt="歐陽建輝"/><br /><sub><b>歐陽建輝</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/小满藏舟.png" width="80px;" alt="小滿藏舟"/><br /><sub><b>小滿藏舟</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/空空.png" width="80px;" alt="空空"/><br /><sub><b>空空</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/chen_jialin123" target="_blank"><img src="./.image/sponsor/陈家林.png" width="80px;" alt="陳家林"/><br /><sub><b>陳家林</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/NULL.png" width="80px;" alt="NULL"/><br /><sub><b>NULL</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/陈勇至.jpg" width="80px;" alt="陈勇至"/><br /><sub><b>陈勇至</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Dark.jpg" width="80px;" alt="Dark"/><br /><sub><b>Dark</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/machh" target="_blank"><img src="./.image/sponsor/machh.jpg" width="80px;" alt="machh"/><br /><sub><b>machh</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/三块两毛四.jpg" width="80px;" alt="三块两毛四"/><br /><sub><b>三块两毛四</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/物语晨水²⁰²⁶.jpg" width="80px;" alt="物语晨水²⁰²⁶"/><br /><sub><b>物语晨水²⁰²⁶</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/L_Z_M" target="_blank"><img src=".image/sponsor/玖零。.jpg" width="80px;" alt="玖零。"/><br /><sub><b>玖零。</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/36436022" target="_blank"><img src=".image/sponsor/金鸿伟.jpg" width="80px;" alt="金鸿伟"/><br /><sub><b>金鸿伟</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/cnlijf" target="_blank"><img src="./.image/sponsor/李江峰.jpg" width="80px;" alt="李江峰"/><br /><sub><b>李江峰</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src=".image/sponsor/Best%20Yao.jpg" width="80px;" alt="Best Yao"/><br /><sub><b>Best Yao</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/weiloser" target="_blank"><img src=".image/sponsor/无为而治.jpg" width="80px;" alt="无为而治"/><br /><sub><b>无为而治</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/shup092_admin" target="_blank"><img src="./.image/sponsor/shup.jpg" width="80px;" alt="shup"/><br /><sub><b>shup</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/gampa" target="_blank"><img src="./.image/sponsor/也许.jpg" width="80px;" alt="也许"/><br /><sub><b>也许</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/leishaozhuanshudi" target="_blank"><img src="./.image/sponsor/⁰ʚᦔrꫀꪖꪑ⁰ɞ%20..jpg" width="80px;" alt="⁰ʚᦔrꫀꪖꪑ⁰ɞ ."/><br /><sub><b>⁰ʚᦔrꫀꪖꪑ⁰ɞ .</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/fateson" target="_blank"><img src="./.image/sponsor/逆.jpg" width="80px;" alt="逆"/><br /><sub><b>逆</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/dongGezzz_admin" target="_blank"><img src="./.image/sponsor/廖东旺.jpg" width="80px;" alt="廖东旺"/><br /><sub><b>廖东旺</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/huangzhen1993" target="_blank"><img src="./.image/sponsor/黄振.jpg" width="80px;" alt="黄振"/><br /><sub><b>黄振</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/fengchunshen" target="_blank"><img src="./.image/sponsor/春生.jpg" width="80px;" alt="春生"/><br /><sub><b>春生</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/mrfox_wang" target="_blank"><img src="./.image/sponsor/贵阳王老板.jpg" width="80px;" alt="贵阳王老板"/><br /><sub><b>贵阳王老板</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/haobaby" target="_blank"><img src="./.image/sponsor/hao_chen.jpg" width="80px;" alt="hao_chen"/><br /><sub><b>hao_chen</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/finalice" target="_blank"><img src="./.image/sponsor/尽千.jpg" width="80px;" alt="尽千"/><br /><sub><b>尽千</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/yuer629" target="_blank"><img src="./.image/sponsor/yuer629.jpg" width="80px;" alt="yuer629"/><br /><sub><b>yuer629</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/cai-peikai/ai-project" target="_blank"><img src="./.image/sponsor/kong.jpg" width="80px;" alt="kong"/><br /><sub><b>kong</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/HB1731276584" target="_blank"><img src="./.image/sponsor/岁月静好.jpg" width="80px;" alt="岁月静好"/><br /><sub><b>岁月静好</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/hy5128" target="_blank"><img src="./.image/sponsor/Kunkka.jpg" width="80px;" alt="Kunkka"/><br /><sub><b>Kunkka</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/guo-dida" target="_blank"><img src="./.image/sponsor/灬.jpg" width="80px;" alt="灬"/><br /><sub><b>灬</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/XyhBill" target="_blank"><img src="./.image/sponsor/Mr.LuCkY.jpg" width="80px;" alt="Mr.LuCkY"/><br /><sub><b>Mr.LuCkY</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/timeforeverz" target="_blank"><img src="./.image/sponsor/泓.jpg" width="80px;" alt="泓"/><br /><sub><b>泓</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/mySia" target="_blank"><img src="./.image/sponsor/i.jpg" width="80px;" alt="i"/><br /><sub><b>i</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/依依.jpg" width="80px;" alt="依依"/><br /><sub><b>依依</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/sunbirder" target="_blank"><img src="./.image/sponsor/小菜鸟先飞.jpg" width="80px;" alt="小菜鸟先飞"/><br /><sub><b>小菜鸟先飞</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/mmy0" target="_blank"><img src="./.image/sponsor/追溯未来-_-.jpg" width="80px;" alt="追溯未来"/><br /><sub><b>追溯未来</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/ccqingshan" target="_blank"><img src="./.image/sponsor/青衫.jpg" width="80px;" alt="青衫"/><br /><sub><b>青衫</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/jiangchunJava" target="_blank"><img src="./.image/sponsor/Fae.jpg" width="80px;" alt="Fae"/><br /><sub><b>Fae</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/huang-xiangtai" target="_blank"><img src="./.image/sponsor/憨憨.jpg" width="80px;" alt="憨憨"/><br /><sub><b>憨憨</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/gu-beichen-starlight" target="_blank"><img src="./.image/sponsor/文艺小青年.jpg" width="80px;" alt="文艺小青年"/><br /><sub><b>文艺小青年</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/zhangnanchao" target="_blank"><img src="./.image/sponsor/lion.jpg" width="80px;" alt="lion"/><br /><sub><b>lion</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/yupccc" target="_blank"><img src="./.image/sponsor/汪汪队立大功.jpg" width="80px;" alt="汪汪队立大功"/><br /><sub><b>汪汪队立大功</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/wcjjjjjjj" target="_blank"><img src="./.image/sponsor/wcj.jpg" width="80px;" alt="wcj"/><br /><sub><b>wcj</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/hufanglei" target="_blank"><img src="./.image/sponsor/🌹怒放de生命😋.jpg" width="80px;" alt="怒放de生命"/><br /><sub><b>怒放de生命</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/juyunsuan" target="_blank"><img src="./.image/sponsor/蓝速传媒.jpg" width="80px;" alt="蓝速传媒"/><br /><sub><b>蓝速传媒</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/achieve275" target="_blank"><img src="./.image/sponsor/Achieve_Xu.jpg" width="80px;" alt="Achieve_Xu"/><br /><sub><b>Achieve_Xu</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/nicholasld" target="_blank"><img src="./.image/sponsor/NicholasLD.jpg" width="80px;" alt="NicholasLD"/><br /><sub><b>NicholasLD</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/ADVISORYZ" target="_blank"><img src=".image/sponsor/ADVISORYZ.jpg" width="80px;" alt="ADVISORYZ"/><br /><sub><b>ADVISORYZ</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/dongxinji" target="_blank"><img src="./.image/sponsor/take%20your%20time%20or.jpg" width="80px;" alt="take your time or"/><br /><sub><b>take your time or</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/xu756" target="_blank"><img src="./.image/sponsor/碎碎念..jpg" width="80px;" alt="碎碎念."/><br /><sub><b>碎碎念.</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/lwisme" target="_blank"><img src="./.image/sponsor/北街.jpg" width="80px;" alt="北街"/><br /><sub><b>北街</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/yu-xinyan71" target="_blank"><img src="./.image/sponsor/Dorky%20TAT.jpg" width="80px;" alt="Dorky TAT"/><br /><sub><b>Dorky TAT</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/chenxiaohong" target="_blank"><img src=".image/sponsor/右耳向西.jpg" width="80px;" alt="右耳向西"/><br /><sub><b>右耳向西</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/派大星" target="_blank"><img src="./.image/sponsor/派大星.jpg" width="80px;" alt="派大星"/><br /><sub><b>派大星</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/wz_vue_gitee_181" target="_blank"><img src="./.image/sponsor/棒槌🧿🍹🍹🧿.jpg" width="80px;" alt="棒槌🧿🍹🍹🧿"/><br /><sub><b>棒槌</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/nctwo" target="_blank"><img src=".image/sponsor/信微输传助手.jpg" width="80px;" alt="信微输传助手"/><br /><sub><b>信微输传助手</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/l9999_admin" target="_blank"><img src=".image/sponsor/一往无前.jpg" width="80px;" alt="一往无前"/><br /><sub><benen>一往无前</benen></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/stenin" target="_blank"><img src="./.image/sponsor/Charon.jpg" width="80px;" alt="Charon"/><br /><sub><b>Charon</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/zhao-yihuiwifi" target="_blank"><img src="./.image/sponsor/赵WIFI..jpg" width="80px;" alt="赵WIFI."/><br /><sub><b>赵WIFI.</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/Yang619" target="_blank"><img src="./.image/sponsor/Chao..jpg" width="80px;" alt="Chao."/><br /><sub><b>Chao.</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/lcrsd123" target="_blank"><img src=".image/sponsor/城市稻草人.jpg" width="80px;" alt="城市稻草人"/><br /><sub><b>城市稻草人</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/Mo_bai1016" target="_blank"><img src=".image/sponsor/Bug写手墨白.jpg" width="80px;" alt="Bug写手墨白"/><br /><sub><b>Bug写手墨白</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/kevinosc_admin" target="_blank"><img src=".image/sponsor/kevin.jpg" width="80px;" alt="kevin"/><br /><sub><b>kevin</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/lhyicn" target="_blank"><img src=".image/sponsor/童年.jpg" width="80px;" alt="童年"/><br /><sub><b>童年</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/dubai100" target="_blank"><img src="./.image/sponsor/sherry金.jpg" width="80px;" alt="sherry金"/><br /><sub><b>sherry金</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/℡夏别.jpg" width="80px;" alt="℡夏别"/><br /><sub><b>℡夏别</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/翠翠草原.jpg" width="80px;" alt="翠翠草原"/><br /><sub><b>翠翠草原</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/慕容曦.jpg" width="80px;" alt="慕容曦"/><br /><sub><b>慕容曦</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Tyrion.jpg" width="80px;" alt="Tyrion"/><br /><sub><b>Tyrion</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/大漠孤烟.jpg" width="80px;" alt="大漠孤烟"/><br /><sub><b>大漠孤烟</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Return.jpg" width="80px;" alt="Return"/><br /><sub><b>Return</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/一杯拿铁.jpg" width="80px;" alt="一杯拿铁"/><br /><sub><b>一杯拿铁</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Thuri.jpg" width="80px;" alt="Thuri"/><br /><sub><b>Thuri</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Liu.jpg" width="80px;" alt="Liu"/><br /><sub><b>Liu</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/三金.jpg" width="80px;" alt="三金"/><br /><sub><b>三金</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/ZPort.jpg" width="80px;" alt="ZPort"/><br /><sub><b>ZPort</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Li.jpg" width="80px;" alt="Li"/><br /><sub><b>Li</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/嘉树.jpg" width="80px;" alt="嘉树"/><br /><sub><b>嘉树</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/俊采星驰.jpg" width="80px;" alt="俊采星驰"/><br /><sub><b>俊采星驰</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/oi.jpg" width="80px;" alt="oi"/><br /><sub><b>oi</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/ZhangY_000.jpg" width="80px;" alt="ZhangY_000"/><br /><sub><b>ZhangY_000</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/℡夏别.jpg" width="80px;" alt="℡夏别"/><br /><sub><b>℡夏别</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/张瑞麟.jpg" width="80px;" alt="张瑞麟"/><br /><sub><b>张瑞麟</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Lion King.jpg" width="80px;" alt="Lion King"/><br /><sub><b>Lion King</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Frank.jpg" width="80px;" alt="Frank"/><br /><sub><b>Frank</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/徐梦阳.jpg" width="80px;" alt="徐梦阳"/><br /><sub><b>徐梦阳</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/九月.jpg" width="80px;" alt="九月"/><br /><sub><b>九月</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/tangl伟.jpg" width="80px;" alt="tangl伟"/><br /><sub><b>tangl伟</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/冯瑞伦.jpg" width="80px;" alt="冯瑞伦"/><br /><sub><b>冯瑞伦</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/杨林.jpg" width="80px;" alt="杨林"/><br /><sub><b>杨林</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/梧桐有语。.jpg" width="80px;" alt="梧桐有语。"/><br /><sub><b>梧桐有语。</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/歌德de花烛.jpg" width="80px;" alt="歌德de花烛"/><br /><sub><b>歌德de花烛</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/泥嚎.jpg" width="80px;" alt="泥嚎"/><br /><sub><b>泥嚎</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/翠翠草原.jpg" width="80px;" alt="翠翠草原"/><br /><sub><b>翠翠草原</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/胡泽龙.jpg" width="80px;" alt="胡泽龙"/><br /><sub><b>胡泽龙</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/苏叶.jpg" width="80px;" alt="苏叶"/><br /><sub><b>苏叶</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/裴先生.jpg" width="80px;" alt="裴先生"/><br /><sub><b>裴先生</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/谭远彪.jpg" width="80px;" alt="谭远彪"/><br /><sub><b>谭远彪</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/陈祺.jpg" width="80px;" alt="陈祺"/><br /><sub><b>陈祺</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/零点就睡.jpg" width="80px;" alt="零点就睡"/><br /><sub><b>零点就睡</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/风之羽.jpg" width="80px;" alt="风之羽"/><br /><sub><b>风之羽</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/fufeng1908" target="_blank"><img src="./.image/sponsor/王守仁.jpg" width="80px;" alt="王守仁"/><br /><sub><b>王守仁</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/kaigejava" target="_blank"><img src="./.image/sponsor/狼ྂ图ྂ腾ྂ.jpg" width="80px;" alt="狼图腾"/><br /><sub><b>狼图腾</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/马到成功.jpg" width="80px;" alt="马到成功"/><br /><sub><b>马到成功</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/做生活的高手.jpg" width="80px;" alt="做生活的高手"/><br /><sub><b>做生活的高手</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/清欢之恋.jpg" width="80px;" alt="清欢之恋"/><br /><sub><b>清欢之恋</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/绝域时空.jpg" width="80px;" alt="绝域时空"/><br /><sub><b>绝域时空</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/风雨.jpg" width="80px;" alt="风雨"/><br /><sub><b>风雨</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Nicola.jpg" width="80px;" alt="Nicola"/><br /><sub><b>Nicola</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/云住.jpg" width="80px;" alt="云住"/><br /><sub><b>云住</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Mr.Zhang.jpg" width="80px;" alt="Mr.Zhang"/><br /><sub><b>Mr.Zhang</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/剑.jpg" width="80px;" alt="剑"/><br /><sub><b>剑</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/shen.jpg" width="80px;" alt="shen"/><br /><sub><b>shen</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/嗯.jpg" width="80px;" alt="嗯"/><br /><sub><b>嗯</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/周华.jpg" width="80px;" alt="周华"/><br /><sub><b>周华</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/太阳鸟.jpg" width="80px;" alt="太阳鸟"/><br /><sub><b>太阳鸟</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/了了.jpg" width="80px;" alt="了了"/><br /><sub><b>了了</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/第七次日落.jpg" width="80px;" alt="第七次日落"/><br /><sub><b>第七次日落</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/npc.jpg" width="80px;" alt="npc"/><br /><sub><b>npc</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/承担不一样的天空.jpg" width="80px;" alt="承担不一样的天空"/><br /><sub><b>承担不一样的天空</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/铁木.jpg" width="80px;" alt="铁木"/><br /><sub><b>铁木</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Orion.jpg" width="80px;" alt="Orion"/><br /><sub><b>Orion</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/森源-金福洪.jpg" width="80px;" alt="森源-金福洪"/><br /><sub><b>森源-金福洪</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/薛继超.jpg" width="80px;" alt="薛继超"/><br /><sub><b>薛继超</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/虎虎虎.jpg" width="80px;" alt="虎虎虎"/><br /><sub><b>虎虎虎</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Everyman.jpg" width="80px;" alt="Everyman"/><br /><sub><b>Everyman</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/NXL.jpg" width="80px;" alt="NXL"/><br /><sub><b>NXL</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/孙涛.jpg" width="80px;" alt="孙涛"/><br /><sub><b>孙涛</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/bcake" target="_blank"><img src=".image/sponsor/大饼.jpg" width="80px;" alt="大饼"/><br /><sub><b>大饼</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/hrsjw1.jpg" width="80px;" alt="hrsjw1"/><br /><sub><b>hrsjw1</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/linguanghuan.jpg" width="80px;" alt="linguanghuan"/><br /><sub><b>linguanghuan</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/YiYaYiYaho.jpg" width="80px;" alt="YiYaYiYaho"/><br /><sub><b>YiYaYiYaho</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/慢慢慢.jpg" width="80px;" alt="慢慢慢"/><br /><sub><b>慢慢慢</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/lilOne.jpg" width="80px;" alt="lilOne"/><br /><sub><b>lilOne</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src=".image/sponsor/icon.jpg" width="80px;" alt="icon"/><br /><sub><b>icon</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/jiang4yu" target="_blank"><img src=".image/sponsor/山寒.jpg" width="80px;" alt="山寒"/><br /><sub><b>山寒</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/baobaomo" target="_blank"><img src="./.image/sponsor/放学丶别走.jpg" width="80px;" alt="放学丶别走"/><br /><sub><b>放学丶别走</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/wagger" target="_blank"><img src="./.image/sponsor/春和.jpg" width="80px;" alt="春和"/><br /><sub><b>春和</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/longbinwu" target="_blank"><img src="./.image/sponsor/章鱼小丸子.jpg" width="80px;" alt="章鱼小丸子"/><br /><sub><b>章鱼小丸子</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Catwings.jpg" width="80px;" alt="Catwings"/><br /><sub><b>Catwings</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/小工头.jpg" width="80px;" alt="小工头"/><br /><sub><b>小工头</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/西乡一粒沙.jpg" width="80px;" alt="西乡一粒沙"/><br /><sub><b>西乡一粒沙</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/爱吃小柚子.jpg" width="80px;" alt="爱吃小柚子"/><br /><sub><b>爱吃小柚子</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/阿龙.jpg" width="80px;" alt="阿龙"/><br /><sub><b>阿龙</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/雨落流殇.jpg" width="80px;" alt="雨落流殇"/><br /><sub><b>雨落流殇</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/遗忘的星空.jpg" width="80px;" alt="遗忘的星空"/><br /><sub><b>遗忘的星空</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/常康.jpg" width="80px;" alt="常康"/><br /><sub><b>常康</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/嘎嗝.jpg" width="80px;" alt="嘎嗝"/><br /><sub><b>嘎嗝</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/曹.jpg" width="80px;" alt="曹"/><br /><sub><b>曹</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/滔滔.jpg" width="80px;" alt="滔滔"/><br /><sub><b>滔滔</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/狗娃.jpg" width="80px;" alt="狗娃"/><br /><sub><b>狗娃</b></sub></a></td>
    </tr>
  </tbody>
</table>

## 💡 期望

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
歡迎提出更好的意見，幫助完善 easyaiot
</p>

## 📄 版權

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
翱翔的雄庫魯/easyaiot 採用 <a href="https://gitee.com/soaring-xiongkulu/easyaiot/blob/main/LICENSE" style="color: #3498db; text-decoration: none; font-weight: 600;">MIT LICENSE</a> 開源協議。我們致力於推動 AI 技術的普及與發展，讓更多人能夠自由使用和受益於這項技術。
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
<strong>使用許可</strong>：個人與企業可 100% 免費使用，無需保留作者、Copyright 資訊。我們相信技術的價值在於被廣泛使用和持續創新，而非被版權束縛。希望您能夠自由地使用、修改、分發本項目，讓 AI 技術真正惠及每一個人。
</p>
