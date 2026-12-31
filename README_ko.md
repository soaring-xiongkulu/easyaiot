<div align="center">
    <img src=".image/logo.png" width="30%" height="30%" alt="EasyAIoT">
</div>

<h1 align="center">EasyAIoT (클라우드-엣지-디바이스 통합 지능형 알고리즘 응용 플랫폼)</h1>

<p align="center" style="font-size: 16px; line-height: 1.8; color: #555; font-weight: 400; margin: 20px 0; text-align: center;">
전 세계 사람들이 이 시스템을 사용하여 AI의 진정한 무장벽화를 실현하고, AI가 가져다주는 혜택을 누리길 바랍니다. 이는 소수의 사람들만이 접근할 수 있는 것이 아닙니다.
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

## 🌐 공식 웹사이트

EasyAIoT 공식 웹사이트: [http://36.111.47.113:8090/](http://36.111.47.113:8090/)

제품 소개, 기능 설명, 4단계 하드웨어 선택, 설치 패키지 다운로드와 문서 진입점을 제공하여 플랫폼 가치를 빠르게 이해하고 배포를 시작할 수 있습니다.

## 🏗️ 플랫폼 아키텍처

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
<strong>여러 칩을 하나의 EasyAIoT 플랫폼에서 관리합니다.</strong> 각 칩에 맞는 런타임과 모델 가중치를 사용하며, 장치·모델·알고리즘 작업·알람은 같은 플랫폼에서 관리합니다.
EasyAIoT는 통합 데이터·이벤트 기반 위에서 현장 장치, 엣지 실행, 플랫폼 지능, 업무 애플리케이션을 연결합니다. 모델·작업·구성·제어 명령은 통합 하달되고, 영상·텔레메트리·추론 결과·알람은 중앙으로 회수되어 감지, 추론, 판정, 알람, 연동의 완전한 폐루프를 형성합니다.
</p>

<div align="center">
    <a href=".image/easyaiot-platform-architecture.png"><img src=".image/easyaiot-platform-architecture.png" width="100%" alt="EasyAIoT 다중 칩 통합 플랫폼 전체 아키텍처"></a>
</div>

## 📖 프로젝트 소개

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
<strong>EasyAIoT</strong>(Easy AI Internet of Things)는 <strong>클라우드-엣지-디바이스 통합 지능형 알고리즘 애플리케이션 플랫폼</strong>으로, 인공지능과 사물인터넷의 깊은 융합에 전념합니다. 카메라, 센서, 엣지 연산 자원이 현장에서 협력하여 동작하도록 하며—디바이스 접속과 데이터 수집부터 실시간 영상 분석, 지능형 판단, 알람 연동까지 전 과정을 하나의 소프트웨어 스택에서 완성합니다.
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
많은 스마트 IoT 프로젝트가 배포 단계에서 같은 벽에 부딪힙니다. 영상 시스템, 디바이스 플랫폼, 알고리즘 서비스가 각각 분리되어 있어 통합 비용이 높고, 운영이 파편화되며, 확장이 어렵습니다. <strong>EasyAIoT는 하나의 플랫폼으로 이 모순을 해소합니다</strong>—동일한 소프트웨어를 <strong>2 GB</strong> 엣지 단기기(edge)에서 먼저 지능 폐루프를 돌리거나, 4–8 GB 엣지 박스(mini)에 단일 지점 지능을 올리거나, AI 일체형 카메라로 층 단위 커버리지를 달성하거나, 기업용 풀스택 어플라이언스에 IoT 관리·대규모 영상 접속·AI 분석 판단을 한 상자에 담을 수 있습니다. 여러 버전을 유지하거나 이기종 시스템을 반복 연동할 필요가 없습니다.
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
플랫폼은 <strong>WEB, APP, DEVICE, EDGE, SENTINEL, VIDEO, RTC, AI, MODEL-CONVERTER, RUNTIME, POST, VISUALIZE, TWIN, TRANSFORM, PANEL, IDEA, HARNESS, SITE, TERMINAL</strong> 등 핵심 모듈로 구성되며, <strong>COMPILE</strong>이 다중 플랫폼 패키징·납품을 담당합니다(Ubuntu / CentOS·RHEL <strong>7–9</strong>(x86 + <strong>CentOS ARM</strong>, el7/el8/el9 패키지) / <strong>Kylin (麒麟) / openEuler (欧拉)</strong> / Windows / macOS / ARM 포함). 역량 측면에서 GB28181 / ONVIF 다중 프로토콜 카메라 접속, <strong>RTC 소비자급 카메라 P2P 브리지</strong>(go2rtc 기반, <strong>Tapo, Tuya, Ring, Nest, Xiaomi, Wyze, DoorBird, GoPro, Roborock</strong> 9대 브랜드 지원 — 매장 Tapo 보완, Tuya 화이트라벨, 해외 Ring/Nest 초인종, Xiaomi 재활용, Wyze 저비용 확장, DoorBird 대화, GoPro 기동 시점, Roborock 청소기 카메라 — Web 원클릭 접속으로 통합 영상·AI 판정), <strong>DJI 도크·드론 공중 시점 접속</strong>, 실시간 / 스냅샷 / 순찰 알고리즘 작업, <strong>RUNTIME 네이티브 고속 실행 계층</strong>(컴파일 바이너리가 풀링·디코딩·YOLO 추론·박스 푸시·다중 원본 전달을 담당 — 인터프리터 경로 대비 CPU/메모리 더 낮고 지연 더 안정, 범용 RUNTIME은 실시간 / 스냅샷 / 순찰 / 전달을 지원), YOLO 객체 검출과 SAM 제로샷 자동 라벨링, 얼굴/번호판 인식, <strong>POST 맞춤 판정</strong>(검출 후 현장 규칙으로 필터·복합 판단 후 경보, 규칙 변경에 재학습 불필요), 연합 연산 클러스터 스케줄링, <strong>SENTINEL 클러스터 노드 센티널</strong>(업무별로 노드 준비도와 스케줄 가능 역량을 지속적으로 파악하고, 결손 시 환경 보완을 요청하며, 실제 역량에 따라 작업을 배정), 그리고 <strong>무한 연합 엣지 클러스터 모드</strong>(일반 개발보드도 즉시 사용, 현장 지능의 로컬 의사결정, 경보·증거 자동 클라우드 집약, 업무에 따른 연산 확장)와 MQTT / TCP / HTTP / Modbus-TCP / Modbus-RTU / OPC UA IoT 장치 수명주기 관리와 <strong>EDGE C# 엣지 수집 런타임</strong>이 현장에서 Modbus RTU/TCP, OPC UA 등 산업 프로토콜 수집, 로컬 스케줄링, MQTT 클라우드-엣지 연동을 플러그인형 수집기로 담당하며, <strong>시각화 대형 화면과 Web SCADA 구성</strong>으로 장치 데이터를 지휘 상황으로 펼치고 공정 화면에 되돌리며; 신규 <strong>POST 맞춤 판정 서비스</strong>로 검출 결과를 현장에 맞는 업무 이벤트로 단련하고—오경보 감소·규칙 구성·상선 전 시운전; 함께 <strong>TRANSFORM 다방향 데이터 흐름 엔진</strong>으로 플랫폼 측 업무 이벤트를 MES / ERP / CRM / WMS 등 외부 시스템에 계약대로 전달해 다자 연동을 구성·추적·재사용 가능하게 하고; 동반 <strong>PANEL 납품·당직 진입점</strong>으로 일체기가 도착한 당일 설치·인수가 가능하고, 당직·장애 대응이 매번 개발자 원격 명령을 기다리지 않게 하며; <strong>SITE 공식 웹사이트</strong>로 제품 가치·4단계 하드웨어 선택·설치 패키지 진입점을 제시해 방문자가 먼저 이해한 뒤 다운로드하고 배포하도록 하며; <strong>IDEA 커뮤니티 온라인 IDE</strong>로 기여자가 브라우저에서 전체 저장소를 열고 GitHub Copilot으로 공동 창작하며, 변경분을 로컬에 배포하고 PR을 제출할 수 있게 해 오픈소스 협업을 「먼저 환경 구성」에서 「열고 바로 수정」으로 바꿉니다. 여기에 더해 <strong>TERMINAL 터미널 모듈</strong>(오픈소스 uniTerm을 통합·개명)이 SSH / RDP / VNC / SFTP / 데이터베이스 / Kubernetes 등 30여 개 프로토콜을 아우르는 올인원 터미널이자 원격 운영 진입점을 제공합니다. 경험 측면에서는 Web 콘솔과 모바일 App / 미니프로그램 능력이 정렬되어 지휘 센터와 현장 순찰이 동일한 업무 논리로 언제 어디서나 처리합니다. 여기에 더해 새로운 <strong>ANDROID / IOS / HARMONYOS 셸 패키징 엔지니어링</strong>이 이 모바일 경험을 APK / IPA / HAP 설치 패키지 형태로 주류 휴대폰 OS에 전달합니다. 하나의 프런트엔드, 원클릭 빌드, 통합 버전 관리.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>한 문장으로:</strong> EasyAIoT = AI + IoT — 만물을 연결하는 동시에 만물에 지능형 시각과 지능형 제어를 실현합니다.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
📄 보다 완전한 그림·문자 소개는 <a href=".doc/项目介绍/EasyAIoT项目介绍 V3.0.pptx" style="color: #3498db; text-decoration: none; font-weight: 600;">EasyAIoT 프로젝트 소개 V3.0 (PPT)</a>, 그리고 <a href=".doc/项目介绍/AI视频监控分析平台.pdf" style="color: #3498db; text-decoration: none; font-weight: 600;">AI 영상 감시 분석 플랫폼 (PDF)</a>를 참조하세요. 배포 완료 후 업무 운영은 플랫폼 운영 매뉴얼을 참고하세요.
</p>

### 🧠 주요 칩 지원과 비즈니스 가치

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>하나의 EasyAIoT 플랫폼이 저비용 엣지 박스부터 중앙 추론 카드까지 전체 컴퓨팅 스펙트럼을 아우릅니다.</strong> 플랫폼은 기기 연결, 모델 변환, 작업 오케스트레이션, 알림과 운영을 통합 담당하고, 칩 전용 런타임은 디코딩·전처리·추론을 각 하드웨어에 최적화합니다. 칩마다 별도의 업무 시스템을 유지할 필요 없이 계산 성능, 전력, 네트워크 조건과 현지화 요구에 맞춰 선택하고, 비즈니스 성장에 따라 단독 실행에서 클러스터로 매끄럽게 확장할 수 있습니다.
</p>

| 칩 / 플랫폼 | 런타임 및 모델 | 핵심 역량 | 비즈니스 가치와 대표 시나리오 |
| :-- | :-- | :-- | :-- |
| **범용 호스트** (x86_64 / 범용 ARM) | `RUNTIME`; ONNX / OpenVINO | CPU 추론, 범용 영상 수집과 알림 폐쇄 루프 | 진입 장벽 낮은 파일럿, 기존 서버 활용, 중앙 플랫폼과 범용 연산 노드 |
| **Rockchip RK3568** | `RUNTIME-RK3568`; INT8 `.rknn` | 단일 코어 NPU, MPP 하드웨어 디코딩, RGA 전처리, 로컬 매니페스트 독립 실행 | 저비용·저전력 대규모 배치; 매장·커뮤니티·창고 등 오프라인에서도 로컬 알림 |
| **Rockchip RK3576** | `RUNTIME-RK3576`; INT8 `.rknn` | 듀얼 코어 NPU, MPP 하드웨어 디코딩, RGA 전처리, 듀얼 코어 병렬 추론 | 성능과 전력의 균형, 단일 박스 다중 스트림 분석; 리테일·캠퍼스·생산라인 엣지 업그레이드 |
| **Rockchip RK3588** | `RUNTIME-RK3588`; INT8 `.rknn` | 6 TOPS 트리플 코어 NPU, 8K 인코딩/디코딩, 듀얼 이더넷과 셀룰러 확장 | 고성능 엣지 일체형 장비; 캠퍼스·산업·교통·이동 현장의 로컬 영상 폐쇄 루프 |
| **D-Robotics RDK X5** (Sunrise 5) | `RUNTIME-SUNRISE5`; INT8 `.bin` | VPU 하드웨어 디코딩(H.264/H.265), BPU 추론(`libdnn`, NV12 YOLOv8), VPU H.264 하드웨어 인코딩, RTMP 푸시 | RDK X5 엣지 박스의 로컬 실시간 검출; 로봇·교육·소형 저전력 비전 시나리오, 실기기 검증 완료 |
| **Sophgo BM1684** | `RUNTIME-BM1684`; `.bmodel` | Sophon VPU 하드웨어 디코딩, BMCV 전처리, BMRuntime 추론 | 기존 BM1684 장비 활용, 데이터룸/캠퍼스 다중 스트림 고처리량 실시간 분석 |
| **Sophgo BM1688 / CV186X** | `RUNTIME-BM1688`; 단일 코어 컴파일 `.bmodel` | VPU + VPSS/BMCV + 듀얼 코어 TPU, 제로 카피 우선, 유계 메모리, 다중 모델 | 저전력 고밀도 엣지 박스; 매장·산업·에너지 등 장기 무인 운영 |
| **Ascend 310B** (310B1 / 310B4) | `RUNTIME-ASCEND-310B`; `.om` | DVPP 하드웨어 디코딩, VPC/AIPP 전처리, AscendCL 추론, 스트림당 다중 모델 | 현지화 저전력 엣지 노드; 지능형 영상 분석, 커뮤니티·캠퍼스, 비용과 통제의 균형 |
| **Ascend 310P1** | `RUNTIME-ASCEND-310P`; `.om` | DVPP 하드웨어 디코딩, VDEC 감지와 FFmpeg 소프트웨어 폴백, 스트림당 다중 OM | 현지화 추론 카드/엣지 서버; 캠퍼스·제조 다중 스트림 실시간 분석 |
| **Atlas 300V** (Ascend310P4) | `RUNTIME-ASCEND-310P`; `ascend300v` 전용 대상 + `.om` | Phytium D2000 / Kylin V10 ARM64 지원, 런타임 전용·단일 박스 플랫폼·클러스터 | 현지화·컴플라이언스 필수 현장; 정부·에너지·산업·격리 네트워크, 실장비에서 984프레임 오류 0 검증 |
| **Atlas 300I Duo** (듀얼 Ascend310P3) | `RUNTIME-ASCEND-300I-DUO`; `.om` | 단일 카드 듀얼 칩 순차 분배, 칩별 독립 프로세스, Ascend310P3 OM 재사용 | 단일 카드의 두 칩을 모두 활용; 캠퍼스·공장·매장·주유소 등 고밀도 배포 |
| **HiSilicon Hi3519DV500** | `RUNTIME-HI3519DV500`; SVP INT8 `.om` | MPP 하드웨어 디코딩(H.264/H.265), VPSS 레터박스 + AIPP, SVP NPU 추론, MPP VENC H.264 하드웨어 인코딩, RTMP 푸시 | 국산 하이실리콘 엣지 영상 분석; 보안·산업 IPC/NVR 현장, 실기기에서 디코딩·추론·인코딩·푸시 오류 0 검증 |
| **HiSilicon Hi3516DV500** | `RUNTIME-HI3516DV500`; SVP INT8 `.om` | MPP 하드웨어 디코딩(H.264/H.265), VPSS 레터박스 + AIPP, SVP NPU 추론, MPP VENC H.264 하드웨어 인코딩, RTMP 푸시 | 비용 민감한 하이실리콘 엣지 비전 박스; Hi3519DV500과 툴체인·변환 경로 공유, 실기기 오류 0 검증 |
| **NVIDIA GPU** (RTX 2080 Ti / 3090 / 4090 D / 5060 Ti) | `RUNTIME-NVIDIA`; TensorRT `.engine` | NVDEC 하드웨어 디코딩, CUDA 융합 전처리, TensorRT + CUDA Graph | 기존 GPU 서버/워크스테이션 업그레이드; 고성능·고정밀 다중 스트림 추론과 프라이빗 배포 |
| **NVIDIA Jetson AGX Orin** | ARM64 / JetPack; 박스에서 TensorRT `.engine` 빌드 | `nvv4l2decoder → NVMM → nvvidconv/VIC → EGL` 로컬 파이프라인 | 로봇·드론·이동 점검·약한 네트워크 현장; 데이터는 박스 안에, 저지연, 단절 내성 |
| **AMD GPU** (Radeon / Ryzen AI iGPU) | `RUNTIME-AMD-GPU`; ONNX(MIGraphX EP) | VAAPI 하드웨어 디코딩, HIP GPU 전처리, MIGraphX GPU 추론, VAAPI 하드웨어 인코딩, RTMP 푸시 | 기존 AMD iGPU/GPU에서 로컬 실시간 영상 분석; 라이젠 AI 워크스테이션과 AMD GPU 엣지 노드 |
| **AMD Ryzen AI NPU** (XDNA) | `RUNTIME-AMD-NPU`; ONNX(VitisAI NPU EP) | VAAPI 하드웨어 디코딩, HIP GPU 전처리, VitisAI NPU 추론, VAAPI 하드웨어 인코딩, RTMP 푸시, 컴파일된 모델 로컬 캐시 | 저전력 고효율 엣지 실시간 분석; 라이젠 AI 장치에서 추론을 NPU로 오프로드하고 iGPU가 디코딩/전처리/인코딩 담당 |

<details>
<summary>RDK X5, HiSilicon 및 AMD GPU / NPU 추론 아키텍처</summary>

![RDK X5 · Sunrise 5](.image/sunrise5/sunrise5-architecture.png)

![HiSilicon Hi3519DV500 / Hi3516DV500](.image/hisi/hisi-architecture.png)

![AMD Radeon GPU / Ryzen AI NPU](.image/amd/amd-architecture.png)

</details>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
<strong>플랫폼 차원의 비즈니스 가치:</strong> 하나의 WEB/VIDEO/DEVICE 업무 기반과 하나의 모델 내보내기·작업 오케스트레이션 흐름이 칩별 SDK, 디코딩, 추론 차이를 추상화합니다. 새 현장은 비용·전력·컴퓨팅·컴플라이언스 요구에 따라 칩을 선택하고, 이후 확장이나 하드웨어 교체 시에도 업무 시스템을 다시 만들 필요가 없습니다. 모델을 한 번 내보내고 대상 칩에 맞춰 변환하며, 작업을 통합 스케줄링하고 알림을 한곳에 모아 멀티 칩 혼합 배포의 통합·운영·마이그레이션 비용을 크게 절감합니다.
</p>

### 🏆 자격증

| | | |
|:---:|:---:|:---:|
| <img src=".image/certificates/openatom-contest-4th-2026-2nd-prize.jpg" width="200" alt="제4회 오픈아톰 대회 2026 · 2등상 (오픈소스 산업 솔루션 혁신 대회 · 지능형 하드웨어 솔루션 부문)"> | <img src=".image/certificates/shanghai-oss-innovation-2026-2nd-prize.jpg" width="200" alt="2026 상하이 오픈소스 소프트웨어 응용 혁신 대회 · 2등상 (AI + 산업 소프트웨어 부문)"> | <img src=".image/certificates/gitee-oss-award-2025-top1.jpg" width="200" alt="Gitee 2025 연례 오픈소스 프로젝트 · 산업 소프트웨어 부문 Top1"> |
| <img src=".image/certificates/gitee-2000-stars.jpg" width="200" alt="Gitee 2000+ Stars"> | <img src=".image/certificates/gitee-gvp-2025.jpg" width="200" alt="Gitee GVP 2025 · 가장 가치 있는 오픈소스 프로젝트"> | <img src=".image/certificates/csdn-blog-expert.jpg" width="200" alt="CSDN 블로그 전문가"> |

## 🚀 빠른 시작

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
README를 열자마자 속으로: 「이거… 내 허접한 기계에서 돌아갈까?」 — <strong>됩니다. 겁먹지 마세요.</strong>
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
가장 가벼운 등급, 컨테이너 총 사용 약 <strong>1 GB</strong>. 카메라 접속·실시간 분석·스마트 경보, 작은 기계로도 폐루프. 낡은 노트북부터 돌려 보세요 — 맛 들리면 그때 올려타도 됩니다.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>세 단계로 탑승 (Linux 예):</strong>
</p>

```bash
git clone https://gitee.com/volara/easyaiot.git
cd easyaiot

# 방식 A (권장; 환경 변수는 sudo 뒤에 써야 스크립트에 전달됩니다)
sudo EASYAIOT_DEPLOY_PROFILE=edge bash .scripts/docker/install_linux.sh install

# 방식 B
# sudo bash .scripts/docker/install_linux.sh edge install
```

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
설치 후 브라우저에서 <code>https://&lt;서버IP&gt;:8888</code> — 기본 계정 <code>admin</code> / <code>admin123</code>. 검증:
</p>

```bash
.scripts/docker/install_linux.sh verify
# 선택: 메모리가 등급 한도 안인지 한 번 더 확인
.scripts/docker/install_linux.sh resources
```

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
초록불이 떴다면 퇴근입니다 — 생각보다 쉽죠. 오늘 커피는 일찍 마셔도 됩니다.
</p>

### 🧩 edge: 단독 / 클러스터 × 범용 / RK3568 / RK3576 / RK3588 / D-Robotics RDK X5 (Sunrise 5) / BM1684 / BM1688(CV186X) / Ascend 310B / 310P1 / Atlas 300V / Atlas 300I DUO / HiSilicon Hi3519DV500 / Hi3516DV500 / NVIDIA / NVIDIA Jetson / AMD GPU / AMD Ryzen AI NPU

![클라우드와 엣지의 연동 구조 및 작업 관리](.image/iframe5.png)

중앙에 연결한 장치도 로컬 설정으로 작업을 관리할 수 있습니다. 아래 클러스터 예제에는 중앙 스케줄링, 장치 모니터링, 현장 VIDEO를 통한 작업 관리가 포함됩니다.

**① 범용 호스트 · 단독 모드** (위 세 단계와 동일)

```bash
# 배포 (설치가 끝나면 이미 실행 중)
sudo EASYAIOT_DEPLOY_PROFILE=edge bash .scripts/docker/install_linux.sh install
# 시작 / 중지 / 재시작 / 상태
bash .scripts/docker/install_linux.sh start
bash .scripts/docker/install_linux.sh stop
bash .scripts/docker/install_linux.sh restart
bash .scripts/docker/install_linux.sh status
```

**② 범용 호스트 · 클러스터 모드** (중앙 1대 + 연산 노드)

```bash
# 중앙 플랫폼: standard / full 중 선택 (mini는 iot-node를 배포하지 않아 연산 노드에 작업을 내려보낼 수 없음)
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # 시작 (install 후 이미 자동 시작됨); stop | restart | status 동일

# 각 연산 노드: 이 저장소를 먼저 clone한 뒤, 범용 RUNTIME만 설치하고 중앙 VIDEO(기본 포트 6000)를 가리킴
sudo VIDEO_BASE_URL=http://<중앙IP>:6000 EASYAIOT_RUNTIME_BUILD_MODE=docker bash .scripts/docker/install_linux.sh runtime
bash RUNTIME/install_linux.sh status               # 검수: 바이너리와 노드 설정이 준비됨

# 노드 등록: 중앙 WEB 「클러스터 관리 → 서버 노드」에서 SSH 정보를 넣어 노드를 생성하면 플랫폼이 Agent를 자동 설치
# 작업 시작: 연산 노드는 상주 서비스가 아닙니다. 작업은 중앙 WEB에서 만들고 VIDEO + Agent이 내려보내 실행합니다
# 알고리즘 작업 → 신규 → 「고성능」→ 스케줄 정책 「지정 노드」 또는 「자동 스케줄 노드」→ 시작
```

**연산 노드 사전 조건**: OS가 RUNTIME 지원 행렬(Ubuntu 24 / 26, RHEL 계열 7 / 8 / 9, openEuler 22 / 24; Kylin arm64는 전용 이미지를 먼저 설정해야 함)에 포함되어야 합니다. 노드에 오프라인 패키지가 없으면 `runtime`이 RUNTIME을 로컬에서 컴파일하며, 외부 네트워크, Docker(없으면 스크립트가 자동 설치를 시도)와 Miniconda(`/opt/miniconda3`에 설치하는 것이 가장 안전하며, `sudo`에서는 시스템 경로로 conda를 찾음)가 필요합니다. 노드에서 컴파일하지 않으려면 먼저 중앙에서 오프라인 패키지를 내보내세요: `bash .scripts/docker/install_linux.sh export-runtime-cpp ubuntu24`(인자는 노드의 os_family, 예: `ubuntu24`, `el9`). 이 패키지를 노드 저장소의 `RUNTIME/.bundle-runtime/<os_family>/<arch>/`에 복사한 뒤 `runtime`을 실행해도 되고, 노드 등록 후 중앙 WEB 「클러스터 관리 → 서버 노드」→「업무 런타임 배포」→「RUNTIME 배포」로 원격 설치해도 됩니다.

**③ RK3568 · 단독 모드**

```bash
cp RUNTIME-RK3568/config/standalone.tasks.example.json ./rk3568.tasks.json
# RK3568 YOLOv8n INT8 모델이 포함되어 있으므로 RTSP 주소, 작업 ID, 제어 포트만 수정
bash .scripts/docker/install_linux.sh rk3568 config-check ./rk3568.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3568 install ./rk3568.tasks.json
# 시작 / 중지 / 재시작 / 상태 / 검수 (install 후 이미 실행 중; 작업 ID를 붙이면 한 스트림만 조작)
bash .scripts/docker/install_linux.sh rk3568 start
bash .scripts/docker/install_linux.sh rk3568 stop
bash .scripts/docker/install_linux.sh rk3568 restart
bash .scripts/docker/install_linux.sh rk3568 status
bash .scripts/docker/install_linux.sh rk3568 verify
```

**④ RK3568 · 클러스터 모드**

```bash
# 중앙 플랫폼: mini / standard / full 중 선택 (박스는 EMQX + iot-sink로 보고하며, edge 규격에는 없음)
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # 시작 (install 후 이미 자동 시작됨); stop | restart | status 동일

# 박스: 매니페스트에서 control_plane.enabled를 켜고 중앙을 가리키도록 설정; 이미 설치된 박스는 매니페스트 수정 후 update 사용
sudo bash .scripts/docker/install_linux.sh rk3568 install ./rk3568.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3568 update ./rk3568.tasks.json
bash .scripts/docker/install_linux.sh rk3568 start      # 시작; stop | restart | status 동일 (status에는 MQTT 플랫폼 관제 온라인 여부도 표시)
```

매니페스트의 `control_plane` 구간은 다음과 같이 작성합니다 (예시 파일은 기본적으로 꺼져 있으며, 클러스터 배포 시 켭니다):

```json
"control_plane": {
  "enabled": true,
  "url": "http://<중앙IP>:48080/admin-api/video/edge",
  "join_token": "<중앙의 EDGE_ENROLL_TOKEN; 중앙에 설정되어 있지 않으면 비워 둠>",
  "node_name": "파크 북구-RK3568-01"
}
```

**비즈니스 가치**: RK3568은 저비용·저전력 단일 NPU 엣지 박스입니다. 단독 모드는 FFmpeg 디먹싱, MPP 하드웨어 디코딩, RGA 전처리와 RKNN INT8 추론을 카메라 옆에서 처리해 원본 영상을 중앙으로 보내지 않아도 되므로 회선 대역폭과 중앙 연산 부담을 줄이고 알람 지연을 낮추며, 외부 네트워크가 끊겨도 독립적으로 감지를 지속합니다. 클러스터 모드는 같은 런타임에 경량 MQTT Agent를 추가해 여러 RK3568 박스를 중앙 WEB「Edge Computing」메뉴로 통합 관리하고 장치 상태, 온도, NPU, 추론 파이프라인과 관제 상태를 한곳에서 확인합니다. 박스 한 대나 한 스트림의 장애가 다른 지점에 영향을 주지 않아 매장·캠퍼스·창고처럼 비용에 민감하고 대규모로 배치하는 현장에 적합합니다.

**⑤ RK3588 · 단독 모드**

```bash
cp RUNTIME-RK3588/config/standalone.tasks.example.json ./rk3588.tasks.json
# 매니페스트 수정: 모델 경로, RTSP 주소, 그리고 control_plane.enabled를 false로 (예시 기본값은 true)
bash .scripts/docker/install_linux.sh rk3588 config-check ./rk3588.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3588 install ./rk3588.tasks.json
# 시작 / 중지 / 재시작 / 상태 (install 후 이미 실행 중; 작업 ID를 붙이면 한 스트림만 조작)
bash .scripts/docker/install_linux.sh rk3588 start
bash .scripts/docker/install_linux.sh rk3588 stop
bash .scripts/docker/install_linux.sh rk3588 restart
bash .scripts/docker/install_linux.sh rk3588 status
```

**⑥ RK3588 · 클러스터 모드**

```bash
# 중앙 플랫폼: mini / standard / full 중 선택 (박스는 EMQX + iot-sink로 보고하며, edge 규격에는 없음)
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # 시작 (install 후 이미 자동 시작됨); stop | restart | status 동일

# 박스: 매니페스트의 control_plane이 중앙을 가리키도록 수정한 뒤 설치; 이미 설치된 박스는 매니페스트 수정 후 update 사용
sudo bash .scripts/docker/install_linux.sh rk3588 install ./rk3588.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3588 update ./rk3588.tasks.json
bash .scripts/docker/install_linux.sh rk3588 start      # 시작; stop | restart | status 동일 (status에는 MQTT Agent 온라인 여부도 표시)
```

매니페스트의 `control_plane` 구간은 다음과 같이 작성합니다 (예시 파일에는 이미 `enabled`가 켜져 있으므로 주소, 토큰, 노드 이름만 바꾸면 됩니다):

```json
"control_plane": {
  "enabled": true,
  "url": "http://<중앙IP>:48080/admin-api/video/edge",
  "join_token": "<중앙의 EDGE_ENROLL_TOKEN; 중앙에 설정되어 있지 않으면 비워 둠>",
"node_name": "파크 북구-RK3588-01"
}
```

**RK3576 · 단독 모드**

```bash
cp RUNTIME-RK3576/config/standalone.tasks.example.json ./rk3576.tasks.json
# 예시에는 RK3576 YOLOv8n INT8 모델(듀얼 코어 NPU)이 포함되어 있음; RTSP 주소를 수정하고 control_plane.enabled=false로 두면 순수 로컬 실행
bash .scripts/docker/install_linux.sh rk3576 config-check ./rk3576.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3576 install ./rk3576.tasks.json
# 시작 / 중지 / 재시작 / 상태 / 검증 (install 후 이미 실행 중; 작업 ID를 붙이면 한 스트림만 조작)
bash .scripts/docker/install_linux.sh rk3576 start
bash .scripts/docker/install_linux.sh rk3576 stop
bash .scripts/docker/install_linux.sh rk3576 restart
bash .scripts/docker/install_linux.sh rk3576 status
bash .scripts/docker/install_linux.sh rk3576 verify
```

`RUNTIME-RK3576/` 디렉터리에서 동일한 명령을 `install_linux.sh`로 직접 실행할 수도 있습니다.

**RK3576 · 클러스터 모드**

```bash
# 중앙 플랫폼: mini / standard / full 중 선택 (박스는 EMQX + iot-sink로 보고하며 edge 규격에는 없음; 알림 통지는 standard / full 필요)
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # 시작 (install 후 이미 자동 시작됨); stop | restart | status 동일

# 박스: ./rk3576.tasks.json의 control_plane.enabled를 true로 두고 중앙 URL, EDGE_ENROLL_TOKEN, node_name을 입력
sudo bash .scripts/docker/install_linux.sh rk3576 config-check ./rk3576.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3576 install ./rk3576.tasks.json
# 이미 설치된 박스는 매니페스트 수정 후 update 실행 (재설치 불필요)
sudo bash .scripts/docker/install_linux.sh rk3576 update ./rk3576.tasks.json
bash .scripts/docker/install_linux.sh rk3576 status   # MQTT Agent 온라인 여부도 표시
```

`control_plane` 필드는 위 RK3588 예시와 동일하며, `node_name`을 `파크 북구-RK3576-01`처럼 RK3576 박스 이름으로 바꾸면 됩니다.

**비즈니스 가치**: RK3576은 단일 코어 RK3568과 트리플 코어 RK3588 사이에 위치하며, 듀얼 코어 NPU로 하드웨어 비용과 전력 소비를 관리하면서 더 강력한 병렬 추론을 제공합니다. 실제 장비에서 두 RTSP 스트림을 동시에 처리하며 각각 약 15 FPS를 유지하고, YOLOv8n INT8 듀얼 코어 벤치마크는 약 93.9 FPS를 기록했습니다.

- **단독 모드**: 박스가 RTSP 하드웨어 디코딩, RGA 전처리, RKNN 추론을 현장에서 직접 수행하며 중앙 플랫폼이나 Docker에 의존하지 않습니다. 공인 인터넷이나 중앙 연결 없이 작동하고 추론 데이터를 현장에 보존하며 배포·운영 부담이 가장 가벼워, 단일 매장·현장·생산 라인의 빠른 납품과 저비용 복제에 적합합니다.
- **클러스터 모드**: MQTT 에이전트가 RK3576 상태를 보고하며 필요하면 FRP로 원격 유지 보수를 할 수 있습니다. 로컬 설정에서 카메라와 모델을 선택하고 장치에서 작업을 시작하거나 중지합니다.

**BM1684 · 단독 실행**

장치에 맞는 SOPHONSDK를 설치하고 BM1684용으로 컴파일한 `.bmodel`을 준비합니다.

```bash
cp RUNTIME-BM1684/config/config.example.ini ./bm1684-gate-a.ini
# bm1684-gate-a.ini에 RTSP 주소, 모델 경로와 알림 수신처를 설정합니다.
sudo bash .scripts/docker/install_linux.sh bm1684 install ./bm1684-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh bm1684 status gate-a
```

로컬 WEB에서 알고리즘 작업을 관리하려면 BM1684 호스트에 edge 프로필을 설치합니다.

```bash
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=bm1684 bash .scripts/docker/install_linux.sh install
```

**⑦ BM1688 / CV186X · 단독 모드 (전용 런타임만 설치)**

```bash
cp RUNTIME-BM1688/config/config.example.ini ./bm1688-gate-a.ini
# RTSP, .bmodel, 알람 목적지를 채운 뒤 설치하면 작업이 자동 시작됩니다
sudo bash .scripts/docker/install_linux.sh bm1688 install ./bm1688-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh bm1688 status gate-a
```

**⑧ BM1688 / CV186X · 클러스터 모드 (중앙 플랫폼 + 박스 로컬 VIDEO 오케스트레이션)**

```bash
# 중앙 플랫폼: 공통 업무 서비스와 알람 집계
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install

# BM1688 박스: 경량 로컬 제어면을 설치하고 작업을 RUNTIME-BM1688에 고정
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=bm1688 bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

현재 BM1688은 중앙 iot-node의 범용 런타임 원격 배포를 받지 않습니다. 박스 로컬 WEB에서 작업을 만들면 로컬 VIDEO가 **BM1688 · VPU + VPSS/BMCV + 듀얼 TPU**를 선택합니다. 무인 전용 런타임만 필요하면 ⑦을 사용하세요.

**⑨ NVIDIA · 단독 모드 (전용 런타임만 설치)**

TensorRT engine은 대상 GPU 아키텍처와 TensorRT 버전에 엄격히 묶이므로 실제 카드에서 직접 빌드해야 합니다. 먼저 GPU 모델과 Compute Capability를 확인하세요:

```bash
nvidia-smi --query-gpu=name,compute_cap --format=csv,noheader
# RTX 2080 Ti -> 7.5; RTX 3090 -> 8.6; RTX 4090 D -> 8.9; RTX 5060 Ti -> 12.0
```

**RTX 2080 Ti (Turing · SM 7.5) · 단독 모드**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-2080ti-gate-a.ini
# rtsp_url, model_path(<repo>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine), classes_path를 절대 경로로 수정
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-2080ti-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

**RTX 3090 (Ampere · SM 8.6) · 단독 모드**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-3090-gate-a.ini
# rtsp_url, model_path(<repo>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine), classes_path를 절대 경로로 수정
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-3090-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

**RTX 4090 D (Ada Lovelace · SM 8.9) · 단독 모드**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-4090d-gate-a.ini
# rtsp_url, model_path(<repo>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine), classes_path를 절대 경로로 수정
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-4090d-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

**RTX 5060 Ti (Blackwell · SM 12.0) · 단독 모드**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-5060ti-gate-a.ini
# rtsp_url, model_path(<repo>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine), classes_path를 절대 경로로 수정
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-5060ti-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

RTX 5060 Ti는 Blackwell(SM 12.0)이며 해당 아키텍처를 지원하는 드라이버, CUDA, TensorRT 10+가 필요합니다. 지원하지 않으면 사전 점검이나 engine 빌드가 명시적으로 실패하고 CPU나 소프트웨어 디코딩으로 폴백하지 않습니다. 다중 GPU 호스트에서는 `CUDA_VISIBLE_DEVICES`로 빌드 카드를 고르고, 설정 `[nvidia]`의 `cuda_device`로 실행 카드를 지정하세요.

**비즈니스 가치**

- **RTX 2080 Ti**: 보유 중이거나 재고인 카드(11GB VRAM)를 활용; 720p H.264 + 480p H.265 듀얼 스트림에서 큐 드롭과 실행 오류 없음을 실측 — 새 카드를 구매하지 않고 예산이 민감한 기존 지점을 개선하기에 적합합니다.
- **RTX 3090**: 24GB VRAM의 Ampere 플래그십; 1080p30 RTSP 듀얼 스트림(H.264 + H.265) 30초 동시 테스트에서 1,835프레임 디코딩·1,834프레임 추론, 큐 드롭과 실행 오류 0 실측 — 다중 스트림 HD 분석과 여러 중급 장비 대체에 적합합니다.
- **RTX 4090 D**: Ada 고연산 밀도; 10 FPS RTSP 단일 스트림 60초에서 YOLOv8n 600프레임 추론, 드롭·오류 0 실측 — 고해상도, 다중 스트림, 저지연 캠퍼스·생산라인 분석에 적합하며 한 대로 여러 저가형 장비를 대체할 수 있습니다.
- **RTX 5060 Ti**: 차세대 주류 카드로 전력과 구매 비용의 균형; 640×480, 10 FPS 단일 스트림 65초에서 624프레임 디코딩·추론, 드롭·오류 없음 실측 — 신규 프로젝트와 대량 복제, 다지점 확장에 적합합니다.
- **단독 모드**: RTSP 접속, NVDEC 디코딩, CUDA 전처리, TensorRT 추론, 알림 콜백이 한 대에서 완결되고 원본 영상은 현장에 남으며 중앙 플랫폼 없이도 동작 — 단일 매장, 단일 현장, 단일 생산라인의 빠른 납품에 적합합니다.

**⑩ NVIDIA · 중앙에서 GPU 서버 지정 또는 노드 로컬 VIDEO로 작업 관리**

```bash
# 중앙 플랫폼: standard 또는 full; 카메라, 작업, 모델, 알람 집계를 통합 관리
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
```

**중앙 관리**. 대상 GPU에서 엔진을 빌드하고 `RUNTIME-NVIDIA`를 설치한 뒤 노드 에이전트를 등록합니다. 중앙 WEB의 실시간 C++ 작업에서 **노드 지정**과 **NVIDIA**를 선택합니다. [작업 관리와 보고](#architecture-deployment)를 참고하세요.

**YOLOv8n**

- `/opt/easyaiot/RUNTIME-NVIDIA/bin/RUNTIME`
- `/opt/easyaiot/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine`
- `/opt/easyaiot/RUNTIME-NVIDIA/models/coco.names`

**로컬 관리** 노드 자체에 WEB과 VIDEO가 필요한 경우에만 아래 각 블록의 `edge` 설치와 상태 확인 명령을 실행합니다.

**RTX 2080 Ti 노드**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**RTX 3090 노드**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**RTX 4090 D 노드**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**RTX 5060 Ti 노드**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

노드의 로컬 WEB에서 작업을 만들고 **NVIDIA · NVDEC + CUDA Graph + TensorRT**를 선택합니다. 런타임만 설치하려면 ⑨를 사용하세요.

**비즈니스 가치**

- **이기종 카드 통합 관리**: 하나의 중앙이 2080 Ti, 3090, 4090 D, 5060 Ti 노드를 같은 영상·알고리즘 작업 체계에 통합합니다. 2080 Ti는 기존 또는 저비트레이트 카메라, 3090은 다중 스트림 HD 분석, 4090 D는 고가치 고밀도 영상, 5060 Ti는 신규 확장을 담당 — 부하에 맞게 카드를 배치하고 기존 투자를 보호합니다.
- **대역폭과 연산의 현장 처리**: 디코딩, 전처리, 추론은 GPU 노드에서 처리되고 알림, 하트비트, 상태만 중앙으로 집계 — 원본 영상 상향 트래픽과 중앙 트랜스코딩·추론 부담을 줄입니다.
- **수평 확장과 통합 운영**: 동일한 명령으로 노드를 추가할 수 있고, 각 노드가 자신의 GPU에 맞는 engine을 빌드하므로 GPU 간 engine 복사로 인한 시작 실패를 방지합니다. 카메라, 모델, 작업, 알림 정책은 중앙에서 일괄 설정합니다.

**NVIDIA Jetson(AGX Orin) · 단독 모드**

Jetson은 ARM64 + JetPack 기반이며 `install_linux_arm.sh`에는 `nvidia` 하위 명령이 없으므로, 순수 런타임 단독 설치는 박스에서 `RUNTIME-NVIDIA/install_linux.sh`를 직접 실행합니다. 빌드 스크립트는 `nvidia,tegra` 장치 트리를 인식해 `nvv4l2decoder → NVMM → nvvidconv/VIC → EGL` 백엔드를 활성화합니다. 실측 검증 기준은 L4T R36.4.3 / CUDA 12.6 / TensorRT 10.3 / SM 8.7입니다.

```bash
sudo apt-get install cmake g++ pkg-config libcurl4-openssl-dev libjsoncpp-dev \
  libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev gstreamer1.0-tools \
  gstreamer1.0-plugins-good gstreamer1.0-plugins-bad
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./install_linux.sh build
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
cp config/config.example.ini ./jetson-gate-a.ini
# rtsp_url 입력; model_path는 위에서 빌드한 .engine의 절대 경로, classes_path는 절대 경로; enable_rtmp=false 유지
sudo ./install_linux.sh install ./jetson-gate-a.ini gate-a
./install_linux.sh status gate-a
curl -fsS http://127.0.0.1:8001/metrics   # decode_ep=jetson-nvv4l2decoder-nvmm-egl, compute_capability=8.7, errors=0
```

단독 일체형(같은 Jetson에 WEB + VIDEO + `RUNTIME-NVIDIA` 설치, 위 명령으로 먼저 이 박스에서 TensorRT engine 빌드):

```bash
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia \
  bash .scripts/docker/install_linux_arm.sh install
bash .scripts/docker/install_linux_arm.sh status
```

**NVIDIA Jetson(AGX Orin) · 클러스터 모드 (중앙 플랫폼 + 박스 로컬 VIDEO 오케스트레이션)**

각 Jetson에서 위 단독 모드 명령으로 런타임 컴파일과 TensorRT engine 빌드를 먼저 마친 뒤 실행합니다:

```bash
# 중앙 플랫폼: standard / full 모두 가능; ARM 중앙은 스크립트를 install_linux_arm.sh로 교체
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install

# Jetson 박스: 경량 로컬 제어면 + VIDEO 오케스트레이션, NVIDIA 런타임 고정
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia \
  bash .scripts/docker/install_linux_arm.sh install
bash .scripts/docker/install_linux_arm.sh status
```

**비즈니스 가치**: Jetson 박스는 NVDEC 하드웨어 디코딩, CUDA 전처리, TensorRT FP16/INT8 추론을 모두 로컬 GPU에서 처리하므로 원본 영상을 중앙으로 보내지 않아도 되고 프레임 데이터가 현장에 남습니다. 공장, 캠퍼스, 매장, 건설 현장처럼 개인정보 보호·규정 준수, 업링크 대역폭, 알람 지연에 민감한 현장에 적합합니다. 실측 검증한 AGX Orin 박스에서는 30초 동안 1080p 30 FPS RTSP 두 스트림(H.264 + H.265, 각각 907프레임)을 동시에 처리하며 큐 드롭과 오류가 모두 0이었습니다. 실제 용량은 대상 박스의 `/metrics`로 확인하세요. 단독 모드는 박스 한 대로 납품하며 순수 런타임만 또는 로컬 WEB + VIDEO 일체형으로 구성할 수 있고 중앙 플랫폼에 의존하지 않아 배포·복제 비용이 가장 낮습니다. 클러스터 모드는 각 박스의 로컬 VIDEO 오케스트레이션과 근접 추론을 유지하고 중앙 플랫폼이 공통 업무 서비스를 제공합니다. 지점마다 Jetson 박스를 추가하면 수평 확장과 단일 장애 격리가 가능하며 중앙 GPU 부하를 키우지 않습니다. TensorRT engine은 박스 GPU 아키텍처와 TensorRT 버전에 엄격히 묶이므로 각 Jetson에서 빌드하고 검수해야 합니다. NVDEC, CUDA, TensorRT 또는 GStreamer 플러그인이 없으면 즉시 실패하며 CPU나 소프트웨어 디코딩으로 폴백하지 않습니다. 독립 GPU 호스트는 ⑨를 사용하세요.

대화형으로 선택하는 방법: `sudo bash .scripts/docker/install_linux.sh install` → `0) edge` 선택 → `1) standalone` 또는 `2) integrated` 선택. 연산 노드 설치 중 Gateway URL이나 MQTT broker를 묻으면 Enter를 누르면 됩니다(MQTT broker는 비워 두어도 되며, 중앙이 정식 작업을 내려보낼 때 알람 버스 주소를 노드에서 접근 가능한 주소로 자동으로 바꿉니다). ①②의 명령은 ARM 호스트에서 스크립트를 `install_linux_arm.sh`로, Kylin에서는 `install_linux_kylin.sh`로 바꾸면 되며 하위 명령은 동일합니다.

## 🌟 프로젝트에 대한 몇 가지 생각

### 📍 프로젝트 포지셔닝

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT는 AI와 IoT의 심층적 융합에 초점을 맞춘 클라우드-엣지-디바이스 통합 지능형 사물인터넷 플랫폼입니다. 플랫폼은 알고리즘 태스크 관리, 실시간 스트림 분석, 모델 서비스 클러스터 추론 등의 핵심 기능을 통해, 디바이스 접속부터 데이터 수집, AI 분석, 지능형 의사결정에 이르는 전 과정의 폐쇄 루프를 실현하여 진정한 만물 인터넷화, 만물 지능화 제어를 실현합니다.
</p>

### 🔧 RK3588 엣지 AI 하드웨어 모듈

`RUNTIME-RK3588`은 Rockchip RK3588을 위한 EasyAIoT의 독립 추론 런타임이며 범용 `RUNTIME`과 별도로 유지됩니다. 영상 처리는 SoC의 하드웨어 유닛에 고정됩니다. FFmpeg은 역다중화만 수행하고, MPP가 디코딩하며, RGA가 리사이즈와 색 변환을 맡고, 3개 NPU 코어가 병렬로 추론하며, MPP가 `h264_rkmpp`로 인코딩합니다. 프레임은 DMA-BUF 형태로 하드웨어 유닛 사이를 이동하며, 오버레이·증거 캡처·스트리밍처럼 CPU 접근이 필요한 경우에만 BGR 이미지를 생성합니다.

- **데이터 경로:** MPP는 개수 제한이 있는 NV12 DMA-BUF 버퍼 그룹을 출력하고, RGA는 사전 할당된 RKNN 입력 메모리에 직접 기록합니다. 프레임별 복사나 텐서 재구성은 없습니다.
- **3코어 병렬 처리:** 각 NPU 코어에는 전용 worker가 바인딩되고 코어마다 독립적인 태스크 링과 완료 링을 가지며 모델 가중치는 공유합니다. 스케줄러는 가장 짧은 lane에 우선 배정하고 결과는 전용 스레드가 수집합니다. 포함된 벤치마크는 지정 YOLOv8n INT8 모델에서 150 FPS 집계 처리량을 인수 목표로 사용합니다.
- **유한 자원:** 프레임 풀, 코어별 태스크·완료 링, 결과 링의 용량은 고정되어 있으며 버퍼와 텐서는 시작 시 한 번만 할당합니다. 과부하 시 가장 오래된 프레임을 버리고 카운트하므로 지연과 메모리가 가동 시간에 따라 증가하지 않습니다.
- **실패 시 중단:** 시작 시 RK3588, RKNPU, RGA, MPP, DRM, `h264_rkmpp`를 검증하며 하나라도 없으면 프로세스를 중단합니다. ONNX, CPU 추론, 소프트웨어 디코딩, `libx264` 폴백이 없어 "동작은 하지만 지연과 CPU 사용량이 사용 불가능한" 배포를 방지합니다.
- **배포 형태:** 로컬 추론은 감지 결과, 알람, 증거 이미지만 전송하고 원본 영상은 현장에 남겨 업링크 대역폭과 응답 지연을 줄입니다. 듀얼 이더넷과 Wi-Fi, 4G/5G, SIM은 격리망, 이동 현장, 백업 회선을 지원합니다.

**RK3568 / RK3576 / RK3588 시스템 아키텍처**

![RK3568 / RK3576 / RK3588 시스템 아키텍처 다이어그램](.image/rk3588/rk3588-architecture.jpg)

위 하드웨어 경로는 아래 RK3588 박스에서 실행됩니다. 사진은 전면 패널과 무선 확장, 본체, 입출력 패널 순서입니다.

<div align="center">
  <img src=".image/rk3588/rk3588-front-wireless.jpg" width="32%" alt="RK3588 전면 패널 및 무선 확장">
  <img src=".image/rk3588/rk3588-box.jpg" width="32%" alt="RK3588 엣지 AI 박스">
  <img src=".image/rk3588/rk3588-io-panel.jpg" width="32%" alt="RK3588 입출력 패널">
</div>

RK3588 모듈은 장비가 로컬에서 실시간 추론을 수행하고 장기간 안정적으로 동작할 수 있는지를 결정합니다. 이어지는 PANEL은 장비를 현장에서 설치, 인수, 운영할 수 있는지를 결정합니다. 두 모듈이 함께 엣지 AI를 실제로 납품 가능한 솔루션으로 만듭니다.

매니페스트는 `RUNTIME`과 같은 규칙을 사용합니다. `models`는 재사용 가능한 RKNN 모델 저장소이고 `tasks`의 각 항목은 하나 이상의 모델을 선택하는 RTSP 한 스트림입니다. 10개 스트림이면 작업 10개이며 단일 스트림·단일 모델 제한이 없습니다. 설치기는 경로, 모델 참조, 포트를 검증하고 스트림별 감독 프로세스를 만든 뒤 `/health`로 MPP, RGA, RKNN 경로를 확인합니다. 단독·클러스터 명령은 위 edge 배포 섹션에 모았습니다.

중앙에 연결되면 박스는 독립 **Edge Computing** 메뉴에 나타나 칩/NPU, 파이프라인, 부하, 온도, 선택적 서비스/SSH 진입점을 보여 줍니다. 텔레메트리는 `RK3588 → EMQX → iot-sink → VIDEO / WEB`으로 흐르며 Kafka와 NODE를 거치지 않습니다. FRP는 선택적 사용자 접근 통로일 뿐입니다.

### ⚡ BM1688 듀얼 TPU 엣지 AI 모듈

`RUNTIME-BM1688`은 범용 프로그램의 ARM 재빌드가 아닙니다. Sophon VPU가 RTSP를 하드웨어 디코딩하고, `cv::bmcv::toBMI`가 YUV 장치 프레임을 직접 참조하며, BMCV/VPSS가 장치에서 리사이즈·패딩·색상 변환·양자화를 수행한 뒤 BMRuntime이 BModel을 core 0과 core 1에 명시적으로 배치합니다.

- 디코딩, 분배, 코어별 추론, 결과 발행을 분리하고 이미지 풀·텐서·신경망 메모리를 시작 시 미리 할당합니다.
- 고정 용량 링 큐로 메모리 상한을 보장하고 혼잡 시 가장 오래된 프레임을 버려 실시간 지연을 지킵니다.
- `.bmodel`, BMRuntime/BMCV, `h264_bm` / `hevc_bm`만 허용합니다. 하드웨어가 없으면 즉시 실패하며 ONNX, CPU, 소프트웨어 코덱으로 우회하지 않습니다.
- VIDEO에서 BM1688 로컬 실시간 대상을 직접 선택하고, 알람은 MQTT → iot-sink 공통 계약으로 저장합니다. 런타임만 단독 납품할 수도 있습니다.
- `/health`와 `/metrics`에서 실제 프레임, 추론 시간, 오류, 링 드롭을 확인합니다.

**BM1684 / BM1688 (CV186X) 시스템 아키텍처**

![BM1684 및 BM1688 (CV186X) 엣지 AI 추론 아키텍처](.image/bm1688/bm1688-architecture.png)

카메라마다 감독 작업 하나를 두며 `model_path_1`, `model_path_2`로 한 스트림에 여러 BModel을 연결할 수 있습니다. BM1688 단독·클러스터 명령은 위 edge 배포 섹션에 모았습니다.

### 🧠 Ascend 310B 및 310P 제품군의 엣지 AI 런타임

`RUNTIME-ASCEND-310B`, `RUNTIME-ASCEND-310P`, `RUNTIME-ASCEND-300I-DUO`는 각각 **Atlas 200I/500 A2 (Ascend 310B)**, **Ascend 310P1 및 Atlas 300V(SoC `Ascend310P4`)**, **Atlas 300I Duo(SoC `Ascend310P3`, 듀얼 칩)**용 실시간 영상 런타임입니다. Atlas 300V와 310P1은 런타임을 공유하며 모델은 각각 `ascend300v`와 `ascend310p`로 등록합니다. 310B와 310P 런타임은 CANN 8.5.0을 사용하며, 300V와 300I DUO는 대상 장치에 맞는 CANN Toolkit을 사용합니다. FFmpeg는 RTSP나 로컬 파일에서 H.264/H.265 Annex B 비트스트림을 추출합니다. DVPP VDEC는 장치 메모리에 NV12 프레임을 디코딩하고, DVPP VPC는 종횡비를 유지한 채 크기를 조정하고 여백을 채운 프레임을 OM 모델 입력에 직접 씁니다. 정적 AIPP가 색상 변환과 정규화를 수행한 뒤 AscendCL이 NPU에서 비동기 추론을 실행합니다. CPU는 YOLO 출력을 후처리하고 검출 상자를 원본 영상 좌표로 변환합니다.

- **310P1 / Atlas 300V / Atlas 300I DUO**에서는 NV12 행 스트라이드를 16바이트에 맞추고 VPC 붙여넣기 영역의 너비와 왼쪽 오프셋을 16픽셀에 맞춥니다. 정렬된 실제 영역을 기준으로 검출 상자를 원본 좌표로 변환합니다. 정적 AIPP 입력 너비는 16의 배수여야 합니다.
- 스트림마다 프로세스 하나와 고유한 `ascend.vdec_channel`을 사용합니다. 채널 번호 범위는 310B에서 0–127, 310P1, Atlas 300V, Atlas 300I DUO에서 0–255입니다. 하나의 프로세스에서 모델별 입출력 버퍼를 재사용하며 여러 `.om` 모델을 실행할 수 있습니다. 300I DUO에서는 `device_id=0`과 `1`이 두 칩에 각각 대응하며, VIDEO는 기본적으로 여러 스트림을 두 칩에 번갈아 배분합니다(`RUNTIME_ASCEND_300I_DUO_DEVICE_ID`로 특정 칩 고정).
- `/health`, `/metrics`, `/detections`는 로컬 루프백 인터페이스에서 사용할 수 있습니다. VIDEO에 알람과 작업 하트비트를 HTTP로 전송할 수 있습니다.

**Ascend 310B 및 310P 제품군의 시스템 아키텍처**

![Ascend 310P 제품군에는 Ascend310P1, Atlas 300V(Ascend310P4), Atlas 300I DUO(Ascend310P3 두 개)가 포함됩니다](.image/ascend/ascend-310b-architecture.png)

빌드 전에 칩에 맞는 CANN Toolkit과 드라이버를 설치합니다. 각 모듈에는 소스 코드, 빌드 스크립트, 작업 설정과 systemd 서비스가 따로 들어 있습니다. 저장소 루트에서 해당 칩의 명령을 실행합니다. `npu-smi info`로 SoC 모델을 확인한 후 그 모델용으로 컴파일한 `.om`을 준비합니다.

**Ascend 310B4(Orange Pi AIpro) · 단독 배포**

```bash
# 준비: 대상 SoC에 맞는 CANN Toolkit, 드라이버, 연산자 패키지 설치, 플랫폼 단일 박스 모드에는 Docker와 Huawei Ascend Docker Runtime도 필요
bash RUNTIME-ASCEND-310B/install_linux.sh build
bash RUNTIME-ASCEND-310B/install_linux.sh preflight
# 예상 출력: ASCEND_PREFLIGHT_OK Ascend310B4 VDEC_OK; VDEC를 사용할 수 없으면 [ascend] decoder=ffmpeg 설정

# 대상 SoC용 OM 변환 (ATC는 numpy가 설치된 Python 필요, YOLOv8n ONNX 모델 사용 가능)
export PATH=/usr/local/miniconda3/bin:$PATH
bash RUNTIME-ASCEND-310B/scripts/convert_om.sh model.onnx RUNTIME-ASCEND-310B/models/yolov8n.om Ascend310B4 images 640 640

# 옵션 A: 한 박스에 310B4 런타임만 설치하고 로컬 systemd로 작업 실행 및 검증
cp RUNTIME-ASCEND-310B/config/config.example.ini RUNTIME-ASCEND-310B/config/gate-a.ini
# gate-a.ini에 RTSP 주소, model_path, 알림/하트비트 수신처를 설정합니다.
sudo bash RUNTIME-ASCEND-310B/install_linux.sh install RUNTIME-ASCEND-310B/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310B/install_linux.sh verify gate-a 8200

# 옵션 B: 단일 박스 플랫폼 폐쇄 루프(WEB + VIDEO + 310B 런타임; 한 호스트에서 수집·분석·알림)
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend310b bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**Ascend 310B4 · 클러스터 배포(중앙 플랫폼 + 다중 310B4 컴퓨트 노드)**

```bash
# 중앙 플랫폼: standard/full 중 선택, 통합 업무·작업 오케스트레이션·알림 집계
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# 각 310B4 컴퓨트 노드: CANN/드라이버 설치 후 런타임 빌드 및 배치(노드에 전체 중앙 플랫폼 중복 배포 불필요)
bash RUNTIME-ASCEND-310B/install_linux.sh build
sudo install -Dm0755 RUNTIME-ASCEND-310B/build/RUNTIME /opt/easyaiot/RUNTIME-ASCEND-310B/bin/RUNTIME
sudo install -Dm0644 RUNTIME-ASCEND-310B/scripts/cann_env.sh /opt/easyaiot/RUNTIME-ASCEND-310B/bin/cann_env.sh
bash RUNTIME-ASCEND-310B/install_linux.sh preflight   # 노드 측 확인: ASCEND_PREFLIGHT_OK Ascend310B4 VDEC_OK

# 중앙 WEB: 클러스터 관리 → 서버 노드 → SSH로 노드 추가, 플랫폼이 Agent 자동 설치 및 관리
# 중앙 WEB: 알고리즘 작업 → 새 실시간 영상 분석(저지연) → 런타임 Ascend 310B · DVPP + AscendCL
#   → 대상 SoC OM 선택 → 스케줄링 정책 지정 노드 선택 및 310B4 노드 지정 → 시작
# 알림과 작업 하트비트는 노드가 HTTP로 중앙 VIDEO에 전송, 310B4 박스를 추가해 병렬 분석 스트림 확장
```

**비즈니스 가치**: 단독 배포는 DVPP 하드웨어 디코딩, AscendCL 추론, 로컬 알림 폐쇄 루프를 Orange Pi AIpro 한 대에 담아 매장·현장 같은 단일 지점의 저비용 빠른 검증에 적합하며, 1080p H.264 실측 평균 프레임당 약 13.9ms입니다. 클러스터 배포는 중앙 플랫폼이 작업·모델·알림을 통합 관리하고 여러 310B4 노드가 병렬 분석 스트림을 수평 확장하며, 원본 영상은 엣지에 남고 알림과 하트비트만 전송되어 업링크 대역폭과 중앙 컴퓨팅 부담을 줄입니다. 두 형태는 동일한 RUNTIME, OM, 설정 자산을 공유하여 단일 박스 검증에서 다중 노드 클러스터로 재적응이나 버전 분기 없이 원활하게 확장할 수 있습니다.

**Ascend 310P1 · 단독 배포**

```bash
bash RUNTIME-ASCEND-310P/install_linux.sh build
cp RUNTIME-ASCEND-310P/config/config.example.ini RUNTIME-ASCEND-310P/config/gate-a.ini
# gate-a.ini에 RTSP 주소, 모델 경로와 알림 수신처를 설정합니다.
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install RUNTIME-ASCEND-310P/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310P/install_linux.sh verify gate-a 8200
```

**Ascend 300V(Atlas 300V / Ascend310P4) · 단독 배포**

```bash
# 준비: Ascend310P4에 맞는 CANN Toolkit, 드라이버, 연산자 패키지 설치, 플랫폼 단일 박스 모드에는 Docker와 Huawei Ascend Docker Runtime도 필요
bash RUNTIME-ASCEND-310P/install_linux.sh build
bash RUNTIME-ASCEND-310P/install_linux.sh preflight
# 예상 출력: ASCEND_PREFLIGHT_OK Ascend310P4 VDEC_OK; decoder=auto는 DVPP VDEC를 우선 사용하고 VDEC를 사용할 수 없으면 FFmpeg 소프트웨어 디코딩으로 폴백

# Ascend310P4용 OM 변환 (ATC는 numpy가 설치된 Python 필요, AIPP 입력 너비는 16의 배수여야 함)
export PATH=/usr/local/miniconda3/bin:$PATH
bash RUNTIME-ASCEND-310P/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-310P/models/yolov8n.om Ascend310P4 images 640 640

# 옵션 A: 한 대의 300V 박스에 런타임만 설치하고 로컬 systemd로 작업 실행 및 검증
cp RUNTIME-ASCEND-310P/config/config.example.ini RUNTIME-ASCEND-310P/config/gate-a.ini
# gate-a.ini에 RTSP 주소, model_path, classes_path, 알림/하트비트 수신처를 설정합니다(target은 ascend300v 또는 ascend310p 가능)
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install RUNTIME-ASCEND-310P/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310P/install_linux.sh verify gate-a 8200

# 옵션 B: 단일 박스 플랫폼 폐쇄 루프(WEB + VIDEO + 300V 런타임; 한 호스트에서 수집·분석·알림)
# Kylin ARM64에서는 .scripts/docker/install_linux_kylin.sh, 기타 ARM 호스트에서는 install_linux_arm.sh 사용
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend300v bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**Ascend 300V · 클러스터 배포(중앙 플랫폼 + 다중 300V 컴퓨트 노드)**

```bash
# 중앙 플랫폼: standard/full 중 선택, 통합 업무·작업 오케스트레이션·알림 집계
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# 각 300V 컴퓨트 노드: CANN/드라이버 설치 후 런타임을 /opt/easyaiot/RUNTIME-ASCEND-310P에 빌드·배치(노드에 전체 중앙 플랫폼 중복 배포 불필요)
bash RUNTIME-ASCEND-310P/install_linux.sh build
bash RUNTIME-ASCEND-310P/install_linux.sh preflight   # 노드 측 확인: ASCEND_PREFLIGHT_OK Ascend310P4 VDEC_OK
bash RUNTIME-ASCEND-310P/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-310P/models/yolov8n.om Ascend310P4 images 640 640
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install-runtime

# 중앙 WEB: 클러스터 관리 → 서버 노드 → SSH로 노드 추가, 플랫폼이 Agent 자동 설치 및 관리
# 중앙 WEB: 알고리즘 작업 → 새 실시간 영상 분석(저지연) → 런타임 Ascend 300V · DVPP + AscendCL
#   → Ascend310P4 OM 선택 → 스케줄링 정책 지정 노드 선택 및 300V 노드 지정 → 시작
# 알림과 작업 하트비트는 노드가 HTTP로 중앙 VIDEO에 전송, 300V 박스를 추가해 병렬 분석 스트림 확장
```

**비즈니스 가치**: Atlas 300V(Phytium D2000, Kylin V10 ARM64, Ascend310P4)는 Ascend 310P1과 `RUNTIME-ASCEND-310P` 및 DVPP VDEC / VPC / AIPP + AscendCL 툴체인을 공유합니다. 단독 배포는 RTSP 수집, 하드웨어 디코딩, 전처리, 추론, 로컬 알림 폐쇄 루프를 한 대의 박스에 담으며, 런타임 전용 모드는 Docker나 중앙 플랫폼 없이 독립 실행되어 격리 네트워크와 무인 현장에 적합합니다. 단일 박스 플랫폼 버전은 WEB/VIDEO 카메라 등록, 작업·모델 관리, 알림 표시를 더해 매장·생산라인 등 단일 지점의 빠른 검증에 적합합니다. 클러스터 배포는 하나의 중앙 플랫폼(standard/full)이 여러 300V 노드의 작업·모델·알림을 통합 관리하며, 영상은 엣지에서 디코딩·분석하고 알림·하트비트·증거만 전송해 업링크 대역폭과 중앙 컴퓨팅 부담을 줄이고 데이터 현지화 요구를 충족합니다. `ascend300v` 제품 대상은 `ascend310p`와 분리되어 작업과 OM 모델을 제품별로 정확히 라우팅하며, 런타임 소스 코드는 하나로 공유해 310P1/300V 버전 분기를 방지합니다. 실제 300V 박스(Phytium D2000, Kylin V10 ARM64)에서 YOLOv8n OM 변환, 984프레임 전체 디코딩·추론 오류 0건, VDEC 감지와 FFmpeg 소프트웨어 디코딩 폴백을 검증했습니다.

**Ascend 300I DUO · 단독 배포**

```bash
# 준비: 대상 SoC에 맞는 CANN Toolkit, 드라이버, 연산자 패키지 설치, 플랫폼 단일 박스 모드에는 Docker와 Huawei Ascend Docker Runtime도 필요
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh build
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh preflight
# 예상 출력: ASCEND_PREFLIGHT_OK Ascend310P3 VDEC_OK; VDEC를 사용할 수 없으면 [ascend] decoder=ffmpeg 설정

# 대상 SoC용 OM 변환 (ATC는 numpy가 설치된 Python 필요, YOLOv8n ONNX 모델 사용 가능)
bash RUNTIME-ASCEND-300I-DUO/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-300I-DUO/models/yolov8n.om Ascend310P3 images 640 640

# 옵션 A: 한 박스에 300I DUO 런타임만 설치하고 로컬 systemd로 작업 실행 및 검증
cp RUNTIME-ASCEND-300I-DUO/config/config.example.ini RUNTIME-ASCEND-300I-DUO/config/gate-a.ini
# gate-a.ini에 RTSP 주소, model_path, 알림/하트비트 수신처를 설정합니다.
sudo bash RUNTIME-ASCEND-300I-DUO/install_linux.sh install RUNTIME-ASCEND-300I-DUO/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh verify gate-a 8200

# 옵션 B: 단일 박스 플랫폼 폐쇄 루프(WEB + VIDEO + 300I DUO 런타임; 한 호스트에서 수집·분석·알림)
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend300iduo bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**Ascend 300I DUO · 클러스터 배포(중앙 플랫폼 + 다중 300I DUO 컴퓨트 노드)**

```bash
# 중앙 플랫폼: standard/full 중 선택, 통합 업무·작업 오케스트레이션·알림 집계
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# 각 300I DUO 컴퓨트 노드: CANN/드라이버 설치 후 런타임 빌드 및 카드 확인(노드에 전체 중앙 플랫폼 중복 배포 불필요)
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh build
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh preflight   # 노드 측 확인: ASCEND_PREFLIGHT_OK Ascend310P3 VDEC_OK

# 런타임을 /opt/easyaiot/RUNTIME-ASCEND-300I-DUO에 설치; 선택적으로 내장 YOLOv8n OM을 먼저 변환하면 install-runtime이 기존 models/*.om, *.names도 함께 복사
bash RUNTIME-ASCEND-300I-DUO/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-300I-DUO/models/yolov8n.om Ascend310P3 images 640 640
sudo bash RUNTIME-ASCEND-300I-DUO/install_linux.sh install-runtime

# 중앙 WEB: 클러스터 관리 → 서버 노드 → SSH로 노드 추가, 플랫폼이 Agent 자동 설치 및 관리
# 중앙 WEB: 알고리즘 작업 → 새 실시간 영상 분석(저지연) → 런타임 Ascend 300I DUO · DVPP + AscendCL
#   → 대상 SoC OM 선택 → 스케줄링 정책 지정 노드 선택 및 300I DUO 노드 지정 → 시작
# 노드의 스트림은 기본적으로 device_id=0/1에 번갈아 분배; 알림과 작업 하트비트는 노드가 HTTP로 중앙 VIDEO에 전송
```

**비즈니스 가치**: Atlas 300I Duo는 한 카드에 두 개의 `Ascend310P3` 칩을 통합하며, 이 런타임은 디먹싱, DVPP 하드웨어 디코딩, VPC 전처리, AscendCL 추론을 모두 카드 안에서 처리합니다. VIDEO는 기본적으로 스트림을 `device_id=0/1`에 번갈아 배분해 한 칩을 놀리지 않고 두 칩이 병렬로 분석하도록 하며, 원본 영상은 현장에 남고 감지 결과·알림·하트비트만 전송되어 업링크 대역폭, CPU 부하, 응답 지연을 줄입니다. 각 스트림은 최대 16개의 `.om` 모델을 실행하는 독립 프로세스이며, `vdec_channel=auto`가 유휴 VDEC 채널을 선택하고 `decoder=auto`는 VDEC를 사용할 수 없을 때 FFmpeg 소프트웨어 디코딩으로 폴백하면서도 DVPP VPC와 AscendCL 추론을 유지합니다. `/health`는 `device_id`, `device_count`, `decode_ep`, 프레임 카운터를 제공하고 `/metrics`는 처리량과 오류를, `/stop`은 정상 종료를 지원합니다. `core`가 제공한 실제 Atlas 300I Duo 박스에서 두 칩이 각각 984 프레임을 디코딩·추론하며 오류가 0이었고 preflight는 두 칩 모두 `VDEC_OK`를 출력했습니다. 단독 배포와 클러스터 배포는 동일한 RUNTIME, OM 모델, 설정 자산을 공유하므로 단일 박스 검증에서 다중 노드 클러스터로 재적응 없이 확장할 수 있습니다.

**로컬 VIDEO에 연결**

대상 호스트에 CANN과 Huawei Ascend Docker Runtime을 설치한 뒤 칩에 맞는 VIDEO 설치 명령을 실행합니다. WEB에서 저지연 실시간 영상 분석 작업을 만들고 해당 Ascend 런타임, 로컬 배포 및 OM 모델을 선택합니다.

**310B**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend310b bash VIDEO/install_linux.sh install
```

**310P1**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend310p bash VIDEO/install_linux.sh install
```

**300V (`RUNTIME-ASCEND-310P` 공용)**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend300v bash VIDEO/install_linux.sh install
```

**300I DUO**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend300iduo bash VIDEO/install_linux.sh install
```

### 🚀 NVIDIA GPU 엣지 AI 모듈

`RUNTIME-NVIDIA`는 영상 AI의 뜨거운 경로를 GPU 안에 유지합니다. NVDEC이 CUDA/NV12 surface를 만들고, 하나의 융합 CUDA kernel이 색상 변환·letterbox·정규화를 TensorRT 입력에 직접 기록합니다. engine은 한 번만 로드하고 각 비기본 CUDA stream은 독립 `IExecutionContext`를 사용하며, 정적 모델은 `enqueueV3`를 CUDA Graph로 캡처할 수 있습니다.

- 호스트 프레임 왕복 없이 추론 직후 NVDEC surface를 해제합니다.
- TensorRT I/O 사전 할당과 고정 용량 링으로 메모리 상한을 보장합니다. “제로 메모리”는 호스트 프레임 복사와 무제한 증가가 없다는 뜻입니다.
- 대상 박스에서 만든 정적 `.engine` / `.plan`만 허용하며 ONNX Runtime, CPU, 소프트웨어 디코딩으로 우회하지 않습니다.
- VIDEO에서 NVIDIA 로컬 실시간 대상을 명확히 선택하고 `/health`, `/metrics`로 GPU·지연·stream·드롭을 실측합니다.

**NVIDIA RTX / Jetson AGX Orin 시스템 아키텍처**

![NVIDIA RTX / Jetson AGX Orin 엣지 AI 모듈 아키텍처](.image/nvidia/nvidia-architecture.png)

TensorRT engine은 대상 GPU와 TensorRT 버전에 맞춰 실제 박스에서 빌드해야 합니다. 카메라마다 감독 작업 하나를 두고 `model_path_1`, `model_path_2`로 한 스트림에 여러 engine을 연결할 수 있습니다. RTX 2080 Ti, RTX 3090, RTX 4090 D, RTX 5060 Ti의 단독·클러스터 배포 명령과 비즈니스 가치는 위 edge 배포 섹션에 모았습니다.

### 🎛️ PANEL: 일체기 도착 당일 설치·인수, 당직은 원격 개발자를 기다리지 않음

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
스마트 IoT 프로젝트는 대개 「마지막 1km」에서 막힙니다. 장비는 현장에 도착했는데 <strong>설치가 안 되고, 인수가 안 되고, 장애 시 개발자 원격 명령만 기다려야</strong> 하면 상주 비용과 인수 주기가 사람에게 묶입니다. PANEL은 통합사와 현장 운영을 위한 <strong>독립 납품·당직 진입점</strong>입니다 — 등급별 원클릭 설치, 장비 전체 건강·의존성 확인, 서비스 기동/정지·로그 조회를 현장에서 끝냅니다; <strong>업무 콘솔이 준비되기 전에도 장비를 올리고 지키고 넘겨줄 수 있어</strong> 「장비 도착 → 플랫폼 가용 → 인수 가능」을 사람 대기에서 당일 폐쇄 루프로 바꿉니다.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>인수 주기 단축</strong>: 도착 후 edge / mini / standard / full 중 하나를 골라 설치하고 진행·결과를 현장에서 확인 — 명령 누락·단계 누락으로 「중간에 멈춤」 감소; PoC와 정식 납품 모두 인수에 더 빨리 도달</li>
  <li><strong>상주·원격 비용 절감</strong>: 컨테이너 가동·자원 압박·로그 정체 지점이 한눈에 — 문서부터 뒤지거나 개발 지원을 기다리지 않고 재시작·캐시 정리·이미지 pull; 당직자가 흔한 장애를 자체 처리</li>
  <li><strong>다수 프로젝트 동일 기준</strong>: 동일 설치·운영 진입점을 다수 일체형·다수 기기에 재사용 — 납품·당직·인수인계 기준을 맞추고 「현장마다 구두 전승」을 피함</li>
</ul>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
📦 <strong>설치 패키지 다운로드</strong>: Ubuntu / Debian, CentOS / RHEL <strong>7–9</strong>(x86 + <strong>CentOS ARM</strong>, el7/el8/el9 RPM), Windows, macOS 및 ARM / <strong>Kylin (麒麟) / openEuler (欧拉)</strong> 대상 패키지는 <a href="https://gitee.com/volara/easyaiot/releases" style="color: #3498db; text-decoration: none; font-weight: 600;">Gitee Releases</a>에서 받을 수 있습니다.
</p>

| | | |
|:---:|:---:|:---:|
| ![시스템 개요](.image/banner/panel/panel_1000.png) | ![컨테이너 관리](.image/banner/panel/panel_1001.png) | ![컨테이너 로그](.image/banner/panel/panel_1002.png) |
| ![원클릭 배포](.image/banner/panel/panel_1003.png) | ![이미지 준비](.image/banner/panel/panel_1004.png) | ![이미지 pull](.image/banner/panel/panel_1005.png) |
| ![시스템 진단](.image/banner/panel/panel_1006.png) | ![시스템 유지보수](.image/banner/panel/panel_1007.png) | ![서비스 토폴로지](.image/banner/panel/panel_1008.png) |

### ⌨️ TERMINAL: 30여 개 프로토콜을 하나의 진입점으로 — 당직 장애 처리에 도구 한 줄을 깔 필요가 없습니다

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
현장 장애 처리에서 시간을 가장 많이 쓰는 곳은 장애 자체가 아니라 도구 잇기입니다. SSH에는 클라이언트 하나, 데이터베이스에는 Navicat을 따로, Redis에는 또 하나, 파일 전송에는 SFTP를 새로, 컨테이너 로그를 보려면 서버에 직접 접속해 명령을 쳐야 합니다 — 계정·터널·점프호스트를 장비마다 따로 설정하고, 장비가 바뀌면 또 다시 설정합니다. TERMINAL은 오픈소스 uniTerm을 통합·개명한 것으로 <strong>30여 개 프로토콜</strong>로 원격 터미널·원격 데스크톱·파일 전송·데이터베이스·컨테이너 다섯 가지 운영 시나리오를 커버하고, 왼쪽 패널에서 EasyAIoT 미들웨어 전 스택을 클릭 한 번으로 연결합니다. Wails v3(Go + Vue 3)로 Windows / macOS / Linux 단일 앱으로 빌드되며 server 모드로 순수 HTTP 실행도 가능해, 「도구 한 줄, 클라이언트 잔뜩」이 「진입점 하나, 모든 현장」으로 바뀝니다.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>원격 터미널 & 데스크톱</strong>: SSH / Telnet / Mosh 원격 터미널과 로컬·시리얼 터미널, 비밀번호 / 키 인증 + <strong>SSH 터널 포트 포워딩</strong>으로 인트라넷까지 직통. RDP / VNC / SPICE / X11 원격 데스크톱으로 원격 제어 프로그램 추가 설치 없이 Windows 장비에 바로 접속</li>
  <li><strong>파일 전송</strong>: SFTP / SCP / FTP / SMB / WebDAV / S3 투 페인트 탐색, <code>rz</code>/<code>sz</code>와 드래그 앤 드롭 업로드 지원 — 로그 묶음과 증거 파일을 그 자리에서 바로 내려받기</li>
  <li><strong>데이터베이스 클라이언트</strong>: MySQL / PostgreSQL / Oracle / SQL Server / Redis / MongoDB 기본 제공 — 테이블 구조, SQL 조회, 결과 편집, Redis 키 시각화를 한자리에서. Navicat / RDM 추가 설치 불필요</li>
  <li><strong>컨테이너 & 모니터링</strong>: Kubernetes / Docker / Podman / nerdctl 컨테이너 터미널·로그·기동/정지를 한 화면에서 처리, CPU / 메모리 / 디스크 / 네트워크 / 프로세스 <strong>실시간 모니터링</strong>으로 병목 원인 파악</li>
</ul>

| | | |
|:---:|:---:|:---:|
| ![SSH 터미널](.image/banner/terminal/terminal_1002.png) | ![컨테이너 관리](.image/banner/terminal/terminal_1000.png) | ![컨테이너 로그](.image/banner/terminal/terminal_1001.png) |
| ![서비스 로그](.image/banner/terminal/terminal_1008.png) | ![테이블 구조](.image/banner/terminal/terminal_1003.png) | ![멀티 DB 관리](.image/banner/terminal/terminal_1005.png) |
| ![SQL 조회](.image/banner/terminal/terminal_1004.png) | ![S3 파일 탐색](.image/banner/terminal/terminal_1007.png) | ![Redis 관리](.image/banner/terminal/terminal_1006.png) |

### 📡 RTC: 소비자급 카메라 P2P 브리지 — 「RTSP 없음」 장치도 플랫폼에

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
가정, 매장, 경량 보안 현장에서 이미 사용 중인 <strong>Tapo, Tuya, Ring, Nest, Xiaomi, Wyze, DoorBird, GoPro, Roborock</strong> 등은 벤더 전용 P2P 프로토콜을 사용하며 <strong>표준 RTSP를 제공하지 않습니다</strong>. EasyAIoT는 <a href="https://github.com/AlexxIT/go2rtc" style="color: #3498db; text-decoration: none; font-weight: 600;">go2rtc</a> 기반 <strong>RTC 모듈</strong>로 <strong>9대 브랜드의 스트리밍·양방향 오디오를 통합</strong> — GB28181/ONVIF와 동일하게 등록, 미리보기, 릴레이, AI 작업, 경보 연동이 가능합니다.
</p>

<table style="width: 100%; border-collapse: collapse; margin: 12px 0 20px; font-size: 14px;">
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 14%;">브랜드</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 18%;">제조사</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 28%;">대표 장치</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600;">가치</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Tapo</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">TP-Link</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">가정/매장 IPC</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">저비용 사각지대 보완; 양방향 오디오</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Tuya</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Tuya Smart</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Tuya 생태 IPC</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">화이트라벨/OEM 대량 온보딩</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Ring</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Amazon</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">초인종, 실외 카메라</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">해외 초인종 모니터링</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Nest</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Google</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Nest Cam, Doorbell</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Google 생태 프리미엄 현장</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Xiaomi</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Mi Home</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Mi Home 카메라</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">기존 설치 장치 재활용</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Wyze</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Wyze</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Wyze Cam v3/v4</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">초저비용 확장</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>DoorBird</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">DoorBird</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">스마트 초인종</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">프리미엄 출입 대화</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>GoPro</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">GoPro</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">HERO9–12</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">기동 순찰 시점</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Roborock</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Roborock</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">카메라 청소기</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">가구 아래 이동 시점</td></tr>
</table>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Web 원클릭 접속</strong>: 「RTC 카메라 접속」브랜드별 동적 폼</li>
  <li><strong>전체 파이프라인</strong>: WEB → VIDEO <code>/register/device/rtc-live</code> → RTC API → go2rtc P2P → RTSP → SRS → Jessibuca + AI</li>
  <li><strong>양방향 오디오</strong>: Tapo, Tuya, Ring, Wyze, DoorBird, Roborock</li>
  <li><strong>수명주기 동기화</strong>: 장치 삭제 시 go2rtc 스트림 자동 정리</li>
  <li><strong>Docker 올인원</strong>: <code>bash RTC/install_linux.sh start</code>로 go2rtc + Python 관리 서비스 실행; P2P LAN용 host network</li>
</ul>

### 🏷️ LLM 스마트 라벨링: 업무 장면을 설명하고 현장 전용 소형 모델로 학습

기존 자동 라벨링은 ‘사람’, ‘차량’, ‘안전모’ 같은 클래스만 받아 실제 현장 규칙을 정확히 표현하기 어렵습니다. EasyAIoT는 <strong>HARNESS 대형 모델 기반</strong>의 독립 흐름을 추가했습니다. 사용자가 자연어로 장면을 설명하면 LLM이 객체, 행동, 관계, 조건, 제외 항목을 이해해 구조화된 라벨을 만들고, 사람의 검토 후 플랫폼이 YOLO 소형 모델 학습·배포·연결·대량 재라벨링을 자동으로 이어갑니다.

- <strong>단순 라벨보다 정확한 요구 표현</strong>: 위치, 행동, 관계, 성립 조건과 예외까지 기술합니다.
- <strong>맞춤형 콜드 스타트</strong>: 성숙한 검출기나 대량 수작업 데이터 없이 첫 학습을 시작합니다.
- <strong>이해력과 효율 결합</strong>: LLM은 복잡한 의미를 처리하고 소형 모델은 빠르고 저렴한 엣지 추론을 담당합니다.
- <strong>추적 가능한 폐쇄 루프</strong>: 장면 설명 → LLM 후보 → 사람 검토 → 학습 → 자동 배포·연결 → 대량 재라벨링.

<strong>SAM3와의 차이:</strong> SAM3는 짧은 시각 프롬프트와 닮은 객체를 찾아 위치 지정·분할하는 데 강합니다. LLM은 완전한 업무 설명에서 어떤 조건의 어떤 목표가 실제 라벨링 대상인지 판단합니다. 일반 객체에는 SAM3를, 행동·관계·조건·예외·산업 의미가 있는 장면에는 LLM을 우선 사용합니다.

### 🔌 EDGE: C# 엣지 수집 런타임 — 산업 현장에서 「정확히 수집, 안정적으로 업링크」

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
공정·빌딩 현장에서는 PLC, 전력량계, 센서가 RS-485나 이더넷에 연결되어 있지만, 클라우드 플랫폼에는 별도 수집 소프트웨어가 필요하고 프로토콜을 각각 따로 작성하며, 설정을 바꿀 때마다 현장에 사람을 보내야 하는 경우가 많습니다. 접속 경로가 길고, 운영이 파편화되며, 클라우드-엣지 지표가 어긋납니다. EasyAIoT는 독립 <strong>EDGE 모듈</strong>(C#)을 <strong>독립 배포 가능한 엣지 수집 런타임</strong>으로 추가합니다 — 다중 프로토콜 수집기 플러그인, 로컬 스케줄링, 설정 기반 파싱, EasyAIoT 클라우드 플랫폼과 MQTT 연동으로 Modbus RTU/TCP, OPC UA 등 현장 측정점을 통합 사물 모델로 업링크하고, 클라우드 설정 하행·속성 쓰기가 엣지에서 바로 실행됩니다.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
<strong>디바이스 관리 「게이트웨이」와의 차이:</strong> 디바이스 관리의 게이트웨이는 클라우드의 제품/디바이스 유형(GATEWAY + 하위 장치 SUBSET 토폴로지)으로, 등록·섀도우·바인딩·하행을 담당합니다. EDGE는 별도 디바이스 페이지가 없고, 현장에서 <strong>그 게이트웨이 역할</strong>을 하는 수집 프로세스입니다 — 수집 데이터는 동일한 디바이스 관리에 표시됩니다. 또 다른 경로는 iot-sink가 <strong>클라우드에서 직접 폴링</strong>하는 Modbus/OPC UA(플랫폼이 현장 장치에 접근 가능해야 함)입니다. EDGE는 현장에서 수집 후 MQTT로만 업링크하므로 OT 격리·RS-485에 적합합니다. 현재 게이트웨이 속성 상하행, 하위 장치 속성 대리 보고, 설정 하행이 정렬되어 현장 산업 게이트웨이로 사용 가능합니다. 토폴로지 능동 신고, 하위 장치 이벤트/서비스 투과, OTA 등 전체 게이트웨이 프로토콜은 아직 진화 중입니다.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
<strong>엣지 IoT 수집에 C#을 선택한 이유</strong>
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>산업 현장 친화</strong>: C#은 공정 제어, SCADA, 상위 시스템 분야에서 생태계가 성숙하고, Modbus·OPC UA·시리얼 통신 등 프로토콜 라이브러리와 엔지니어링 경험이 풍부해 통합사·자동화 엔지니어의 학습 비용이 낮습니다</li>
  <li><strong>강타입 + 구조화된 엔지니어링</strong>: 측정점 매핑, 레지스터 파싱, 설정 검증을 컴파일 시점에 발견 — 다중 프로토콜 수집기를 장기 유지할 때 스크립트 언어보다 안정적이고 테스트하기 쉽습니다</li>
  <li><strong>비동기 동시성·비차단</strong>: <code>async/await</code>가 다중 장치 폴링, 시리얼/네트워크 I/O 동시 처리에 적합 — 동일 게이트웨이에서 수십 개 하위 장치 수집을 스케줄링하며, 고빈도 폴링에서 Python GIL 등 인터프리터 경로의 처리량 병목을 피합니다</li>
  <li><strong>장기 상주 서비스 안정성</strong>: .NET 런타임은 엣지 게이트웨이 7×24 상주 프로세스에 적합하고, 메모리·GC 동작이 예측 가능합니다. 의존성 주입·플러그인 아키텍처로 수집기 핫스왑·버전 업데이트 시 전체 재시작이 필요 없습니다</li>
  <li><strong>크로스 플랫폼 배포</strong>: 동일 C# 소스를 Linux x86_64 / ARM64 공업용 PC·엣지 박스에 배포 — 단일 파일/자체 포함 배포로 현장에 Python 가상환경이나 JVM을 둘 필요가 없습니다</li>
  <li><strong>클라우드 플랫폼과 역할 분담</strong>: 엣지는 「수집·해석·전송」에 집중하고, DEVICE는 사물 모델·장치 수명주기를 담당 — C#은 플랫폼 핵심 업무·AI 추론을 맡지 않아 리소스가 가볍고, RS-485 버스 측·저연산 게이트웨이에서 독립 실행에 적합합니다</li>
</ul>

<table style="width: 100%; border-collapse: collapse; margin: 12px 0 20px; font-size: 14px;">
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50; width: 18%;">수집기</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50;">프로토콜 / 시나리오</td>
</tr>
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;"><code>modbus-rtu</code></td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">Modbus RTU(RS485/시리얼) — 전력량계, 계기, PLC 등 버스 측 장치</td>
</tr>
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;"><code>modbus-tcp</code></td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">Modbus TCP — 이더넷 측 공업 장치, 인버터, 게이트웨이</td>
</tr>
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;"><code>opc-ua</code></td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">OPC UA — 현대화 공정·상위 시스템 상호연동</td>
</tr>
</table>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>플러그인형 수집 아키텍처</strong>: <code>ICollector</code> 구현으로 신규 프로토콜 확장; Host가 등록·스케줄링·결과 보고를 통합하고 수집 로직과 런타임을 분리합니다</li>
  <li><strong>설정 이중 채널</strong>: 로컬 <code>device-jobs.json</code>으로 오프라인 운영; 클라우드 MQTT <code>config/downstream/push</code>로 원격 수집 작업 덮어쓰기 — 현장 설정 변경에 사람을 보낼 필요가 없습니다</li>
  <li><strong>MQTT 클라우드-엣지 일체</strong>: 플랫폼 GATEWAY로 접속 — 게이트웨이 속성 보고, 하위 장치 속성 대리 보고, 클라우드 속성 쓰기 하행, EMQX로 DEVICE/<strong>iot-sink</strong> 연동; 하위 장치 자동 생성·섀도우 입고; 데이터는 「디바이스 관리」에 표시</li>
  <li><strong>독립 패키징·납품</strong>: <code>pack_linux.sh</code>로 x86_64 / ARM64 Linux 배포 패키지 생성 — 공업용 PC·엣지 게이트웨이에 설치, 플랫폼 메인 스택과 분리 배포</li>
  <li><strong>E2E 연동 즉시 사용</strong>: <code>bash EDGE/demo/run_e2e.sh</code>로 수집 → MQTT 업링크 → 클라우드 입고 전체 체인을 원클릭 검증</li>
</ul>

### 🛰️ SENTINEL: 클러스터 노드 센티널 — 「등록 즉시 준비, 실제 역량으로 스케줄」

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
연합 확장이 자주 막히는 지점은 「머신은 들어왔지만, 일을 받을 수 있는지 모른다」입니다 — 영상 분석, 스트림 전달, 모델 학습은 각각 다른 준비 조건이 필요하고, 작업이 내려간 뒤에야 환경 결손을 발견하며, 현장은 의존성 설치를 위해 서버에 반복 접속하다가 「설치는 됐는데 안 돌아간다」에서 인수 검사에 걸립니다. EasyAIoT는 독립 <strong>SENTINEL 모듈</strong>을 추가합니다. 스케줄 가능한 각 노드를 따라가는 <strong>업무 준비도 센티널</strong>로, 선택한 업무를 실제로 받을 수 있는지 지속적으로 확인하고 스케줄 가능 역량을 콘솔에 모으며, 결손 시 환경 보완을 요청할 수 있습니다 — 운영은 서버 접속을 줄이고, 작업은 헛발질을 줄이며, 확장 당일 인수할 수 있습니다.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>업무 선택으로 역량 인정</strong>: 영상 분석, 스트림 전달, 라이브 접속, 모델 학습, 대규모 모델, 스마트 라벨링 — 선택한 업무의 준비도를 추적하며, 역할로 「대충 뭘 할 수 있을지」 추측하지 않습니다</li>
  <li><strong>등록 즉시 모니터링</strong>: 노드가 플랫폼에 편입되면 센티널 점검이 자동 시작 — 확장 당일 「일을 받을 수 있는지」를 확인</li>
  <li><strong>실제 역량 기반 스케줄</strong>: 환경이 진짜 준비된 노드만 스케줄 풀에 들어가 「배정됐는데 안 돌아감」 재작업을 줄입니다</li>
  <li><strong>결손 자가 보완</strong>: 기대 환경이 비면 플랫폼에 보완을 요청 — 현장 수동 설치를 플랫폼 폐루프로 압축</li>
  <li><strong>단절망에서도 확장</strong>: 공인망 없음·제한 네트워크 현장도 오프라인 등록과 환경 동기화 가능</li>
  <li><strong>콘솔 한눈에 인수</strong>: 컴포넌트 상태와 스케줄 가능 기능이 같은 화면 — 추측·서버 순회를 줄이고 납품 언어를 통일</li>
</ul>


### 🧭 POST: 맞춤 판정 — 「검출」을 운영 가능한 업무 이벤트로

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
비전 프로젝트는 「모델이 이미 사람/차량/물체를 박스로 잡았는데 경보를 쓸 수 없다」에서 자주 막힙니다 — 구역 밖 통행도 울리고, 정상 작업도 울리며, 고객이 원하는 것은 선 넘기·체류·인원 초과인데 팀은 모델만 다시 학습하고 작업을 멈추고 개발을 기다립니다. EasyAIoT는 독립 <strong>POST 맞춤 판정 서비스</strong>를 추가해 <strong>화면 인식</strong>과 <strong>업무 판단</strong>을 분리합니다. 검출은 「보는」 데 집중하고, 판정은 작업별로 「경보할지·무엇을 보고할지」를 편성합니다 — 규칙을 바꿔도 재학습이 없고, 분석도 멈추지 않아 경보가 공사장·단지·교통·공장의 관리 기준에 맞춰집니다.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>작업별 판정 편성</strong>: 알고리즘 작업마다 후처리 단계를 독립 구성 — 기본은 검출 구역 필터 후 표준 경보; 업무 스크립트·산업 플러그인으로 인원 집계·선 넘기·체류 초과·구역 체류·다중 조건 복합 경보를 현장형 규칙 체인으로 구성, 동일 시나리오는 한 번 구성·다작업 재사용</li>
  <li><strong>업무가 관심 있는 범위만 경보</strong>: 장치 「구역 검출」과 연동해 구역 밖 목표는 자동 필터 — 화면 폭주 없음; 구역을 안 그리면 경보를 막지 않음. 금지 구역·통로·작업대에 집중해 오경보와 수동 검토 비용이 크게 감소</li>
  <li><strong>업무 스크립트와 규칙 체인 병행</strong>: 기본 설정의 스크립트는 현장 언어로 판단을 쓰고, 규칙 페이지는 필터와 단계 순서를 담당. 두 능력은 독립·동시 사용 가능 — 「스크립트 vs 단계」 양자택일 불필요</li>
  <li><strong>산업 로직 플러그형</strong>: 단지·공사장·교통의 차별 판정을 위해 플랫폼 코어를 고치지 않음. SI·솔루션사는 판정 능력을 등록·기동/정지하고 작업에 연결 — 동일 검출 모델로 다수 고객 프로젝트 서비스</li>
  <li><strong>상선 전 시운전</strong>: 샘플·실제 검출 이벤트로 현재 규칙을 온라인 재생 — 통과/폐기와 경보 발생 여부를 단계별로 확인. 「이 규칙이 무엇을 막았는지」를 인수에서 답할 수 있음</li>
  <li><strong>규칙 변경 즉시 반영</strong>: 실행 중 작업에 규칙을 저장하면 새 기준이 적용 — 분석 중단·영상 재푸시 불필요. 금지 구역 임시 변경·판단 단계 추가도 당일 운영 가능</li>
  <li><strong>인식과 판정이 서로를 끌어내리지 않음</strong>: 감시 화면은 계속 분석하고 업무 판단은 필요에 따라 확장; 판정 실패 시 「이 단계 건너뛰고 경보 유지」 또는 「잘못된 경보보다 미경보」를 선택. standard/full은 기본 포함, 경량 단기는 먼저 검출-경보 루프를 닫고 심화 운영 시 승급</li>
  <li><strong>내장 판정 플러그인 4종(등록 불필요)</strong>: <strong><code>line_cross</code></strong>(선 넘기, <code>line</code> 검출선+추적), <strong><code>region_enter_exit</code></strong>(구역 진입/이탈), <strong><code>dwell_timer</code></strong>(체류/잔류 초과), <strong><code>headcount_gate</code></strong>(인원 임계값) — 구역 게이트·통과·업무 스크립트·산업 플러그인과 조합해 현장형 규칙 체인 구성</li>
</ul>

### 📱 ANDROID / IOS / HARMONYOS: 하나의 프런트엔드, 세 개의 네이티브 셸 — 어떤 폰이든 하나의 App

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
모바일 납품은 흔히 '플랫폼 커버리지'에서 막힙니다. 하나의 OS에서만 실행되는 App은 현장 인력을 회사가 지급한 단말에 묶어두고, 네이티브 코드를 하나 더 유지할 때마다 비용은 두 배로 늘면서 기능은 조금씩 어긋납니다. EasyAIoT의 모바일은 <strong>하나의 uni-app 프런트엔드 + 세 개의 네이티브 셸</strong>로 구성됩니다. 동일한 <strong>APP</strong> 페이지를 <strong>ANDROID</strong>(DCloud 오프라인 런타임 + Gradle → APK), <strong>IOS</strong>(WKWebView 셸 + xcodebuild → .app / .ipa), <strong>HARMONYOS</strong>(ArkWeb 셸 + hvigor → HAP) 세 플랫폼의 설치형 앱으로 각각 컴파일합니다. 하나의 업무 로직으로 주류 휴대폰 OS 전부에 네이티브 설치 패키지를 제공하며, 코드 세 벌을 유지할 필요가 없습니다.
</p>

<table style="width: 100%; border-collapse: collapse; margin: 12px 0 20px; font-size: 14px;">
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 14%;">플랫폼</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 34%;">셸 기술</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 30%;">빌드 산출물</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600;">원클릭 스크립트</td>
</tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>ANDROID</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">DCloud uni-app 오프라인 런타임 + Gradle</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>easyaiot-&lt;버전&gt;-&lt;환경&gt;-android.apk</code></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>ANDROID/make-apk.sh</code> / <code>make-apk.bat</code></td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>IOS</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">WKWebView 셸 + xcodebuild (Xcode 16+)</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>.app</code> (시뮬레이터, 서명 없음) / <code>.ipa</code> (실기기)</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>IOS/make-ipa.sh</code></td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>HARMONYOS</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">ArkWeb 셸 + hvigor (DevEco Studio)</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>easyaiot-&lt;버전&gt;-&lt;환경&gt;-harmonyos.hap</code></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>HARMONYOS/make-hap.sh</code></td></tr>
</table>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>하나의 코드, 제로 분기</strong>: 세 셸이 동일한 APP 페이지와 admin-api를 공유합니다 — 디바이스 관리, 실시간 미리보기, 스트림 전달, 알고리즘 작업, 경보 센터, 모델 추론/훈련 — Android·iOS·HarmonyOS에서 PC 관리 콘솔과 동일한 기능을 제공하며, 프런트엔드의 네이티브 능력 차이는 조건부 컴파일로 완전히 격리되어 한 번의 수정이 세 플랫폼에 적용됩니다</li>
  <li><strong>플랫폼마다 시스템 네이티브 렌더링</strong>: Android는 uni-app 오프라인 런타임으로 네이티브 App 경험을 제공합니다. iOS는 커스텀 스킴 <code>easyiot://</code>로 H5 빌드를 서비스하여 페이지가 '정상적인 웹사이트'처럼 동작합니다(ES Module, localStorage, admin-api에 대한 cross-origin 요청 모두 실제 배포와 동일). HarmonyOS는 rawfile 리소스를 ArkWeb의 가상 호스트 <code>http://appassets.local/</code>로 매핑합니다 — 서드파티 엔진 없음, file:// 제약 없음, 동작 분기 없음</li>
  <li><strong>플랫폼마다 원클릭 패키징</strong>: <code>make-apk.sh</code> / <code>make-ipa.sh</code>(시뮬레이터 .app 또는 실기기 .ipa) / <code>make-hap.sh</code>가 버전 일치 검증 → 프런트엔드 빌드 → 리소스 동기화 → 네이티브 빌드 → 명명된 산출물 순으로 수행합니다. prod / test / dev 환경이 각각 독립 패키지를 만들어 서로 덮어쓰지 않습니다</li>
  <li><strong>통합 관리 진입점</strong>: <code>.scripts/docker/mobile.sh</code>가 세 플랫폼을 한 번에 관리합니다 — <code>status</code>(세 플랫폼 버전 일치 / 도구 체인 준비도 / 기존 산출물), <code>build android|ios|harmonyos|all</code>, <code>bump</code>, <code>artifacts</code>, <code>clean</code> — 일상 작업에서 각 모듈에 따로 들어갈 필요가 없습니다</li>
  <li><strong>한 번의 명령으로 다섯 곳의 버전 번호 정렬</strong>: APP manifest + Android build.gradle + <code>dcloud_control.xml</code> + iOS pbxproj(Debug/Release) + HarmonyOS <code>app.json5</code> — <code>.scripts/docker/mobile.sh bump 1.0.1 101</code>이 모든 복사본을 수정한 뒤 다시 읽어 검증합니다. 다섯 곳이 어긋나면 각 패키징 스크립트가 빌드를 거부하므로, 잘못된 버전이 나갈 일이 없습니다</li>
  <li><strong>표준화된 산출물 명명</strong>: 소문자 kebab-case <code>easyaiot-&lt;버전&gt;-&lt;환경&gt;-&lt;플랫폼&gt;.&lt;형식&gt;</code> — 보관에 적합한 안정적인 정렬, 객체 스토리지 / CDN 및 CI 산출물 수집에 가장 친숙합니다. <code>mobile.sh artifacts/clean/status</code>는 신·구 명명 규칙을 모두 인식합니다</li>
  <li><strong>CI 친화적 파이프라인 분리</strong>: 어떤 Linux runner든 <code>--skip-native</code>로 프런트엔드 빌드와 리소스 동기화를 먼저 수행한 뒤, 준비된 프로젝트를 macOS runner(iOS) 또는 자체 호스팅 DevEco runner(HarmonyOS)에 넘겨 최종 네이티브 컴파일을 진행할 수 있습니다 — 하나의 파이프라인으로 세 플랫폼을 빌드하며, 모든 머신에 플랫폼 도구 체인을 설치할 필요가 없습니다</li>
  <li><strong>서명과 배포 준비 완료</strong>: Android는 내장 <code>iot.jks</code>로 서명합니다(DCloud AppKey 등록 완료). iOS 시뮬레이터 빌드는 계정이 필요 없고, 실기기 / App Store 빌드는 Team ID 기반 자동 서명을 사용합니다. HarmonyOS는 DevEco에서 디버그 서명을 자동 생성하며, 배포 서명은 AppGallery Connect를 통해 진행합니다</li>
  <li><strong>모듈별 문서와 트러블슈팅</strong>: 각 모듈에 환경 준비(JDK / Xcode 16+ / DevEco), 버전 관리, 서명, FAQ 표를 다루는 자체 README가 포함됩니다. 세 플랫폼 통합 가이드는 <a href="MOBILE.md" style="color: #3498db; text-decoration: none; font-weight: 600;">MOBILE.md</a></li>
</ul>

### 🎯 네 가지 하드웨어, 하나의 플랫폼

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
많은 지능형 IoT 프로젝트가 배포 단계에서 막힙니다. <strong>기능을 모두 넣으면 작은 기기에 안 들어가고, 들어가게 하려면 기능을 줄이고 버전을 나누고 여러 배포 패키지를 유지해야 합니다.</strong> EasyAIoT는 하나의 플랫폼으로 이 딜레마를 해결합니다 — <strong>edge 초경량 단기기 합장</strong>부터 <strong>엣지 박스로 점 단위 지능, AI 일체형 카메라로 벽면 즉시 분석, AIoT 풀스택 일체기로 한 박스에 전체 스택</strong>까지. 네 가지 흔한 현장 하드웨어 중 하나를 고르면, 「일단 기동」부터 단일 지점 시범·층면 커버리지·풀스택 납품까지 동일 소프트웨어로 진행 — 버전 분리 없음.
</p>

| 등급 | 대표 하드웨어 (예) | 권장 메모리 | 할 수 있는 것 | 실측 검증 |
| :-- | :-- | :--: | :-- | :--: |
| **edge** 엣지 단기기 | <strong>경량 엣지 단기기</strong> (2 GB 산업용 PC, 낡은 노트북, 클라우드 최소 사양, 매장 시범기) | ≥ 2 GB | <strong>한 대로 먼저 폐루프</strong> (단독 모드): WEB + VIDEO + RUNTIME; 카메라 접속·실시간 분석·스마트 경보; DEVICE 없음, 로그인은 VIDEO 주도; 클러스터 모드에서는 연산 노드만 설치해 중앙에 연결 | 약 **1.02 GB**, 여유 거의 1 GB |
| **mini** 엣지 경량판 | <strong>엣지 박스</strong> (8 GB 산업용 PC, 매장 보안 일체기, 현장 게이트웨이) | ≥ 8 GB | <strong>한 지점에 지능 설치</strong>: 카메라 접속·실시간 분석·스마트 경보·모델 추론; 이벤트 평면은 standard/full과 동일(Gateway + iot-sink + EMQX) | 약 4–6 GB, 여유 충분 |
| **standard** 표준판 | <strong>AI 일체형 카메라</strong> (스마트 카메라 단말, 연산 내장 AI 감시 카메라, 다목 AI 분석 일체기) | ≥ 16 GB | <strong>각 카메라가 스마트 노드</strong>: 다수 카메라 벽면 배치로 층/단지 커버, 장치·규칙·연산 통합 오케스트레이션; <strong>POST 맞춤 판정</strong>으로 경보를 현장 기준에 맞춤 | 약 10 GB, 안정적 여유 |
| **full** 완전판 (기본) | <strong>AIoT 풀스택 일체기</strong> (엔터프라이즈 풀스택 지능관제 일체기, 산업 IoT 풀스택 호스트, 클라우드-엣지-디바이스 통합 플랫폼) | ≥ 20 GB | <strong>한 박스에 IoT + 영상 + AI</strong>: 장치 통합관리·대량 접속·지능 분석·지휘 판단 일체화, 전량 역량 장기 안정; <strong>POST 맞춤 판정</strong>과 대외 업무 흐름 포함 | 약 14 GB, 전 기능 여유 확보 |

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
단독 및 클러스터 배포 명령은 위의 하드웨어 표와 각 런타임 절을 참고하세요.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>설치 등급 선택 및 리소스 적합성 (실측):</strong>
</p>

| | |
|:---:|:---:|
| ![엣지 단기기 edge](.image/deploy-profile-edge.png) | ![엣지 박스 mini](.image/deploy-profile-mini.png) |
| ![AI 일체형 카메라 standard](.image/deploy-profile-standard.png) | ![풀스택 일체형 full](.image/deploy-profile-full.png) |

#### 🧠 AI 기능

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>RUNTIME 고속 실행 계층</strong>: 「보기·계산·푸시」를 인터프리터 경로에서 분리해 <strong>네이티브 바이너리</strong>가 <strong>풀링 → 디코딩 → 추론 → 경보 콜백 → 박스 푸시</strong>를 관통합니다. Python 경로 대비 GIL·다중 프로세스 오버헤드를 피해 동일 하드웨어에서 <strong>박스당 채널 수↑, 종단 지연↓, CPU/메모리↓</strong>; 실시간 / 스냅샷 / 순찰과 다중 원본 전달이 동일 실행 능력을 공유하며 기본 <code>executor=cpp</code>. 업무상 NVR 수십 채널을 먼저 선명·안정적으로 띄운 뒤 핵심 채널에만 AI를 켜고, 원본·박스 판정을 전환해도 서로를 끌어내리지 않으며, VIDEO/WEB는 오케스트레이션·아카이브·권한을, 실행 계층은 처리량·지연에 집중 — 채널 확장이 곧 장비 교체로 이어지지 않습니다</li>
  <li><strong>고성능 스트림 전달</strong>: 「먼저 대시보드/분할 화면을 채우고, 모든 채널에 알고리즘을 켤 필요는 없음」 — NVR 일괄·다지점 원클릭 작업화. 기본 경로는 <strong>RUNTIME</strong> 고성능(호환 모드 전환 가능)으로 다중 원본을 더 낮은 자원으로 상영. 원본 시청과 AI 판정 병행; 알고리즘 시작/중지 후 전달 정책 자동 추종. 나란히 미리보기로 인수 주기 단축</li>
  <li><strong>전체 접점에서 플랫폼 이름 및 Logo 사용자 정의</strong>: EasyAIoT를 현장에 배포한 후 사용자가 보는 것은 범용 제품명이 아니라 「자신의 플랫폼」이어야 합니다. 모니터링 대시보드에 시각적 「플랫폼 식별 설정」이 내장되어 있어, 관리자가 UI에서 브랜드를 교체할 수 있습니다 — 관리 콘솔의 플랫폼 이름·Logo(사이드바·브라우저 제목 동기화), 모니터링 대시보드 독립 지휘 타이틀, 로그인 페이지 이름·Logo·폼 제목·밝은/어두운 배경 이미지. 세 접점 시각 통일, 즉시 적용, 저장 및 원클릭 초기화 지원.
    <ul style="margin: 5px 0; padding-left: 20px;">
      <li><strong>시스템 통합사 및 솔루션 제공사</strong>: 프론트엔드 스킨 변경·맞춤 개발·배포 비용 절감; PoC 시연과 정식 납품 간 고객 브랜드 빠른 전환, 단일 코드베이스로 다고객 프로젝트 지원, 회수 주기 단축 및 솔루션 재사용률 향상</li>
      <li><strong>정부·단지·병원 등 최종 사용자</strong>: 로그인 페이지, 지휘 대시보드, 일상 관리 콘솔에 소속 기관 명칭·식별 표시 — 지도 방문 및 대내 홍보 시 소속감과 신뢰성 강화, 공공기관 및 대기업 IT 브랜드 요구 충족</li>
      <li><strong>프라이빗 배포 및 운영 팀</strong>: 현장 설치 후 당일 설정으로 검수 가능, 개발 일정 대기 불필요; 다고객 시연·단계적 파일럿 종료 후 원클릭 초기 복원, 운영 전환·재배포 비용 절감</li>
    </ul>
  </li>
  <li><strong>YOLO26 차세대 객체 감지 기능</strong>: 플랫폼에 내장된 최신 세대 객체 감지 기능으로, 별도 설정 없이 실시간 화면 분석과 스냅샷 인식에 바로 활용할 수 있습니다. 동일한 하드웨어에서 더 많은 카메라 채널을 연결하고, 더 빠르게 응답하며, 오탐을 줄일 수 있습니다. 데이터 수집·라벨링·학습부터 배포·추론까지 전 과정을 지원하여, 낮은 비용으로 맞춤형 감지 모델을 지속적으로 개선하고, 안전모 착용, 무단 침입, 화재 위험 등 일반적인 보안·산업 시나리오를 빠르게 커버할 수 있어 「정확히 보고, 빠르게 연산하고, 유연하게 확장」이 기본 역량이 됩니다</li>
  <li><strong>YOLO26 인체 자세 분석</strong>: 객체 감지 기능 위에 인체 키포인트 및 골격 자세 분석을 추가하여, 별도 설정 없이 바로 사용할 수 있습니다. 이미지, 동영상, 카메라 실시간 스트림 세 가지 입력 방식을 지원합니다. 이미지 모드는 골격 주석과 인원 수 통계를 동시에 출력하고, 동영상 모드는 진행률 추적과 결과 다운로드를 지원하며, 카메라 모드는 RTSP/RTMP 실시간 스트림에 연결하여 자세 인식 결과를 오버레이하여 재스트리밍하여 원격 감시 및 행동 분석에 활용할 수 있습니다. 모델 추론 페이지에서 「자세 분석」과 「객체 감지」를 원클릭으로 전환할 수 있으며, 건설 현장 작업 규범, 피트니스 동작 평가, 군중 집결 상황 인식 등 「인체 구조와 동작 형태를 명확히 파악」해야 하는 시나리오에 적합하며, 플랫폼을 「대상을 박스로 표시」에서 「자세를 이해」하는 단계로 한 걸음 더 나아가게 합니다</li>
  <li><strong>다중 프로토콜 카메라 접근 지원</strong>: GB28181 및 ONVIF 두 가지 주요 비디오 감시 프로토콜을 완전히 지원하여 표준화된 장치 접근 및 관리를 실현합니다. GB28181은 중국 국가 표준으로 국내 주요 감시 장비에 완벽하게 적합하며, ONVIF는 국제 범용 표준으로 전 세계 주요 카메라 브랜드와 광범위하게 호환됩니다. 이중 프로토콜 지원을 통해 플랫폼은 기존 감시 시스템과 원활하게 통합할 수 있으며, 플러그 앤 플레이 장치 접근, 자동 발견 및 통합 관리를 실현하여 장치 접근 장벽을 크게 낮추고 시스템 호환성과 확장성을 향상시키며 대규모 카메라 배포를 위한 견고한 기술 기반을 제공합니다. 또한 동일·교차 서브넷에서 NVR 일괄 스캔·등록·통합 관리 기능을 추가하였으며, 하이크비전·다화·화웨이·이즈비즈·샤오미 등 주요 브랜드를 지원합니다. 장치 네이티브 프로토콜 기반 서브넷 발견, 원클릭 등록, 채널 일괄 가져오기를 제공합니다. Mi Home 등 RTSP 미지원 소비자급 카메라는 <strong>RTC 모듈(go2rtc 브리지)</strong>로 동일 플랫폼에 통합하여 대규모 감시 장비 접속·운영 비용을 더욱 절감합니다</li>
  <li><strong>DJI 도크 / 드론 공중 시야 접속</strong>: 고정 카메라의 「지면만 보고 광역 커버가 어렵다」는 한계를 넘어, DJI FlightHub 체계의 도크·드론 고공 영상을 플랫폼 통합 영상·AI 판정 루프에 포함합니다. 스트리밍 모듈의 「DJI 라이브 접속」: <strong>FlightHub API로 라이브 시작</strong>과 <strong>수동 라이브 소스</strong> 두 가지 접속 방식을 지원 — API 모드에서 원클릭으로 제조사 라이브 스트림을 수신하고 장치를 자동 등록; 수동 모드는 RTSP / RTMP / HTTP-FLV / HLS 등 라이브 소스를 직접 입력. 접속 후 공중 화면은 GB28181/ONVIF 고정 포인트와 동일 화면으로 공관할 수 있으며, 관리자는 고정 카메라처럼 도크·기체 실황을 조회하고 실시간 AI 분석, 경보 연동, 증거 보관을 추가로 연결할 수 있습니다 — 광역 순찰, 비상 정찰, 주경계 보완 등 고정 포인트로는 닿기 어려운 시나리오를 빠르게 커버하고 「발견—위치 확정—대응」 응답 체인을 크게 단축하여, 스마트 보안을 평면 배치에서 천지일체 협동 감지로 고도화합니다.</li>
  <li><strong>RTC 소비자급 카메라 P2P 브리지</strong>: <strong>Tapo, Tuya, Ring/Nest, Xiaomi Mi Home, Wyze, DoorBird, GoPro, Roborock</strong> 9대 브랜드를 한 번에 — 표준 RTSP 미지원. go2rtc 기반 RTC 모듈이 P2P 브리지와 통합 관리 API 제공. Web 콘솔 「RTC 카메라 접속」브랜드별 폼/OAuth; 브리지 후 소비자급·GB28181/ONVIF 전문 카메라 <strong>동일 화면·AI 작업·경보 연동</strong></li>
  <li><strong>실시간 인터콤 및 PTZ 원격 제어</strong>: 전통적인 감시의 「볼 수만 있고, 관리할 수 없는」 한계를 돌파합니다. 감시 담당자는 실시간 미리보기 화면에서 음성 방송과 PTZ 제어를 동시에 수행할 수 있습니다 — 시스템 전환 없이, 현장 방문 없이 원격 소통, 대피 유도, 위반 행위 제지가 가능하며, 대응을 「현장 파견」에서 「말하면 즉시 도달」로 압축합니다. PTZ 제어로 카메라를 자유롭게 회전·줌·포커스할 수 있어, 돌발 상황 시 사고 지역을 신속히 조준하고 세부 사항을 확대하여 「잘 보고, 정확히 지시하고, 말하면 전달된다」는 일체화된 현장 대응 선순환을 형성합니다. GB28181 및 ONVIF 장치와 완벽 호환, 기존 감시 자산을 활용하고 별도의 인터콤 장비나 서드파티 소프트웨어 없이 배포된 카메라에 즉시 원격 소통 및 유연한 디스패치 기능을 부여하여, 시스템 사일로와 감시 비용을 크게 절감합니다</li>
  <li><strong>POST 맞춤 판정(오케스트레이션 가능 후처리)</strong>: 「검출은 되지만 판단이 어렵다」는 병목을 독립 <strong>POST</strong> 서비스가 업무 판정 계층으로 돌파해, 화면 인식 결과를 운영·추적·통계 가능한 업무 이벤트로 전환합니다. 알고리즘 작업 안에서 규칙 체인을 편성: 기본은 검출 구역 필터 후 경보, 업무 스크립트와 산업 플러그인으로 인원 집계·선 넘기·체류 초과·구역 체류·다중 조건 복합 경보를 구성 — 모델 반복 조정 없이 공사장 안전·단지 보안·교통 통제에 맞춤. 상선 전 샘플 이벤트로 규칙을 시운전하고, 실행 중 규칙 저장은 즉시 반영되어 분석을 멈출 필요 없음. 인식과 판정은 독립 병렬 — 오경보·미경보와 수동 검토 비용을 줄이고 「보이는」 데서 「판단·통제·활용」으로</li>
  <li><strong>다중 센터 노드 × 다중 워커 노드 연합 클러스터</strong>: 지역 간·다중 데이터센터·클라우드-엣지 협업 배포를 위해 플랫폼은 「N개 센터 노드 + N개 워커 노드」 연합 아키텍처를 채택합니다 — 센터 노드가 통합 오케스트레이션을, 워커 노드가 연산·미디어 실행을 담당하며 수평 확장이 가능합니다. 각 센터 노드는 소속 워커 노드를 관리하고, 스트리밍, 오디오·비디오 트랜스코딩, 영상 분석, 모델 추론·학습 등 역량의 원격 배포와 원클릭 배치를 지원합니다. 다중 센터 노드 간 상호 연동·동기화가 가능하며, 클러스터 스윔레인 뷰에서 「센터—워커」 토폴로지와 자원 수위를 직관적으로 표시합니다. 알고리즘 태스크, 자동 라벨링 파이프라인, 스트림 릴레이 등 워크로드는 노드 역할과 GPU 역량에 따라 지능적으로 스케줄링되어, 대량 스트림 접속·고동시성 추론·분산 학습이 동일 클러스터에서 협력 실행됩니다 — 「등록 용이, 스케줄 명확, 확장 유연, 통합 관리」를 실현합니다</li>
  <li><strong>SENTINEL 클러스터 노드 센티널</strong>: 연합 확장과 다중 전산실 연산 풀을 위해 「머신은 들어왔지만 일을 받을 수 있는지 모른다」는 납품 통증을 해결합니다 — 업무 기능별로 각 노드의 준비도와 스케줄 가능 역량을 지속적으로 파악해, 진짜 준비된 머신에만 작업을 배정합니다. 결손 시 환경 보완을 요청할 수 있고, 공인망 없는 현장도 오프라인 등록·확장이 가능하여 클러스터가 「등록 용이, 인식 명확, 배정 정확, 서버 접속 감소」를 실현합니다</li>

  <li><strong>SAM 제로 스타트 자동 라벨링 오케스트레이션 파이프라인</strong>: 라벨링 샘플과 사용 가능한 검출 모델이 없는 콜드 스타트 시나리오를 위해, 플랫폼은 SAM 개방 어휘 분할 기능을 통합하여 원클릭 무인 라벨링 파이프라인을 제공합니다. 전략에 따라 시스템은 카메라 프레임 추출, SAM 텍스트 프롬프트 초기 라벨링, 기준 달성 시 YOLO 미세 조정 학습 자동 트리거, 양산 단계에서 YOLO 고속 추론을 주력으로 하되 누락 검출에 SAM 지능 보완, 주기적 반복 학습 및 데이터셋 자동 패키징·보내기를 자동으로 연결하여 「수집—라벨링—학습—보내기」 전 과정을 완결합니다. 작업 일시정지·재개 및 로컬/클러스터 컴퓨팅 탄력 스케줄링을 지원하며, 시각적 전략 설정과 실행 로그와 함께, 사용자는 제로 샘플·제로 모델에서 출발하여 맞춤형 검출 역량을 빠르게 축적할 수 있습니다 — 「카테고리를 말로 정의하고 모델이 완성되기를 기다리기」가 데이터셋 구축의 기본 경로가 됩니다</li>
  <li><strong>만 노드급 탄력적 컴퓨팅 클러스터 및 수평 확장 풀</strong>: 초대규모 AI·영상 비즈니스를 위해 클라우드-엣지-디바이스 통합 분산 컴퓨팅 기반을 구축하고, 알고리즘 태스크·스트림 릴레이·알고리즘 서비스·모델 학습·추론을 수평 부하 분산과 탄력적 확장 체계로 통합합니다. 신규 서버는 원클릭으로 등록·연동되어 즉시 스케줄 가능한 컴퓨팅 단위가 되며, 스케줄러가 자원 수위와 업무 부하에 따라 작업을 자동 분배·균형 조정합니다. 수백~수만 대 카메라, 단일 머신~만 노드급까지 선형 확장이 가능하며, 재배포나 수동 튜닝 없이 대량 스트림 접속·고동시성 추론·분산 학습이 동일 컴퓨팅 풀에서 협력 실행되어 「확장 가능, 안정 운영, 통합 관리」를 실현합니다</li>
  <li><strong>분산 스토리지 드라이버(연산 + 스토리지 이중 클러스터 분리)</strong>: 노드별 로컬 디렉터리 마운트, 경로 고정, 확장 시마다 설정 변경이 필요했던 기존 방식을 넘어, 플랫폼은 원시 로컬 디렉터리 드라이버 대신 <strong>클러스터 이벤트 구동</strong> 방식을 채택합니다 — Export 준비, 클라이언트 마운트, 주·백 전환, 다중 클러스터 브리지 등 스토리지 상태 변경이 이벤트로 자동 감지·연동되며, 스냅샷·녹화·알람 증거·모델 자산이 분산 NFS 클러스터에 통합 저장되어 업무 계층은 마운트 세부사항을 신경 쓸 필요가 없습니다. 연산과 스토리지는 <strong>이중 클러스터로 분리</strong> — 연산 측은 <strong>C++ RUNTIME</strong> 고속 실행 체인을 전면 채택하고, 스토리지 측은 수평 무한 확장 가능한 NFS 클러스터 풀을 독립 구축하여 연산 확장과 스토리지 확장이 서로 묶이지 않고 각자 수위에 따라 탄력적으로 스케일합니다. 클러스터 스윔레인, 토폴로지 뷰, 다중 클러스터 브리지 동기화를 갖추고, 신규 노드는 원클릭 등록으로 스토리지 도메인에 즉시 합류 — 대량 스트림 접속 환경에서 「연산 가능」과 「저장 가능」이 동시에 성립, 「연산·스토리지 분리, 각자 확장, 이벤트 연동, 통합 관리, 무한 확장」을 실현합니다</li>
  <li><strong>천지도 공간 시각화 및 지도 기반 분석</strong>: 국가 천지도를 연동하여 카메라, 알람, 인·차량 인식 역량을 한 장의 지도에 모았습니다. 감시를 「화면 보기」에서 「전체 보기」로 업그레이드합니다. 스트리밍 미디어와 알람 모듈 모두 「지도 분포」 뷰를 제공하며, 장치 디렉터리 트리와 연동해 구역별로 집중 조회할 수 있어 검문소 배치와 온라인 상태를 한눈에 파악합니다. 지도 클릭, 장소 검색, 좌표 일괄 가져오기를 지원하여 GB 채널, NVR 채널, 직접 연결 카메라를 빠르게 배치할 수 있으며, 모든 영상에 명확한 공간 소속을 부여합니다. 알람 이벤트는 카메라 좌표와 자동 연계되어 지도에 표시되며, 시간·이벤트 유형·작업·업무 태그로 필터링하고 선택하면 스냅샷과 녹화를 바로 확인할 수 있어, 「어디서 발생했는지」에서 신속한 대응으로 이어집니다. 얼굴·번호판 라이브러리 인식과 결합하면 동일 대상의 다중 지점 적중 기록을 공간적 맥락으로 연결할 수 있습니다 — <strong>인물 추적</strong>으로 중점 인물의 출현 경로와 활동 범위를 복원하고, <strong>차량 추적</strong>으로 통과 기록을 연결해 차량 경로와 체류 구역을 빠르게 파악하여, 인·차량 수색, 순찰 배치, 사후 복기에 직관적 단서를 제공합니다. 이동형 장치는 궤적 재생을 지원하여 순찰·이동 경로를 시간축으로 재현합니다. 벡터 지도와 위성 영상을 자유롭게 전환하고 시야를 자동 맞춤하여, 관리자가 지도를 중심으로 이상 징후를 발견하고 목표를 잠금하며 지휘·조정할 수 있습니다</li>
  <li><strong>Qwen / DeepSeek 다중 GPU 배포</strong>: Qwen, DeepSeek 등 대규모 언어 모델을 다중 GPU 병렬 방식으로 배포할 수 있습니다. 클러스터 및 Worker 단위로 GPU 자원을 유연하게 스케줄링하여 모델 인스턴스의 탄력적 확장 및 로드 밸런싱을 실현하고, 고동시성 추론 및 긴 컨텍스트 시나리오에서 안정적인 서비스를 제공합니다</li>
  <li><strong>비전 대규모 모델 지능형 이해</strong>: QwenVL3 비전 대규모 모델을 통합하여 실시간 비디오 프레임에 대한 심층 비전 추론 및 의미론적 이해를 지원하며, 프레임 내용에 대한 지능형 분석 및 장면 이해를 수행할 수 있어 더 풍부한 시각적 인지 능력을 제공하며, 픽셀 수준의 인식에서 의미론적 수준의 이해로의 도약을 실현합니다</li>
  <li><strong>카메라 실시간 영상 AI 분석</strong>: RTSP/RTMP 실시간 스트림에 대해 풀링·디코딩·모델 추론부터 구조화 출력·경보 연동까지 전 과정 분석; 기본으로 <strong>RUNTIME</strong>이 담당(캡처·순찰과 동일 실행기 체계), 밀리초 응답으로 구조화 검출 이벤트를 생성하고 <strong>기본으로 박스 검출 스트림을 푸시</strong>해 근무자가 전환 판정. 시청(원본)과 알고리즘(검출) 체인은 독립; 감지 영역·방어 시간대·얼굴/번호판·후처리 규칙과 연결</li>
  <li><strong>카메라 지능형 순찰</strong>: 카메라 대수는 많지만 인력이 부족한 감시 시나리오를 위해, 플랫폼은 분할 화면 순찰과 장치 디렉터리 일괄 순찰 기능을 제공하여 제한된 동시 연결로 대규모 카메라에 대한 순환식 AI 분석을 수행합니다. 순환·연결 풀·혼합 세 가지 스케줄링 모드를 지원하며, 설정 간격으로 자동 캡처·검출 모델 실행·경보 및 얼굴/번호판 인식 연동이 가능합니다. 혼합 모드에서는 중점 채널을 상시 감시하고 배경 채널은 풀 방식으로 순환하여 중점 배치와 전역 커버를 모두 충족합니다. 순찰 진행 상황을 실시간으로 전송하고 캡처 프레임을 자동 보관하며, 분할 화면 또는 장치 디렉터리에서 수백 대 카메라 순찰 세션을 원클릭으로 시작할 수 있어, 「적은 연결, 넓은 커버, 빠른 발견」으로 기존의 수동 화면 전환 감시를 지능형 자동 순찰로 업그레이드합니다</li>
  <li><strong>클라우드-엣지-디바이스 통합 알고리즘 경보 모니터링 대시보드</strong>: 통일된 클라우드-엣지-디바이스 통합 알고리즘 경보 모니터링 대시보드를 제공하며, 디바이스 상태, 알고리즘 태스크 실행 상황, 경보 이벤트 통계, 비디오 스트림 분석 결과 등 주요 정보를 실시간으로 표시합니다. 다차원 데이터 시각화 표시를 지원하여 클라우드, 엣지, 디바이스 측의 통합 모니터링 및 관리를 실현하며, 의사결정자에게 전역적 관점의 지능형 모니터링 지휘 센터를 제공합니다.</li>
  <li><strong>얼굴 인식 및 얼굴 라이브러리 관리 기능</strong>: 카메라 작업에서 얼굴 인식 기능을 유연하게 활성화할 수 있으며, 얼굴 라이브러리 및 얼굴 특징 관리 체계를 통해 얼굴 샘플/특징의 등록, 조회, 수정, 삭제와 효율적인 검색 기능을 제공합니다. 캡처 프레임에서 고효율 얼굴 비교 및 신원 검색을 지원하고, 매칭 결과, 캡처 이미지, 카메라 위치 정보, 장치 컨텍스트를 완전하게 기록하여 인원 동선 추적, 보안 포렌식, 다차원 통계 분석을 지원합니다.</li>
  <li><strong>번호판 인식 및 번호판 라이브러리 관리 기능</strong>: 모니터링 작업에서 원클릭으로 번호판 인식을 활성화할 수 있습니다. 지나가는 차량 화면에서 번호판 정보를 자동으로 인식하고, 자체 구축 번호판 라이브러리와 실시간으로 대조합니다. 화이트리스트·블랙리스트·업무 태그를 유연하게 관리하고, 규칙에 해당하는 차량이 감지되면 즉시 경보를 연동합니다. 출입구 통행 통제, 중점 차량 감시, 방문 차량과 등록 차량 분류 관리 등의 요구를 지원합니다. 새로 나타난 번호판을 자동 등록하고, 캡처 및 매칭 기록을 완전히 보존하여 사후 차량 조회, 경로 확인, 증거 보관에 활용할 수 있습니다. 인식 과정은 기존 영상 분석과 병렬로 실행되어 모니터링 및 경보 주 흐름의 안정성과 실시간성에 영향을 주지 않습니다</li>
  <li><strong>디바이스 감지 영역 그리기</strong>: 시각적 디바이스 감지 영역 그리기 도구를 제공하며, 디바이스 스냅샷 이미지에서 사각형 및 다각형 감지 영역 그리기를 지원합니다. 영역과 알고리즘 모델 간의 유연한 연관 구성 설정을 지원하며, 영역의 시각적 관리, 편집, 삭제 등의 작업을 지원합니다. 그리기 효율성을 높이기 위한 키보드 단축키를 지원하며, 정밀한 영역 감지 구성을 실현하고 알고리즘 태스크에 대한 정확한 감지 범위 정의를 제공합니다.</li>
  <li><strong>지능형 연동 경보 메커니즘</strong>: 감지 영역, 방어 시간대 및 이벤트 경보 간의 삼중 연동 메커니즘을 지원합니다. 시스템은 감지된 이벤트가 지정된 감지 영역 범위를 동시에 충족하고, 방어 시간대 내에 있으며 경보 이벤트 유형과 일치하는지 지능적으로 판단합니다. 세 가지 조건이 모두 충족될 때만 경보가 트리거되어 정밀한 시공간 조건 필터링을 실현하고, 오탐률을 크게 낮추며 경보 시스템의 정확성과 실용성을 향상시킵니다.</li>
  <li><strong>알람 워크오더 (AI 알람 책임 폐쇄 루프)</strong>: 「AI가 경보를 올렸다」가 실제로 「책임자 배정, 절차 진행, 결과 추적 가능」으로 이어지게 합니다. 경보가 저장되면 <strong>라우팅 규칙</strong>(경보 객체/이벤트/태스크/장치/엣지 노드 조건 조합)에 따라 자동 매칭되어, 조건이 맞으면 즉시 <strong>알람 워크오더</strong>가 생성되고 처리 프로세스가 시작됩니다 — 수동 배정 없이 책임이 바로 사람에게 연결됩니다. 워크오더는 플랫폼 내장 <strong>프로세스 오케스트레이션</strong>(시각적 플로우 디자이너: 승인, 합의 서명, 참조, 조건 분기, 병렬 분기, 타임아웃 알림 등)을 기반으로 실행되며, 승인/거부/반려/위임/이관/추가 서명 등의 조치와 앱 내·모바일 알림(딥링크로 승인 상세 페이지 바로 이동)을 지원합니다. 각 경보의 처리 상태, 현재 담당자, 소요 시간이 전 과정 기록되어 「경보→워크오더→처리→검토」 완전한 폐쇄 루프를 형성합니다. 기존 경보도 수동으로 워크오더를 발급할 수 있어 누락을 방지합니다.</li>
  <li><strong>대규모 카메라 관리</strong>: 수백 대 규모의 카메라 접속을 지원하며, 수집, 라벨링, 학습, 추론, 내보내기, 분석, 경보, 녹화, 저장, 배포 등의 전 과정 서비스를 제공합니다.</li>
  <li><strong>알고리즘 태스크 관리</strong>: 실시간·스냅샷·순찰 유형의 알고리즘 태스크 생성 및 관리를 지원하며, 각 태스크는 프레임 추출기와 정렬기를 유연하게 바인딩하여 정밀한 비디오 프레임 추출 및 결과 정렬을 실현합니다.
    <ul style="margin: 5px 0; padding-left: 20px;">
            <li><strong>실시간 알고리즘 태스크</strong>: RTSP/RTMP 실시간 분석; 기본 백엔드 <code>executor=cpp</code>(<strong>RUNTIME</strong> 기동, 기본 박스 AI 스트림 푸시 + 경보/하트비트), <code>python</code> 호환 경로 선택 가능</li>
      <li><strong>캡처 알고리즘 태스크</strong>: 캡처 이미지 분석; 기본으로도 <code>executor=cpp</code>(RUNTIME SnapScheduler / Cron)</li>
      <li><strong>순찰 알고리즘 태스크</strong>: 다채널 라운드로빈 / 연결 풀; 기본으로도 <code>executor=cpp</code>(RUNTIME PatrolScheduler)</li>
    </ul>
  </li>
  <li><strong>데이터셋 라벨링 및 다중 포맷 데이터셋 관리</strong>: 시각적 이미지 라벨링 작업 공간을 제공하며, 사각형·다각형 등 라벨링 형태와 카테고리 관리, 진행률 추적을 지원합니다. YOLO, COCO, ImageFolder 등 주류 데이터셋 포맷의 유연한 가져오기·내보내기를 전면 지원하고, 클라우드 플랫폼 데이터셋 연동을 통해 클라우드 데이터셋의 원클릭 가져오기 및 동기화 내보내기를 지원하여 데이터 수집, 라벨링, 학습, 배포 추론에 이르는 전 과정을 원활하게 연결합니다.</li>
  <li><strong>멀티 GPU 학습, 체크포인트 이어학습 및 노드 측 배포</strong>: 「GPU는 있는데 쓰지 못하고, 작업은 통제하기 어렵고, 중단되면 성과가 사라지는」 학습 현장의 병목을 뚫고, 멀티 GPU 활용·작업 통제 가능한 스케줄링·노드 측 배포를 체계적으로 연결하여 현장 GPU를 실제로 쓸 수 있게 하고 학습 작업을 정말로 통제할 수 있게 합니다. 플랫폼은 서버의 모든 GPU를 자동 인식·스케줄링하며, 사용자는 학습 페이지에서 필요에 따라 단일/다중 카드를 선택할 수 있어 더 이상 「한 장만 보이는」 제한에 묶이지 않습니다. 일반 데이터셋 형식과 디렉터리 구조를 폭넓게 호환하고 대용량 로컬 데이터셋 업로드를 지원하며, 학습 실패 후에도 원본 데이터를 남겨 빠르게 재시도할 수 있어 데이터 준비와 반복 작업 비용을 크게 줄입니다. 학습 진행 상황이 전 과정에 걸쳐 보이며 작업을 멈추고 이어갈 수 있어, 중단 후 결과 손실이나 「중지를 눌렀는데도 백그라운드에서 계속 도는」 문제를 줄이고, 로컬·원격 스케줄링 실패 시에도 신속히 되돌리며 명확한 피드백을 제공합니다 — 「학습—게시—사용」 루프를 더 원활하고 신뢰성 있게 만듭니다</li>
  <li><strong>스트림 전달</strong>: 알고리즘을 켜지 않고도 카메라 실시간 화면을 시청; 다중 일괄 푸시·NVR 채널 자동 작업 생성이 바로 사용 가능. 기본 <strong>RUNTIME</strong> 고성능 경로로 다중 원본이 더 절약·상영 용이 — 「대시보드를 먼저 채우고, 핵심 채널에 AI」; 특수 환경은 Python/FFmpeg 호환 모드</li>
  <li><strong>GPU 탐지, 부하 기반 할당 및 다중 GPU 협업</strong>: 플랫폼은 GPU 자원을 탐지하고 지능형으로 스케줄링합니다. 사용 가능한 GPU 수를 인식한 뒤 GPU별 실시간 부하에 따라 비디오 인코딩/디코딩과 알고리즘 추론 작업을 다중 GPU에 동적으로 분산·병렬 실행하여 다중 스트림 처리량과 자원 활용도를 높이면서 안정성을 유지하며, 다중 GPU 환경에서 화면 처리와 모델 추론을 조화롭게 운용합니다.</li>
  <li><strong>지능형 전송 프로토콜 및 고신뢰 스트림 수신</strong>: RTSP 등 풀(Pull) 경로에서 시나리오에 맞게 전송 방식을 자동 선택하여 지연과 안정성의 균형을 맞춥니다. 회색 화면, 디코딩 오류 또는 화면 정체가 감지되면 자동으로 재연결 및 링크 복구를 수행하여 장시간 화면 깨짐·정지가 업무에 미치는 영향을 줄입니다.</li>
  <li><strong>시청과 판정 이중 경로</strong>: 「대시보드/분할로 원본 보기」와 「알고리즘으로 결과 보기」를 분리 스케줄 — 근무 측은 선명·원활을 우선; 판정 측은 박스 결과를 독립 출력해 서로 대역을 빼앗지 않음. 동일 카메라는 실황과 분석 화면을 동시에 유지해 교대 전환이 자연스럽고, 확장 시 「잘 보기」와 「충분히 계산」 사이 양자택일을 피할 수 있음</li>
  <li><strong>모델 서비스 클러스터 추론</strong>: 분산형 모델 추론 서비스 클러스터를 지원하여 지능형 부하 분산, 장애 자동 전환 및 고가용성 보장을 실현하며, 추론 처리량과 시스템 안정성을 크게 향상시킵니다.</li>
  <li><strong>방어 시간대 관리</strong>: 완전 방어 모드(All-defense)와 반방어 모드(Semi-defense) 두 가지 방어 전략을 지원하며, 다른 시간대의 방어 규칙을 유연하게 구성하여 정밀한 시간대별 지능형 모니터링 및 경보를 실현합니다.</li>
  <li><strong>OCR 및 음성 인식</strong>: 고정밀 문자 인식과 음성-텍스트 변환 기능을 제공하며, 다중 언어 인식을 지원합니다.</li>
  <li><strong>다중 모달 비전 대형 모델</strong>: 객체 인식, 문자 인식 등 다양한 비전(Vision) 태스크를 지원하며, 강력한 이미지 이해 및 장면 분석 능력을 제공합니다.</li>
  <li><strong>LLM 대형 언어 모델</strong>: RTSP 스트림, 비디오, 이미지, 음성, 텍스트 등 다양한 입력 형식의 지능형 분석 및 이해를 지원하여 다중 모달 콘텐츠 이해를 실현합니다.</li>
  <li><strong>모델 배포 및 버전 관리</strong>: AI 모델의 빠른 배포 및 버전 관리를 지원하여 모델 원클릭 배포, 버전 롤백 및 카나리아 배포를 실현합니다.</li>
  <li><strong>다중 인스턴스 관리</strong>: 여러 모델 인스턴스의 동시 실행 및 리소스 스케줄링을 지원하여 시스템 활용도와 리소스 이용 효율성을 향상시킵니다.</li>
  <li><strong>카메라 캡처</strong>: 카메라 실시간 캡처 기능을 지원하며, 캡처 규칙 및 트리거 조건을 구성하여 지능형 캡처 및 이벤트 기록을 실현합니다.</li>
  <li><strong>캡처 공간 관리</strong>: 캡처 이미지의 저장 공간 관리를 제공하며, 공간 할당량 및 정리 정책을 지원하여 저장 리소스의 합리적 이용을 보장합니다.</li>
  <li><strong>녹화 공간 관리</strong>: 녹화 파일의 저장 공간 관리를 제공하며, 자동 정리 및 아카이빙을 지원하여 저장 리소스의 지능형 관리를 실현합니다.</li>
  <li><strong>캡처 이미지 관리</strong>: 캡처 이미지의 조회, 검색, 다운로드, 삭제 등의 전 생명주기 관리를 지원하여 편리한 이미지 관리 기능을 제공합니다.</li>
  <li><strong>디바이스 디렉토리 관리</strong>: 디바이스 트리 구조 디렉토리 관리를 제공하며, 디바이스 그룹화, 계층 관리 및 권한 제어를 지원하여 디바이스의 체계적 조직화 및 세밀한 관리를 실현합니다.</li>
  <li><strong>경보 녹화</strong>: 경보 이벤트 자동 트리거 녹화 기능을 지원합니다. 이상 이벤트가 감지되면 관련 비디오 클립을 자동으로 녹화하여 완전한 경보 증거 체인을 제공하며, 경보 녹화의 조회, 다운로드 및 관리를 지원합니다.</li>
  <li><strong>경보 이벤트</strong>: 완전한 경보 이벤트 관리 기능을 제공하며, 경보 이벤트의 실시간 푸시, 기록 조회, 통계 분석, 이벤트 처리 및 상태 추적을 지원하여 경보 전 생명주기 관리를 실현합니다.</li>
  <li><strong>녹화 재생</strong>: 기록 녹화의 빠른 검색 및 재생 기능을 지원하며, 타임라인 위치 지정, 배속 재생, 키 프레임 점프 등 편리한 조작을 제공합니다. 다중 비디오 동기 재생을 지원하여 이벤트 복원 및 분석 요구를 충족시킵니다.</li>
  <li><strong>경보 전후 상황 확인 및 갤러리 AI 분석</strong> — 엣지 장치에서 정기 촬영을 시작하면 관제 담당자는 카메라와 시간대별로 경보 전후 사진을 찾아 사람이나 차량의 이동 경로를 확인하고 주요 장면을 증거 자료로 내보낼 수 있습니다. 경보가 누락된 것으로 의심되면 갤러리에서 장치와 시간 범위로 사진을 선별해 AI로 일괄 분석할 수 있어 사진을 한 장씩 확인하는 수고를 덜 수 있습니다.</li>
</ul>

#### 🌐 IoT 기능

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
많은 프로젝트가 IoT를 「디바이스 대장 + 메시지 중계」로 만들고 결과는 이렇습니다: 연결은 되지만 관리되지 않고, 보고는 되지만 밀어내지 못하며, 경보는 되지만 현장을 보지 못하고, 데이터는 있지만 화면으로 펼치지 못하며 공정과 맞지 않습니다. EasyAIoT는 IoT를 <strong>감지—이해—결정—실행</strong> 폐루프의 실행 신경으로 둡니다. 센서와 액추에이터가 「수치」를, 카메라와 AI가 「영상」을 제공하고, 시각화 대형 화면과 SCADA가 「수치」를 지휘 가능한 상황으로, 규칙과 섀도가 둘을 운영 가능한 업무 동작으로 엮어 — 플랫폼이 「보이기만」 하는 것이 아니라 「화면으로 펼치고, 공정을 이해하고, 관리하고, 정확히 제어하며, 확장할 수 있게」 합니다.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>시각화 관리</strong>: 디바이스 측정점, 경보, 업무 지표가 목록과 메시지에만 머물면 리더는 전체를, 근무자는 현장을 보기 어렵고 보고용 PPT를 또 만들어야 합니다 — 데이터 가치가 「수집은 되지만 전시는 안 됨」에 막힙니다. 플랫폼은 시각화 프로젝트, 템플릿 센터, 소재 라이브러리, 데이터 소스, 서비스 배포를 하나의 역량으로 통합: IoT 데이터를 드래그하여 단지 상황, 생산라인 KPI, 장비 운행 등 운영 가능한 대형 화면을 구성, 초안 수정·성숙 후 배포·투입 가능 — IoT를 「백엔드에 데이터」에서 「프론트에 화면」으로 업그레이드, 지휘 판단과 대외 전시에 별도 대형 화면 도구 불필요</li>
  <li><strong>시각화 프로젝트 전 생애주기</strong>: 대형 화면 프로젝트가 개인 PC와 임시 링크에 흩어지면 인수인계가 엉키고 버전이 유실되며 온라인 전환 시 분쟁이 납니다. 플랫폼은 대형 화면 프로젝트의 생성·편집·미리보기·배포·하선을 통합 관리, 테이블/카드 이중 뷰로 손쉽게 파악, 배포/미배포를 한눈에 구분 — 누가 하고, 어디까지 왔는지, 투영 가능한지, 프로젝트 상태를 파악·인수·검수 가능, 「화면 하나 만들기」를 운영 가능한 납품 자산으로</li>
  <li><strong>시각화 템플릿 센터</strong>: 프로젝트마다 빈 캔버스부터 다시 만들면 납품 주기가 설계와 연동에 끌립니다. 성숙한 단지 종합 현황, 공장 상황, 장비 대시보드 등 템플릿을 축적·재사용, 신규 프로젝트에 원클릭 적용 후 미세 조정 — 동류 시나리오에서 처음부터 그리지 않아 PoC와 다프로젝트 복제가 더 빠르고 기준이 통일, 「한 번 할 줄 아는 것」을 「여러 번 납품할 수 있는 것」으로</li>
  <li><strong>시각화 소재·데이터 소스 거버넌스</strong>: 아이콘, 배경, 영상 소재를 프로젝트마다 따로 보관하고 데이터 인터페이스를 화면마다 따로 쓰면 후기에 스타일 충돌, 필드 불일치가 필연입니다. 소재 라이브러리에 재사용 가능한 시각 자산을 중앙 보관, 데이터 소스를 장치·업무 인터페이스에 통합 연결 — 동일 소재 스타일·동일 데이터 기준이 여러 대형 화면에 서비스, 한 곳 수정으로 다수 혜택, 중복 구축·기준 분쟁 감소</li>
  <li><strong>시각화 배포·서비스 배치</strong>: 대형 화면을 만들어도 투입하지 못하면 무의미합니다. 프로젝트 배포 확인 후 서비스 배치와 연계, 지휘 센터·근무실·대외 전시 입구 등 시나리오별 투입, 미리보기와 정식 투입이 동일 프로젝트 — 「편집 상태」에서 「근무 상태」로 명확한 출구, 검수와 일상 근무가 임시 링크·구두 약속에 의존하지 않음</li>
  <li><strong>SCADA 관리</strong>: 산업·빌딩 현장에서 「계기판만 가득, 공정은 이해 못 함」이 가장 두렵습니다 — 전력량계, 밸브, 탱크 액위에 수치는 있지만 근무자는 배관·공정과 맞추지 못하고, 이상은 구두로 도면 대조·경험 추측에 의존. 플랫폼은 Web SCADA 역량 제공, 장치 측정점을 정수장 공정 개요, 생산라인 운행 대시보드, 공장 관망 토폴로지, 배전실 전력 감시 등 공정 화면에 바인딩, 편집·미리보기 동일 입구, 배포 즉시 근무 — 「수치」가 「도면」으로 돌아와 공정 상태가 한눈에, 근무가 표 넘기며 추측에서 공정도 판단·조치로</li>
  <li><strong>SCADA 화면 실시간 감시·제한적 제어</strong>: 순수 목록 모니터링은 「측정점은 보이지만 공정은 안 보임」, 이상 위치 파악이 느리고 교대 인수가 어렵고 현장 교육은 선배에 의존. SCADA 운행 상태는 핵심 측정점을 탱크, 밸브 그룹, 모터, 스위치에 애니메이션, 추세·상태 동시 갱신, 필요 시 화면에서 시작/중지·리셋 등 제한적 조작 — 신입도 도면을 보며 시작, 팀 교대가 동일 화면, 이상이 「측정점 찾기」에서 「공정 보기」로 압축, 공장 현장을 진정으로 근무·인수·확장 가능한 일상 운영에 편입</li>
  <li><strong>제품 모델 관리</strong>: IoT 현장의 가장 큰 비용은 종종 장비 구매가 아니라, 유형을 추가할 때마다 프로필을 다시 짜는 일입니다. 플랫폼은 제품을 동종 디바이스 템플릿으로 사용 — 생성·시작/중지·검색과 테이블/카드 이중 뷰, 적용 시나리오·제조사·모델을 한 번에 구성 — 이후 확장은 제품 템플릿을 그대로 적용해 기기마다 처음부터 채울 필요 없음; 동종 디바이스를 한 번 등록해 다수에 재사용, 「접속 비용」을 선형 증가에서 복제 가능한 자산으로 압착</li>
  <li><strong>다중 유형 제품 모델링</strong>: 직결 단말·엣지 게이트웨이·게이트웨이 하위 디바이스·비디오 장비가 공존할 때 한 경로로 억지로 맞추면 토폴로지가 흔들리고 프로토콜이 틀립니다. 직결·게이트웨이·게이트웨이 하위 디바이스·비디오 네 형태로 제품을 분리 구축 — 엣지 집약·직결 단말·비디오가 각자 경로를 탐 — 토폴로지가 섞이지 않고 프로토콜이 오설정되지 않으며, 규모화 관제를 위한 올바른 제품 골격을 확보</li>
  <li><strong>제품 접속 프로토콜·인증 구성</strong>: 기기마다 프로토콜·인증을 따로 정하는 것은 연동 재작업의 온상입니다. 제품 수준에서 접속 프로토콜(MQTT / TCP / HTTP / Modbus-TCP / Modbus-RTU / OPC UA)·데이터 형식·인증 방식·암복호화 전략을 한 번에 확정하고 하위 디바이스가 동일 규범을 자동 상속 — 연동 시 기기마다 인증·메시지 형식을 다시 약속하지 않음; 접속 규범이 「입소문」에서 「제품급 상속 계약」으로</li>
  <li><strong>Modbus-TCP 산업 이더넷 접속</strong>: 전력량계·PLC·인버터 등 이더넷 측 산업 장치를 위해 플랫폼에 내장 Modbus-TCP 마스터 수집 역량을 제공합니다. 제품/장치에서 접속 파라미터와 측정점을 구성하면 즉시 가동할 수 있으며 — 읽기 값이 장치 섀도·온라인 상태로 자동 유입되고, 쓰기 값·속성 하행이 연결되어 산업 측정점이 IoT 사물 모델, 규칙 엔진, 경보와 동일한 폐루프로 운영됩니다. 별도 수집 소프트웨어를 두지 않아도 됩니다.</li>
  <li><strong>Modbus-RTU 시리얼 현장 접속</strong>: 현장 계측기가 여전히 RS-485 버스에 있을 때 TCP 게이트웨이만 쓰면 접속 비용과 장애점이 배가됩니다. 플랫폼은 Modbus-RTU 시리얼 마스터 수집을 지원하며, 가상·실제 시리얼 시나리오 모두에 적합합니다 — 버스 측 장치도 통합 관리·상하행 제어에 편입되어 「이더넷으로는 들어가기 어렵고, 시리얼은 관리되지 않던」 현장 공백을 보완합니다.</li>
  <li><strong>OPC UA 산업 상호접속</strong>: 현대화된 공정·상위 시스템 상호연동 시나리오를 위해 플랫폼은 OPC UA 클라이언트 접속을 지원하며, 구독/읽기/쓰기 구성을 완료할 수 있습니다 — 복잡한 장치 모델을 플랫폼 사물 모델 속성으로 매핑하고, 상행 수집·하행 쓰기가 기존 장치 섀도, 규칙 체인, 메시지 푸시와 원활히 연결되어 OPC UA 현장 자산이 진정으로 「보고·제어·연동」 가능한 AIoT 운영 체계에 편입됩니다.</li>
  <li><strong>EDGE C# 엣지 수집 런타임</strong>: 공정 현장에 독립 배포 가능한 엣지 수집 모듈 — C# 플러그인형 수집기로 Modbus RTU, Modbus TCP, OPC UA 등 프로토콜을 담당하고, 로컬 스케줄 수집·설정 기반 파싱, DEVICE/<strong>iot-sink</strong> 클라우드 플랫폼과 MQTT 연동. 디바이스 관리의 GATEWAY 역할에 해당(별도 디바이스 페이지 없음): 현장 집약, 클라우드 통합 관리; 게이트웨이/하위 장치 속성 상하행·설정 하행을 포함; 토폴로지와 하위 장치 이벤트/서비스 투과는 아직 진화 중. x86_64 / ARM64 Linux 공업용 PC·엣지 게이트웨이에 패키징 배포 가능 — 「현장에서 정확히 수집, 클라우드에서 확실히 관리」하는 클라우드-엣지 협업 폐루프</li>
  <li><strong>사물 모델 속성 정의</strong>: 대시보드·규칙·경보가 각자 측정점명을 쓰면 나중에는 서로 알아듣지 못합니다. 보고/읽기·쓰기 가능한 측정점을 먼저 확정하고 표준 템플릿·커스텀을 지원, 초안 편집 후 게시 — 대시보드·규칙·경보가 동일 필드를 공유; 「무엇을 볼 수 있는지」에 통일된 의미, 측정점명 제각각의 재작업을 뿌리부터 차단</li>
  <li><strong>사물 모델 서비스 정의</strong>: 원격 시작/중지·리셋을 동작마다 일회성 API로 만들면 제어면이 파편화됩니다. 원격 호출 가능한 서비스와 입·출력 파라미터를 계약으로 작성, 초안 편집 후 게시 — 「원격으로 무엇을 할 수 있는지」는 계약에 따라 파라미터만 채우면 됨; 동작마다 일회성 인터페이스를 쌓지 않고, 제어 능력을 재사용·감사 가능하게</li>
  <li><strong>사물 모델 이벤트 정의</strong>: 디바이스가 보고할 업무 이벤트를 미리 합의하지 않으면 경보 표현이 앞뒤로 충돌합니다. 이벤트 유형을 먼저 약속하고 초안 게시 후 통일 적용 — 이벤트 로그·규칙 트리거가 동일 의미를 공유; 「어떤 일이 발생할 수 있는지」에 통일된 표현, 경보가 제각각이 되지 않음</li>
  <li><strong>사물 모델 게시 통제</strong>: 모델 변경을 온라인 디바이스에 바로 치면 한 번의 오조작으로 전체 단말을 충격할 수 있습니다. 변경은 먼저 초안에 두고 확인·게시 후에야 디바이스 측에 반영 — 변경에 완충이 있어 미검증 변경이 현장 온라인 장비를 바로 치지 않음; 오조작 위험 크게 감소</li>
  <li><strong>프로토콜 스크립트 어댑트</strong>: 현장에서 가장 어려운 것은 표준 MQTT가 아니라 각사 사유 메시지와 「로컬 도구로만 디버그 가능한」 블랙박스입니다. 표준 메시지는 즉시 사용; 사유 프로토콜은 상·하행 인코딩/디코딩을 플랫폼에서 작성, 템플릿·검증·즉시 디버그·저장 후 핫 리로드 — 연동이 「펌웨어 수정·벤더 일정 대기」에서 「스크립트 구성·핫 적용」으로; 이기종 레거시 장비를 펌웨어 수정 없이 통합 사물 모델에 편입</li>
  <li><strong>제품 접속 가이드</strong>: 신규 인력 연동이 현장 전문가의 구두에만 의존하면 납품 리듬이 사람에게 묶입니다. 제품 상세에 연동 파라미터·인증·메시지·인수 설명을 내장해 페이지대로 검증 가능 — 제품 납품 시 표준 연동 매뉴얼 포함; 현장 전문가 구두 의존을 줄이고 PoC·인수 리듬을 더 빠르고 안정적으로</li>
  <li><strong>제품 연동 디바이스 일람</strong>: 운영과 인수는 자주 「이 배치가 실제로 얼마나 커버하는지, 온라인율은 어떤지」로 다툽니다. 제품을 열면 소속 디바이스 목록과 온라인 상태가 보임 — 온라인율·커버리지를 한눈에; 운영·인수가 각자 구간을 맡고 책임 경계가 명확</li>
  <li><strong>디바이스 프로필 관리</strong>: 스프레드시트·채팅·현장 기억에 흩어진 장비는 재고·인계가 통제 불능입니다. CRUD, 제품/식별자/온라인 상태 검색, 테이블·카드 전환 — 흩어진 단말을 검색 가능한 대장으로; 재고·인계·확장이 한 입구로</li>
  <li><strong>온라인·활성화 상태</strong>: 문제 기기가 「전체 디바이스」에 묻히면 근무자는 맹목 검색만 합니다. 목록·상세에 연결·활성화·활성화 시각·마지막 온라인 시각을 바로 표시 — 오프라인·미활성 기기가 우선 부상; 운영 역량을 진짜 이상 장비에 먼저 집중</li>
  <li><strong>제품별 디바이스 등록</strong>: 확장 시 기기마다 프로토콜을 다시 고르고 인증을 다시 채우는 것이 규모화 온라인의 최대 마찰입니다. 생성 시 소속 제품을 바인딩해 프로토콜·시나리오를 함께 상속 — 등록과 동시에 올바른 제품 템플릿 적용; 제품 복제로 확장, 프로토콜·인증 재선택 단계 감소</li>
  <li><strong>산업 수집 접속 구성</strong>: 전력계·센서 측정점을 별도 수집 도구로 또 구성하면 현장이 이중 시스템이 됩니다. 산업 수집형 디바이스 등록 시 호스트·측정점·수집 주기를 함께 구성 — 현장 측정점을 한 번에 등록; 다른 수집 도구로 전환할 필요 없이 산업 수집과 플랫폼 관제를 일체로</li>
  <li><strong>디바이스 기초 정보 프로필</strong>: 교체·책임 추적·대사에서 「이것이 누구인지」를 구두로만 확인하면 책임 사슬이 끊깁니다. 이름·식별자·SN·제품·버전·IP 등 기기당 1건이 축적 — 프로필을 열어 신원 확인; 구두 확인과 현장 찾기를 줄임</li>
  <li><strong>디바이스 접속 가이드</strong>: 현장 연동이 여전히 두꺼운 문서와 전문가 질의에 의존하면 온라인 주기가 늘어납니다. 유형별 추천 명령·연동 파라미터·인증·메시지·인수 설명, 파라미터 변경 후 명령 복사 가능 — 연동이 문서 찾기에서 명령 복사 인수로; 온라인·PoC 리듬이 더 타이트</li>
  <li><strong>실행 상태 실시간 조회</strong>: 근무자가 매번 장비에 로그인하고 원시 메시지를 씹어야 측정점 정상 여부를 판단하면 근무 비용이 치솟습니다. 사물 모델 기준으로 현재 속성 실황을 펼치고 테이블/카드·새로고침 지원 — 장비 로그인·원시 메시지 없이 핵심 측정점의 현재 정상 여부를 한눈에</li>
  <li><strong>센서 부동 데이터 예측</strong>: 핵심 측정점을 사후에만 이력 곡선으로 본다면, 이상은 종종 「이미 경계를 넘은 뒤」에야 보입니다. 플랫폼이 센서 부동 속성의 추세를 예측해 과거 수치를 전망 가능한 궤적으로 전환 — 운영이 「사후에 숫자 보기」에서 「사전 통찰」로 올라가 조치 시간을 확보</li>
  <li><strong>실행 상태 속성 임계값 설정</strong>: 건강 경계가 코드나 구두 약속에만 있으면 기종·시나리오가 바뀔 때마다 재작업입니다. 사물 모델 기준으로 실행 상태 속성의 상·하한 임계값을 설정 — 경계를 정의·재사용·세분화할 수 있어, 장치의 「정상 구간」이 흩어진 경험이 아닌 관리 가능한 자산이 됨</li>
  <li><strong>임계값 알람·임계값 규칙</strong>: 초과를 모르거나 알아도 연동하지 못하면 임계값 설정은 장식에 불과합니다. 측정점 초과 시 자동 알람, 규칙 연동 조치까지 — 「경계를 넘으면 곧 알고, 알면 관리」, 건강 경계를 운영 가능한 폐루프로</li>
  <li><strong>중심 장치 연관 하위 장치 한 화면 장악</strong>: 하위 장치 건강을 기기마다 넘겨 보면 순검과 이상 대응이 늘 반 박자 늦습니다. 중심 장치 관점에서 연관 하위 장치 실행 상태를 한 화면에 — 기기별 전환 없이 현장 순검·이상 위치 파악 효율이 크게 높아져, 장치 측이 「숫자를 보고, 경계를 관리하고, 알람을 내고, 전체를 파악하는」 역량 폐루프를 갖춤</li>
  <li><strong>디바이스 섀도 대조</strong>: 전통 장애 대응의 고통은 「원하던 것」과 「실제」를 구분하지 못하는 것입니다. 보고 상태·기대 상태·차이를 같은 화면에 두고 전체 JSON 보존 — 장애 대응이 추측에서 대조로; 기대와 실황 일치 여부를 한눈에</li>
  <li><strong>속성 기대값 하달</strong>: 파라미터 하나 바꾸려 출장하는 것은 규모화 운영의 전형적 낭비입니다. 쓰기 가능 속성의 기대값을 일괄 수정 후 원클릭 하달, 처리 중/성공/실패 전 과정 추적 — 원격 튜닝에 회신이 있어 파라미터 변경을 위해 출장할 필요 없음; 불필요 출동 감소</li>
  <li><strong>사물 모델 서비스 호출</strong>: 시작/중지·리셋을 내린 뒤 실행 여부를 확인할 수 없으면 조치는 구두 대사에만 의존합니다. 게시된 서비스에 파라미터를 채워 호출하고 명령 회신을 추적 — 동작 하달 후 실행 여부를 확인; 조치 과정이 감사 가능, 「말로 제어했다」에서 「회신 있는 폐루프」로</li>
  <li><strong>오프라인 명령 대기열</strong>: 약한 네트워크나 짧은 오프라인에서 명령이 바로 사라지면 복귀 후 다시 해야 합니다. 일시 오프라인 시 명령을 기대 섀도에 먼저 쓰고, 온라인 후 프로토콜에 따라 자동 가져오기/수신 — 약한 네트워크 지터에도 제어 의도 유지; 복귀 시 보완, 반복 조작 한 번 감소</li>
  <li><strong>하위 디바이스 게이트웨이 프록시 제어</strong>: 엣지 단말이 모두 플랫폼에 직결되어야 하면 접속 복잡도와 인증서 관리 비용이 지수적으로 뜁니다. 하위 디바이스 제어는 소속 게이트웨이를 통해 하달 — 엣지 단말이 플랫폼에 직결되지 않아도 통일 원격 제어; 단말 접속 복잡도 감소, 게이트웨이가 진짜 운영 가능한 집약면이 됨</li>
  <li><strong>연관 카메라</strong>: 센서 경보에 현장이 보이지 않으면 근무자는 「수치만 듣고 추측」합니다. IoT 디바이스가 카탈로그의 카메라를 바인딩해 측정점과 영상 위치를 대응 — 이상 발생 시 어느 영상을 볼지 파악; 「숫자 하나」에서 「화면을 찾을 수 있음」으로</li>
  <li><strong>분할 화면 모니터링·AI 연동</strong>: EasyAIoT가 순수 IoT 대비 갖는 핵심 차이 — 순수 IoT는 「수치는 보이지만 현장은 안 보이고」, 순수 비디오는 「현장은 보이지만 장비를 제어하지 못함」. 기능 호출에서 연관 카메라를 1/4/9 분할 미리보기로 전환하고 AI 분석을 바로 기동 — 파라미터 변경·명령 하달과 동시에 현장 주시; 「수치」와 「영상」을 같은 화면에서 검증·조치, 시스템 전환·누락 감소, AI + IoT 융합 가치를 실제로 구현</li>
  <li><strong>이벤트 로그</strong>: 경보 팝업이 스치고 지나면 사후 복기는 기억과 다툼에만 남습니다. 정보/경고/오류 이벤트를 집약하고 유형·이름·시간으로 필터 — 복기는 원시 이벤트 스트림을 읽음; 「현장에서 무엇이 있었는지」에 근거가 있고 순간 팝업에만 의존하지 않음</li>
  <li><strong>명령 로그</strong>: 연동 장애 대응에서 가장 두려운 것은 양측이 각각 「명령이 내려갔는지, 장비가 수락했는지」를 주장하는 것입니다. 속성 설정·서비스 호출의 처리 중/성공/실패가 전 과정 기록 — 연동·장애 대응이 구두 대사를 끝내고; 명령 체인이 대조·추책 가능</li>
  <li><strong>디바이스 로그</strong>: 펌웨어·업무 이상을 찾으려 장비에 로그인해 로컬 파일을 뒤지면 현장 네트워크·권한에 막힙니다. 디바이스 측 다단계 로그가 클라우드로 모이고 키워드·시간 검색 — 클라우드에서 이상 위치 파악; 장비에 다시 로그인할 필요 없음</li>
  <li><strong>게이트웨이 하위 디바이스 바인딩</strong>: 산업·빌딩에서 「게이트웨이 하나에 수십·수백 하위 디바이스」가 흔하고, 토폴로지가 입소문이면 확장·장애 격리가 통제 불능입니다. 일괄 바인딩/해제 — 누가 누구에 매달렸는지 명확; 확장·게이트웨이 교체·장애 격리 시 책임 경계가 흐려지지 않음</li>
  <li><strong>Topic 기능 목록</strong>: 개발과 통합이 각자 채널 계약을 들고 있으면 연동은 불일치로 재작업됩니다. 디바이스별로 구성·섀도·속성·서비스·이벤트·OTA·시계 동기화 등 상·하행 채널 설명 — 동일 카탈로그로 연동; 채널 계약 불일치 재작업 감소</li>
  <li><strong>OTA 업그레이드 패키지 관리</strong>: 패치·펌웨어를 USB로 기기마다 복사하면 규모화 업그레이드는 거의 불가능합니다. 소프트웨어/펌웨어 패키지 통합 업로드·아카이브, 버전·다운로드·편집·삭제·이중 뷰 — 패치·펌웨어를 한곳에 두고 재사용; 매체 복사 불필요, 펌웨어가 관제 가능한 납품 자산이 됨</li>
  <li><strong>OTA 업그레이드 전략</strong>: 누락 업그레이드는 보안 구멍, 무질서 업그레이드는 호환 위험 — 규모화 운영의 딜레마입니다. 핵심 버전 표시, 강제/비강제 선택 — 긴급 수정은 밀어넣고 일상 버전은 난승하지 않음; 누락·호환 위험 통제</li>
  <li><strong>규칙 체인 관리</strong>: 업무 연동 규칙이 흩어져 중앙에서 켜고 끌 수 없으면 오트리거와 유휴 체인이 늘어납니다. 추가·시작/중지·일괄 삭제, 목록/카드 관리 — 업무 연동 체인을 중앙에서 스위치; 유휴 규칙을 언제든 끄고 오트리거를 한 단 줄임</li>
  <li><strong>규칙 체인 시각화 오케스트레이션</strong>: 현장 업무는 매일 변합니다 — 임계값 조정·연동 추가 — 매번 개발이 하드코딩할 때까지 기다리면 응답은 늘 반 박자 늦습니다. 체인 캔버스에서 데이터 흐름·조건 판단·하류 동작을 의도대로 연결 — 시나리오 변경을 드래그로 착지; 개발 일정 대기 없이 「데이터가 들어온 뒤 무엇을 할지」를 업무 담당자가 구성</li>
  <li><strong>규칙 가져오기/내보내기</strong>: 성숙한 규칙을 가져갈 수 없으면 프로젝트마다 처음부터 다시 씁니다. 가져오기/내보내기 지원 — 환경 간 이전·다프로젝트 재사용을 그대로 가져감; 성숙 규칙이 복제 가능한 납품 자산으로 축적</li>
  <li><strong>메시지 구성</strong>: 알림 채널·계정 변경에 업무 코드를 건드려야 하면 운영이 개발에 막힙니다. 알림 채널과 메시지 기본 설정을 중앙 유지 — 채널·계정 변경은 구성만, 업무 코드는 건드리지 않음</li>
  <li><strong>메시지 템플릿</strong>: 경보 문구를 임시로 짜면 오류가 나고 표현도 통일되지 않습니다. 이메일·SMS·기업 위챗·딩톡·페이슈·Webhook 등 채널별 템플릿 — 문안을 한 번 확정해 다수에 재사용; 경보 문구 통일, 임시 조합 실수 감소</li>
  <li><strong>메시지 푸시</strong>: 아무리 정확한 검출·완전한 이벤트라도 시스템 안에 갇혀 사람이 열어보기를 기다리면 가치는 제로입니다. 채널별 푸시 작업 생성, 테스트 후 정식 시작 — 경보·업무 이벤트가 담당자의 일상 업무 입구로 바로 도착; 시스템 안에 막히지 않음</li>
  <li><strong>푸시 이력</strong>: 발송·도달 기록이 없으면 감사와 최적화는 추측에 의존합니다. 채널별 푸시 기록 회고 — 발송 여부·도달 여부에 근거; 감사와 도달 전략 최적화에 기반 확보</li>
  <li><strong>알림 사용자·그룹</strong>: 핵심 경보를 전원에게 뿌리면 경보 피로가 생기고, 필요한 사람에게 안 가면 누락이 납니다. 알림 사용자·그룹을 유지해 역할/교대별 정밀 도달 — 필요한 사람이 받고, 전원 스팸 피로는 줄어듦; 「감지—판단—알림—조치」가 사람에게까지 진짜 폐루프</li>
  <li><strong>TRANSFORM 다방향 업무 흐름</strong>: 플랫폼 측 경보·장치 이벤트·업무 결과가 EasyAIoT 안에만 머무르면 MES / ERP / CRM / WMS 연동은 여전히 프로젝트별 맞춤 API가 되어 납품 주기와 재작업 비용이 커집니다. TRANSFORM은 「누구에게, 어떤 규칙으로, 필드를 어떻게 맞추고, 전달됐는지」를 구성 가능 능력으로 모읍니다: 목적지·전달 규칙·매핑 템플릿을 한 번 구성해 재사용하고, 전달 과정을 모니터링·회고 — 다자 시스템 연동이 「파트너마다 맞춤 API」에서 「계약으로 연결·궤적으로 인수」로 바뀌어 플랫폼 데이터가 고객의 기존 업무 루프에 실제로 들어갑니다</li>
</ul>

#### 📱 모바일 APP

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>멀티 채널 접근</strong>: 스마트폰, 미니 프로그램, App에서 이용 가능 — 운영·관리가 책상에 묶이지 않고, 현장에서도 즉시 확인·조치</li>
  <li><strong>기능 일치</strong>: PC 관리 콘솔과 동일한 업무 기능, 기기를 바꿔도 제어 끊기지 않음</li>
  <li><strong>디바이스 관리</strong>: 다양한 접속 방식을 통합 관리, 목록·채널 한눈에 파악, 탭 한 번으로 실시간 화면 — 외부 순찰도 상황 파악</li>
  <li><strong>스트림 전달</strong>: 언제든 전달 생성·중지, 노드·채널 상태 파악; 다중 원본을 효율적으로 상영 — 외출 중에도 영상 자원 스케줄링</li>
  <li><strong>알고리즘 작업</strong>: 실시간·스냅샷 작업을 이동 중에도 즉시 시작·중지, 검출 성과 실시간 확인 — 이상 발견을 사무실 복귀까지 미루지 않음</li>
  <li><strong>경보 센터</strong>: 경보 즉시 검색, 캡처·녹화 즉시 확인 — 모바일 근무 중에도 빠른 검증·후속 조치</li>
  <li><strong>모델 관리</strong>: 모델 배포 상태 한눈에 확인, 진행 상황 명확히 파악</li>
  <li><strong>모델 추론</strong>: 현장에서 이미지 업로드 즉시 결과 확인 — PC 복귀 없이 현장 검증·샘플링</li>
  <li><strong>모델 훈련</strong>: 훈련 진행률 실시간 모니터링, 필요 시 원격 일괄 중지 — 불필요한 연산 낭비 방지</li>
  <li><strong>개인 센터</strong>: 계정·테넌트·앱 설정 일원 관리 — 여러 단말에서 편리하게 이용</li>
  <li><strong>원활한 시청</strong>: 실시간 화면·경보 녹화를 모바일에서 끊김 없이 재생 — 저지연·부드러운 근무 경험</li>
  <li><strong>지속 연결</strong>: 로그인 상태 자동 유지, 재로그인 최소화 — 클라우드-엣지-디바이스 지능형 제어를 스마트폰·미니 프로그램까지</li>
</ul>

#### 💻 IDEA 온라인 IDE

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>브라우저에서 바로 개발</strong>: code-server 기반 VS Code 스타일 온라인 IDE, 기본적으로 EasyAIoT 전체 저장소를 clone — 기여자가 로컬 환경을 먼저 구성하지 않아도 코드 수정, 모듈 검증, PR 제출 가능</li>
  <li><strong>독립 포털과 다중 사용자</strong>: 운영 콘솔은 <code>:9300</code>에서 WEB 관리 콘솔과 분리; 1인 1 Docker 워크스페이스; 포트 풀 13338–13437로 동시 접속; 콘솔 플로팅 볼로 포털 원클릭 이동</li>
  <li><strong>6개 언어 도구 체인을 호스트와 정렬</strong>: <strong>JDK 21</strong>, Node 22, Python, Go, CMake/C++, .NET 8 사전 설치 — WEB / DEVICE / AI / RUNTIME / EDGE의 열람·경량 수정·모듈 검증 지원</li>
  <li><strong>AI 공동 창작</strong>: GitHub Copilot 사전 설치(본인 GitHub 계정 로그인, 플랫폼이 키를 보관하지 않음); Copilot 구독이 없으면 OpenAI 호환 API Key를 Continue로 사용; 툴바로 HARNESS AI 어시스턴트를 분할 화면으로 열고, 파일을 끌어 자동 <code>@</code> 하며 수정과 질의를 병행</li>
  <li><strong>로컬 배포</strong>: 워크스페이스 변경 경로로 대상 모듈을 제안하고, 원클릭으로 빌드 후 호스트에서 실행 중인 동일 컨테이너를 교체 — 새로고침으로 검증해 「수정 → 확인」 루프를 단축</li>
  <li><strong>OAuth와 유휴 회수</strong>: Gitee / GitHub 로그인(필수화 가능), 1인 1존 계정 바인딩; 기본 8시간 유휴 시 자동 중지, 하트비트와 IDE 열기가 활성 시간을 갱신해 연산 낭비 방지</li>
  <li><strong>기여 루프</strong>: 개인 fork 연결 → 브랜치 → 코드 수정 → fork로 푸시 → 공식 저장소에 PR</li>
</ul>

### 🔌 LLM 통합 게이트웨이 — 하나의 프로토콜, 모든 주요 LLM 벤더

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
플랫폼은 모든 주요 LLM 벤더를 단일 OpenAI 호환 프로토콜(<code>/v1/chat/completions</code>)로 통합합니다. 동시에 활성화되는 모델은 1개뿐이며, 페이지 내 모든 AI 기능(이미지/영상 이해, 자동 라벨링, 채팅)이 즉시 전환됩니다. 벤더 추가는 코드 변경 없이 템플릿 레지스트리에 한 줄만 추가하면 됩니다. 최초 배포 시 프리셋 템플릿 데이터가 자동 초기화되며(플레이스홀더 키 <code>sk-placeholder-*</code>, 비활성), 편집 화면에서 실제 API 키를 입력하면 활성화할 수 있습니다 — UI가 전체 과정을 안내합니다.
</p>

| 벤더 | 템플릿 키 | 모델 ID (추천 목록) | 비고 |
| :-- | :-- | :-- | :-- |
| DeepSeek | `deepseek` | deepseek-v4-flash, deepseek-v4-pro, deepseek-v4-flash-vision-exp | 1M 컨텍스트, 공식 API |
| 알리바바 클라우드 백련 | `dashscope` | qwen3.8-max, qwen3.7-max/plus/flash, qwen3.6-plus/flash, qwen3.5-plus/flash, qwen3.5-omni-plus/flash, qwen3-vl-plus/flash, qwen-vl-max | OpenAI 호환 모드 엔드포인트 |
| Zhipu GLM | `zhipu` | glm-5.3, glm-5.2, glm-5.1, glm-5-turbo, glm-5, glm-4.7, glm-4.7-flash, glm-4.5-flash, glm-4-plus/flash/air, glm-4v-plus/flash, glm-ocr | v4 엔드포인트 |
| OpenAI | `openai` | gpt-5.6-sol, gpt-5.6, gpt-5.6-sol-pro, gpt-5.6-terra, gpt-5.6-luna, gpt-5.5, gpt-5.4-mini, gpt-4.1-mini | max_completion_tokens 자동 호환 |
| Kimi (Moonshot) | `kimi` | kimi-k2.6, kimi-k2.7-code | K2는 temperature=1 강제 |
| Claude (Anthropic) | `claude` | claude-opus-4-7/4-6/4-5, claude-sonnet-4-6/4-5, claude-haiku-4-5 | 네이티브 Messages API — OpenAI 호환 릴레이/게이트웨이로 연결 |
| Anthropic 호환 | `anthropic` | — | OpenAI 호환 릴레이 엔드포인트 입력 |
| 커스텀 | `custom` | — | 모든 OpenAI 호환 엔드포인트 |

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>프리셋 템플릿 데이터</strong>: 신규 배포 시 6개 템플릿(DeepSeek / 백련 / GLM / OpenAI / Kimi / Claude) 자동 초기화; 플레이스홀더를 실제 키로 교체하기 전까지 활성화·연결 테스트 차단 안내</li>
  <li><strong>다른 서비스 직접 사용</strong>: 활성 모델을 OpenAI 호환 엔드포인트(<code>POST /v1/chat/completions</code>, <code>GET /v1/models</code>)로 노출 — 모든 OpenAI SDK가 Bearer 토큰으로 호출 가능</li>
  <li><strong>호출 복원력</strong>: 순차 파라미터 폴백(temperature → max_completion_tokens), SSE 스트리밍, 벤더별 타임아웃</li>
</ul>

### 🤖 RAG 지식 베이스 및 AI 에이전트

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
통합 LLM 게이트웨이 위에서 플랫폼은 업무 문서를 <strong>답변 가능한 지식 자산</strong>으로 바꾸고 대화형 <strong>AI 에이전트</strong>로 패키징합니다 — 지식 축적부터 검색 기반 답변, 페이지·IDE 내 어시스턴트까지 하나의 파이프라인으로 연결됩니다.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>문서 → 세그먼트 → 지식 세트</strong>: TXT / Markdown / CSV / JSON / LOG 파일(UTF-8, 최대 10MB)을 업로드하면 자동 분할되어 Milvus에 벡터 인덱싱됩니다. 세그먼트는 편집·개별 검색 참여 토글이 가능하며, 여러 문서의 세그먼트를 조합해 재사용 가능한 지식 세트로 만듭니다</li>
  <li><strong>RAG 전문가(에이전트)</strong>: 여러 지식 세트를 결합하고 역할 프롬프트와 환영 메시지를 설정하면 바로 대화합니다 — 답변은 <code>【자료 N】</code>을 인용하고, 자료가 부족하면 지어내지 않으며, 모델에 연결할 수 없으면 검색 전용 모드로 자동 전환됩니다</li>
  <li><strong>하이브리드 검색</strong>: Milvus 벡터 검색과 키워드(BM25 스타일) 점수를 융합합니다. 오프라인 <code>local-hash</code> 임베딩 폴백 덕분에 외부 키 없이도 전체 체인을 시연할 수 있습니다</li>
  <li><strong>AI 어시스턴트</strong>: 업무 페이지의 플로팅 어시스턴트가 즉시 질문·확인을 처리합니다. HARNESS 대화형 어시스턴트는 IDEA 클라우드 IDE에 내장되어 파일 드래그 자동 <code>@</code>·분할 화면 공동 창작을 지원하며, 동일한 <code>easyaiot_*</code> 능력은 MCP + Cursor Skill로 Cursor 등 IDE에 노출됩니다</li>
</ul>

### 🧠 LLM 알림 후처리 (LLM 판단) — "감지"에서 "신뢰"로

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
전통적인 영상 알고리즘은 "본다"는 문제를 해결했지만 "믿을지 말지"는 사람에게 맡겼습니다 — 안전모, 선 넘기, 화염, 수면 감지의 검출 박스가 매일 넘쳐나고, 당직자는 매건 사진을 열어 수동으로 확인해야 하며, 오탐이 진짜 경보를 묻고 진짜 경보는 놓칠까 두렵습니다. EasyAIoT는 <strong>대규모 언어 모델의 의미 이해를 알림 파이프라인에 연결</strong>합니다: 알고리즘 작업에 <strong>LLM 후처리 규칙</strong>을 구성하면, 규칙에 걸린 알림은 자동으로 전용 판단 큐에 들어가고, 멀티모달 대규모 언어 모델이 현장 이미지(또는 짧은 영상)를 하나씩 살펴 <strong>"확인 성립 / 오탐 판정" 결론, 신뢰도, 근거</strong>를 알림에 다시 기록합니다 — 당직은 "이미지를 한 장씩 들여다보는 것"에서 "결론만 보는 것"으로 바뀌고, 잦은 오탐은 알림 밖으로 차단됩니다.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>독립 비동기 판단 큐</strong>: 규칙 매칭 후 Kafka로 전달되어 비동기로 실행되므로 판단이 느리거나 모델이 불안정해도 알림 저장과 알림 전송 체인은 절대 막히지 않습니다. 판단 실패는 로그만 남기고 메인 흐름을 절대 지연시키지 않습니다</li>
  <li><strong>샘플링·속도 제한으로 비용 통제</strong>: 규칙에 걸린 알림은 <strong>샘플링 비율</strong>(예: 10% = 10건 중 1건)에 따라 LLM 큐에 들어가며, <strong>작업별 최소 판단 간격</strong>을 더해 고빈도 이벤트의 중복 호출을 방지합니다. 샘플링에 걸리지 않거나 제한된 알림은 "미샘플링 / 속도 제한 스킵"으로 자동 표시됩니다 — LLM 비용이 알림량에서 분리되어 규모가 커져도 비용을 통제할 수 있습니다</li>
  <li><strong>이미지 / 영상 이중 판단</strong>: 기본은 이미지 판단이며, 짧은 영상 판단으로 전환하고 이벤트 전후 창과 슬라이스 최대 길이를 구성할 수 있습니다. 녹화가 없으면 자동으로 이미지 판단으로 폴백하여 체인이 끊기지 않습니다</li>
  <li><strong>게이트 알림 (2차 판단)</strong>: 오탐에 민감한 작업에서는 <strong>LLM이 이벤트 성립을 확인했을 때만 알림을 보내고, 오탐 판정이면 알림을 바로 억제</strong>합니다 — "알림 폭풍"이 "정밀 알림"으로 줄어들어 당직 휴대폰이 오탐으로 도배되지 않습니다</li>
  <li><strong>실패 전략은 현장에 맞게</strong>: 모델 호출 실패 시 <code>skip</code>(원본 결과 유지) / <code>confirm</code>(알림 통과) / <code>reject</code>(알림 억제) 중 선택 — 누락과 오탐 사이에서 현장 위험 선호도에 따라 정합니다</li>
  <li><strong>에이전트·모델 바인딩 가능</strong>: 판단에 RAG 전문가(지식 베이스 컨텍스트를 담아 답변)를 붙이거나, 전용 대규모 언어 모델을 지정하고 판단 프롬프트를 덮어쓰고 JSON 구조화 출력을 강제할 수 있으며, 통합 LLM 게이트웨이로 원클릭 제공사 전환도 됩니다</li>
  <li><strong>결론 완전한 재기록·표시</strong>: 판단 상태(확인 성립 / 오탐 / 판단 중 / 판단 실패 / 미샘플링 등), 신뢰도, 근거, 구조화 속성이 모두 알림에 다시 기록됩니다. WEB·APP 알림 목록에 상태 태그가 표시되고 "샘플링됨 / 미샘플링 / 각 결론"으로 필터링할 수 있으며, 판단 상세는 이미지·결론·근거·실행 정보를 한 화면에서 볼 수 있습니다</li>
</ul>

### 📦 내장 AI 모델

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
플랫폼은 즉시 사용 가능하며, 보안 모니터링, 산업 현장, 스마트 교통 등 다양한 시나리오를 위한 사전 학습 모델이 내장되어 있습니다. 알고리즘 작업에서 직접 선택하여 빠르게 배포 및 추론할 수 있으며, 처음부터 학습하지 않아도 일반적인 시각 검출 요구를 충족할 수 있습니다.
</p>

| 모델 이름 | 추론 형식 | 기본 모델 | 기능 설명 |
| :-- | :--: | :--: | :-- |
| 안전모 모델 | ONNX | YOLOv8 | 작업자의 안전모 착용 여부 검출 |
| 수면 근무 모델 | PyTorch | YOLOv8 | 근무 중 수면, 이탈 등 이상 행동 식별 |
| 사람 검출 모델 | PyTorch | YOLOv8 | 화면 내 사람 식별 및 위치 파악을 위한 범용 인체 검출 |
| 번호판 모델 | ONNX | YOLOv8 | 차량 번호판 정보 인식 |
| 반사 조끼 모델 | PyTorch | YOLOv8 | 작업자의 반사 조끼 착용 여부 검출 |
| 화염 모델 | PyTorch | YOLOv8 | 개방 화염, 화재 위험 식별 |
| 흡연 모델 | PyTorch | YOLOv8 | 흡연 행동 식별 |
| 통화 모델 | ONNX | YOLOv8 | 통화 및 휴대폰 사용 행동 식별 |
| 도로 침수 모델 | ONNX | YOLOv8 | 도로 침수, 노면 적수 등 이상 상황 식별 |
| 마스크 모델 | ONNX | YOLOv8 | 마스크 올바른 착용 여부 검출 |
| 낙상 검출 모델 | ONNX | YOLOv8 | 낙상 등 이상 자세 식별 |
| 얼굴 검출 모델 | ONNX | YOLOv8 | 화면 내 얼굴 위치 검출, 얼굴 인식 파이프라인 지원 |

### 💡 기술 철학

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
우리는 어떤 프로그래밍 언어도 모든 것을 잘할 수는 없다고 생각합니다. EasyAIoT는 시나리오별로 여섯 가지 프로그래밍 언어를 혼합 사용합니다: Java는 플랫폼 아키텍처, Python은 AI 알고리즘과 모델 변환, C++는 영상 실행, Go는 프로토콜 게이트웨이, TypeScript는 관제 UI, C#은 엣지 산업 수집을 담당 — 클라우드 관리, 알고리즘, 실행, 프로토콜, UI, 현장 수집이 각자 제자리에 있어 완전한 클라우드-엣지-디바이스 기술 폐루프를 이룹니다.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
Java는 안정적이고 신뢰할 수 있는 플랫폼 아키텍처 구축에 능숙하지만, 네트워크 프로그래밍과 AI 개발에는 맞지 않습니다. Python은 네트워크 프로그래밍과 AI 알고리즘에 능숙하지만, 고채널·저지연 프레임 실행에서는 GIL과 프로세스 오버헤드 병목이 있습니다. C++는 고성능 태스크 실행에 능숙하지만, 플랫폼 아키텍처와 알고리즘 오케스트레이션에는 적합하지 않습니다. Go는 고병행 네트워크 프로그래밍과 프로토콜 구현에 능숙하지만, 플랫폼 제어면과 AI 알고리즘에는 적합하지 않습니다. TypeScript는 복잡한 프론트엔드 인터랙션과 타입 안전한 엔지니어링 UI에 능숙하지만, 고성능 백엔드 연산과 AI 추론에는 적합하지 않습니다. C#은 산업 프로토콜 수집과 엣지 런타임 오케스트레이션에 능숙하며, 강타입으로 측정점 매핑·프로토콜 파싱의 신뢰성을 보장하고, <code>async/await</code>로 다중 장치 동시 폴링을 지원하며, .NET 크로스 플랫폼 배포가 x86/ARM 공업 현장에 적합하고, 공정/SCADA 생태계가 성숙해 통합사가 빠르게 온보딩할 수 있지만, 클라우드 플랫폼 핵심 업무와 AI 알고리즘에는 적합하지 않습니다. 여섯 언어가 각자 강점을 살리고 약점을 피합니다 — 구현은 도전적이지만, 사용은 매우 편리합니다.
</p>

![EasyAIoT 기술 아키텍처와 언어별 역할](.image/iframe2.jpg)

<a name="architecture-data-flow"></a>

### 🔄 모듈 데이터 흐름

![모듈 데이터 흐름](.image/iframe3.jpg)

<a name="architecture-labeling"></a>

### 🤖 제로샷 라벨링 기술

SAM3는 대상 단어를 바탕으로 첫 이미지 묶음의 후보 상자나 마스크를 생성합니다. HARNESS는 자연어로 설명한 장면을 시각 모델에 전달해 행동, 관계, 조건에 맞는 후보 상자를 생성합니다. 검수자가 라벨을 수정하고 품질 기준 통과를 확인하면 AI가 YOLO 모델을 학습시켜 데이터셋에 연결할 수 있습니다. 후속 자동 라벨링을 켜면 학습된 모델이 나머지 이미지에 일괄 적용됩니다.

![제로샷 라벨링과 YOLO 후속 작업](.image/iframe4.jpg)

<a name="architecture-model-delivery"></a>

### 📦 멀티칩 모델 배포

AI는 내보내기를 비동기로 처리하고 완료된 칩별 결과물을 원본 모델과 대상별로 등록합니다. 컴파일 환경은 대상별로 독립 배포할 수 있습니다. VIDEO는 알고리즘 작업을 준비할 때 선택한 런타임에 맞는 가중치와 클래스 정보를 가져옵니다.

![멀티칩 모델 배포](.image/easyaiot-model-delivery-architecture.png)

[칩별 런타임과 모델 파일 대응표](.image/easyaiot-runtime-architecture.png)

<a name="architecture-deployment"></a>

### 🏗️ 프로젝트 아키텍처 특징

edge 독립 모드는 단일 호스트에서 영상 수집, 추론, 알람, 재생을 처리합니다. mini는 현장용 경량 플랫폼을 제공합니다. standard와 full에서는 iot-node가 SENTINEL 보고를 바탕으로 연산 노드를 관리하고, VIDEO는 작업에 필요한 런타임과 가중치를 확인합니다. 영상과 캡처는 별도의 공유 NFS에 저장할 수 있습니다.

**GPU 서버로 작업 전송**. 중앙에 `standard` 또는 `full`을 설치하고 서버를 등록한 뒤 SENTINEL이 온라인인지 확인합니다. 서버에 `RUNTIME-NVIDIA`를 설치하고 GPU 및 TensorRT 버전에 맞는 엔진을 준비합니다. 중앙 WEB에서 실시간 C++ 작업을 만들고 **NVIDIA**와 **노드 지정**을 선택한 뒤 런타임과 모델을 확인하고 실행합니다. 자동 스케줄링은 범용 `RUNTIME`을 사용하며 GPU 우선 설정은 노드 선택에 영향을 줍니다. [추론 지표](RUNTIME-NVIDIA/README.md)에서 추론한 프레임 수가 증가하는지 확인합니다.

**독립형 장치의 보고**. 로컬 설정 파일에서 영상 소스와 모델을 지정하고 현장에서 서비스를 관리합니다. `heartbeat_url` (`/video/algorithm/heartbeat/realtime`)에 중앙 VIDEO 주소를 지정하고 `task_id`를 [기존 작업](VIDEO/app/blueprints/algorithm_task.py#L329)의 ID와 일치시킵니다. 모듈에 따라 HTTP 또는 MQTT로 알림을 보내고 필요하면 표시 영상을 SRS에 전송합니다. Rockchip의 MQTT 에이전트는 온도와 부하를 보고하며 작업 하트비트와 별도로 설정합니다. [NVIDIA INI](RUNTIME-NVIDIA/config/config.example.ini)

![클라우드·엣지 배포와 작업 스케줄링](.image/easyaiot-edge-deployment-architecture.png)

<div style="margin: 30px 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white;">

<p style="font-size: 16px; line-height: 1.8; margin: 0; font-weight: 500;">
🌟 진정한 오픈소스는 쉽지 않습니다. 이 프로젝트가 도움이 되셨다면, 떠나시기 전에 별(Star) 하나를 눌러 주세요. 이는 저에게 가장 큰 지지가 될 것입니다!<br>
<small style="font-size: 14px; opacity: 0.9;">(가짜 오픈소스가 횡행하는 이 시대에, 이 프로젝트는 한 이질적인 존재로, 순전히 열정으로 전기를 생산합니다)</small>
</p>

</div>

### 🌍 현지화 지원

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT는 현지화 전략에 적극적으로 대응하며, 현지화 하드웨어와 운영체제를 전면적으로 지원하여 사용자에게 안전하고 제어 가능한 AIoT 솔루션을 제공합니다. 이미 <strong>Kylin (麒麟) / openEuler (欧拉)</strong> 등 국산 OS의 배포와 PANEL 설치 패키지 납품을 지원합니다.</p>

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0;">

<div style="padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🖥️ 서버 측 지원</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>하이곤(Hygon) x86 아키텍처 프로세서와 완벽하게 호환됩니다.</li>
  <li>현지화 서버 하드웨어 플랫폼을 지원합니다.</li>
  <li>대상 성능 최적화 솔루션을 제공합니다.</li>
  <li>기업급 응용의 안정적인 운영을 보장합니다.</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">📱 엣지 측 지원</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>일반 개발 보드도 현장에서 지능형 근무를 바로 담당할 수 있습니다</li>
  <li><strong>EDGE</strong> C# 엣지 수집을 공업용 PC·RS485 현장에 독립 배포 가능</li>
  <li>현장은 경량 배치로, 각 지점마다 무거운 스토리지를 쌓을 필요가 없습니다</li>
  <li>즉시 지능화하여 엣지 가동 주기를 단축합니다</li>
  <li>연산이 지점별로 펼쳐지고, 경보·증거가 자동으로 클라우드에 집약됩니다</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🖱️ 운영체제 지원</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li><strong>Kylin (麒麟) / openEuler (欧拉)</strong>와 호환됩니다.</li>
  <li>팡더(Founder) 등 현지화 Linux 배포판을 지원합니다.</li>
  <li>통신 UOS 등 주류 현지화 운영체제에 적합합니다.</li>
  <li>완전한 현지화 배포 솔루션을 제공합니다.</li>
</ul>
</div>

</div>

## 🎯 적용 시나리오

<img src=".image/适用场景.png" alt="적용 시나리오" style="max-width: 100%; height: auto; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">

## 🧩 프로젝트 구조

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT는 WEB, APP, DEVICE, EDGE, SENTINEL, VIDEO, RTC, AI, MODEL-CONVERTER, RUNTIME, POST, VISUALIZE, TWIN, TRANSFORM, PANEL, IDEA, HARNESS, SITE, TERMINAL 등 핵심 모듈로 구성되며, COMPILE 다중 플랫폼 패키징·납품 능력을 함께 제공합니다:
</p>

<table style="width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 14px;">
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50; width: 20%;">모듈</td>
<td style="padding: 15px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50;">설명</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>SITE 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>공식 가치 진입점</strong>: 방문자·통합사·최종 고객을 위한 독립 공식 웹사이트 — 클라우드-엣지-디바이스 통합 가치를 명확히 설명한 뒤 다운로드와 배포로 안내</li>
    <li><strong>인지 경로 단축</strong>: 제품 특성, 4단계 하드웨어 선택, 설치 패키지, 문서를 한 사이트에서 제공 — 저장소 검색·문의·패키지 찾기 비용 감소</li>
    <li><strong>선택 의사결정 지원</strong>: edge / mini / standard / full로 경량 단기기, 엣지 박스, AI 일체형 카메라, 풀스택 일체기 시나리오를 제시해 현장에서 한 번에 맞는 등급을 선택</li>
    <li><strong>관심에서 설치까지</strong>: 공식 사이트, 데모, 오픈소스 저장소, Releases가 하나의 흐름을 형성 — 이해 → 체험 → 다운로드 → 설치</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>WEB 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>통합 관리 UI</strong>: 프론트엔드 관리 인터페이스, 일관된 사용자 경험</li>
    <li><strong>다중 프로토콜 온보딩</strong>: IPC / NVR / GB28181 / RTC; ONVIF, 교차 서브넷 스캔, RTSP, DJI 라이브, 소비자급 P2P</li>
    <li><strong>RTC 플랫폼 접속</strong>: 「RTC 카메라 접속」<strong>Tapo / Tuya / Ring / Nest / Xiaomi / Wyze / DoorBird / GoPro / Roborock</strong> 브랜드별 동적 폼; OAuth는 go2rtc WebUI 바인딩</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>APP 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>멀티 채널 접근</strong>: 한 번 구축, 여러 단말 — 스마트폰, 미니 프로그램, App</li>
    <li><strong>기능 일치</strong>: PC 관리 콘솔과 동일한 업무 기능, 멀티 테넌트 전환 지원</li>
    <li><strong>디바이스 관리</strong>: 직접 연결 카메라, GB28181, NVR, RTC 소비자급 카메라 등 통합 관리, 온라인 상태·채널 탐색, 상세에서 원터치 실시간 미리보기</li>
    <li><strong>스트림 전달</strong>: 작업 생성·시작/중지, 노드 상태와 다중 화면 조회; 현장에 따라 고성능/호환 모드 전환</li>
    <li><strong>알고리즘 작업</strong>: 실시간/스냅샷 알고리즘 작업 목록, 시작/중지 제어 및 검출/프레임 통계</li>
    <li><strong>경보 센터</strong>: 경보 이벤트 검색, 스냅샷 미리보기, 경보 녹화 VOD 재생</li>
    <li><strong>모델 & AI</strong>: 모델 목록 및 배포 상태, 모바일 이미지 추론 워크벤치, 훈련 작업 진행률 모니터링 및 중지</li>
    <li><strong>개인 센터</strong>: 개인 프로필, 계정 보안, FAQ, 피드백 및 앱 설정</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>ANDROID / IOS / HARMONYOS 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>하나의 프런트엔드, 세 개의 네이티브 셸</strong>: APP의 uni-app 페이지를 Android(DCloud 오프라인 런타임 + Gradle → APK), iOS(WKWebView 셸 + xcodebuild → .app / .ipa), HarmonyOS(ArkWeb 셸 + hvigor → HAP) 설치형 앱으로 패키징 — 주류 휴대폰 OS에서 동일한 업무 로직</li>
    <li><strong>원클릭 패키징</strong>: <code>make-apk.sh</code> / <code>make-ipa.sh</code> / <code>make-hap.sh</code>가 버전 일치 검증 포함; prod / test / dev 환경이 각각 독립 산출물 생성</li>
    <li><strong>통합 관리</strong>: <code>.scripts/docker/mobile.sh</code>가 status / build / bump / artifacts / clean 담당; <code>bump</code>가 다섯 곳의 버전 번호를 한 번에 정렬하며, 버전이 일치하지 않으면 패키징을 거부합니다</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>DEVICE 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>디바이스 관리</strong>: 디바이스 등록, 인증, 상태 모니터링, 생명주기 관리</li>
    <li><strong>제품 관리</strong>: 제품 정의, 사물 모델 관리, 제품 구성</li>
    <li><strong>프로토콜 지원</strong>: MQTT, TCP, HTTP, Modbus-TCP, Modbus-RTU, OPC UA 등 다양한 IoT·산업 프로토콜</li>
    <li><strong>디바이스 인증</strong>: 디바이스 동적 등록, 신원 인증, 안전한 접속</li>
    <li><strong>규칙 엔진</strong>: 데이터 흐름 규칙, 메시지 라우팅, 데이터 변환</li>
    <li><strong>데이터 수집</strong>: 디바이스 데이터 수집, 저장, 조회 및 분석</li>
    <li><strong>노드 오케스트레이션</strong>: 컴퓨트/미디어 노드 통합 관리, 연결 검사, 워크로드 스케줄링 및 미디어 노드 풀 할당</li>
    <li><strong>시각화 백엔드</strong>: 대형 화면/SCADA 프로젝트, 템플릿, 소재, 데이터 소스, 서비스 배포를 통합 관리하며, 시각화 편집기와 Web SCADA에 엔지니어링 메타데이터·배포 역량 제공</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>EDGE 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>왜 C#인가</strong>: 강타입 측정점 매핑, 비동기 다중 장치 동시 폴링, 7×24 장기 상주 안정성, Linux x86/ARM 크로스 플랫폼 자체 포함 배포 — 공정 생태계 성숙, 통합사 빠른 온보딩</li>
    <li><strong>C# 엣지 수집 런타임</strong>: 독립 배포 가능한 엣지 측 수집 서비스 — 플러그인형 수집기 + 로컬 스케줄링 + 설정 기반 파싱</li>
    <li><strong>다중 프로토콜 수집기</strong>: 내장 Modbus RTU(RS485/시리얼), Modbus TCP, OPC UA 수집기; 작업별 <code>ICollector</code> 플러그인 확장</li>
    <li><strong>MQTT 클라우드-엣지 연동</strong>: 디바이스 관리 GATEWAY로 접속 — 속성 보고, 하위 장치 속성 대리 보고, 클라우드 설정 하행(<code>config/downstream/push</code>)·속성 쓰기 — DEVICE/<strong>iot-sink</strong> 연동; 동일한 디바이스 관리에 표시, 클라우드 산업 폴링(플랫폼이 현장 장치에 직접 접근)과 상호 보완 — EDGE는 OT 격리·RS-485 현장에 적합</li>
    <li><strong>설정 이중 채널</strong>: 로컬 <code>device-jobs.json</code>과 클라우드 MQTT 설정 푸시 모두 수집 작업을 구동</li>
    <li><strong>Linux 패키징</strong>: <code>pack_linux.sh</code>로 x86_64 / ARM64 독립 배포 패키지 생성 — 공업용 PC·엣지 게이트웨이용</li>
    <li><strong>연동 바로 사용</strong>: 내장 E2E Demo로 수집 → MQTT 업링크 → 클라우드 저장 검증; 클라우드 플랫폼 연동 지원</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>SENTINEL 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>업무 준비도 센티널</strong>: 스케줄 가능한 각 노드를 따라가며, 선택한 업무를 실제로 받을 수 있는지 지속적으로 확인</li>
    <li><strong>등록 즉시 모니터링</strong>: 편입 후 자동 점검 시작 — 확장 당일 준비도 인수 가능</li>
    <li><strong>스케줄 가능 역량 집약</strong>: 「이 노드가 해당 업무를 돌릴 수 있는가」를 콘솔에 모아 실제 역량으로 배정</li>
    <li><strong>결손 자가 보완</strong>: 기대 환경 결손 시 플랫폼에 보완 요청 — 현장 설치 감소</li>
    <li><strong>단절망 친화 확장</strong>: 공인망 없는 현장도 오프라인 등록·환경 동기화</li>
    <li><strong>납품 언어 통일</strong>: 컴포넌트 상태와 스케줄 가능 기능을 한 화면에서 — 인수·장애 대응 시 추측 감소</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>VIDEO 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>스트리밍 미디어 처리</strong>: RTSP/RTMP 스트림 실시간 처리 및 전송 지원</li>
    <li><strong>다중 프로토콜 카메라 접속</strong>: GB28181, ONVIF, NVR 일괄 스캔, DJI FlightHub 라이브, RTC 소비자급 카메라 통합 관리</li>
    <li><strong>RTC 연동 API</strong>: <code>/register/device/rtc-live</code> 원클릭 go2rtc 스트림 등록·장치 등록; 삭제 시 RTC 스트림 자동 정리</li>
    <li><strong>알고리즘 태스크 관리</strong>: 실시간 / 스냅샷 / 순찰 지원; 기본 고성능 실행 경로로 박스 판정 화면 출력, 현장별로 호환 모드 전환 가능</li>
    <li><strong>스트림 전달 오케스트레이션</strong>: 다중 원본 일괄 상영은 기본 고성능; 특수 환경은 호환 모드; 작업 시작/중지·정책 변경 자동 추종으로 수동 재작업 감소</li>
    <li><strong>프레임 추출기 및 정렬기</strong>: 유연한 프레임 추출 전략과 결과 정렬 메커니즘을 지원하며, 각 알고리즘 태스크는 독립적인 프레임 추출기와 정렬기에 바인딩할 수 있습니다</li>
    <li><strong>방범 시간대</strong>: 전체 방범 모드 및 반방범 모드의 시간대별 구성 지원</li>
    <li><strong>오케스트레이션과 실행 분담</strong>: VIDEO는 장치 오케스트레이션·원본 미리보기·경보 아카이브·시작/중지; 무거운 일은 <strong>RUNTIME</strong>(추론·고성능 전달) — 「관리」와 「속도」를 분리해 채널·지연이 Python 오케스트레이션에 끌려가지 않음</li>
    <li><strong>POST 판정 연계</strong>: 알고리즘 작업에 후처리 규칙을 구성해 검출 결과가 맞춤 판정 후 표준 경보로 진입 — 규칙 변경에 분석 중단 불필요</li>
    <li><strong>인수 미리보기</strong>: 원본과 판정 화면을 나란히 대조해 현장 지연·표기 품질을 빠르게 확인</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>RTC 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>go2rtc</strong>: <a href="https://github.com/AlexxIT/go2rtc">go2rtc</a> 소스 기반; install 스크립트로 vendor pull</li>
    <li><strong>9대 브랜드 P2P 브리지</strong>: Tapo, Tuya, Ring, Nest, Xiaomi, Wyze, DoorBird, GoPro, Roborock</li>
    <li><strong>통합 관리 API</strong>: 플랫폼 레지스트리, 스트림 URL 빌더, go2rtc REST 프록시; 포트 6100 / 1984 / 8554</li>
    <li><strong>VIDEO 전체 파이프라인</strong>: P2P → RTSP → SRS → Web + AI</li>
    <li><strong>Docker 올인원</strong>: go2rtc + Python 관리 서비스; P2P LAN용 host network</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>AI 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>지능형 분석</strong>: 비디오 분석 및 AI 알고리즘 실행을 담당합니다.</li>
    <li><strong>모델 서비스 클러스터</strong>: 분산형 모델 추론 서비스를 지원하여 부하 분산 및 고가용성을 실현합니다.</li>
    <li><strong>실시간 추론</strong>: 밀리초 단위 응답의 실시간 지능형 분석 능력을 제공합니다.</li>
    <li><strong>모델 관리</strong>: 모델 배포, 버전 관리 및 다중 인스턴스 스케줄링을 지원합니다.</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>MODEL-CONVERTER 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  AI는 내보내기 대상에 맞는 독립 툴체인을 호출합니다. RK3588, D-Robotics RDK X5 (Sunrise 5), BM1684, BM1688, Ascend 310B, 310P1, Atlas 300V 및 Atlas 300I DUO, HiSilicon Hi3519DV500/Hi3516DV500, NVIDIA, OpenVINO를 지원합니다. VIDEO는 칩 런타임에 맞는 등록된 가중치를 선택합니다.
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>RUNTIME 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
    <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>고성능 네이티브 실행</strong>: 단일 바이너리가 풀링·디코딩·ONNX 추론·경보/하트비트 콜백·박스 푸시를 관통; 기본 <code>executor=cpp</code> — Python 경로 대비 박스당 채널↑·지연↓·자원↓</li>
    <li><strong>네 가지 현장 형태</strong>: 실시간 감시, 예약 스냅샷, 순환 순찰, 원본 전용 전달 — 업무에 맞게 선택해 「화면만 볼 때」도 풀 AI 비용을 내지 않음</li>
    <li><strong>원본+판정 이중 화면</strong>: 실시간 태스크는 기본으로 박스 검출 스트림을 출력하고 VIDEO 원본 미리보기와 분리 — 서로 대역을 뺏지 않음</li>
    <li><strong>다중 원본 절약 상영</strong>: 스트림 전달 기본 경로가 고성능이라 NVR 다중 채널에서 「다수 원본 시청, 소수 AI」가 성립</li>
    <li><strong>경보·상태 센터 회신</strong>: 분석·전달 과정의 경보·상태가 VIDEO로 집약되어 저장·통지; 노드 로컬에 업무 데이터를 쌓지 않음</li>
    <li><strong>과부하 시 실시간 우선</strong>: 연산이 빠듯할 때 현재 화면과 경보 신선도를 우선 — 「바쁠수록 지연, 지연일수록 누락」을 피함</li>
    <li><strong>가속 우선, 실패 시 지속</strong>: 가속 카드가 있으면 우선 사용, 없으면 자동 폴백해 계속 실행 — 태스크가 중단되지 않음</li>
    <li><strong>원클릭 배포</strong>: WEB 「업무 런타임 배포」 또는 설치 스크립트 일괄 배포; 센터 VIDEO 설치 시 로컬 실행기 자동 마운트</li>
    <li><strong>이벤트면 MQTT</strong>: 경보/스냅샷/후처리는 EMQX 알고리즘 버스로 전송, <strong>iot-sink</strong>가 저장·아카이브·알림 enrichment</li>
    <li><strong>관리면 HTTP 하트비트</strong>: 태스크 생존은 VIDEO로 보고, 기동/중지와 태스크 테이블은 VIDEO가 관리</li>
    <li><strong>NFS 미디어 루트</strong>: 경보 이미지·SRS 녹화는 <strong>NFS 공유 미디어 루트</strong>에 기록(<code>EASYAIOT_MEDIA_ROOT</code>, 기본 <code>/mnt/easyaiot-media</code>; sudo 없으면 <code>$HOME/easyaiot/media</code>로 fallback); MQTT는 경로만 전달, <strong>iot-sink</strong>가 디스크를 읽어 RustFS에 아카이브</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>POST 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>맞춤 판정</strong>: 객체 검출 위에서 독립 업무 판단 — 「목표를 박스」에서 「경보할지·어떤 기준으로」로</li>
    <li><strong>작업별 규칙</strong>: 구역 필터·통과·업무 스크립트·산업 플러그인을 규칙 체인으로 편성</li>
    <li><strong>오경보 감소·인수 가능</strong>: 구역 밖 폭주 없음; 상선 전 규칙 시운전</li>
    <li><strong>기준 변경해도 분석 유지</strong>: 실행 중 규칙 저장이 즉시 반영</li>
    <li><strong>인식·판정 분리</strong>: 화면 분석은 계속, 업무 로직은 확장; 산업 능력 플러그형</li>
    <li><strong>내장 플러그인</strong>: <code>line_cross</code> 선 넘기, <code>region_enter_exit</code> 구역 진입/이탈, <code>dwell_timer</code> 체류 초과, <code>headcount_gate</code> 인원 임계값 — 알고리즘 작업 「후처리 규칙」에서 바로 선택, 등록 불필요; 선 넘기/진입·이탈/체류는 목표 추적(<code>track_id</code>) 필요</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>VISUALIZE 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>드래그식 대형 화면 편집기</strong>: 고성능 로우코드 시각화 편집기, 캔버스 편집·미리보기에 집중</li>
    <li><strong>WEB 일체 연동</strong>: 프로젝트 생성, 템플릿, 소재, 데이터 소스, 배포·투입은 관리 백엔드 「시각화」 메뉴에서 완료; 「편집기 열기」 클릭 시 캔버스로 바로 진입</li>
    <li><strong>대형 화면 납품 역량</strong>: 차트, 지표, 레이아웃 드래그 구성, 컴포넌트가 플랫폼 데이터 소스·IoT 측정점에 연결, 단지 상황, 생산라인 KPI, 장비 운영, 에너지·소비 등 지휘 대형 화면 빠른 완성</li>
    <li><strong>SCADA와 역할 분담 명확</strong>: 지휘 대형 화면은 본 모듈에서 편집; 공정 SCADA는 Web SCADA 역량; 엔지니어링 메타데이터는 DEVICE 측 시각화 백엔드에서 통합 관리</li>
    <li><strong>배포 형태</strong>: APP와 동일하게 full 완전판 역량, mini / standard는 현장 하드웨어에 따라 생략 가능, 엣지 경량 배포 용량 감소</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>TWIN 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;"><ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>다산업 디지털 트윈</strong>: 산업단지, 스마트 캠퍼스, 스마트 항만, 넷제로 에너지 기지용 Three.js 3D 장면 4종을 기본 제공</li>
    <li><strong>3D 탐색과 공간 위치</strong>: 회전, 확대/축소, 프리셋 뷰의 부드러운 전환과 장비 상태·실시간 경보 연동 표시</li>
    <li><strong>건물·층 운영</strong>: 건물 집중, 층 전환, 해당 층 장비 분리 표시와 장비·온라인·경보·미연결 수량 집계</li>
    <li><strong>장비·데이터 바인딩</strong>: 편집 모드에서 3D 객체를 센서, 카메라, PLC / 엣지 게이트웨이와 MQTT, Modbus TCP, OPC UA, GB28181, ONVIF로 연결</li>
    <li><strong>교체 가능한 모델과 데이터 계층</strong>: 현재 MVP는 프로시저럴 장면과 시뮬레이션 데이터를 사용하며, 안정적인 장비 ID 매핑으로 Blender / GLB 자산과 EasyAIoT API, MQTT over WebSocket, 백엔드 WebSocket으로 교체 가능</li>
  </ul></td>
</tr><tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>TRANSFORM 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>다방향 업무 흐름</strong>: 플랫폼 측 경보·장치 이벤트·업무 결과를 계약에 따라 MES / ERP / CRM / WMS 등 외부 시스템으로 전달해 「플랫폼에 데이터 있음 → 업무 시스템이 쓸 수 있음」의 마지막 구간을 연결</li>
    <li><strong>구성 가능 연동</strong>: 데이터 목적지·전달 규칙·필드 매핑을 한 번 구성해 재사용 — 「고객 시스템마다 맞춤 API」 비용을 줄임</li>
    <li><strong>검증 가능한 전달</strong>: 런타임 클러스터와 전달 궤적을 모니터링·회고 가능 — 「전달됐는지, 어디서 막혔는지」를 인수·연동에서 답할 수 있음</li>
    <li><strong>수평 확장</strong>: 트래픽 증가 시 업무 계약에 맞춰 소비·전달 능력을 확장 — 다수 라인·공장·시스템 병렬 연동 지원</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>PANEL 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>납품·당직 진입점</strong>: 업무 콘솔과 독립: 도착 당일 설치·인수·당직 — 인수 주기 단축, 상주·원격 지원 비용 절감</li>
    <li><strong>당일 폐쇄 루프</strong>: UI로 등급별 설치, 진행·결과를 현장에서 확인 — 업무 콘솔 준비 전에도 장비를 올리고 넘겨줄 수 있음</li>
    <li><strong>자체 장애 대응</strong>: 컨테이너 건강·자원 수위·작업 로그·이미지 준비도가 한눈에 — 흔한 기동/정지·pull·캐시 정리를 개발자 명령 없이 처리</li>
    <li><strong>다수 현장 재사용</strong>: 동일 진입점이 다수 일체형·다수 기기를 관통 — PoC와 양산 납품 기준 일치</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>IDEA 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>커뮤니티 온라인 IDE</strong>: 브라우저에서 VS Code 스타일 워크스페이스를 열고 기본적으로 전체 저장소를 clone; 1인 1 Docker 존, 로컬 배포와 유휴 회수 지원 — 오픈소스 기여를 「먼저 환경 구성」에서 「열면 바로 수정」으로</li>
    <li><strong>분할 화면 AI 어시스턴트</strong>: 툴바로 오른쪽 HARNESS 열기, 드래그 자동 <code>@</code>; <code>?file=&harness=1</code> 딥링크</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>HARNESS 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>대화형 어시스턴트</strong>: 상태·아키텍처·문제 파악 — 장애 대응과 PoC 단축, 벤더 의존 감소</li>
    <li><strong>페이지 내 플로팅 서랍</strong>: 업무 페이지 이탈 없이 대화; <code>mini / standard / full</code> 기본 포함</li>
    <li><strong>IDEA 분할 화면 연동</strong>: 에디터 오른쪽에 어시스턴트; 드래그-<code>@</code>, 딥링크, 양방향 점프</li>
    <li><strong>MCP / Skill</strong>: 콘솔과 IDE가 플랫폼 시맨틱 공유, Skill 프로젝트 간 재사용</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>TERMINAL 모듈</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>올인원 터미널(終端 / Terminal)</strong>: 오픈소스 <code>uniTerm</code>을 통합·개명. SSH / Telnet / Mosh 원격 터미널과 로컬·시리얼 터미널, 비밀번호 / 키 인증, SSH 터널 포트 포워딩 지원</li>
    <li><strong>다중 프로토콜 원격 운영</strong>: SFTP / SCP / FTP / SMB / WebDAV / S3 파일 전송(투 페인 탐색과 <code>rz</code>/<code>sz</code>), RDP / VNC / SPICE / X11 원격 데스크톱, MySQL / PostgreSQL / Oracle / SQL Server / Redis / MongoDB 등 데이터베이스 클라이언트</li>
    <li><strong>컨테이너 · 모니터링</strong>: Kubernetes / Docker / Podman / nerdctl 컨테이너 접속, 서버 CPU / 메모리 / 디스크 / 네트워크 / 프로세스 실시간 모니터링</li>
    <li><strong>크로스플랫폼 데스크톱 납품</strong>: Wails v3(Go + Vue 3) 기반. Windows / macOS / Linux 산출물 제공, <code>server</code> 모드 순수 HTTP 서버 실행도 가능</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>COMPILE 패키징</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>다중 플랫폼 산출물</strong>: PANEL 등 능력을 Ubuntu / Debian, CentOS / RHEL <strong>7–9</strong>(x86 + <strong>CentOS ARM</strong>, el7/el8/el9 패키지), Windows, macOS 및 ARM / <strong>Kylin (麒麟) / openEuler (欧拉)</strong> 대상 설치 패키지·실행 파일로 제작 — 현장에서 소스 컴파일 없이 고객 설치 가능</li>
    <li><strong>납품 경로 단축</strong>: 통합사가 대상 환경에 맞는 패키지로 배포·업그레이드 — 설치·기동/정지·제거 경로를 통일해 OS 간 납품 편차 감소</li>
    <li><strong>PANEL과 연계</strong>: 패키지 산출물이 곧 현장 운영 진입점으로 이어져 「패키징」과 「도착 후 설치·당직」을 한 납품 사슬로 연결</li>
  </ul>
</td>
</tr>
</table>

## 🖥️ 크로스 플랫폼 배포 장점

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT는 Linux, Mac, Windows 세 가지 주류 운영체제에서의 배포를 지원하여 다양한 환경의 사용자에게 유연하고 편리한 배포 솔루션을 제공합니다; <strong>COMPILE</strong>로 대상 OS별 설치 패키지·실행 파일을 만들고, <strong>PANEL</strong>로 현장 설치와 일상 당직을 완료합니다:
</p>

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0;">

<div style="padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🐧 Linux 배포 장점</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>프로덕션 환경에 적합하며, 안정적이고 신뢰할 수 있으며 리소스 점유율이 낮습니다.</li>
  <li>Docker 컨테이너화 배포를 지원하여 모든 서비스를 원클릭으로 시작할 수 있습니다.</li>
  <li>서버, 엣지 컴퓨팅 디바이스 (예: RK3588 등 ARM 아키텍처 디바이스)에 완벽하게 적합합니다.</li>
  <li>완전한 자동화 설치 스크립트를 제공하여 배포 프로세스를 단순화합니다.</li>
  <li>Ubuntu, CentOS/RHEL <strong>7–9</strong>(<strong>CentOS ARM</strong> 포함), <strong>Kylin (麒麟) / openEuler (欧拉)</strong> 등 주류 서버 배포판을 지원합니다.</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🍎 Mac 배포 장점</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>개발 및 테스트 환경에 적합하며, macOS 시스템과 깊이 통합됩니다.</li>
  <li>로컬 개발 및 디버깅을 지원하여 기능을 빠르게 검증할 수 있습니다.</li>
  <li>편리한 설치 스크립트를 제공하며, Homebrew 등의 패키지 관리자를 지원합니다.</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🪟 Windows 배포 장점</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Windows 서버 환경에 적합하여 학습 비용을 낮춥니다.</li>
  <li>PowerShell 자동화 스크립트를 지원하여 배포 작업을 단순화합니다.</li>
  <li>Windows Server 및 데스크톱 Windows 시스템과 호환됩니다.</li>
  <li>그래픽 설치 마법사를 제공하여 사용자 친화적입니다.</li>
</ul>
</div>

</div>


<p style="font-size: 14px; line-height: 1.8; color: #2c3e50; font-weight: 500; margin: 20px 0; padding: 15px; background-color: #e8f4f8; border-left: 4px solid #3498db; border-radius: 4px;">
<strong>통일된 경험</strong>: 어떤 운영체제를 선택하든 EasyAIoT는 일관된 설치 스크립트와 배포 문서를 제공하여 크로스 플랫폼 배포 경험의 일관성을 보장합니다.
</p>

## ☁️ EasyAIoT = AI + IoT = 클라우드-엣지-디바이스 통합 솔루션

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
수천 가지 수직 시나리오를 지원하며, AI 모델 맞춤화 및 AI 알고리즘 맞춤형 개발을 지원하고, 심층적으로 융합됩니다.
</p>

<div style="background-color: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #3498db;">
<h3 style="color: #2c3e50; margin-top: 0;">만물 지능형 시각화를 위한 역량 부여: EasyAIoT</h3>
<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 10px 0;">
IoT 디바이스(특히 대량의 카메라)의 효율적인 접속 및 제어 네트워크를 구축했습니다. 우리는 스트리밍 미디어 실시간 전송 기술과 최첨단 인공지능(AI)을 심층적으로 융합하여 통합 서비스 핵심을 구축했습니다. 이 솔루션은 이기종 디바이스의 상호 연결 및 통신을 뚫을 뿐만 아니라 고화질 비디오 스트림과 강력한 AI 해석 엔진을 심층적으로 통합하여 모니터링 시스템에 "지능형 눈"을 부여합니다. 이는 얼굴 인식, 이상 행동 분석, 위험 인원 배치 및 주변 침입 감지를 정확하게 실현합니다.
</p>
<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 10px 0;">
범용 런타임에서 실시간·캡처·순찰 작업은 기본으로 <strong>RUNTIME 고속 실행 계층</strong>(<code>executor=cpp</code>)을 사용할 수 있습니다 — 네이티브 바이너리로 장시간 풀링·디코딩·YOLO 추론·결과 회신을 수행하고, 실시간은 <strong>기본 박스 AI 검출 스트림 푸시</strong>; 캡처는 Cron 채집; 순찰은 다채널 라운드로빈; 스트림 전달도 동일 고성능 경로로 다중 원본 절약 상영. Python 호환 백엔드 대비 RUNTIME이 고채널·저지연에 더 잘 견딥니다. 경보·하트비트는 VIDEO로 회신합니다. 알고리즘 태스크 관리로 프레임 추출·정렬을 유연하게 두고, 모델 서비스 클러스터 추론으로 밀리초 응답·고가용성을 확보합니다. 완전/반방어 모드로 시간대별 정밀 모니터링·경보를 구성합니다.
</p>
<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 10px 0;">
IoT 디바이스 관리 측면에서 EasyAIoT는 완전한 디바이스 생명주기 관리 능력을 제공하며, 다양한 IoT·산업 프로토콜(MQTT, TCP, HTTP, Modbus-TCP, Modbus-RTU, OPC UA)을 지원합니다. 디바이스 관리의 게이트웨이는 클라우드 GATEWAY / 하위 장치 토폴로지입니다. <strong>EDGE</strong> C# 엣지 수집 런타임이 현장에서 해당 게이트웨이 역할을 하며, 산업 프로토콜 수집과 MQTT 클라우드-엣지 연동을 담당하고, 데이터는 동일한 디바이스 관리로 돌아갑니다 — 디바이스의 빠른 접속, 안전 인증, 실시간 모니터링 및 지능형 제어를 실현합니다. 규칙 엔진을 통해 디바이스 데이터의 지능형 흐름 및 처리를 실현하며, AI 기능과 결합하여 디바이스 데이터를 심층 분석합니다. 이는 디바이스 접속, 데이터 수집, 지능형 분석에서 의사결정 실행에 이르는 전 과정 자동화를 실현하여 진정한 만물 인터넷화, 만물 지능화 제어를 실현합니다.
</p>
</div>

<a name="architecture-alert-evidence"></a>

### 알람 처리와 증거 자료

![알람 처리와 증거 자료](.image/iframe1.jpg)

## ⚠️ 책임 한계

EasyAIoT는 오픈소스 학습 프로젝트이며 상업적 행위와 무관합니다. 사용자는 이 프로젝트를 사용할 때 법률 및 규정을 준수해야 하며 불법 활동을 해서는 안 됩니다. 만약 EasyAIoT가 사용자의 불법 행위를 발견하면 관련 기관의 조사에 협력하고 정부 부서에 신고할 것입니다. 사용자의 불법 행위로 인한 모든 법적 책임은 사용자가 스스로 부담하며, 사용자의 사용으로 인해 제3자에게 손해가 발생한 경우 사용자는 법에 따라 배상해야 합니다. EasyAIoT의 모든 관련 리소스 사용은 사용자가 스스로 위험을 부담합니다.

## 📚 배포 문서

- [플랫폼 배포 문서](.doc/部署文档/平台部署文档_ko.md) — Linux(Ubuntu / CentOS·RHEL **7–9** / **CentOS ARM** / ARM / **Kylin (麒麟) / openEuler (欧拉)**) / Mac / Windows 단계별 가이드
- [macOS 이미지 배포](.doc/部署文档/平台macOS部署文档_ko.md) — Docker Desktop으로 사전 빌드 이미지 원클릭 pull
- [Windows 이미지 배포](.doc/部署文档/平台Windows部署文档_ko.md) — `install_windows.ps1` 권장 진입점
- [배포 모범 사례](.doc/部署文档/部署最佳实践_ko.md) — 프로파일, 환경 요구, 원클릭 배포(CentOS **7–9** / **CentOS ARM** / **Kylin (麒麟) / openEuler (欧拉)** 포함), 운영 문제 해결 및 프로덕션 권장

## 📘 운영 매뉴얼

납품·당직·업무 운영용: **운영 체인**(목표 → 선행 조건 → 단계 → 검수)으로 구성. 플랫폼이 이미 배포·사용 가능한 상태를 전제로 합니다. (본문은 현재 간체 중문입니다.)

- 플랫폼 운영 매뉴얼(목차) — 읽는 법, 최단 폐루프, 문서 색인
- [운영 체인 개요](.doc/操作手册/00-操作链总览.md) — 전체 지도, 메뉴 빠른 참조, PoC 당일 검수 목록
- [로그인 및 기본 준비](.doc/操作手册/01-登录与基础准备.md) — 계정, 조직, 권한, 알림 채널
- [영상 장비 접속](.doc/操作手册/02-视频设备接入.md) — ONVIF / NVR / GB28181 / RTC / DJI → 미리보기·푸시
- [AI 알고리즘 작업 폐루프](.doc/操作手册/03-AI算法任务闭环.md) — 라벨링/모델 → 작업 → 경보
- [IoT 장비 접속](.doc/操作手册/04-物联网设备接入.md) — 제품 물모델 → 장비 → EDGE / 산업 수집
- [경보·알림 및 외부 연동](.doc/操作手册/05-告警通知与对外联动.md) — 경보 처리, 알림, TRANSFORM
- [시각화 대시보드](.doc/操作手册/06-可视化大屏.md) — 대시보드/공정 편집·게시·송출
- [APP 모바일 당직](.doc/操作手册/07-APP移动值守.md) — 모바일과 WEB 기능 대조

## 🎮 데모 환경

- 데모 주소: http://36.111.47.113:8888/
- 계정: admin
- 비밀번호: admin123

## 🎬 데모 영상

- Bilibili: https://www.bilibili.com/video/BV1Kkaw6NE1B/?vd_source=2f810014df44025e0bcef187560a91c4

## ⚙️ 프로젝트 주소

- Gitee: https://gitee.com/soaring-xiongkulu/easyaiot
- Github: https://github.com/soaring-xiongkulu/easyaiot
- GitCode: <https://gitcode.com/soaring-xiongkulu/easyaiot>

## 📸 스크린샷

<div>
  <img src=".image/banner/banner-video1000.gif" alt="데모" width="49%" style="margin-right: 10px">
  <img src=".image/banner/banner-video1001.gif" alt="데모" width="49%">
</div>

#### 🖥️ 모니터링 대형 화면

| | | |
|:---:|:---:|:---:|
| ![상황](.image/banner/banner1001.png) | ![개요](.image/banner/banner1076.jpg) | ![경보](.image/banner/banner1074.jpg) |
| ![대시보드](.image/banner/banner1075.jpg) | ![다차원](.image/banner/banner1095.jpg) | ![종합](.image/banner/banner1096.jpg) |
| ![모니터링](.image/banner/banner1078.jpg) | ![실시간](.image/banner/banner1077.jpg) |  |

#### 📺 시각화 SCADA

| | | |
|:---:|:---:|:---:|
| ![프로젝트](.image/banner/banner1185.png) | ![SCADA](.image/banner/banner1186.png) | ![편집](.image/banner/banner1187.png) |
| ![미리보기](.image/banner/banner1188.png) | ![컴포넌트](.image/banner/banner1189.png) | ![데이터소스](.image/banner/banner1190.png) |
| ![배포](.image/banner/banner1191.png) | ![실행](.image/banner/banner1192.png) | ![템플릿](.image/banner/banner1193.png) |
| ![자산](.image/banner/banner1194.png) | ![대형화면](.image/banner/banner1195.png) | ![전시](.image/banner/banner1196.png) |
| ![디지털 트윈](.image/banner/banner1258.png) | ![전개 뷰](.image/banner/banner1259.png) | ![층 뷰](.image/banner/banner1260.png) |
| ![디지털 트윈](.image/banner/banner1261.png) | ![전개 뷰](.image/banner/banner1262.png) | ![층 뷰](.image/banner/banner1263.png) |
| ![디지털 트윈](.image/banner/banner1264.png) | ![전개 뷰](.image/banner/banner1265.png) | ![층 뷰](.image/banner/banner1266.png) |
| ![디지털 트윈](.image/banner/banner1267.png) | ![전개 뷰](.image/banner/banner1268.png) | ![층 뷰](.image/banner/banner1269.png) |

#### 📹 영상 모니터링

| | | |
|:---:|:---:|:---:|
| ![영상 모니터링](.image/banner/banner1255.png) | ![영상 모니터링](.image/banner/banner1256.png) | ![영상 모니터링](.image/banner/banner1257.png) |
| ![영상 모니터링](.image/banner/banner1237.png) | ![영상 모니터링](.image/banner/banner1238.png) | ![영상 모니터링](.image/banner/banner1239.png) |
| ![영상 모니터링](.image/banner/banner1225.png) | ![영상 모니터링](.image/banner/banner1226.png) | ![영상 모니터링](.image/banner/banner1227.png) |
| ![영상 모니터링](.image/banner/banner1228.png) | ![영상 모니터링](.image/banner/banner1229.png) | ![영상 모니터링](.image/banner/banner1230.png) |
| ![영상 모니터링](.image/banner/banner1219.png) | ![영상 모니터링](.image/banner/banner1220.png) | ![영상 모니터링](.image/banner/banner1221.png) |
| ![영상 모니터링](.image/banner/banner1222.png) | ![영상 모니터링](.image/banner/banner1223.png) | ![영상 모니터링](.image/banner/banner1224.png) |
| ![영역 검출](.image/banner/banner1213.png) | ![영역 검출](.image/banner/banner1214.png) | ![영역 검출](.image/banner/banner1218.png) |
| ![후처리 규칙 체인](.image/banner/banner1216.png) | ![후처리 규칙 체인](.image/banner/banner1217.png) | ![후처리 규칙 체인](.image/banner/banner1215.png) |
| ![라이브](.image/banner/banner1145.jpg) | ![미리보기](.image/banner/banner1146.jpg) | ![카메라](.image/banner/banner1051.jpg) |
| ![목록](.image/banner/banner1053.jpg) | ![푸시](.image/banner/banner1083.jpg) | ![전달](.image/banner/banner1084.jpg) |
| ![저장](.image/banner/banner1121.png) | ![스냅샷](.image/banner/banner1122.png) | ![녹화](.image/banner/banner1123.png) |
| ![구성](.image/banner/banner1124.png) | ![용량](.image/banner/banner1125.png) | ![재생](.image/banner/banner1126.png) |
| ![스냅샷](.image/banner/banner1117.png) | ![파일](.image/banner/banner1118.png) | ![정책](.image/banner/banner1119.png) |
| ![쿼터](.image/banner/banner1120.png) | ![갤러리](.image/banner/banner1057.jpg) | ![아카이브](.image/banner/banner1058.jpg) |
| ![모니터링](.image/banner/banner1068.jpg) | ![통계](.image/banner/banner1069.jpg) | ![지도](.image/banner/banner1113.png) |
| ![위치](.image/banner/banner1114.png) | ![분포](.image/banner/banner1115.png) | ![포인트](.image/banner/banner1116.png) |
| ![실황](.image/banner/banner1026.jpg) | ![다채널](.image/banner/banner1028.jpg) | ![푸시](.image/banner/banner1103.png) |
| ![미리보기](.image/banner/banner1104.png) | ![접속](.image/banner/banner1105.png) | ![NVR](.image/banner/banner1106.png) |
| ![실황](.image/banner/banner1183.jpg) | ![지도](.image/banner/banner1184.jpg) |  |

#### 🤖 RAG 지식 베이스 및 AI 에이전트

| | | |
|:---:|:---:|:---:|
| ![LLM 게이트웨이](.image/banner/banner1240.png) | ![LLM 모델 관리](.image/banner/banner1241.png) | ![LLM 구성](.image/banner/banner1242.png) |
| ![모델 템플릿](.image/banner/banner1243.png) | ![벤더 연동](.image/banner/banner1244.png) | ![모델 호출](.image/banner/banner1245.png) |
| ![지식 베이스](.image/banner/banner1246.png) | ![지식 문서](.image/banner/banner1247.png) | ![지식 세그먼트](.image/banner/banner1248.png) |
| ![지식 세트](.image/banner/banner1249.png) | ![RAG 전문가](.image/banner/banner1250.png) | ![RAG Q&A](.image/banner/banner1251.png) |
| ![AI 어시스턴트](.image/banner/banner1252.png) | ![에이전트 대화](.image/banner/banner1253.png) | ![에이전트 효과 테스트](.image/banner/banner1254.png) |
| ![IDEA 로그인](.image/banner/banner1203.png) | ![IDEA 워크스페이스](.image/banner/banner1204.png) | ![IDEA 개발](.image/banner/banner1205.png) |
| ![AI 어시스턴트 대화](.image/banner/banner1210.png) | ![AI 어시스턴트 분석](.image/banner/banner1211.png) | ![AI 어시스턴트 협업](.image/banner/banner1212.png) |

#### 🧠 AI 모델

| | | |
|:---:|:---:|:---:|
| ![다중 클러스터 동기화](.image/banner/banner1200.png) | ![NFS 클러스터 토폴로지](.image/banner/banner1198.png) | ![NFS 클러스터 관리](.image/banner/banner1197.png) |
| ![노드 관리](.image/banner/banner1199.png) | ![NFS 파일 디렉터리](.image/banner/banner1201.png) | ![NFS 디렉터리 탐색](.image/banner/banner1202.png) |
| ![Qwen](.image/banner/banner1093.jpg) | ![비전모델](.image/banner/banner1094.jpg) | ![목록](.image/banner/banner1099.png) |
| ![구성](.image/banner/banner1100.png) | ![상세](.image/banner/banner1101.png) | ![호출](.image/banner/banner1102.png) |
| ![학습](.image/banner/banner1019.jpg) | ![작업](.image/banner/banner1020.jpg) | ![목록](.image/banner/banner1023.jpg) |
| ![진행](.image/banner/banner1024.jpg) | ![파라미터](.image/banner/banner1017.jpg) | ![평가](.image/banner/banner1018.jpg) |
| ![상세](.image/banner/banner1021.png) | ![로그](.image/banner/banner1022.jpg) | ![관리](.image/banner/banner1097.png) |
| ![저장소](.image/banner/banner1098.png) | ![버전](.image/banner/banner1039.jpg) | ![자산](.image/banner/banner1061.jpg) |
| ![추론](.image/banner/banner1040.jpg) | ![구성](.image/banner/banner1042.jpg) | ![결과](.image/banner/banner1043.jpg) |
| ![온라인](.image/banner/banner1044.jpg) | ![일괄](.image/banner/banner1047.jpg) | ![모니터링](.image/banner/banner1048.jpg) |
| ![서비스](.image/banner/banner1045.jpg) | ![배포](.image/banner/banner1046.jpg) | ![클러스터](.image/banner/banner1049.jpg) |
| ![호출](.image/banner/banner1050.jpg) | ![가중치](.image/banner/banner1111.png) | ![다운로드](.image/banner/banner1112.png) |
| ![자세](.image/banner/banner1147.jpg) | ![인식](.image/banner/banner1148.jpg) | ![작업](.image/banner/banner1085.jpg) |
| ![구성](.image/banner/banner1086.jpg) | ![상세](.image/banner/banner1087.jpg) | ![실행](.image/banner/banner1088.jpg) |
| ![영역](.image/banner/banner1079.jpg) | ![검출박스](.image/banner/banner1080.jpg) | ![경계](.image/banner/banner1081.jpg) |
| ![미리보기](.image/banner/banner1082.jpg) | ![알고리즘](.image/banner/banner1062.jpg) | ![생성](.image/banner/banner1063.png) |
| ![화면](.image/banner/banner1064.jpg) | ![분석](.image/banner/banner1065.jpg) | ![결과](.image/banner/banner1066.jpg) |
| ![다시보기](.image/banner/banner1067.jpg) | ![실황](.image/banner/banner1052.jpg) | ![스마트](.image/banner/banner1054.jpg) |

#### 📦 데이터셋

| | | |
|:---:|:---:|:---:|
| ![관리](.image/banner/banner1015.png) | ![목록](.image/banner/banner1010.jpg) | ![어노테이션](.image/banner/banner1027.png) |
| ![작업](.image/banner/banner1016.jpg) | ![도구](.image/banner/banner1059.jpg) | ![미리보기](.image/banner/banner1060.jpg) |
| ![상세](.image/banner/banner1107.png) | ![가져오기](.image/banner/banner1108.png) | ![프로젝트](.image/banner/banner1109.png) |
| ![심사](.image/banner/banner1110.png) | ![생성](.image/banner/banner1007.jpg) | ![샘플](.image/banner/banner1008.jpg) |

#### 🔌 사물인터넷

| | | |
|:---:|:---:|:---:|
| ![물모델](.image/banner/banner1149.jpg) | ![정의](.image/banner/banner1150.jpg) | ![제품](.image/banner/banner1151.jpg) |
| ![상세](.image/banner/banner1152.jpg) | ![디바이스](.image/banner/banner1153.jpg) | ![상세](.image/banner/banner1154.jpg) |
| ![상태](.image/banner/banner1155.jpg) | ![속성](.image/banner/banner1156.jpg) | ![서비스](.image/banner/banner1157.jpg) |
| ![이벤트](.image/banner/banner1158.jpg) | ![섀도](.image/banner/banner1159.jpg) | ![토폴로지](.image/banner/banner1160.jpg) |
| ![하위디바이스](.image/banner/banner1161.jpg) | ![그룹](.image/banner/banner1162.jpg) | ![제어](.image/banner/banner1163.jpg) |
| ![텔레메트리](.image/banner/banner1164.jpg) | ![이력](.image/banner/banner1165.jpg) | ![프로토콜](.image/banner/banner1166.jpg) |
| ![연결](.image/banner/banner1167.jpg) | ![인증](.image/banner/banner1168.jpg) | ![디버그](.image/banner/banner1169.jpg) |
| ![기능](.image/banner/banner1170.jpg) | ![읽기쓰기](.image/banner/banner1171.jpg) | ![서비스](.image/banner/banner1172.jpg) |
| ![구독](.image/banner/banner1173.jpg) | ![로그](.image/banner/banner1174.jpg) | ![온라인](.image/banner/banner1175.jpg) |
| ![통계](.image/banner/banner1176.jpg) | ![개요](.image/banner/banner1177.jpg) | ![대시보드](.image/banner/banner1178.jpg) |
| ![제품](.image/banner/banner1006.jpg) | ![디바이스](.image/banner/banner1009.jpg) | ![OTA](.image/banner/banner1179.jpg) |
| ![펌웨어](.image/banner/banner1180.jpg) | ![작업](.image/banner/banner1181.jpg) | ![진행](.image/banner/banner1182.jpg) |
| ![규칙](.image/banner/banner1013.jpg) | ![오케스트레이션](.image/banner/banner1014.png) | ![포워딩](.image/banner/banner1206.png) |
| ![실행](.image/banner/banner1209.png) | ![목적지](.image/banner/banner1207.png) | ![전달](.image/banner/banner1208.png) |

#### 🖥️ 클러스터

| | | |
|:---:|:---:|:---:|
| ![개요](.image/banner/banner1127.jpg) | ![연산력](.image/banner/banner1128.jpg) | ![노드](.image/banner/banner1129.jpg) |
| ![상세](.image/banner/banner1130.jpg) | ![모니터링](.image/banner/banner1131.jpg) | ![스케줄링](.image/banner/banner1132.jpg) |
| ![목록](.image/banner/banner1133.jpg) | ![상태](.image/banner/banner1134.jpg) | ![구성](.image/banner/banner1135.jpg) |
| ![할당](.image/banner/banner1136.jpg) |  |  |

#### 🔔 경보 이벤트

| | | |
|:---:|:---:|:---:|
| ![이벤트](.image/banner/banner1089.jpg) | ![처리](.image/banner/banner1090.jpg) | ![알림](.image/banner/banner1029.jpg) |
| ![구성](.image/banner/banner1030.jpg) | ![목록](.image/banner/banner1072.jpg) | ![상세](.image/banner/banner1031.jpg) |
| ![조치](.image/banner/banner1070.jpg) | ![통계](.image/banner/banner1071.jpg) |  |

#### 📋 알람 워크오더

| | | |
|:---:|:---:|:---:|
| ![플로우 디자인](.image/banner/banner1231.png) | ![노드 구성](.image/banner/banner1232.png) | ![승인자 선택](.image/banner/banner1233.png) |
| ![조건 분기](.image/banner/banner1234.png) | ![조건 규칙](.image/banner/banner1235.png) | ![병렬 분기](.image/banner/banner1236.png) |

#### ⚙️ 시스템

| | | |
|:---:|:---:|:---:|
| ![브랜딩](.image/banner/banner1143.jpg) | ![초기화](.image/banner/banner1144.jpg) | ![사용자](.image/banner/banner1003.png) |
| ![권한](.image/banner/banner1004.png) | ![메뉴](.image/banner/banner1005.png) | ![구성](.image/banner/banner1002.png) |

#### 📱 APP

| | | |
|:---:|:---:|:---:|
| ![APP 스크린샷](.image/banner/app/app_1008.jpg) | ![APP 스크린샷](.image/banner/app/app_1009.jpg) | ![APP 스크린샷](.image/banner/app/app_1010.jpg) |
| ![APP 스크린샷](.image/banner/app/app_1011.jpg) | ![APP 스크린샷](.image/banner/app/app_1012.jpg) | ![APP 스크린샷](.image/banner/app/app_1013.jpg) |
| ![APP 스크린샷](.image/banner/app/app_2023.png) | ![APP 스크린샷](.image/banner/app/app_2024.png) | ![APP 스크린샷](.image/banner/app/app_2025.png) |
| ![APP 스크린샷](.image/banner/app/app_2026.png) | ![APP 스크린샷](.image/banner/app/app_2027.png) | ![APP 스크린샷](.image/banner/app/app_2028.png) |
| ![APP 스크린샷](.image/banner/app/app_1014.jpg) | ![APP 스크린샷](.image/banner/app/app_1015.jpg) | ![APP 스크린샷](.image/banner/app/app_1016.jpg) |
| ![APP 스크린샷](.image/banner/app/app_1017.jpg) | ![APP 스크린샷](.image/banner/app/app_1018.jpg) | ![APP 스크린샷](.image/banner/app/app_1019.jpg) |
| ![APP 스크린샷](.image/banner/app/app_1020.jpg) | ![APP 스크린샷](.image/banner/app/app_1021.jpg) | ![APP 스크린샷](.image/banner/app/app_1022.jpg) |
| ![APP 스크린샷](.image/banner/app/app_2029.jpg) | ![APP 스크린샷](.image/banner/app/app_2030.jpg) | ![APP 스크린샷](.image/banner/app/app_2031.jpg) |

## 📞 연락처

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
먼저 아래 공식 계정을 팔로우한 후, 기술 교류 그룹 또는 WeChat으로 문의해 주세요.
</p>

## 👥 공식 계정

<div>
  <img src=".image/公众号.jpg" alt="공식 계정" width="30%">
</div>

## 💬 기술 교류 그룹

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
공식 계정을 팔로우한 후, WeChat으로 아래 QR 코드를 스캔하여 EasyAIoT 기술 교류 그룹에 가입하세요.
</p>

<div>
  <img src=".image/交流群3群.jpg" alt="EasyAIoT 기술 교류 그룹" width="30%">
</div>

## 💬 WeChat 연락처

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
공식 계정을 팔로우한 후, 1:1 문의가 필요하시면 아래 QR 코드를 스캔하여 WeChat 친구를 추가해 주세요.
</p>

<div>
  <img src=".image/微信联系方式.jpg" alt="WeChat 연락처" width="200">
</div>

## 🪐 지식 스타 (Knowledge Planet):

<p>
  <img src=".image/知识星球.jpg" alt="지식 스타" width="30%">
</p>

## 💰 후원하기

<div>
    <img src=".image/微信支付.jpg" alt="위챗페이" width="30%" height="30%">
    <img src=".image/支付宝支付.jpg" alt="알리페이" width="30%" height="10%">
</div>

## 🤝 기여 가이드

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
우리는 모든 형태의 기여를 환영합니다! 코드 개발자, 문서 작성자, 문제 보고자이든 상관없이 여러분의 기여가 EasyAIoT를 더 좋게 만드는 데 도움이 될 것입니다. 다음은 주요 기여 방법입니다:
</p>

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0;">

<div style="padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">💻 코드 기여</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>프로젝트를 GitHub/Gitee 계정으로 Fork</li>
  <li>기능 브랜치 생성 (git checkout -b feature/AmazingFeature)</li>
  <li>변경사항 커밋 (git commit -m 'Add some AmazingFeature')</li>
  <li>브랜치에 푸시 (git push origin feature/AmazingFeature)</li>
  <li>Pull Request 제출</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">📚 문서 기여</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>기존 문서 내용 개선</li>
  <li>사용 예제 및 모범 사례 추가</li>
  <li>다국어 번역 제공</li>
  <li>문서 오류 수정</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🌟 기타 기여 방법</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>버그 보고 및 수정</li>
  <li>기능 개선 제안</li>
  <li>커뮤니티 토론 참여 및 다른 개발자 도움</li>
  <li>사용 경험 및 사례 공유</li>
</ul>
</div>

</div>

## 🌟 주요 기여자

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
다음은 EasyAIoT 프로젝트에 중요한 기여를 한 탁월한 기여자들입니다. 그들의 기여는 프로젝트 개발을 촉진하는 데 핵심적인 역할을 했습니다. 진심으로 감사드립니다!
</p>

<table style="width: 100%; table-layout: fixed; border-collapse: collapse; margin: 20px 0; font-size: 14px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
<thead>
<tr style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
<th style="padding: 15px; text-align: left; font-weight: 600; border: 1px solid #e0e0e0; width: 32%; min-width: 9rem;">기여자</th>
<th style="padding: 15px; text-align: left; font-weight: 600; border: 1px solid #e0e0e0;">기여 내용</th>
</tr>
</thead>
<tbody>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>℡夏别</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT 프로젝트를 위해 Windows 배포 문서를 기여하여 Windows 플랫폼 사용자에게 완전한 배포 가이드를 제공하고, Windows 환경에서의 배포 난이도를 크게 낮춰 더 많은 사용자가 EasyAIoT 플랫폼을 편리하게 사용할 수 있도록 했습니다.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>YiYaYiYaho</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT 프로젝트를 위해 Mac 컨테이너 원클릭 배포 스크립트를 기여하여 Mac 플랫폼 사용자에게 자동화된 배포 솔루션을 제공하고, Mac 환경에서의 배포 프로세스를 크게 단순화하여 개발자와 사용자의 배포 경험을 향상시켰습니다.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>山寒</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT 프로젝트를 위해 Linux 컨테이너 배포 스크립트를 기여하여 Linux 플랫폼 사용자에게 컨테이너화된 배포 솔루션을 제공하고, 빠르고 안정적인 컨테이너 배포를 실현하여 프로덕션 환경의 안정적인 운영을 위한 중요한 보장을 제공했습니다.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>玖零。</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT 프로젝트를 위해 Linux 컨테이너 배포 스크립트를 기여하여 Linux 플랫폼의 컨테이너화된 배포 솔루션을 더욱 개선하고, 다양한 Linux 배포판 사용자에게 더 많은 선택권을 제공하며, 프로젝트의 크로스 플랫폼 배포 능력을 촉진했습니다.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>爱吃小柚子</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT가 「제대로 돌아가고, 안정적으로 돌아가며, 부담 없이 돌릴 수 있는」 학습 경험을 갖추도록, 멀티 GPU 학습·체크포인트 이어학습·노드 측 배포를 체계적으로 연결하여 현장 연산력을 실제로 쓸 수 있게 하고 학습 작업을 통제 가능하게 만들었습니다. 서버의 모든 GPU를 자동 인식·활용하고, 학습 페이지에서 필요에 따라 단일/다중 카드를 선택할 수 있어 더 이상 한 장만 보이는 제한에 묶이지 않습니다. 일반 데이터셋 형식과 디렉터리 구조를 폭넓게 호환하고 대용량 로컬 데이터셋 업로드를 지원하며, 학습 실패 후에도 원본 데이터를 남겨 빠르게 재시도할 수 있어 데이터 준비와 반복 작업 비용을 크게 줄였습니다. 학습 진행 상황을 보이게 하고 작업을 멈추고 이어갈 수 있게 하여, 중단 후 결과 손실이나 「중지」를 눌렀는데도 백그라운드에서 계속 도는 문제를 줄였으며, 로컬·원격 스케줄링 실패 시에도 신속히 되돌리고 명확한 피드백을 제공합니다 — 「학습—게시—사용」 루프를 더 원활하고 신뢰성 있게 만들었습니다. 이전에 국가 표준 GB28181과 AI 업무 프로세스의 종단 간 연동 검증 및 화면 선명도 전담 평가도 주도하여, 국표 접속 신뢰성과 시청 경험 개선에 중요한 근거를 제공하였습니다.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>Dark</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">국가 표준 영상 감시 방향에서 EasyAIoT의 GB28181 기능을 종단 간으로 연결하는 데 기여하였으며, 영상 재생과 PTZ(팬·틸트) 제어를 구현하여 GB28181 장치 접속에 실시간 모니터링과 원격 카메라 제어가 가능하도록 하였습니다.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>machh</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT-Edge 프로젝트에 기여하여 카메라 연동과 AI 기능을 종단 간으로 검증하고, 관련 기능을 엣지 환경에서 하나의 연속된 흐름으로 연결하였습니다.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>遗忘的星空</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT의 직접 연결 기기 온보딩 발전에 기여하여 다중 브랜드 IP 카메라 자산 인벤토리 및 서브넷 스캐너를 제공하고, 하이크비전 IPC·NVR 등 장비의 일괄 발견·식별을 지원함. 동일·교차 서브넷 환경에서 직접 연결 장비의 일괄 검색 및 원클릭 등록 절차를 개선하고, 장치 네이티브 프로토콜 기반 접속으로 하이크비전 SDK를 우회·플랫폼 의존을 줄여, 개방적이고 통제 가능한 대규모 카메라 접속 기반을 마련함.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>阿龙</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">지도 시각화 및 공간 분석 방향에서 EasyAIoT의 발전을 위해 국가 천지도(Tianditu) 공간 시각화 기능의 완전한 코드 구현을 독립적으로 기여하였습니다. 국가 천지도 베이스맵 연동, 카메라·알람 장치 배치, 지도 분포 뷰, 장소 검색 및 좌표 일괄 가져오기, 알람 이벤트 자동 지도 표시, 인물·차량 추적 및 이동 장치 궤적 재생 등 핵심 기능을 포함하여, 플랫폼의 「천지도 공간 시각화 및 지도 기반 분석」 역량을 설계 단계에서 실제 운영 가능한 형태로 구현하였습니다. 이를 바탕으로, 「실제 도로를 따라 추적 궤적 그리기」 참조 코드를 선제적으로 기여하였습니다 — 궤적 분석에서 「촬영 지점 직결, 건물과 수역을 직선으로 관통, 실제 이동 경로와 불일치」라는 공통적인 문제를 정면으로 해결하기 위해, 인접한 촬영 지점을 출발점·도착점으로 삼아 지도 경로 탐색 서비스를 구간별로 호출하여 통행 가능한 도로를 매칭(차량은 운전 전략, 인원은 보행 전략)한 뒤 렌더링을 중첩하는 기술 방안을 제시하고, 경로 탐색 결과 파싱, 실패 구간 단계적 폴백 등의 핵심 구현 참조를 정리하였습니다. 이를 통해 인물과 차량의 이동 궤적을 「두 점 직선 연결」에서 「거리 단위 재구성」으로 업그레이드하여, 추적·분석 결론이 실제 이동 경로에 훨씬 가까워지고 시공간 분석의 가독성, 신뢰성과 실전 가치를 크게 향상시켰습니다. 재사용 가능한 참조 구현을 아낌없이 공유한 덕분에 커뮤니티의 유사 기능 구축에 기술적 장벽도 제거되고 재현 문턱도 크게 낮아졌습니다.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>雨落流殇</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">초대규모 스트리밍 미디어 처리 방향에서 EasyAIoT의 발전을 위해 이기종 스트리밍 미디어 서버 클러스터의 배포·스케줄링 접근법을 기여하였습니다. 다중 노드 풀 협업, 스트리밍 미디어와 업무 계층 분리, 노드 등록·스케줄링 등 확장 가능한 방안을 제시하여, 플랫폼이 수만 대 카메라의 동시 접속, 안정적인 배포 및 탄력적 확장을 지원할 수 있는 중요한 아키텍처 기반을 마련하였습니다.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>常康</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">지능형 교통 및 차량 통제 방향에서 EasyAIoT의 발전을 위해 번호판 인식 알고리즘과 완전한 코드 구현을 독립적으로 기여하였습니다. 번호판 위치 검출, 번호·색상 인식, 이중층 번호판 병합 및 기울기·원근 보정, 번호판 라이브러리 관리 및 다중 라이브러리 순차 매칭, 알고리즘 태스크 원클릭 연동 및 비동기 비교 등 핵심 기능을 포함하며, 청/황/녹/백색판 및 신에너지 차량 번호판 등 주류 유형을 포괄적으로 지원하여, 플랫폼의 「번호판 인식 및 라이브러리 관리」 역량을 기획 단계에서 실제 운영 가능한 폐루프 애플리케이션으로 구현하였습니다.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>Li</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">청년 개발자 커뮤니티 및 협업 생태계 구축을 위해 뛰어난 조직 리더십과 모범력으로 교내 학생들을 이끌어 프로젝트 공동 구축에 깊이 참여하게 하고, 청년의 지혜와 팀의 결속력을 모아 EasyAIoT에 끊임없이 지속되는 발전 동력을 불어넣었으며, 프로젝트 홍보·실천 적용·후속 인재 양성 등에서도 중차대하고 대체 불가능한 기여를 하였습니다.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>陈家林</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT의 IoT 장치 상호운용·산업 프로토콜 접속·공중–지상 영상 융합 발전을 위해 장치 명령·상태 데이터의 상·하행 폐루프를 열어 플랫폼이 진정으로 「내려보내고, 보고, 제어할 수 있게」 하였으며; Modbus-TCP·Modbus-RTU·OPC UA 산업 프로토콜 접속을 체계적으로 기여해 이더넷·시리얼 측 산업 장치 및 OPC UA 노드의 통합 수집·레지스터/포인트 읽기쓰기·물모델 매핑을 완성, 전력량계·센서·PLC·컨트롤러 등 대량 산업 장치 데이터를 통합 집계·모니터링·연동할 수 있게 하여 「현장을 보고 장치도 들을 수 있는」 핵심 퍼즐을 보완; 동시에 DJI FlightHub 도크·드론 영상 접속을 기여해 공중 순찰 시야를 통합 영상·알람 체계에 포함시키고, 산업 데이터 수집·라인 지능 제어·광역 순찰·비상 정찰·천지일체 협동 감지에서의 현장 가치를 크게 확장하였습니다.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>空空</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT의 카메라 직접 연결을 「발견 가능」에서 「현장 배포 가능」으로 발전시키기 위해, 인증·채널 동기화·설정 변경·다중 브랜드 출류 등 핵심 공백을 보완하여 실제 NVR / 다중 벤더 현장에서 납품 가능한 가용성을 갖추게 하였습니다: 장치 로그인 인증을 열어 직접 연결 장치가 진정으로 「로그인되고 관리될 수 있게」 하였으며; NVR 채널 동기화 이후의 스트림 취득 모델을 개선하여 일괄 동기화된 스트림이 재생·사용 가능하도록 해 NVR 규모화 접속 효율을 크게 높였으며; 접속 파라미터가 지속적으로 유지보수 가능하도록 보장하였고; 국내 주요 감시 브랜드 출류 규칙 라이브러리를 구축하고 사용자 정의 브랜드 규칙을 개방하여, 이종 벤더·이종 모델 장치가 원클릭으로 출류할 수 있게 하여 수동 주소 시도에 의존하지 않도록 하였습니다 — 직접 연결 역량을 「장치 스캔 가능」에서 「로그인 가능·동기화 정확·설정 변경 가능·다중 브랜드 출류 가능」한 생산 가용 형태로 끌어올려, 이후 PTZ·줌 등 제어 역량 고도화의 견고한 기반을 마련하였습니다.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>狗娃</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT의 「IoT 데이터를 화면으로 전시」 방향 발전을 위해, 시각화 Board(드래그 대시보드) 모듈 제품 구상을 선제적으로 제안: 전통 대형 화면은 화면마다·컴포넌트마다 SQL을 따로 작성해야 해 납품이 느리고 한 번 수정하면 전체가 움직이며, 업무 담당자가 스스로 화면을 만들기 거의 불가능. Board 방안은 차트, 지표, 레이아웃을 드래그 캔버스로 구성하고, 컴포넌트 변수를 플랫폼 IoT 사물 모델 측정점에 직접 연결 — 실시간·이력 값을 장치 측에서 원클릭 취득, 대시보드마다 쿼리를 따로 짤 필요 없음; 단지 상황, 생산라인 KPI, 장비 운영 등 대형 화면을 「개발이 SQL을 써야 화면이 나옴」에서 「측정점 선택·컴포넌트 드래그로 화면 완성」으로 업그레이드, 시각화 납품 주기를 크게 단축, IoT 「백엔드에 데이터」를 「프론트에 화면」 운영 역량으로. 이전에도 센서 부동 데이터 예측, 운행 상태 속성 상·하한 임계값 설정, 임계값 알람·규칙 연동, 중심 장치 연관 하위 장치 운행 상태 한 화면 표시를 기여해 「예측—경계—알람—규칙—한 화면 장악」 장치 운행 폐루프를 열었으며, 플랫폼 장치 측이 「숫자를 보고, 경계를 관리하고, 알람을 내고, 전체를 파악하는」 역량을 갖추게 하였습니다.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>大老刘</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT의 대외 소개 및 솔루션 표현 방향 발전을 위해 《AI 영상 감시 분석 플랫폼》 도문 소개 자료를 기여하여, AI 영상 감시 분석 시나리오에서 플랫폼의 역량 전모와 현장 가치를 체계적으로 정리함으로써, 더 많은 사용자·시스템 통합사·파트너가 플랫폼 포지셔닝과 핵심 강점을 빠르게 이해하도록 도왔으며, 프로젝트의 대외 전파와 비즈니스 커뮤니케이션 효율을 크게 높였습니다.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>刘兆中ᯤ⁵ᴳ</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT의 macOS 원클릭 배포 방향 발전을 위해 Mac 원클릭 배포 스크립트의 일부를 선도적으로 기여하여, 이미지 풀·컨테이너 오케스트레이션·환경 사전 검사 등 주요 경로를 대부분 열어 「마지막 1마일」만 보완하면 되도록 만들었습니다. 그의 탐색과 실천은 팀이 Mac 측 배포 체인의 핵심 노드와 리스크를 명확히 하는 데 도움을 주었고, 이후 엔지니어링 마무리 경로를 크게 단축시켰으며, macOS 배포 역량이 제로에서 가용까지 이르는 과정에서 없어서는 안 될 기반 기여입니다.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>添旺</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT의 클라우드-엣지 협업 영상 수집과 AI 분석 방향의 발전을 위해 여러 핵심 역량을 독자적으로 기여하여, 실제 엣지 현장의 핵심 난제 — 「카메라를 못 넣는다, 스케줄링이 빗나간다, 실제로는 한 경로만 동작한다, 과거를 다시 볼 수 없다」 — 에 정면으로 응했습니다. 첫째, 엣지 카메라 접속과 알고리즘 노드 어피니티를 개척하여, IPC/NVR 장치가 온라인 엣지 노드를 「접속 노드」로 지정하면 장치 발견·대역 스캔·ONVIF 탐색·NVR 채널 열거가 모두 해당 노드에서 로컬로 수행되고 원본 스트림은 컨트롤 플레인 미디어 서비스로 회수되어 통일된 배포·재생이 이루어지므로, 지점이나 크로스 세그먼트/사설망의 카메라도 중앙 플랫폼과 직접 연결될 필요 없이 온보딩·출류할 수 있으며, 알고리즘 작업은 카메라가 등록된 접속 노드에 자동 고정되어 소스 스트림에 도달할 수 없는 노드에 배정되어 헛돌 일을 원천 차단하고 연산 자력이 카메라 가까이에서 오케스트레이션되도록 했습니다. 둘째, 같은 카메라에 여러 작업 및 멀티 모델 파이프라인이 있을 때 단일 경로만 유효한 치명적 결함을 진단하고 수정하여 — 작업별 스트림 식별자로 추론 체인을 격리하고, 전용 카메라 소스 서비스로 공유 디코딩을 재사용해 동시 작업을 지원하며, 작업 식별자를 알림과 실행 상태까지 종단 간 전파함으로써 — 하나의 카메라가 여러 알고리즘 작업과 멀티 모델 검출(예: 얼굴+차량 동시 인식)을 안정적으로 병렬 수행할 수 있게 하고 독립 스트림 서비스와 회귀 테스트로 이를 장기 보호했습니다. 셋째, 엣지 녹화의 계층화 저장과 통합 이벤트 리플레이를 지원하여, 녹화본은 엣지에 계층별로 현지 보존하고 알림 이벤트와 영상 증거는 클라우드-엣지 통합 입구에서 검색·재생할 수 있게 함으로써 「이벤트는 근거 있게 조회되고 증거는 신뢰할 수 있게 재생되는」 증거 폐루프를 완성했습니다. 이러한 성과는 복잡한 실제 네트워크 환경에서 플랫폼의 전달 확실성과 AI 분석 결과의 신뢰도를 크게 높였습니다.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>临海轩</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT의 엣지 박스 솔루션 방향 발전을 위해 RK3588 엣지 컴퓨팅 박스 한 대를 흔쾌히 기여하여, 엣지 측 솔루션 검증·성능 평가·실제 시나리오 적응에 핵심 하드웨어 지원을 제공했습니다. 이를 통해 엣지 박스 솔루션은 플래그십급 NPU 연산 기반 위에서 엔드 투 엔드 검증과 성능 벤치마킹을 완료할 수 있었고, 「실행되는가, 성능은 어떠한가, 어떤 시나리오에 적합한가」라는 물음이 가정에서 근거 있는 엔지니어링 결론으로 바뀌었으며, 검증에서 복제 가능하고 인도 가능한 착지 형태로 나아가는 과정이 크게 가속화되어 프로젝트 엣지 역량 체계의 완성과 발전에 중요한 가치를 더했습니다. 실제 하드웨어로 오픈소스를 떠받치고 행동으로 공유 정신을 실천한 그의 오픈소스 정신은 더없이 귀합니다. 특별히 감사드립니다!</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>松香接地走</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT의 RK3588 엣지 측 실기기 검증과 현장 적용 방향 발전을 위해 RK3588 실기기 테스트와 문제 피드백을 적극 추진하고, 실기기 배포 검증과 장애 진단에 참여하여 환경 배포·영상 입력부터 추론 실행까지의 엔드 투 엔드 실기기 경로를 여는 데 기여했습니다. 이를 통해 RK3588 엣지 솔루션이 실제 하드웨어에서 「실행 가능」을 넘어 「안정적으로 사용 가능」한 단계로 나아가도록 도왔으며, 프로젝트 엣지 컴퓨팅 역량의 엔지니어링 적용과 지속적인 개선에 귀중한 현장 실천 기반을 제공했습니다.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>墨者</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">국산 엣지 컴퓨팅 플랫폼 방향의 EasyAIoT 발전을 위해 BM1684, 어센드 310B, 어센드 310B1 실기기 테스트 환경을 제공하고 지속적으로 실기기 검증을 수행했습니다. BM1684의 경우 모델 변환·추론 실행·플랫폼 배포 전 구간 연동에 깊이 참여하고 실제 환경 문제를 적극적으로 피드백하며 원인 분석과 문제 해결을 도와, 환경 배포·영상 입력부터 추론 알림까지의 엔드 투 엔드 실기기 경로를 열고 BM1684 엣지 솔루션이 기술 검증을 넘어 실제 비즈니스 시나리오에 적용되도록 추진했습니다. 어센드의 경우 Ascend 310B와 310B1 RUNTIME의 실기기 배포 및 설치를 지원하여 두 경로 모두 DVPP 하드웨어 디코딩 → NPU 추론 → HTTP 콜백 전 구간을 통과했고 디코딩 및 콜백 오류는 모두 0건이었으며, 실기기에서 발생한 알림과 하트비트도 VIDEO 인터페이스 리플레이로 검증되어 어센드 엣지 솔루션이 실제 환경에 안정적으로 적용되었음을 확인했습니다. 탄탄한 현장 실측과 지속적인 피드백으로 국산 컴퓨팅 플랫폼의 엣지 인텔리전스가 「실행 가능」에서 「안정적으로 사용 가능」한 단계로 나아가도록 도왔으며, 프로젝트 엣지 컴퓨팅 역량의 엔지니어링 적용, 산업 시나리오 적응 및 비즈니스 납품에 귀중한 실천 기반을 제공했습니다. 또한 NVIDIA GeForce RTX 3090 24GB 실기기 테스트 환경을 흔쾌히 제공하여 팀이 RTX 3090(Ampere · SM 8.6)에서 RUNTIME-NVIDIA의 엔드 투 엔드 구축·검증을 완료하도록 지원했습니다: CUDA 12.9, TensorRT 10.16, FFmpeg NVDEC 환경 구축과 런타임 컴파일, FP16 engine 빌드를 완료했고, 단일 720p30 및 1080p30(H.264 + H.265) 듀얼 동시 RTSP 스트림에서 큐 드롭과 오류 0을 확인했습니다. 듀얼 스트림 30초 테스트에서 1,835프레임 디코딩·1,834프레임 추론을 달성했으며 systemd 서비스 설치와 /metrics, /stop 제어 경로도 검증하여 24GB Ampere 데스크톱/서버급 GPU에서 RUNTIME-NVIDIA의 재현 가능하고 인도 가능한 실기기 인수 기준을 마련했습니다.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>Nukez</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT의 BM1688 엣지 컴퓨팅 방향 발전을 위해 BM1688 실기기 서버를 실기기 테스트 환경으로 아낌없이 제공하여, 이 핵심 하드웨어 기반으로 BM1688 엣지 솔루션의 실기기 배포와 엔드 투 엔드 검증을 지원했습니다. BM1688 RUNTIME을 실제 장치에 배포하고 전체 영상 추론 체인 인수를 통과시켰으며, H.264·H.265 RTSP 입력 모두 VPU 하드웨어 디코딩과 BMCV 전처리를 완료했고, YOLOv8n이 TPU 코어 0과 코어 1에서 모두 안정적으로 사람 검출 결과를 산출했으며, 알림 스크린샷과 하트비트 콜백도 검증되었습니다. SRS로 송출한 1080p H.264 영상 역시 정상적으로 다시 가져와 디코딩했습니다. 이번 실기기 검증으로 영상 입력·하드웨어 디코딩 및 전처리·듀얼 코어 TPU 추론부터 알림 회신과 영상 전달까지 BM1688의 엔드 투 엔드 경로를 열었고, BM1688 엣지 솔루션이 실제 장치에서 「실행 가능」을 넘어 「안정적으로 사용 가능하고 납품 가능」한 단계로 나아가도록 했으며, 국산 엣지 컴퓨팅 솔루션이 기술 검증을 넘어 실제 비즈니스 시나리오 적용과 대규모 납품으로 나아가는 과정을 효과적으로 앞당겼습니다. 프로젝트 엣지 컴퓨팅 역량 체계의 완성에 중요한 가치를 제공했습니다.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>小满藏舟</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT가 Ascend 310B 엣지 컴퓨팅 환경에서 안정적으로 배포될 수 있도록 Orange Pi AIpro 20T 등 Ascend 310B 실기기 환경을 제공하고 지속적으로 실기기 테스트를 지원하여, 프로젝트가 여러 핵심 안정성 개선을 완료하도록 도왔습니다. VDEC을 사용할 수 없을 때 FFmpeg 소프트웨어 디코딩으로 자동 fallback하도록 지원하고(새로운 decoder=auto|dvpp|ffmpeg 옵션 추가, 소프트웨어 디코딩된 NV12 프레임도 DVPP VPC와 AscendCL NPU 추론 경로를 그대로 유지, preflight/--check-device에 VDEC 감지 및 설정 안내 추가), 일부 이미지 커널에서 VDEC 펌웨어 메모리 매핑이 거부되는 문제를 해결했습니다. 또한 HOME 환경 변수 누락으로 systemd 서비스가 시작되지 않고 aclrtSetDevice 초기화 오류(ACL_ERROR_RT_DEV_SETUP_ERROR)가 발생하던 문제를 수정하여 실제 장치에서 Ascend 310B가 안정적으로 시작되고 지속 실행되도록 보장했습니다. 이번 실기기 검증으로 Ascend 310B 솔루션이 「특정 환경에서 실행 가능」에서 「다양한 환경에서 안정적으로 사용 가능하고 배포 가능」한 단계로 나아갔으며, 현장 배포와 문제 해결 비용을 크게 줄여 프로젝트의 Ascend 엣지 컴퓨팅 플랫폼 엔지니어링 적용, 장치 적응 및 비즈니스 납품에 귀중한 현장 실천 기반을 제공했습니다.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>子非渔</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT 팀에 NVIDIA GeForce RTX 5060 Ti 그래픽 카드를 제공하여 RTSP 영상 수신, NVDEC 하드웨어 디코딩, CUDA 전처리, TensorRT 추론, HTTP 알림 전송까지 RUNTIME-NVIDIA의 전 과정을 실제 장비에서 검증할 수 있도록 지원했습니다. 640×480 해상도의 영상 한 채널을 10 FPS로 반복 재생한 65초 테스트에서 624프레임을 디코딩하고 모든 프레임에 YOLOv8n 추론을 수행했으며, 프레임 손실과 실행 오류는 모두 0건이었습니다. 이 테스트를 배포 전에 반복하면 드라이버와 추론 환경의 호환성 문제를 미리 파악할 수 있습니다. 실측 결과를 바탕으로 고객에게 맞는 GPU를 선정하고 검수 기준을 정해 현장 디버깅과 재작업을 줄일 수 있습니다.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>simon</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT 팀이 여러 GPU를 장착한 서버에서 RUNTIME-NVIDIA를 검증할 수 있도록 NVIDIA GeForce RTX 4090 D 그래픽 카드를 제공했습니다. 팀은 컨테이너가 할당받은 GPU 한 장을 인식하면서도 NVDEC 하드웨어 디코딩을 시작하지 못하는 문제를 찾아 해결했습니다. 초당 10프레임의 RTSP 테스트 스트림 한 개로 60초간 검증한 결과, YOLOv8n은 600프레임을 누락이나 오류 없이 모두 처리했고 로컬 HTTP 서버는 경보 20건과 하트비트 22건을 수신했습니다. 구축팀은 고객의 컨테이너 설정으로 현장 투입 전에 디코딩, 객체 탐지, 경보 수신까지 확인할 수 있어 현장 문제 해결 시간을 줄이고 납기 지연 위험을 낮출 수 있습니다. 또한 simon은 RUNTIME-ASCEND-310B 테스트를 위해 Ascend 310B4 실기기 박스를 제공하고 310B4 적응 및 검증을 위한 여러 커밋을 제출했습니다. Ascend310B4(Orange Pi AIpro, CANN 7.0.0) 환경에서 사전 점검(ASCEND_PREFLIGHT_OK Ascend310B4 VDEC_OK), 정확한 SoC를 대상으로 한 YOLOv8n OM 변환, DVPP VDEC 하드웨어 디코딩 → DVPP VPC/AIPP → AscendCL NPU 추론 → HTTP 제어 엔드포인트까지의 전체 경로를 검증했습니다. 1080p H.264 영상 269프레임을 디코딩 오류 0건으로 모두 디코딩·추론했으며 평균 프레임당 약 13.9ms에 차량을 정상 감지했습니다. 또한 VDEC 채널 127 및 자동 선택, FFmpeg 소프트웨어 디코딩 폴백, systemd 설치·시작·중지 흐름을 검증했고 빈 요청 본문의 POST /stop이 400을 반환하던 문제를 수정했습니다. 이러한 실기기 검증은 Ascend 310B4의 SoC 인식, 모델 변환부터 배포 인수까지 재현 가능한 폐루프를 만들었고, 현장 투입 전 310B4 전용 호환성 문제를 점검하고 디버깅·재작업을 줄일 수 있는 실측 근거를 제공합니다.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>core</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT 팀이 RUNTIME-NVIDIA를 Jetson에 맞게 개발하고 실제 장비에서 검증할 수 있도록 NVIDIA Jetson AGX Orin 엣지 컴퓨팅 박스를 제공했습니다. 팀은 이 장비에서 H.264와 H.265 형식의 1080p RTSP 영상 두 개를 각각 초당 30프레임으로 동시에 처리하며 NVDEC 하드웨어 디코딩, CUDA 전처리, TensorRT FP16 추론을 검증했습니다. 30초 동안 런타임에 기록된 큐 프레임 손실과 오류는 모두 0건이었습니다. 또한 NVIDIA GeForce RTX 2080 Ti 그래픽 카드를 제공해 팀이 이 카드에서 YOLOv8n FP16 엔진을 빌드하고 두 RTSP 스트림을 동시에 처리할 수 있는지 검증하도록 도왔습니다. 25초간 두 영상을 동시에 재생했을 때 평균 추론 속도는 H.264(1280×720)에서 29.96 FPS, H.265(640×480)에서 10 FPS였습니다. 두 스트림 모두 큐에서 누락된 프레임과 실행 오류가 없었으며, 로컬 HTTP 테스트 서버는 알림 25건과 하트비트 19건을 수신했습니다. 또한 EasyAIoT 팀이 RUNTIME-ASCEND-310P의 Atlas 300V 공용 지원을 실제 장비에서 검증할 수 있도록 Atlas 300V 엣지 박스(Phytium D2000, Kylin V10 ARM64, Ascend310P4 SoC)를 제공했습니다. 팀은 이 장비에서 런타임 빌드와 컨트랙트 테스트를 완료하고, ATC로 YOLOv8n을 OM 모델로 변환했으며, DVPP VDEC 하드웨어 디코딩, AscendCL 추론, systemd 서비스 관리, /health 상태 점검을 검증했습니다. 검증 테스트에서 984프레임을 디코딩하고 추론했으며 디코딩 및 추론 오류는 0건이었고, preflight 결과는 VDEC_OK였습니다. 또한 RK3576 엣지 AI 박스(HZ-RK3576B38-CM, Rockchip RK3576)를 제공해 팀이 독립 모듈 RUNTIME-RK3576을 실제 장비에서 개발하고 검증할 수 있도록 했습니다. 팀은 MPP 하드웨어 디코딩, RGA 전처리, 듀얼 코어 RKNPU INT8 추론을 검증했으며, 두 RTSP 스트림을 동시에 처리할 때 각각 약 15 FPS로 안정적으로 동작하고 NPU 추론 오류와 큐 프레임 손실은 모두 0건이었습니다. YOLOv8n INT8 벤치마크는 두 NPU 코어에서 93.90 FPS를 기록했습니다. 또한 Atlas 300I Duo 박스(Hygon 3350, Kylin V10 x86, 듀얼 Ascend310P3 칩)를 제공해 팀이 독립형 RUNTIME-ASCEND-300I-DUO 모듈을 실제 장비에서 빌드하고 검증할 수 있도록 지원했습니다. 팀은 이 장비에서 런타임 빌드와 컨트랙트 테스트를 완료하고, ATC로 YOLOv8n을 OM 모델로 변환했으며, DVPP VDEC 하드웨어 디코딩, AscendCL 추론, 두 칩의 동시 구동, FFmpeg 소프트웨어 디코딩 폴백, /health 상태 점검, /stop 중지 인터페이스를 검증했습니다. 듀얼 칩 검증 테스트에서 각 칩이 984프레임을 디코딩하고 추론했으며 디코딩 및 추론 오류는 0건이었고, 두 칩 모두 preflight 결과가 VDEC_OK였습니다.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>智能化弱电-叶生</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT 프로젝트의 RK3568 엣지 컴퓨팅 플랫폼 방향 발전을 위해 RK3568 엣지 컴퓨팅 박스 한 대를 흔쾌히 제공하여 독립 모듈 RUNTIME-RK3568의 실기기 검증 환경으로 사용할 수 있게 했습니다. 팀은 이 박스에서 RKNN Runtime 2.3.2와 단일 코어 RKNPU를 연동하고 MPP 하드웨어 디코딩 → RGA 전처리 → RKNN INT8 추론 전체 경로를 완성했으며, 640×360·15 FPS RTSP 듀얼 스트림 실시간 작업의 systemd 관리와 상태 검증까지 통과했습니다. 각 스트림은 약 15 FPS로 안정적으로 동작했고 NPU 추론 오류는 0이었으며, YOLOv8n INT8 벤치마크는 목표 10 FPS 대비 24.8 FPS를 기록했습니다. 이 박스는 RK3568 독립 런타임의 엔드 투 엔드 배포, 성능 측정, 실기기 검증에 핵심적인 하드웨어 지원을 제공하여 국산 중저가 엣지 컴퓨팅 플랫폼에서 재현 가능하고 납품 가능한 실기기 검증 폐루프를 구축했으며, 엣지 컴퓨팅 제품군을 보강하는 데 중요한 가치를 더했습니다.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>刘帅</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT 프로젝트의 AMD 하드웨어 생태계 대응과 이기종 연산 커버리지 확장을 위해 AMD GPU와 Ryzen AI NPU 듀얼 하드웨어 추론 런타임의 전체 구현을 처음부터 기여했습니다(독립 모듈 RUNTIME-AMD-GPU, RUNTIME-AMD-NPU): 「RTSP 수신 → VAAPI 하드웨어 디코딩 → HIP GPU 전처리 → ONNX Runtime 추론 → VAAPI H.264 하드웨어 인코딩 → RTMP 푸시」로 이어지는 엔드 투 엔드 하드웨어 가속 영상 경로를 완성했고, GPU 측은 MIGraphX EP, NPU 측은 VitisAI NPU EP로 추론을 구현했습니다. 하드웨어 경로가 없으면 CPU 소프트웨어 경로로 폴백하지 않고 즉시 실패하며, GPU 추론과 VAAPI 인코딩을 프로세스 내 상호 배제로 직렬화해 MIGraphX와 VAAPI 간 동시성 충돌을 방지합니다. 또한 의존성 준비, 환경 사전 점검, 빌드·설치 스크립트와 systemd 서비스, VIDEO 클라우드 측 런타임 타깃 선택과 모듈별 배포 회귀 테스트를 함께 기여했고, AMD Ryzen AI Max+ 395(Strix Halo) 참조 실기기에서 GPU와 NPU 두 경로를 엔드 투 엔드 검증(NPU 단일 스트림 YOLO11n 전체 프레임 추론 25fps, 프레임당 약 10.5ms, 오류 0)하여 AMD iGPU와 XDNA NPU를 동시에 지원하는 몇 안 되는 오픈소스 AI 영상 솔루션을 만들고 프로젝트의 이기종 연산 지평을 크게 넓혔습니다.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>哒宰~🐾</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">EasyAIoT 프로젝트의 국산 하이실리콘 칩 엣지 영상 분석 방향 발전을 위해 하이실리콘 Hi3519DV500 / Hi3516DV500 SVP 듀얼 런타임의 전체 구현을 처음부터 기여했습니다(독립 모듈 RUNTIME-HI3519DV500, RUNTIME-HI3516DV500, PR !117로 병합, 88개 파일 9,300여 줄): 「RTSP 수신 → MPP VDEC 하드웨어 디코딩 → VPSS letterbox + AIPP → SVP ACL OM 추론 → MPP VENC H.264 하드웨어 인코딩 → RTMP 푸시」로 이어지는 엔드 투 엔드 하드웨어 가속 영상 경로를 완성했고, 추론은 하이실리콘 ATC 툴체인으로 변환한 .om 모델(YUV420SP AIPP 입력, DecBBox → Filter → Sort → NMS 융합 커스텀 연산자)을 사용합니다. 엄격 모드에서는 하드웨어 경로가 없으면 CPU 추론이나 소프트웨어 인코딩으로 폴백하지 않고 즉시 실패합니다. 또한 MODEL-CONVERTER에 두 하이실리콘 대상의 모델 변환 경로, VIDEO 클라우드 측 런타임 타깃 인식과 배포 오케스트레이션, WEB 작업 설정과 엣지 모니터링 표시 대응, 배포 회귀 테스트를 함께 기여했고, Hi3519DV500과 Hi3516DV500 보드에서 디코딩·추론·인코딩·RTMP 푸시 전 경로가 오류 0으로 정상 동작하는 실기기 검증을 완료하여 하이실리콘 SVP 연산 경로의 공백을 메우고 국산화 엣지 연산 매트릭스를 크게 넓혔습니다. 또한 哒宰~🐾는 D-Robotics RDK X5(Sunrise 5) 실기기 하드웨어를 직접 제공하여 Sunrise 5 런타임, 모델 변환 및 VIDEO/WEB/DEVICE 전 경로 통합과 실제 비즈니스 시나리오 검증을 지원했습니다. 이 핵심 하드웨어 지원으로 플랫폼은 국산 엣지 AI 연산 제품군을 완성하고 실제 납품 가능한 RDK X5 비즈니스 솔루션을 확보할 수 있었으며, 프로젝트의 사업화와 생태계 확장에 중요한 기여를 했습니다.</td>
</tr>
</tbody>
</table>

<p style="font-size: 14px; line-height: 1.8; color: #2c3e50; font-weight: 500; margin: 20px 0; padding: 15px; background-color: #e8f4f8; border-left: 4px solid #3498db; border-radius: 4px;">
<strong>특별 감사</strong>: 위 기여자들의 노력은 크로스 플랫폼 배포 문서·스크립트, macOS 원클릭 배포 스크립트 기반 구축과 경로 탐색, 국가 표준 영상(GB28181) 역량 구현, AI 연동 검증, 멀티 GPU 학습 가용성 및 체크포인트 이어학습 역량 구현, 다중 브랜드 카메라 직접 연결 발견 및 일괄 온보딩, 천지도 공간 시각화 완전 구현, 이기종 스트리밍 미디어 클러스터 배포 및 스케줄링 아키텍처, 번호판 인식 알고리즘 및 완전한 코드 구현, EasyAIoT-Edge 종단 간 연동(카메라·AI), 교내 개발자 커뮤니티 조직 및 청년 협업 생태계 구축, IoT 장치 상·하행 폐루프와 DJI FlightHub 공중 시야 접속, Modbus-TCP / Modbus-RTU / OPC UA 산업 프로토콜 접속, 카메라 직접 연결의 발견부터 로그인/동기화/설정/다중 브랜드 출류까지의 현장 폐루프, 드래그 대시보드(Board) 구상 및 IoT 측정점 실시간/이력 값 직접 연동, 센서 부동 데이터 예측과 임계값 알람·규칙 및 중심 장치 연관 하위 장치 운행 상태 한 화면 표시, AI 영상 감시 분석 플랫폼 도문 소개 자료, 엣지 카메라 접속 및 알고리즘 노드 어피니티 스케줄링, 동일 카메라 멀티 작업·멀티 모델 단일 경로 문제의 격리 수정, 엣지 녹화 계층화 저장 및 통합 이벤트 리플레이, RK3588 실기기 테스트·문제 피드백 및 실기기 배포 경로 확보, BM1684 실기기 테스트 및 비즈니스 시나리오 적용 검증, BM1688 실기기 서버 핵심 하드웨어 지원 및 엔드 투 엔드 배포 검증 지원, 어센드 310B/310B1 실기기 배포 및 엔드 투 엔드 검증, 어센드 310B 실기기 환경 지원 및 안정성 개선 검증, RK3588 엣지 컴퓨팅 박스 핵심 하드웨어 지원, RTX 5060 Ti 및 RTX 4090 D 그래픽 카드 제공을 통한 RUNTIME-NVIDIA 실기기 통합 검증, core가 제공한 Jetson AGX Orin과 RTX 2080 Ti 그래픽 카드에서의 두 영상 스트림 동시 디코딩 및 추론 검증, core가 제공한 Atlas 300V 엣지 박스(Phytium D2000, Kylin V10 ARM64, Ascend310P4)에서의 공용 310P 런타임 실기기 검증, core가 제공한 RK3576 엣지 AI 박스에서의 독립 RUNTIME-RK3576 모듈 실기기 검증, core가 제공한 Atlas 300I Duo 박스(Hygon 3350, Kylin V10 x86, 듀얼 Ascend310P3)에서의 듀얼 칩 동시 구동을 포함한 RUNTIME-ASCEND-300I-DUO 엔드 투 엔드 실기기 검증, simon이 제공한 Ascend 310B4 실기기와 여러 310B4 적응·실기기 검증 커밋, 智能化弱电-叶生이 제공한 RK3568 엣지 컴퓨팅 박스와 RUNTIME-RK3568 독립 모듈의 듀얼 스트림 실기기 배포 검증, 墨者가 제공한 NVIDIA GeForce RTX 3090 그래픽 카드와 실기기 서버에서의 RUNTIME-NVIDIA RTX 3090(SM 8.6) 엔드 투 엔드 실기기 검증, 刘帅이 기여한 AMD GPU와 Ryzen AI NPU 듀얼 하드웨어 추론 런타임 전체 구현 및 Strix Halo 참조 실기기에서의 GPU/NPU 경로 엔드 투 엔드 검증, 哒宰~🐾가 기여한 하이실리콘 Hi3519DV500/Hi3516DV500 SVP 듀얼 하드웨어 런타임 전체 구현 및 두 보드에서의 엔드 투 엔드 실기기 검증, 그리고 Sunrise 5 전 경로 통합과 비즈니스 검증을 가능하게 한 RDK X5(Sunrise 5) 실기기 하드웨어 제공 등 여러 측면에서 EasyAIoT의 발전에 기여했습니다. 그들의 전문성과 헌신은 우리가 배우고 존경할 만합니다. 다시 한 번 이 탁월한 기여자들에게 진심으로 감사드립니다! 🙏
</p>

## 💝 오픈소스 수호자

오픈소스 프로젝트를 지속적으로 발전시키는 것은 코드와 문서만으로는 충분하지 않습니다. EasyAIoT의 연산 자원이 가장 부족하고 프로젝트가 거의 멈춰설 위기에 처했던 그 시기, 아래 분들께서 실질적인 재정 지원으로 프로젝트에 가장 필요한 추진력을 불어넣어 주셨습니다. 한 줄의 코드도 기여하지 않으셨을지 모르지만, 매 한 번의 신뢰와 지지가 EasyAIoT가 가장 어려운 고비를 넘기고 계속 전진할 수 있게 해 주었습니다. 사용자가 있고 지지자가 있는 한, 오픈소스 생태계는 더 멀리 나아갈 가치가 있습니다. EasyAIoT가 오늘 이 자리에 이를 수 있었던 것은 위기의 순간에 손을 내밀어 주신 동행자들 덕분입니다. 도움의 손길을 보내 주신 모든 분께 깊은 존경과 감사를 드립니다! 아래 순위는 특별한 순서 없이 나열되었습니다:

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

## 🏆 최우수 실천자

그들은 EasyAIoT를 「사용 가능」에서 「쉽고 잘 사용」으로 이끄는 선구자입니다. 아래 분들은 EasyAIoT 프로젝트 배포 또는 업무 시나리오 구축을 완료하였으며, 그들의 탐색과 성과는 커뮤니티에 복제·참고 가능한 벤치마크를 제시했습니다. 이 뛰어난 실천자들에게 경의와 진심 어린 축하를 드립니다! 아래 순서는 무작위입니다:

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

## 🙏 감사의 말

다음 분들께 코드 기여, 문제 피드백, 자금 기부 등 다양한 방식으로 이 프로젝트를 지원해 주셔서 감사드립니다! 아래 순서는 무작위입니다:
<table>
  <tbody>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/默者.png" width="80px;" alt="默者"/><br /><sub><b>默者</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/小满藏舟.png" width="80px;" alt="小满藏舟"/><br /><sub><b>小满藏舟</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/空空.png" width="80px;" alt="空空"/><br /><sub><b>空空</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/chen_jialin123" target="_blank"><img src="./.image/sponsor/陈家林.png" width="80px;" alt="陈家林"/><br /><sub><b>陈家林</b></sub></a></td>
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

## 💡 기대

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
더 나은 의견을 환영합니다. easyaiot을 함께 완성해 주세요.
</p>

## 📄 저작권

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Soaring Xiongkulu / easyaiot는 <a href="https://gitee.com/soaring-xiongkulu/easyaiot/blob/main/LICENSE" style="color: #3498db; text-decoration: none; font-weight: 600;">MIT LICENSE</a> 오픈소스 라이선스를 채택합니다. AI 기술의 대중화와 발전을 촉진하여 더 많은 사람들이 이 기술을 자유롭게 사용하고 혜택을 받을 수 있도록 노력하고 있습니다.
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
<strong>사용 라이선스</strong>: 개인과 기업은 100% 무료로 사용할 수 있으며, 작성자 또는 Copyright 정보를 유지할 필요가 없습니다. 기술의 가치는 널리 사용되고 지속적인 혁신에 있다고 믿으며, 저작권에 얽매이지 않기를 바랍니다. 여러분이 이 프로젝트를 자유롭게 사용, 수정, 배포하여 AI 기술이 모든 사람에게 진정으로 혜택을 줄 수 있기를 희망합니다.
</p>
