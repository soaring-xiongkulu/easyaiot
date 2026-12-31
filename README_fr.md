<div align="center">
    <img src=".image/logo.png" width="30%" height="30%" alt="EasyAIoT">
</div>

<h1 align="center">EasyAIoT (Plateforme d'application d'algorithmes intelligents intégrée cloud-bord-périphérie)</h1>

<p align="center" style="font-size: 16px; line-height: 1.8; color: #555; font-weight: 400; margin: 20px 0; text-align: center;">
Mon souhait est que ce système soit utilisé dans le monde entier, rendant l'IA véritablement accessible à tous, permettant à chacun de bénéficier des avantages de l'IA, et non pas seulement réservée à une minorité.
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

## 🌐 Site officiel

Site officiel EasyAIoT : [http://36.111.47.113:8090/](http://36.111.47.113:8090/)

Présentation produit, fonctionnalités, quatre niveaux matériels, téléchargement des installateurs et accès à la documentation — pour comprendre rapidement la valeur de la plateforme et démarrer le déploiement.

## 🏗️ Architecture de la plateforme

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
<strong>Une seule plateforme EasyAIoT pour plusieurs familles de puces.</strong> Les équipements, modèles, tâches algorithmiques et alertes sont gérés au même endroit. Chaque puce utilise un runtime et des poids de modèle adaptés.
EasyAIoT relie les équipements de terrain, l'exécution en périphérie, l'intelligence de la plateforme et les applications métier grâce à un socle unifié de données et d'événements. Les modèles, tâches, configurations et commandes descendent de façon centralisée, tandis que les vidéos, télémesures, résultats d'inférence et alertes remontent, formant une boucle complète de la perception à l'action.
</p>

<div align="center">
    <a href=".image/easyaiot-platform-architecture.png"><img src=".image/easyaiot-platform-architecture.png" width="100%" alt="Architecture unifiée d’EasyAIoT pour plusieurs familles de puces"></a>
</div>

## 📖 Présentation du projet

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
<strong>EasyAIoT</strong> (Easy AI Internet of Things) est une <strong>plateforme d'application d'algorithmes intelligents à intégration cloud-bord-périphérique</strong>, dédiée à la fusion profonde de l'intelligence artificielle et de l'Internet des objets — permettant aux caméras, capteurs et ressources de calcul en périphérie de collaborer sur le terrain. De la connexion des appareils et la collecte de données à l'analyse visuelle en temps réel, l'évaluation intelligente et l'orchestration des alertes, l'ensemble de la chaîne s'accomplit au sein d'une seule pile logicielle.
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
De nombreux projets IoT intelligents se heurtent au même obstacle lors du déploiement : systèmes vidéo, plateformes d'appareils et services algorithmiques fonctionnent en silos — l'intégration est coûteuse, l'exploitation fragmentée et la montée en charge difficile. <strong>EasyAIoT résout ce problème avec une plateforme unique</strong> — le même logiciel peut fermer la boucle intelligente sur un standalone edge <strong>2 Go</strong> (edge), atterrir sur une box 4–8 Go (mini) pour l'intelligence ponctuelle, monter sur des caméras IA tout-en-un pour une couverture d'étage, ou entrer dans un appliance full-stack d'entreprise regroupant gestion IoT, accès vidéo massif et analyse IA — sans maintenir plusieurs versions ni réintégrer des systèmes hétérogènes.
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
La plateforme comprend notamment les modules <strong>WEB, APP, DEVICE, EDGE, SENTINEL, VIDEO, RTC, AI, MODEL-CONVERTER, RUNTIME, POST, VISUALIZE, TWIN, TRANSFORM, PANEL, IDEA, HARNESS, SITE et TERMINAL</strong>, avec <strong>COMPILE</strong> pour le packaging et la livraison multiplateformes (dont Ubuntu / CentOS·RHEL <strong>7–9</strong> (x86 + <strong>CentOS ARM</strong>, paquets el7/el8/el9) / <strong>Kylin (麒麟) / openEuler (欧拉)</strong> / Windows / macOS / ARM). Côté capacités : accès caméra multi-protocoles GB28181 / ONVIF, <strong>pont P2P RTC pour caméras grand public</strong> (basé sur go2rtc, couvrant <strong>Tapo, Tuya, Ring, Nest, Xiaomi, Wyze, DoorBird, GoPro et Roborock</strong> — complément Tapo en magasin, onboarding Tuya white-label, sonnettes Ring/Nest à l'étranger, réutilisation Xiaomi, scale-out Wyze, interphone DoorBird, vues mobiles GoPro, caméras Roborock — onboarding Web en un clic vers vidéo unifiée et jugement IA), <strong>accès vue aérienne dock/drone DJI</strong>, tâches algorithmiques temps réel / capture / patrouille, <strong>couche d’exécution native haute vitesse RUNTIME</strong> (binaire compilé pour pull/décodage, inférence YOLO, push à cadres et relais multi-canal brut — moins de CPU/mémoire et latence plus stable qu’une chaîne interprétée. Le RUNTIME générique couvre le temps réel, la capture, la patrouille et le relais), détection d'objets YOLO et annotation automatique SAM zero-shot, reconnaissance faciale/plaques, post-traitement métier orchestrable, planification de clusters de calcul fédérés, <strong>sentinelle de nœuds SENTINEL</strong> (révèle en continu la disponibilité métier et la capacité ordonnancable de chaque nœud, demande le complément d’environnement en cas de manque, et dispatch selon la vraie capacité), et <strong>mode cluster edge fédéré illimité</strong> (cartes de développement ordinaires prêtes à l'emploi, décision intelligente sur site, alertes et preuves agrégées automatiquement vers le cloud, puissance de calcul déployable selon les besoins), ainsi que la gestion du cycle de vie des appareils IoT MQTT / TCP / HTTP / Modbus-TCP / Modbus-RTU / OPC UA, avec le <strong>runtime de collecte edge EDGE C#</strong> qui prend en charge sur site les protocoles industriels Modbus RTU/TCP, OPC UA et autres via des collecteurs pluginnés, une planification locale et l'intégration MQTT cloud-edge, et <strong>grands écrans de visualisation et synoptiques de processus Web</strong>, pour que les données alimentent la situation de commandement et les synoptiques de processus ; plus le nouvel <strong>service de jugement personnalisé POST</strong>, qui transforme les détections en événements métier prêts pour le terrain — moins de fausses alertes, règles configurables, essais avant mise en production ; et le <strong>engine TRANSFORM de flux de données multidirectionnel</strong>, qui livre les événements métier de la plateforme vers MES / ERP / CRM / WMS selon contrat — intégration multipartite configurable, traçable et réutilisable ; et l'<strong>entrée de livraison et de permanence PANEL</strong> pour installer et réceptionner l'appliance dès l'arrivée, sans attendre à chaque fois que les développeurs tapent des commandes à distance ; ainsi que le <strong>site officiel SITE</strong> pour présenter la valeur produit, quatre niveaux matériels et l'entrée téléchargement — comprendre d'abord, puis télécharger et déployer ; et l'<strong>IDEA IDE communautaire en ligne</strong> pour que les contributeurs ouvrent le dépôt complet dans le navigateur, co-créent avec GitHub Copilot, publient les changements en local et soumettent des PR — la contribution open source passe de « d'abord configurer l'environnement » à « ouvrir et modifier » ; et le <strong>module TERMINAL</strong> (intégré et renommé depuis l'open-source uniTerm), une entrée tout-en-un de terminal et d'exploitation à distance couvrant plus de 30 protocoles dont SSH / RDP / VNC / SFTP / bases de données / Kubernetes. Côté expérience : console Web et App mobile / mini-programme alignées — centres de commande et inspections terrain partagent la même logique métier, partout et à tout moment ; les nouvelles <strong>coques de packaging ANDROID / IOS / HARMONYOS</strong> déclinent cette expérience mobile en installateurs (APK / IPA / HAP) sur tous les systèmes de téléphone courants, depuis un seul front-end, avec un build en une commande et une gestion de version unifiée.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>En une phrase :</strong> EasyAIoT = IA + IoT — interconnecter toutes choses tout en leur donnant une vision et un contrôle intelligents.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
📄 Pour une présentation illustrée plus complète, consultez <a href=".doc/项目介绍/EasyAIoT项目介绍 V3.0.pptx" style="color: #3498db; text-decoration: none; font-weight: 600;">Présentation du projet EasyAIoT V3.0 (PPT)</a>, ainsi que <a href=".doc/项目介绍/AI视频监控分析平台.pdf" style="color: #3498db; text-decoration: none; font-weight: 600;">Plateforme d'analyse de vidéosurveillance IA (PDF)</a>. Pour les opérations métier après déploiement, voir le manuel d'exploitation de la plateforme.
</p>

### 🧠 Compatibilité avec les principales puces et valeur métier

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>Une seule plateforme EasyAIoT couvre tout le spectre de calcul, du boîtier edge à faible coût à la carte d'inférence centrale.</strong> La plateforme gère l'intégration des équipements, la conversion des modèles, l'orchestration des tâches, les alertes et l'exploitation ; les runtimes dédiés à chaque puce placent le décodage, le prétraitement et l'inférence directement sur le matériel correspondant. Vous ne maintenez pas une pile métier distincte par puce : choisissez selon le calcul, la consommation, le réseau et les exigences de localisation, puis passez progressivement du mode autonome au cluster à mesure que l'activité grandit.
</p>

| Puce / plateforme | Runtime et modèle | Capacités clés | Valeur métier et scénarios typiques |
| :-- | :-- | :-- | :-- |
| **Hôte générique** (x86_64 / ARM générique) | `RUNTIME` ; ONNX / OpenVINO | Inférence CPU, ingestion vidéo générale et boucle d'alerte | Projets pilotes accessibles, réutilisation des serveurs existants, plateforme centrale et nœuds de calcul génériques |
| **Rockchip RK3568** | `RUNTIME-RK3568` ; INT8 `.rknn` | NPU monocœur, décodage matériel MPP, prétraitement RGA, exécution autonome par manifeste local | Déploiements massifs à faible coût et faible consommation ; commerces, résidences, entrepôts — alertes locales même hors ligne |
| **Rockchip RK3576** | `RUNTIME-RK3576` ; INT8 `.rknn` | NPU double cœur, décodage matériel MPP, prétraitement RGA, inférence parallèle sur deux cœurs | Équilibre performance/consommation pour l'analyse multi-flux sur un boîtier ; commerces, campus, lignes de production |
| **Rockchip RK3588** | `RUNTIME-RK3588` ; INT8 `.rknn` | NPU triple cœur 6 TOPS, encodage/décodage 8K, double Ethernet et extension cellulaire | Boîtiers edge hautes performances ; campus, industrie, transport et sites mobiles avec boucle vidéo locale |
| **D-Robotics RDK X5** (Sunrise 5) | `RUNTIME-SUNRISE5` ; INT8 `.bin` | Décodage matériel VPU (H.264/H.265), inférence BPU (`libdnn`, YOLOv8 NV12), encodage matériel VPU H.264, push RTMP | Détection locale en temps réel sur boîtiers edge RDK X5 ; robotique, éducation et scénarios visuels compacts à faible consommation, validé sur matériel réel |
| **Sophgo BM1684** | `RUNTIME-BM1684` ; `.bmodel` | Décodage matériel Sophon VPU, prétraitement BMCV, inférence BMRuntime | Réutilisation des parc BM1684 existants ; analyse temps réel multi-flux à haut débit en salle serveur et sur campus |
| **Sophgo BM1688 / CV186X** | `RUNTIME-BM1688` ; `.bmodel` compilé monocœur | VPU + VPSS/BMCV + TPU double cœur, zéro-copie prioritaire, mémoire bornée, multi-modèles | Boîtiers edge compacts à faible consommation ; exploitation sans surveillance prolongée en commerce, industrie et énergie |
| **Ascend 310B** (310B1 / 310B4) | `RUNTIME-ASCEND-310B` ; `.om` | Décodage matériel DVPP, prétraitement VPC/AIPP, inférence AscendCL, plusieurs modèles par flux | Nœuds edge localisés à faible consommation ; analyse vidéo intelligente, résidences et campus — coût et contrôle maîtrisés |
| **Ascend 310P1** | `RUNTIME-ASCEND-310P` ; `.om` | Décodage matériel DVPP, détection VDEC avec repli logiciel FFmpeg, plusieurs OM par flux | Cartes d'inférence et serveurs edge localisés ; analyse temps réel multi-flux en campus et industrie |
| **Atlas 300V** (Ascend310P4) | `RUNTIME-ASCEND-310P` ; cible dédiée `ascend300v` + `.om` | Adapté au Phytium D2000 / Kylin V10 ARM64 ; runtime seul, plateforme sur un boîtier et cluster | Projets de localisation et de conformité ; administration, énergie, industrie, sites en réseau isolé ; validé sur matériel réel avec 984 images et zéro erreur |
| **Atlas 300I Duo** (deux Ascend310P3) | `RUNTIME-ASCEND-300I-DUO` ; `.om` | Carte unique à deux puces, répartition par alternance, un processus par puce, réutilisation des OM Ascend310P3 | Exploite les deux puces d'une même carte ; déploiements haute densité en campus, usines, commerces et stations-service |
| **HiSilicon Hi3519DV500** | `RUNTIME-HI3519DV500` ; SVP INT8 `.om` | Décodage matériel MPP (H.264/H.265), mise à l'échelle VPSS + AIPP, inférence NPU SVP, encodage matériel MPP VENC H.264, push RTMP | Analyse vidéo edge HiSilicon domestique ; sites de sécurité et d'industrie IPC/NVR, validé sur matériel réel sans erreur |
| **HiSilicon Hi3516DV500** | `RUNTIME-HI3516DV500` ; SVP INT8 `.om` | Décodage matériel MPP (H.264/H.265), mise à l'échelle VPSS + AIPP, inférence NPU SVP, encodage matériel MPP VENC H.264, push RTMP | Boîtiers edge HiSilicon économiques ; partage la chaîne d'outils et de conversion avec le Hi3519DV500, validé sur matériel réel sans erreur |
| **NVIDIA GPU** (RTX 2080 Ti / 3090 / 4090 D / 5060 Ti) | `RUNTIME-NVIDIA` ; TensorRT `.engine` | Décodage matériel NVDEC, prétraitement CUDA fusionné, TensorRT + CUDA Graph | Mise à niveau de serveurs/postes GPU existants ; inférence multi-flux à haute puissance et haute précision, déploiement privé |
| **NVIDIA Jetson AGX Orin** | ARM64 / JetPack ; `.engine` TensorRT construit sur le boîtier | Pipeline local `nvv4l2decoder → NVMM → nvvidconv/VIC → EGL` | Robotique, drones, inspection mobile et sites à réseau faible ; données confinées au boîtier, faible latence, tolérance aux coupures |
| **AMD GPU** (Radeon / Ryzen AI iGPU) | `RUNTIME-AMD-GPU` ; ONNX (MIGraphX EP) | Décodage matériel VAAPI, prétraitement GPU HIP, inférence GPU MIGraphX, encodage matériel VAAPI, push RTMP | Analyse vidéo locale en temps réel sur iGPU/GPU AMD existants ; stations de travail Ryzen AI et nœuds edge AMD GPU |
| **AMD Ryzen AI NPU** (XDNA) | `RUNTIME-AMD-NPU` ; ONNX (VitisAI NPU EP) | Décodage matériel VAAPI, prétraitement GPU HIP, inférence NPU VitisAI, encodage matériel VAAPI, push RTMP, cache local du modèle compilé | Analyse edge temps réel à faible consommation ; sur les appareils Ryzen AI, l'inférence est déchargée sur le NPU, l'iGPU gérant décodage/prétraitement/encodage |

<details>
<summary>Schémas d’inférence pour RDK X5, HiSilicon et les GPU / NPU AMD</summary>

![RDK X5 · Sunrise 5](.image/sunrise5/sunrise5-architecture.png)

![HiSilicon Hi3519DV500 / Hi3516DV500](.image/hisi/hisi-architecture.png)

![AMD Radeon GPU / Ryzen AI NPU](.image/amd/amd-architecture.png)

</details>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
<strong>Valeur métier de la plateforme :</strong> une base métier WEB/VIDEO/DEVICE unique et un flux unique d'export de modèles et d'orchestration des tâches masquent les différences de SDK, de décodage et d'inférence entre puces. Les nouveaux sites choisissent leur puce selon le coût, la consommation, la puissance de calcul et la conformité ; toute extension ou tout remplacement matériel ultérieur ne demande pas de refaire les applications métier. Exporter une fois un modèle, le convertir pour la puce cible, planifier les tâches et agréger les alertes de manière uniforme réduit nettement les coûts d'intégration, d'exploitation et de migration des déploiements multi-puces.
</p>

### 🏆 Certificats

| | | |
|:---:|:---:|:---:|
| <img src=".image/certificates/openatom-contest-4th-2026-2nd-prize.jpg" width="200" alt="4e Concours OpenAtom 2026 · 2ᵉ prix (innovation de solutions open source · parcours solutions matérielles intelligentes)"> | <img src=".image/certificates/shanghai-oss-innovation-2026-2nd-prize.jpg" width="200" alt="Concours d'innovation applicative open source de Shanghai 2026 · 2ᵉ prix (IA + logiciels industriels)"> | <img src=".image/certificates/gitee-oss-award-2025-top1.jpg" width="200" alt="Gitee Annual OSS Award 2025 · Top 1 du secteur des logiciels industriels"> |
| <img src=".image/certificates/gitee-2000-stars.jpg" width="200" alt="Gitee 2000+ étoiles"> | <img src=".image/certificates/gitee-gvp-2025.jpg" width="200" alt="Gitee GVP 2025 · Projet open source le plus précieux"> | <img src=".image/certificates/csdn-blog-expert.jpg" width="200" alt="Expert blogueur CSDN"> |

## 🚀 Démarrage rapide

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Vous ouvrez le README et murmurez : « Mon petit PC peut vraiment faire tourner ça ? » — <strong>Oui. Pas de panique.</strong>
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Niveau le plus léger, les conteneurs consomment environ <strong>1 Go</strong>. Caméras, analyse temps réel, alertes intelligentes — une petite machine ferme déjà la boucle. Lancez d’abord ce vieux laptop ; montez de niveau quand vous aurez pris goût.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>Trois étapes (Linux) :</strong>
</p>

```bash
git clone https://gitee.com/volara/easyaiot.git
cd easyaiot

# Option A (recommandé ; placer les variables d'environnement après sudo pour qu'elles atteignent le script)
sudo EASYAIOT_DEPLOY_PROFILE=edge bash .scripts/docker/install_linux.sh install

# Option B
# sudo bash .scripts/docker/install_linux.sh edge install
```

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
Puis ouvrez <code>https://&lt;IP-serveur&gt;:8888</code> — compte par défaut <code>admin</code> / <code>admin123</code>. Vérifiez :
</p>

```bash
.scripts/docker/install_linux.sh verify
# Optionnel : jeter un œil à la mémoire vs le budget du niveau
.scripts/docker/install_linux.sh resources
```

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
Tout vert ? C’est plié — plus simple que vous ne le craigniez. Allez prendre un café plus tôt.
</p>

### 🧩 edge : autonome / cluster × générique / RK3568 / RK3576 / RK3588 / D-Robotics RDK X5 (Sunrise 5) / BM1684 / BM1688 (CV186X) / Ascend 310B / 310P1 / Atlas 300V / Atlas 300I DUO / HiSilicon Hi3519DV500 / Hi3516DV500 / NVIDIA / NVIDIA Jetson / AMD GPU / AMD Ryzen AI NPU

![Architecture cloud-edge et gestion des tâches](.image/iframe5.png)

Un boîtier connecté peut garder la main sur ses tâches. Les exemples de clusters ci-dessous couvrent l’ordonnancement central, la surveillance des appareils et l’orchestration locale.

**① Hôte générique · mode autonome** (les trois étapes ci-dessus)

```bash
# Déploiement (déjà démarré à la fin de l'install)
sudo EASYAIOT_DEPLOY_PROFILE=edge bash .scripts/docker/install_linux.sh install
# Démarrer / arrêter / redémarrer / état
bash .scripts/docker/install_linux.sh start
bash .scripts/docker/install_linux.sh stop
bash .scripts/docker/install_linux.sh restart
bash .scripts/docker/install_linux.sh status
```

**② Hôte générique · mode cluster** (un centre + des nœuds de calcul)

```bash
# Plateforme centrale : choisir standard / full (mini ne déploie pas iot-node et ne peut donc pas distribuer de tâches aux nœuds de calcul)
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # Démarrer (déjà lancé automatiquement par install) ; stop | restart | status fonctionnent pareil

# Chaque nœud de calcul : cloner ce dépôt d'abord, puis n'installer que le RUNTIME générique, en pointant vers le VIDEO central (port 6000 par défaut)
sudo VIDEO_BASE_URL=http://<ip-centre>:6000 EASYAIOT_RUNTIME_BUILD_MODE=docker bash .scripts/docker/install_linux.sh runtime
bash RUNTIME/install_linux.sh status               # Acceptation : binaire et configuration du nœud en place

# Rattacher le nœud : dans le WEB central, « Gestion de cluster → Nœuds serveur », créez-le avec ses informations SSH ; la plateforme installe l'Agent
# Démarrer des tâches : un nœud de calcul n'est pas un service résident. Les tâches se créent sur le WEB central et sont dispatchées par VIDEO + Agent
# Tâches d'algorithmes → Nouvelle → « Hautes performances » → Politique de planification « Nœud spécifique » ou « Planification automatique » → Démarrer
```

**Prérequis du nœud de calcul** : l'OS doit figurer dans la matrice RUNTIME (Ubuntu 24 / 26, famille RHEL 7 / 8 / 9, openEuler 22 / 24 ; Kylin arm64 exige d'abord une image dédiée). Tant que le nœud n'a pas de paquet hors ligne, `runtime` compile RUNTIME sur place : il faut un accès Internet, Docker (le script tente de l'installer automatiquement s'il manque) et Miniconda (`/opt/miniconda3` est l'emplacement le plus sûr : sous `sudo`, conda est recherché par chemin système). Pour éviter de compiler sur le nœud, exportez d'abord le paquet sur le centre : `bash .scripts/docker/install_linux.sh export-runtime-cpp ubuntu24` (avec l'os_family du nœud, p. ex. `ubuntu24`, `el9`). Avec ce paquet, vous pouvez soit le copier dans `RUNTIME/.bundle-runtime/<os_family>/<arch>/` du nœud puis lancer `runtime`, soit — une fois le nœud rattaché — l'installer à distance depuis le WEB central via « Gestion de cluster → Nœuds serveur » → « Distribution des runtimes » → « Distribuer RUNTIME ».

**③ RK3568 · mode autonome**

```bash
cp RUNTIME-RK3568/config/standalone.tasks.example.json ./rk3568.tasks.json
# Le modèle RK3568 YOLOv8n INT8 est inclus ; modifiez les URL RTSP, les ID de tâche et les ports de contrôle
bash .scripts/docker/install_linux.sh rk3568 config-check ./rk3568.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3568 install ./rk3568.tasks.json
# Démarrer / arrêter / redémarrer / état / vérification (déjà démarré après l'install ; ajouter un ID de tâche pour n'opérer qu'un flux)
bash .scripts/docker/install_linux.sh rk3568 start
bash .scripts/docker/install_linux.sh rk3568 stop
bash .scripts/docker/install_linux.sh rk3568 restart
bash .scripts/docker/install_linux.sh rk3568 status
bash .scripts/docker/install_linux.sh rk3568 verify
```

**④ RK3568 · mode cluster**

```bash
# Plateforme centrale : choisir mini / standard / full (le boîtier remonte via EMQX + iot-sink, absents du niveau edge)
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # Démarrer (déjà lancé automatiquement par install) ; stop | restart | status fonctionnent pareil

# Boîtier : activer control_plane.enabled dans le manifeste et pointer vers le centre ; sur un boîtier déjà installé, utiliser update après modification du manifeste
sudo bash .scripts/docker/install_linux.sh rk3568 install ./rk3568.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3568 update ./rk3568.tasks.json
bash .scripts/docker/install_linux.sh rk3568 start      # Démarrer ; stop | restart | status fonctionnent pareil (status indique aussi si la gestion MQTT est en ligne)
```

Renseignez la section `control_plane` ainsi (désactivée par défaut dans l'exemple ; activez-la pour un déploiement cluster) :

```json
"control_plane": {
  "enabled": true,
  "url": "http://<ip-centre>:48080/admin-api/video/edge",
  "join_token": "<EDGE_ENROLL_TOKEN du centre ; laisser vide si le centre n'en définit pas>",
  "node_name": "Parc Nord-RK3568-01"
}
```

**Valeur métier** : le RK3568 est un boîtier edge à faible coût et faible consommation doté d'un seul NPU. Le mode autonome exécute le démultiplexage FFmpeg, le décodage matériel MPP, le prétraitement RGA et l'inférence RKNN INT8 au plus près des caméras : la vidéo brute n'a pas besoin de remonter au centre, ce qui réduit la bande passante et la charge de calcul centrales, abaisse la latence des alertes et maintient la détection même si la liaison WAN est coupée. Le mode cluster ajoute au même runtime un Agent MQTT léger et rattache plusieurs boîtiers RK3568 au menu **Edge Computing** du WEB central pour suivre l'état des équipements, la température, le NPU, les pipelines d'inférence et le statut de gestion. La panne d'un boîtier ou d'un flux n'affecte pas les autres sites, ce qui convient aux déploiements massifs à coût maîtrisé dans les commerces, campus et entrepôts.

**⑤ RK3588 · mode autonome**

```bash
cp RUNTIME-RK3588/config/standalone.tasks.example.json ./rk3588.tasks.json
# Le modèle RK3588 INT8 est inclus ; modifier les URL RTSP et n'activer control_plane qu'en cas de rattachement au centre
bash .scripts/docker/install_linux.sh rk3588 config-check ./rk3588.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3588 install ./rk3588.tasks.json
# Démarrer / arrêter / redémarrer / état (déjà démarré après l'install ; ajouter un ID de tâche pour n'opérer qu'un flux)
bash .scripts/docker/install_linux.sh rk3588 start
bash .scripts/docker/install_linux.sh rk3588 stop
bash .scripts/docker/install_linux.sh rk3588 restart
bash .scripts/docker/install_linux.sh rk3588 status
```

**⑥ RK3588 · mode cluster**

```bash
# Plateforme centrale : choisir mini / standard / full (le boîtier remonte via EMQX + iot-sink, absents du niveau edge)
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # Démarrer (déjà lancé automatiquement par install) ; stop | restart | status fonctionnent pareil

# Boîtier : pointer le control_plane du manifeste vers le centre, puis installer ; sur un boîtier déjà installé, utiliser update après modification du manifeste
sudo bash .scripts/docker/install_linux.sh rk3588 install ./rk3588.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3588 update ./rk3588.tasks.json
bash .scripts/docker/install_linux.sh rk3588 start      # Démarrer ; stop | restart | status fonctionnent pareil (status indique aussi si l'Agent MQTT est en ligne)
```

Renseignez la section `control_plane` ainsi (l'exemple a déjà `enabled` activé — changez juste l'adresse, le jeton et le nom du nœud) :

```json
"control_plane": {
  "enabled": true,
  "url": "http://<ip-centre>:48080/admin-api/video/edge",
  "join_token": "<EDGE_ENROLL_TOKEN du centre ; laisser vide si le centre n'en définit pas>",
"node_name": "Parc Nord-RK3588-01"
}
```

**RK3576 · mode autonome**

```bash
cp RUNTIME-RK3576/config/standalone.tasks.example.json ./rk3576.tasks.json
# Le modèle RK3576 YOLOv8n INT8 (NPU double cœur) est inclus ; modifier les URL RTSP et laisser control_plane.enabled=false pour un mode purement local
bash .scripts/docker/install_linux.sh rk3576 config-check ./rk3576.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3576 install ./rk3576.tasks.json
# Démarrer / arrêter / redémarrer / état / validation (déjà démarré après l'install ; ajouter un ID de tâche pour n'opérer qu'un flux)
bash .scripts/docker/install_linux.sh rk3576 start
bash .scripts/docker/install_linux.sh rk3576 stop
bash .scripts/docker/install_linux.sh rk3576 restart
bash .scripts/docker/install_linux.sh rk3576 status
bash .scripts/docker/install_linux.sh rk3576 verify
```

Les mêmes commandes peuvent être exécutées depuis `RUNTIME-RK3576/` avec son script `install_linux.sh`.

**RK3576 · mode cluster**

```bash
# Plateforme centrale : choisir mini / standard / full (le boîtier remonte via EMQX + iot-sink, absents du niveau edge ; les notifications d'alerte exigent standard / full)
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # Démarrer (déjà lancé automatiquement par install) ; stop | restart | status fonctionnent pareil

# Boîtier : passer control_plane.enabled=true dans ./rk3576.tasks.json et renseigner l'URL du centre, EDGE_ENROLL_TOKEN et node_name
sudo bash .scripts/docker/install_linux.sh rk3576 config-check ./rk3576.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3576 install ./rk3576.tasks.json
# Sur un boîtier déjà installé, utiliser update après modification du manifeste (pas de réinstallation nécessaire)
sudo bash .scripts/docker/install_linux.sh rk3576 update ./rk3576.tasks.json
bash .scripts/docker/install_linux.sh rk3576 status   # Indique aussi si l'Agent MQTT est en ligne
```

Les champs `control_plane` sont identiques à l'exemple RK3588 ci-dessus ; remplacez `node_name` par le nom du boîtier RK3576, par exemple `Parc Nord-RK3576-01`.

**Valeur métier** : le RK3576 se situe entre le RK3568 monocœur et le RK3588 tri-cœur. Son NPU double cœur offre une inférence parallèle renforcée avec un coût et une consommation maîtrisés ; en test matériel réel, il traite deux flux RTSP simultanés à environ 15 images/s chacun, et le benchmark YOLOv8n INT8 sur deux cœurs atteint environ 93,9 images/s.

- **Mode autonome** : le boîtier assure localement le décodage matériel RTSP, le prétraitement RGA et l’inférence RKNN, sans plateforme centrale ni Docker. Il fonctionne sans Internet public ni connexion au centre, garde l’inférence sur site et demande le moins d’efforts de déploiement et d’exploitation — idéal pour une livraison rapide et une réplication à faible coût sur un point de vente, un chantier ou une ligne de production.
- **Mode cluster** : l’agent MQTT remonte l’état des boîtiers RK3576. FRP permet la maintenance à distance. Le manifeste local définit les caméras et les modèles, et le boîtier pilote les tâches.

**BM1684 · mode autonome**

Installez le SOPHONSDK adapté à l’appareil et préparez un `.bmodel` compilé pour BM1684.

```bash
cp RUNTIME-BM1684/config/config.example.ini ./bm1684-gate-a.ini
# Renseignez l’URL RTSP, le modèle et la destination des alertes dans bm1684-gate-a.ini.
sudo bash .scripts/docker/install_linux.sh bm1684 install ./bm1684-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh bm1684 status gate-a
```

Pour gérer les tâches dans le WEB local, installez le profil edge sur l’hôte BM1684.

```bash
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=bm1684 bash .scripts/docker/install_linux.sh install
```

**⑦ BM1688 / CV186X · mode autonome (runtime dédié uniquement)**

```bash
cp RUNTIME-BM1688/config/config.example.ini ./bm1688-gate-a.ini
# Renseigner RTSP, .bmodel et la destination des alertes ; install démarre la tâche
sudo bash .scripts/docker/install_linux.sh bm1688 install ./bm1688-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh bm1688 status gate-a
```

**⑧ BM1688 / CV186X · mode cluster (plateforme centrale + orchestration VIDEO locale au boîtier)**

```bash
# Plateforme centrale : services métier partagés et agrégation des alertes
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install

# Boîtier BM1688 : plan de contrôle local léger et tâches épinglées à RUNTIME-BM1688
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=bm1688 bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

BM1688 refuse actuellement la distribution du runtime générique par iot-node. Créez les tâches dans le WEB local du boîtier ; son VIDEO choisit **BM1688 · VPU + VPSS/BMCV + double TPU**. Utilisez ⑦ pour un boîtier runtime sans interface locale.

**⑨ NVIDIA · mode autonome (runtime dédié uniquement)**

Les engines TensorRT sont strictement liés à l'architecture du GPU cible et à la version de TensorRT ; ils doivent donc être construits sur la carte réelle. Vérifiez d'abord le modèle de GPU et sa Compute Capability :

```bash
nvidia-smi --query-gpu=name,compute_cap --format=csv,noheader
# RTX 2080 Ti -> 7.5 ; RTX 3090 -> 8.6 ; RTX 4090 D -> 8.9 ; RTX 5060 Ti -> 12.0
```

**RTX 2080 Ti (Turing · SM 7.5) · mode autonome**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-2080ti-gate-a.ini
# Renseigner rtsp_url, model_path (<dépôt>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine) et classes_path en chemins absolus
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-2080ti-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

**RTX 3090 (Ampere · SM 8.6) · mode autonome**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-3090-gate-a.ini
# Renseigner rtsp_url, model_path (<dépôt>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine) et classes_path en chemins absolus
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-3090-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

**RTX 4090 D (Ada Lovelace · SM 8.9) · mode autonome**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-4090d-gate-a.ini
# Renseigner rtsp_url, model_path (<dépôt>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine) et classes_path en chemins absolus
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-4090d-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

**RTX 5060 Ti (Blackwell · SM 12.0) · mode autonome**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-5060ti-gate-a.ini
# Renseigner rtsp_url, model_path (<dépôt>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine) et classes_path en chemins absolus
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-5060ti-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

La RTX 5060 Ti repose sur Blackwell (SM 12.0) et exige un pilote, CUDA et TensorRT 10+ prenant en charge cette architecture ; sinon le précontrôle ou la construction de l'engine échoue explicitement, sans repli CPU ni décodage logiciel. Sur un hôte multi-GPU, utilisez `CUDA_VISIBLE_DEVICES` pour choisir la carte de construction et réglez `cuda_device` dans `[nvidia]` pour la carte d'exécution.

**Valeur métier**

- **RTX 2080 Ti** : réutiliser des cartes existantes ou en stock (11 Go de VRAM) ; testée sur deux flux 720p H.264 + 480p H.265 sans perte en file ni erreur d'exécution — adaptée à la rénovation de sites existants à budget maîtrisé, sans acheter de nouvelles cartes.
- **RTX 3090** : fleuron Ampere avec 24 Go de VRAM ; testée sur deux flux RTSP 1080p30 (H.264 + H.265) pendant 30 s avec 1 835 images décodées, 1 834 inférées, zéro perte en file et zéro erreur — adaptée à l'analyse multi-flux haute définition et au remplacement de plusieurs machines de milieu de gamme.
- **RTX 4090 D** : forte densité de calcul Ada ; testée sur un flux RTSP 10 i/s pendant 60 s avec 600 images YOLOv8n inférées, zéro perte et zéro erreur — adaptée à l'analyse haute résolution, multi-flux ou faible latence en campus et atelier, une machine remplaçant plusieurs boîtiers bas de gamme.
- **RTX 5060 Ti** : carte grand public de nouvelle génération, bon compromis puissance/coût ; testée sur un flux 640×480 à 10 i/s pendant 65 s avec 624 images décodées et inférées sans perte ni erreur — adaptée aux nouveaux projets et au déploiement en série.
- **Mode autonome** : ingestion RTSP, décodage NVDEC, prétraitement CUDA, inférence TensorRT et rappels d'alerte bouclent sur une seule machine ; la vidéo brute reste sur site et aucun centre n'est requis — livraison rapide pour un magasin, un chantier ou une ligne.

**⑩ NVIDIA · serveur GPU piloté par le centre ou orchestration VIDEO locale**

```bash
# Plateforme centrale : standard ou full ; gestion des caméras, tâches, modèles et agrégation des alertes
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
```

**Pilotage central.** Construisez le moteur sur le GPU cible, installez `RUNTIME-NVIDIA` et enregistrez l’agent. Dans la console WEB centrale, sélectionnez le nœud cible et **NVIDIA** pour une tâche C++ en temps réel. Voir [la configuration](#architecture-deployment).

**YOLOv8n**

- `/opt/easyaiot/RUNTIME-NVIDIA/bin/RUNTIME`
- `/opt/easyaiot/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine`
- `/opt/easyaiot/RUNTIME-NVIDIA/models/coco.names`

**Orchestration locale.** Exécutez les commandes d’installation `edge` et de vérification de chaque bloc si le site a besoin de ses propres WEB et VIDEO.

**Nœud RTX 2080 Ti**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**Nœud RTX 3090**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**Nœud RTX 4090 D**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**Nœud RTX 5060 Ti**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

Dans la console WEB du nœud, créez la tâche avec **NVIDIA · NVDEC + CUDA Graph + TensorRT**. Pour un boîtier autonome, voir ⑨.

**Valeur métier**

- **Gestion unifiée de cartes hétérogènes** : un centre intègre les nœuds 2080 Ti, 3090, 4090 D et 5060 Ti dans le même système vidéo et de tâches algorithmiques ; la 2080 Ti traite les caméras existantes ou à faible débit, la 3090 les analyses multi-flux haute définition, la 4090 D les vidéos à forte valeur et densité, la 5060 Ti la nouvelle extension — adéquation carte/charge et protection de l'investissement existant.
- **Bande passante et calcul traités localement** : décodage, prétraitement et inférence restent sur le nœud GPU ; seuls alertes, heartbeats et états remontent au centre, réduisant l'upload vidéo brut et la charge de transcodage/inférence centrale.
- **Montée en charge horizontale et exploitation unifiée** : ajoutez des nœuds avec les mêmes commandes ; chaque nœud construit un engine adapté à son GPU, évitant les échecs liés à la copie d'un engine entre GPU ; caméras, modèles, tâches et règles d'alerte sont configurés au centre.

**NVIDIA Jetson (AGX Orin) · mode autonome**

Jetson est ARM64 + JetPack et `install_linux_arm.sh` n'a pas de sous-commande `nvidia` ; pour un boîtier autonome avec runtime seul, exécutez donc `RUNTIME-NVIDIA/install_linux.sh` directement sur le boîtier. Le build détecte l'arbre de périphériques `nvidia,tegra` et active le backend `nvv4l2decoder → NVMM → nvvidconv/VIC → EGL` ; la base validée est L4T R36.4.3 / CUDA 12.6 / TensorRT 10.3 / SM 8.7.

```bash
sudo apt-get install cmake g++ pkg-config libcurl4-openssl-dev libjsoncpp-dev \
  libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev gstreamer1.0-tools \
  gstreamer1.0-plugins-good gstreamer1.0-plugins-bad
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./install_linux.sh build
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
cp config/config.example.ini ./jetson-gate-a.ini
# Renseigner rtsp_url ; model_path pointe vers le chemin absolu du fichier .engine construit ci-dessus et classes_path est un chemin absolu ; conserver enable_rtmp=false
sudo ./install_linux.sh install ./jetson-gate-a.ini gate-a
./install_linux.sh status gate-a
curl -fsS http://127.0.0.1:8001/metrics   # decode_ep=jetson-nvv4l2decoder-nvmm-egl, compute_capability=8.7, errors=0
```

Appliance autonome sur un seul boîtier (WEB + VIDEO + `RUNTIME-NVIDIA` sur le même Jetson ; construire d'abord l'engine TensorRT sur ce boîtier avec les commandes ci-dessus) :

```bash
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia \
  bash .scripts/docker/install_linux_arm.sh install
bash .scripts/docker/install_linux_arm.sh status
```

**NVIDIA Jetson (AGX Orin) · mode cluster (plateforme centrale + orchestration VIDEO locale au boîtier)**

Construisez d'abord le runtime et l'engine TensorRT sur chaque Jetson avec les commandes du mode autonome ci-dessus, puis exécutez :

```bash
# Plateforme centrale : standard ou full (sur un centre ARM, remplacer le script par install_linux_arm.sh)
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install

# Boîtier Jetson : plan de contrôle local léger + orchestration VIDEO épinglée sur le runtime NVIDIA
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia \
  bash .scripts/docker/install_linux_arm.sh install
bash .scripts/docker/install_linux_arm.sh status
```

**Valeur métier** : le boîtier Jetson conserve le décodage matériel NVDEC, le prétraitement CUDA et l'inférence TensorRT FP16/INT8 sur son GPU local : la vidéo brute n'est pas renvoyée et les données d'image restent sur site, ce qui convient aux sites sensibles à la confidentialité/conformité, à la bande passante montante et à la latence des alertes (usines, campus, commerces, chantiers). Sur le boîtier AGX Orin validé, deux flux RTSP 1080p 30 i/s simultanés (H.264 + H.265, 907 images chacun sur 30 s) ont tourné sans perte en file ni erreur ; vérifiez la capacité réelle dans `/metrics` sur le boîtier cible. Le mode autonome livre une seule machine — runtime seul ou appliance WEB + VIDEO locale — sans dépendance au centre, avec le coût de déploiement le plus faible. Le mode cluster garde l'orchestration VIDEO et l'inférence au plus près de chaque boîtier tandis que la plateforme centrale fournit les services métier partagés ; ajoutez un Jetson par site pour monter en charge horizontalement et isoler les pannes sans augmenter la charge GPU centrale. Les engines TensorRT sont liés à l'architecture GPU du boîtier et à la version de TensorRT : construisez-les et validez-les sur chaque Jetson ; si NVDEC, CUDA, TensorRT ou les plugins GStreamer manquent, l'échec est immédiat, sans repli CPU ni décodage logiciel. Pour un hôte à GPU discret, utilisez ⑨.

Équivalent interactif : `sudo bash .scripts/docker/install_linux.sh install` → choisir `0) edge` → puis `1) standalone` ou `2) integrated`. Si l'installation d'un nœud de calcul demande un Gateway URL ou un MQTT broker, validez par Entrée (le MQTT broker peut rester vide : lorsqu'elle distribue une tâche formelle, la plateforme centrale réécrit elle-même l'adresse du bus d'alarmes vers une adresse joignable par le nœud). Pour ① et ②, sur hôte ARM remplacer le script par `install_linux_arm.sh`, sur Kylin par `install_linux_kylin.sh` ; les sous-commandes sont identiques.

## 🌟 Réflexions sur le projet

### 📍 Positionnement du projet

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT est une plateforme intelligente d'Internet des Objets (IoT) à intégration cloud-bord-périphérique, se concentrant sur l'intégration profonde de l'IA et de l'IoT. Grâce à des capacités fondamentales telles que la gestion des tâches algorithmiques, l'analyse de flux en temps réel et le raisonnement en cluster de services de modèles, la plateforme réalise une boucle fermée complète allant de la connexion des appareils à la collecte de données, l'analyse par IA et la prise de décision intelligente, atteignant véritablement l'interconnexion et le contrôle intelligent de toutes choses.
</p>

### 🔧 Module matériel IA edge RK3588

`RUNTIME-RK3588` est un runtime d'inférence autonome d'EasyAIoT pour Rockchip RK3588, maintenu séparément du `RUNTIME` générique. Le traitement vidéo est fixé sur les unités matérielles du SoC : FFmpeg ne fait que démultiplexer, MPP décode, RGA redimensionne et convertit les couleurs, les trois cœurs NPU infèrent en parallèle et MPP encode via `h264_rkmpp`. Les images circulent entre les unités sous forme de DMA-BUF ; des images BGR ne sont créées que là où un accès CPU est nécessaire : incrustation, capture de preuve et diffusion.

- **Chemin de données :** MPP produit un groupe borné de buffers NV12 DMA-BUF ; RGA écrit directement dans la mémoire d'entrée RKNN préallouée, sans copie ni reconstruction de tenseur par image.
- **Parallélisme trois cœurs :** chaque cœur NPU est associé à un worker dédié, avec son propre anneau de tâches et de résultats ; les poids du modèle sont partagés. L'ordonnanceur choisit la lane la plus courte et un thread dédié collecte les résultats. Le benchmark fourni vise 150 FPS agrégés pour le modèle YOLOv8n INT8 spécifié.
- **Ressources bornées :** le pool d'images, les anneaux de tâches et de résultats par cœur et l'anneau de résultats ont une capacité fixe ; buffers et tenseurs sont alloués une seule fois au démarrage. En surcharge, l'image la plus ancienne est abandonnée et comptée, donc latence et mémoire ne croissent pas avec la durée de service.
- **Arrêt en cas d'absence :** au démarrage, RK3588, RKNPU, RGA, MPP, DRM et `h264_rkmpp` sont vérifiés ; un élément manquant arrête le processus. Aucun repli ONNX, inférence CPU, décodage logiciel ou `libx264`, ce qui évite les déploiements qui « fonctionnent » avec une latence et une charge CPU inacceptables.
- **Forme de déploiement :** l'inférence locale ne transmet que détections, alertes et images de preuve, laisse la vidéo d'origine sur site et réduit la bande passante montante et le délai de réaction. Double Ethernet, Wi-Fi, 4G/5G et SIM couvrent réseaux isolés, sites mobiles et liaisons de secours.

**Architecture système RK3568 / RK3576 / RK3588**

![Schéma d'architecture RK3568 / RK3576 / RK3588](.image/rk3588/rk3588-architecture.jpg)

Ce chemin matériel est implémenté par le boîtier RK3588 présenté ci-dessous : face avant avec extension sans fil, boîtier et connectique.

<div align="center">
  <img src=".image/rk3588/rk3588-front-wireless.jpg" width="32%" alt="Face avant et extension sans fil RK3588">
  <img src=".image/rk3588/rk3588-box.jpg" width="32%" alt="Boîtier edge RK3588">
  <img src=".image/rk3588/rk3588-io-panel.jpg" width="32%" alt="Connectique RK3588">
</div>

Le module RK3588 détermine si l'appliance peut inférer localement en temps réel et rester stable dans la durée ; PANEL, juste après, détermine si elle peut être installée, réceptionnée et exploitée sur le terrain. Ensemble, ils font de l'IA edge une solution livrable.

Le manifeste suit la convention de `RUNTIME` : `models` est un registre RKNN réutilisable et chaque entrée de `tasks` représente un flux RTSP pouvant sélectionner un ou plusieurs modèles. Dix flux correspondent à dix tâches, sans limite artificielle à un flux ou un modèle. L'installateur valide chemins, références et ports, crée un processus supervisé par flux et vérifie le chemin MPP, RGA et RKNN via `/health`. Les commandes autonome et cluster sont centralisées dans la section de déploiement edge ci-dessus.

Rattaché au centre, le boîtier apparaît dans le menu indépendant **Edge Computing** avec puce/NPU, pipelines, charge, température et accès service/SSH optionnels. La télémétrie suit `RK3588 → EMQX → iot-sink → VIDEO / WEB`, sans Kafka ni NODE ; FRP reste un canal d'accès humain facultatif.

### ⚡ Module Edge AI BM1688 à double cœur TPU

`RUNTIME-BM1688` n'est pas une recompilation ARM générique. Le chemin chaud est conçu pour BM1688 / CV186X : le VPU Sophon décode RTSP, `cv::bmcv::toBMI` référence directement les images YUV, BMCV/VPSS effectue redimensionnement, padding, couleur et quantification sur le périphérique, puis BMRuntime distribue les BModels aux cœurs 0 et 1.

- Décodage, distribution, inférence par cœur et publication sont découplés ; images, tenseurs et mémoire neuronale sont préalloués.
- Des anneaux à capacité fixe bornent la mémoire et abandonnent l'image la plus ancienne en cas de congestion afin de préserver le temps réel.
- Seuls `.bmodel`, BMRuntime/BMCV et `h264_bm` / `hevc_bm` sont acceptés. Aucun repli ONNX, CPU ou codec logiciel.
- VIDEO expose une cible BM1688 temps réel locale, avec persistance commune MQTT → iot-sink ; le runtime peut aussi être livré seul.
- `/health` et `/metrics` donnent les mesures réelles : images, latence d'inférence, erreurs et pertes des anneaux.

**Architecture système BM1684 / BM1688 (CV186X)**

![Architecture d’inférence Edge AI des BM1684 et BM1688 (CV186X)](.image/bm1688/bm1688-architecture.png)

Chaque caméra dispose d'une tâche supervisée ; `model_path_1`, `model_path_2`, etc. associent plusieurs BModels à un flux. Les commandes BM1688 autonome et cluster sont centralisées dans la section de déploiement edge ci-dessus.

### 🧠 Runtimes edge des familles Ascend 310B et 310P

`RUNTIME-ASCEND-310B`, `RUNTIME-ASCEND-310P` et `RUNTIME-ASCEND-300I-DUO` sont les runtimes vidéo temps réel d’EasyAIoT pour **Atlas 200I/500 A2 (Ascend 310B)**, **Ascend 310P1 et Atlas 300V (SoC `Ascend310P4`)** et **Atlas 300I Duo (SoC `Ascend310P3`, double puce)**. Atlas 300V et 310P1 partagent un runtime, avec des cibles de modèle distinctes, `ascend300v` et `ascend310p` respectivement. Les runtimes 310B et 310P utilisent CANN 8.5.0 ; les runtimes 300V et 300I DUO utilisent le CANN Toolkit adapté à la machine cible. FFmpeg démultiplexe les flux RTSP ou les fichiers locaux en H.264/H.265 au format Annex B. DVPP VDEC décode la vidéo en NV12 dans la mémoire de l'accélérateur. DVPP VPC redimensionne l'image en conservant ses proportions, la complète et écrit directement dans le tampon d'entrée du modèle OM. L'AIPP statique convertit et normalise les couleurs, puis AscendCL exécute l'inférence asynchrone sur le NPU. Le CPU traite la sortie YOLO et ramène les cadres de détection aux coordonnées de l'image source.

- Sur **310P1 / Atlas 300V / Atlas 300I DUO**, le runtime aligne le pas de ligne NV12 sur 16 octets, et la largeur ainsi que le décalage gauche de la zone de collage VPC sur 16 pixels. Il utilise cette zone pour ramener les cadres aux coordonnées d’origine. La largeur d’entrée de l’AIPP statique doit être un multiple de 16.
- Chaque flux utilise son propre processus et son propre `ascend.vdec_channel`. Les identifiants de canal vont de 0 à 127 sur 310B et de 0 à 255 sur 310P1, Atlas 300V et Atlas 300I DUO. Un processus peut exécuter plusieurs modèles `.om` avec des tampons d’entrée et de sortie réutilisables. Sur 300I DUO, `device_id=0` et `1` correspondent aux deux puces ; VIDEO répartit les flux entre les deux par défaut (`RUNTIME_ASCEND_300I_DUO_DEVICE_ID` permet d’en fixer une).
- `/health`, `/metrics` et `/detections` sont accessibles sur l'interface de boucle locale. Les alertes et les signaux de présence des tâches peuvent être transmis à VIDEO par HTTP.

**Architecture des familles Ascend 310B et 310P**

![La famille Ascend 310P comprend Ascend310P1, Atlas 300V (Ascend310P4) et Atlas 300I DUO (deux Ascend310P3)](.image/ascend/ascend-310b-architecture.png)

Installez le CANN Toolkit et les pilotes correspondant à la puce avant la compilation. Chaque runtime possède son propre code source, ses scripts de compilation, sa configuration et son service systemd. Exécutez les commandes correspondant à votre puce depuis la racine du dépôt. Vérifiez le SoC avec `npu-smi info` et préparez un modèle `.om` compilé pour ce SoC.

**Ascend 310B4 (Orange Pi AIpro) · déploiement autonome**

```bash
# Prérequis : installer le CANN Toolkit, les pilotes et les paquets d’opérateurs correspondant au SoC cible ; le mode plateforme sur un seul boîtier nécessite aussi Docker et Huawei Ascend Docker Runtime
bash RUNTIME-ASCEND-310B/install_linux.sh build
bash RUNTIME-ASCEND-310B/install_linux.sh preflight
# Attendu : ASCEND_PREFLIGHT_OK Ascend310B4 VDEC_OK ; si VDEC est indisponible, définir [ascend] decoder=ffmpeg

# Convertir un OM pour le SoC exact (ATC nécessite Python avec numpy ; un modèle YOLOv8n ONNX convient)
export PATH=/usr/local/miniconda3/bin:$PATH
bash RUNTIME-ASCEND-310B/scripts/convert_om.sh model.onnx RUNTIME-ASCEND-310B/models/yolov8n.om Ascend310B4 images 640 640

# Option A : runtime seul sur un boîtier ; systemd lance la tâche et vérifiez le point de santé
cp RUNTIME-ASCEND-310B/config/config.example.ini RUNTIME-ASCEND-310B/config/gate-a.ini
# Renseignez l’URL RTSP, model_path et la destination des alertes/heartbeats dans gate-a.ini.
sudo bash RUNTIME-ASCEND-310B/install_linux.sh install RUNTIME-ASCEND-310B/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310B/install_linux.sh verify gate-a 8200

# Option B : boucle plateforme sur un boîtier (WEB + VIDEO + runtime 310B ; ingestion, analyse et alertes sur une même machine)
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend310b bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**Ascend 310B4 · déploiement en cluster (plateforme centrale + plusieurs nœuds de calcul 310B4)**

```bash
# Plateforme centrale : standard ou full ; gestion métier, orchestration des tâches et agrégation des alertes unifiées
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# Chaque nœud de calcul 310B4 : installez CANN/pilotes, compilez et installez le runtime (pas de plateforme centrale complète sur le nœud)
bash RUNTIME-ASCEND-310B/install_linux.sh build
sudo install -Dm0755 RUNTIME-ASCEND-310B/build/RUNTIME /opt/easyaiot/RUNTIME-ASCEND-310B/bin/RUNTIME
sudo install -Dm0644 RUNTIME-ASCEND-310B/scripts/cann_env.sh /opt/easyaiot/RUNTIME-ASCEND-310B/bin/cann_env.sh
bash RUNTIME-ASCEND-310B/install_linux.sh preflight   # Côté nœud : ASCEND_PREFLIGHT_OK Ascend310B4 VDEC_OK

# WEB central : Gestion du cluster → Nœuds serveurs → ajoutez le nœud avec SSH ; la plateforme installe l’Agent automatiquement
# WEB central : Tâches algorithmiques → nouvelle Analyse vidéo temps réel (faible latence) → runtime Ascend 310B · DVPP + AscendCL
#   → choisissez un OM pour le SoC exact → politique d’ordonnancement Nœud spécifié et sélectionnez le nœud 310B4 → démarrer
# Le nœud envoie les alertes et les heartbeats des tâches à VIDEO central via HTTP ; ajoutez des boîtiers 310B4 pour augmenter les flux analysés en parallèle
```

**Valeur métier** : Le déploiement autonome regroupe le décodage matériel DVPP, l’inférence AscendCL et la boucle d’alerte locale sur un seul Orange Pi AIpro : les pilotes sur site (boutique, chantier) sont rapides et peu coûteux, avec une moyenne mesurée d’environ 13,9 ms par image en 1080p H.264. Le déploiement en cluster confie à la plateforme centrale la gestion des tâches, des modèles et des alertes, tandis que plusieurs nœuds 310B4 augmentent horizontalement le nombre de flux analysés ; la vidéo brute reste en périphérie et seuls les alertes et heartbeats remontent, ce qui réduit la bande passante montante et la charge de calcul centrale. Les deux modes partagent le même RUNTIME, les mêmes modèles OM et les mêmes configurations : un pilote peut passer d’un boîtier à un cluster multi-nœuds sans réadaptation ni divergence de versions.

**Ascend 310P1 · déploiement autonome**

```bash
bash RUNTIME-ASCEND-310P/install_linux.sh build
cp RUNTIME-ASCEND-310P/config/config.example.ini RUNTIME-ASCEND-310P/config/gate-a.ini
# Renseignez l’URL RTSP, le modèle et la destination des alertes dans gate-a.ini.
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install RUNTIME-ASCEND-310P/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310P/install_linux.sh verify gate-a 8200
```

**Ascend 300V (Atlas 300V / Ascend310P4) · déploiement autonome**

```bash
# Prérequis : installez le CANN Toolkit, les pilotes et les paquets d’opérateurs correspondant à Ascend310P4 ; le mode plateforme sur un seul boîtier nécessite aussi Docker et Huawei Ascend Docker Runtime
bash RUNTIME-ASCEND-310P/install_linux.sh build
bash RUNTIME-ASCEND-310P/install_linux.sh preflight
# Attendu : ASCEND_PREFLIGHT_OK Ascend310P4 VDEC_OK ; decoder=auto privilégie DVPP VDEC et bascule sur le décodage logiciel FFmpeg si VDEC est indisponible

# Convertir un OM pour Ascend310P4 (ATC nécessite Python avec numpy ; la largeur d’entrée AIPP doit être un multiple de 16)
export PATH=/usr/local/miniconda3/bin:$PATH
bash RUNTIME-ASCEND-310P/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-310P/models/yolov8n.om Ascend310P4 images 640 640

# Option A : runtime seul sur un boîtier 300V ; systemd lance la tâche et vérifie le point de santé
cp RUNTIME-ASCEND-310P/config/config.example.ini RUNTIME-ASCEND-310P/config/gate-a.ini
# Renseignez l’URL RTSP, model_path, classes_path et la destination des alertes/heartbeats dans gate-a.ini (target peut être ascend300v ou ascend310p)
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install RUNTIME-ASCEND-310P/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310P/install_linux.sh verify gate-a 8200

# Option B : boucle plateforme sur un boîtier (WEB + VIDEO + runtime 300V ; ingestion, analyse et alertes sur une même machine)
# Sur Kylin ARM64, utilisez .scripts/docker/install_linux_kylin.sh ; sur les autres hôtes ARM, install_linux_arm.sh
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend300v bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**Ascend 300V · déploiement en cluster (plateforme centrale + plusieurs nœuds de calcul 300V)**

```bash
# Plateforme centrale : standard ou full ; gestion métier, orchestration des tâches et agrégation des alertes unifiées
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# Chaque nœud de calcul 300V : installez CANN/pilotes, compilez et publiez le runtime dans /opt/easyaiot/RUNTIME-ASCEND-310P (pas de plateforme centrale complète sur le nœud)
bash RUNTIME-ASCEND-310P/install_linux.sh build
bash RUNTIME-ASCEND-310P/install_linux.sh preflight   # Côté nœud : ASCEND_PREFLIGHT_OK Ascend310P4 VDEC_OK
bash RUNTIME-ASCEND-310P/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-310P/models/yolov8n.om Ascend310P4 images 640 640
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install-runtime

# WEB central : Gestion du cluster → Nœuds serveurs → ajoutez le nœud avec SSH ; la plateforme installe l’Agent automatiquement
# WEB central : Tâches algorithmiques → nouvelle Analyse vidéo temps réel (faible latence) → runtime Ascend 300V · DVPP + AscendCL
#   → choisissez un OM pour Ascend310P4 → politique d’ordonnancement Nœud spécifié et sélectionnez le nœud 300V → démarrer
# Le nœud envoie les alertes et les heartbeats des tâches à VIDEO central via HTTP ; ajoutez des boîtiers 300V pour augmenter les flux analysés en parallèle
```

**Valeur métier** : L’Atlas 300V (Phytium D2000, Kylin V10 ARM64, Ascend310P4) partage `RUNTIME-ASCEND-310P` et la chaîne DVPP VDEC / VPC / AIPP + AscendCL avec l’Ascend 310P. Le déploiement autonome regroupe l’ingestion RTSP, le décodage matériel, le prétraitement, l’inférence et la boucle d’alerte locale sur un seul boîtier ; le mode runtime seul fonctionne sans Docker ni plateforme centrale, ce qui convient aux réseaux isolés et aux sites non surveillés, tandis que la version plateforme sur un boîtier ajoute l’intégration des caméras WEB/VIDEO, la gestion des tâches et modèles et l’affichage des alertes pour un pilote rapide en boutique ou en ligne de production. Le déploiement en cluster confie à une plateforme centrale (standard/full) la gestion des nœuds, tâches, modèles et alertes de plusieurs boîtiers 300V ; la vidéo est décodée et analysée en périphérie et seuls les alertes, heartbeats et preuves remontent, ce qui réduit la bande passante montante et la charge de calcul centrale tout en respectant la localisation des données. La cible produit `ascend300v` reste distincte d’`ascend310p` afin d’aiguiller précisément tâches et modèles OM, tout en partageant un même code de runtime pour éviter la divergence de versions 310P1/300V. Sur un boîtier 300V réel (Phytium D2000, Kylin V10 ARM64), la conversion YOLOv8n en OM, le décodage et l’inférence complets de 984 images sans erreur, ainsi que la détection VDEC et le repli logiciel FFmpeg ont été validés.

**Ascend 300I DUO · déploiement autonome**

```bash
# Prérequis : installer le CANN Toolkit, les pilotes et les paquets d’opérateurs correspondant au SoC cible ; le mode plateforme sur un seul boîtier nécessite aussi Docker et Huawei Ascend Docker Runtime
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh build
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh preflight
# Attendu : ASCEND_PREFLIGHT_OK Ascend310P3 VDEC_OK ; si VDEC est indisponible, définir [ascend] decoder=ffmpeg

# Convertir un OM pour le SoC exact (ATC nécessite Python avec numpy ; un modèle YOLOv8n ONNX convient)
bash RUNTIME-ASCEND-300I-DUO/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-300I-DUO/models/yolov8n.om Ascend310P3 images 640 640

# Option A : runtime seul sur un boîtier ; systemd lance la tâche et vérifiez le point de santé
cp RUNTIME-ASCEND-300I-DUO/config/config.example.ini RUNTIME-ASCEND-300I-DUO/config/gate-a.ini
# Renseignez l’URL RTSP, model_path et la destination des alertes/heartbeats dans gate-a.ini.
sudo bash RUNTIME-ASCEND-300I-DUO/install_linux.sh install RUNTIME-ASCEND-300I-DUO/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh verify gate-a 8200

# Option B : boucle plateforme sur un boîtier (WEB + VIDEO + runtime 300I DUO ; ingestion, analyse et alertes sur une même machine)
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend300iduo bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**Ascend 300I DUO · déploiement en cluster (plateforme centrale + plusieurs nœuds de calcul 300I DUO)**

```bash
# Plateforme centrale : standard ou full ; gestion métier, orchestration des tâches et agrégation des alertes unifiées
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# Chaque nœud de calcul 300I DUO : installez CANN/pilotes, compilez le runtime et vérifiez la carte (pas de plateforme centrale complète sur le nœud)
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh build
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh preflight   # Côté nœud : ASCEND_PREFLIGHT_OK Ascend310P3 VDEC_OK

# Installez le runtime dans /opt/easyaiot/RUNTIME-ASCEND-300I-DUO ; convertissez éventuellement d’abord le modèle YOLOv8n OM intégré, install-runtime copie aussi les fichiers models/*.om et *.names existants
bash RUNTIME-ASCEND-300I-DUO/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-300I-DUO/models/yolov8n.om Ascend310P3 images 640 640
sudo bash RUNTIME-ASCEND-300I-DUO/install_linux.sh install-runtime

# WEB central : Gestion du cluster → Nœuds serveurs → ajoutez le nœud avec SSH ; la plateforme installe l’Agent automatiquement
# WEB central : Tâches algorithmiques → nouvelle Analyse vidéo temps réel (faible latence) → runtime Ascend 300I DUO · DVPP + AscendCL
#   → choisissez un OM pour le SoC exact → politique d’ordonnancement Nœud spécifié et sélectionnez le nœud 300I DUO → démarrer
# Les flux du nœud sont répartis par défaut sur device_id=0/1 ; alertes et heartbeats reviennent au VIDEO central via HTTP
```

**Valeur métier** : l’Atlas 300I Duo intègre deux puces `Ascend310P3` sur une seule carte, et ce runtime garde le démultiplexage, le décodage matériel DVPP, le prétraitement VPC et l’inférence AscendCL sur la carte. VIDEO répartit les flux par défaut sur `device_id=0/1`, afin que les deux puces analysent en parallèle au lieu d’en laisser une inactive ; la vidéo brute reste sur site et seules les détections, alertes et heartbeats remontent, ce qui réduit la bande passante montante, la charge CPU et la latence de réponse. Chaque flux utilise un processus isolé avec jusqu’à 16 modèles `.om` ; `vdec_channel=auto` choisit un canal VDEC libre et `decoder=auto` revient au décodage logiciel FFmpeg tout en conservant le prétraitement VPC DVPP et l’inférence AscendCL. `/health` expose `device_id`, `device_count`, `decode_ep` et les compteurs d’images, `/metrics` la charge et les erreurs, et `/stop` permet un arrêt propre. Sur le boîtier Atlas 300I Duo réel fourni par `core`, les deux puces ont décodé et inféré 984 images chacune sans erreur de décodage ni d’inférence, et le preflight a renvoyé `VDEC_OK` pour les deux. Les déploiements autonome et en cluster partagent le même RUNTIME, les mêmes modèles OM et les mêmes configurations : un projet pilote peut passer à un cluster multi-nœuds sans réadaptation.

**Utilisation avec VIDEO en local**

Installez CANN et Huawei Ascend Docker Runtime sur l’hôte cible, puis lancez la commande VIDEO correspondant à la puce. Dans WEB, créez une tâche d’analyse vidéo temps réel à faible latence et sélectionnez le runtime Ascend, l’exécution locale et le modèle OM correspondants.

**310B**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend310b bash VIDEO/install_linux.sh install
```

**310P1**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend310p bash VIDEO/install_linux.sh install
```

**300V (partage `RUNTIME-ASCEND-310P`)**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend300v bash VIDEO/install_linux.sh install
```

**300I DUO**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend300iduo bash VIDEO/install_linux.sh install
```

### 🚀 Module Edge AI NVIDIA GPU

`RUNTIME-NVIDIA` garde le chemin vidéo sur le GPU : NVDEC produit des surfaces CUDA/NV12, un kernel CUDA fusionné réalise couleur, letterbox et normalisation directement dans l'entrée TensorRT, puis plusieurs streams non par défaut utilisent des `IExecutionContext` indépendants sur un engine partagé. Les formes statiques peuvent capturer `enqueueV3` en CUDA Graph.

- Aucun aller-retour d'image par la RAM hôte ; la surface NVDEC est libérée dès la fin de l'inférence.
- E/S TensorRT préallouées et anneaux bornés : « zéro mémoire » signifie zéro copie d'image hôte et aucune croissance sans limite, pas zéro RAM/VRAM.
- Seuls `.engine` / `.plan` statiques construits sur le boîtier cible sont acceptés. Aucun repli ONNX Runtime, CPU ou décodage logiciel.
- VIDEO expose NVIDIA comme cible temps réel locale explicite ; `/health` et `/metrics` donnent GPU, latence, streams, octets préalloués et pertes réelles.

**Architecture système NVIDIA RTX / Jetson AGX Orin**

![Architecture du module Edge AI NVIDIA RTX / Jetson AGX Orin](.image/nvidia/nvidia-architecture.png)

Les engines TensorRT doivent être construits sur le boîtier cible pour son GPU et sa version TensorRT. Une caméra correspond à une tâche supervisée ; `model_path_1`, `model_path_2`, etc. ajoutent plusieurs engines au même flux. Les commandes autonomes et cluster ainsi que la valeur métier pour RTX 2080 Ti, RTX 3090, RTX 4090 D et RTX 5060 Ti sont centralisées dans la section de déploiement edge ci-dessus.

### 🎛️ PANEL : installer et réceptionner dès l'arrivée — permanence sans attendre le remote

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Les projets IoT intelligents butent le plus souvent sur le « dernier kilomètre » : la machine est sur site, mais <strong>elle ne s'installe pas, ne passe pas la recette, et en panne on ne peut qu'attendre que les développeurs tapent des commandes à distance</strong> — coût de présence et délai de réception restent bloqués sur les personnes. PANEL est une <strong>entrée indépendante de livraison et de permanence</strong> pour intégrateurs et exploitation terrain — installation en un clic par niveau, santé et dépendances de la machine visibles, démarrer/arrêter et lire les journaux sur place ; <strong>même avant que la console métier soit prête, on peut monter, tenir et livrer l'appliance</strong>, transformant « machine sur site → plateforme utilisable → prête à la recette » d'une attente en une boucle fermée le jour même.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Recette plus rapide</strong> : Sur place, choisir edge / mini / standard / full, installer, voir progrès et résultats immédiatement — moins de « bloqué à mi-chemin sans savoir où » ; PoC et livraison série passent la recette plus vite</li>
  <li><strong>Moins de coût présence et remote</strong> : Conteneurs actifs, pression ressources, logs bloqués — visibles d'un coup d'œil ; redémarrer, nettoyer le cache, tirer les images sans d'abord fouiller la doc ni attendre le support développeur ; la permanence traite seule les pannes courantes</li>
  <li><strong>Un même référentiel multi-projets</strong> : La même entrée d'install et d'ops se réutilise sur appliances et salles — livraison, permanence et handover partagent un standard, sans « chaque site a sa tradition orale »</li>
</ul>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
📦 <strong>Téléchargement des installateurs</strong> : Paquets pour Ubuntu / Debian, CentOS / RHEL <strong>7–9</strong> (x86 + <strong>CentOS ARM</strong>, RPM el7/el8/el9), Windows, macOS et cibles ARM / <strong>Kylin (麒麟) / openEuler (欧拉)</strong> sur <a href="https://gitee.com/volara/easyaiot/releases" style="color: #3498db; text-decoration: none; font-weight: 600;">Gitee Releases</a>.
</p>

| | | |
|:---:|:---:|:---:|
| ![Vue d'ensemble](.image/banner/panel/panel_1000.png) | ![Conteneurs](.image/banner/panel/panel_1001.png) | ![Journaux](.image/banner/panel/panel_1002.png) |
| ![Déploiement](.image/banner/panel/panel_1003.png) | ![Images prêtes](.image/banner/panel/panel_1004.png) | ![Pull images](.image/banner/panel/panel_1005.png) |
| ![Diagnostic](.image/banner/panel/panel_1006.png) | ![Maintenance](.image/banner/panel/panel_1007.png) | ![Topologie](.image/banner/panel/panel_1008.png) |

### ⌨️ TERMINAL : 30+ protocoles derrière une seule entrée — fini la panoplie d'outils pour la permanence

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Sur le terrain, le dépannage perd moins de temps sur l'incident lui-même que sur le bricolage d'outils : un client pour SSH, Navicat à installer pour les bases de données, un autre logiciel pour Redis, un client SFTP pour les transferts, et des connexions brutes au serveur pour taper des commandes docker — comptes, tunnels et bastions configurés pour chaque machine, puis reconfigurés à chaque nouvelle. TERMINAL, intégré et renommé depuis l'open-source uniTerm, couvre <strong>plus de 30 protocoles</strong> sur cinq scénarios d'exploitation — terminal distant, bureau à distance, transfert de fichiers, bases de données et conteneurs — et connecte en un clic toute la pile middleware EasyAIoT depuis le panneau de gauche ; empaqueté avec Wails v3 (Go + Vue 3) en application unique Windows / macOS / Linux, ou exécutable en mode serveur HTTP pur — « une panoplie d'outils et une pile de clients » devient « une entrée, tous les sites ».
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Terminaux & bureaux distants</strong> : terminaux distants SSH / Telnet / Mosh plus terminaux local et série, authentification par mot de passe / clé et <strong>redirection de ports par tunnel SSH</strong> jusque dans l'intranet ; bureaux distants RDP / VNC / SPICE / X11 — prenez la main sur une machine Windows sans y installer d'outil de contrôle à distance</li>
  <li><strong>Transfert de fichiers</strong> : navigation double volets sur SFTP / SCP / FTP / SMB / WebDAV / S3, avec <code>rz</code>/<code>sz</code> et glisser-déposer — rappelez sur place paquets de logs et fichiers d'expertise</li>
  <li><strong>Clients de bases de données</strong> : MySQL / PostgreSQL / Oracle / SQL Server / Redis / MongoDB prêts à l'emploi — structures de tables, requêtes SQL, édition des résultats et gestion visuelle des clés Redis en un seul endroit, sans Navicat / RDM à côté</li>
  <li><strong>Conteneurs & supervision</strong> : terminaux, journaux et démarrage / arrêt des conteneurs Kubernetes / Docker / Podman / nerdctl sur un seul écran, avec supervision temps réel CPU / mémoire / disque / réseau / processus pour localiser les goulots d'étranglement</li>
</ul>

| | | |
|:---:|:---:|:---:|
| ![Terminal SSH](.image/banner/terminal/terminal_1002.png) | ![Conteneurs](.image/banner/terminal/terminal_1000.png) | ![Journaux de conteneurs](.image/banner/terminal/terminal_1001.png) |
| ![Journaux de services](.image/banner/terminal/terminal_1008.png) | ![Structures de tables](.image/banner/terminal/terminal_1003.png) | ![Multi-bases](.image/banner/terminal/terminal_1005.png) |
| ![Requête SQL](.image/banner/terminal/terminal_1004.png) | ![Fichiers S3](.image/banner/terminal/terminal_1007.png) | ![Clés Redis](.image/banner/terminal/terminal_1006.png) |

### 📡 RTC : pont P2P caméras grand public — intégrer les appareils « sans RTSP »

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
À la maison, en magasin ou en sécurité légère, de nombreux appareils proviennent de <strong>Tapo, Tuya, Ring, Nest, Xiaomi, Wyze, DoorBird, GoPro et Roborock</strong> — protocoles P2P propriétaires, <strong>sans RTSP standard</strong>. EasyAIoT ajoute le module <strong>RTC</strong> basé sur <a href="https://github.com/AlexxIT/go2rtc" style="color: #3498db; text-decoration: none; font-weight: 600;">go2rtc</a>, qui <strong>unifie flux et audio bidirectionnel pour les neuf marques</strong> — enregistrement, prévisualisation, relais, tâches IA et alertes comme les caméras GB28181/ONVIF.
</p>

<table style="width: 100%; border-collapse: collapse; margin: 12px 0 20px; font-size: 14px;">
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 14%;">Marque</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 18%;">Fabricant</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 28%;">Appareils typiques</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600;">Valeur</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Tapo</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">TP-Link</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">IPC maison/magasin</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Complément à faible coût ; audio bidirectionnel</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Tuya</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Tuya Smart</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">IPC écosystème Tuya</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Onboarding white-label/OEM massif</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Ring</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Amazon</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Sonnettes, caméras extérieures</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Surveillance sonnettes à l'étranger</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Nest</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Google</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Nest Cam, Doorbell</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Sites premium écosystème Google</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Xiaomi</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Mi Home</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Caméras Mi Home</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Réutilisation du parc installé</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Wyze</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Wyze</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Wyze Cam v3/v4</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Scale-out ultra low-cost</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>DoorBird</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">DoorBird</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Sonnettes intelligentes</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Interphone d'entrée premium</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>GoPro</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">GoPro</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">HERO9–12</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Vues tactiques mobiles</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Roborock</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Roborock</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Aspirateurs avec caméra</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Vues mobiles sous les meubles</td></tr>
</table>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Onboarding Web en un clic</strong> : « Connecter caméra RTC » avec formulaires dynamiques par marque</li>
  <li><strong>Chaîne complète</strong> : WEB → VIDEO <code>/register/device/rtc-live</code> → API RTC → go2rtc P2P → RTSP → SRS → Jessibuca + IA</li>
  <li><strong>Audio bidirectionnel</strong> : Tapo, Tuya, Ring, Wyze, DoorBird, Roborock</li>
  <li><strong>Cycle de vie synchronisé</strong> : suppression appareil nettoie les flux go2rtc</li>
  <li><strong>Docker tout-en-un</strong> : <code>bash RTC/install_linux.sh start</code> lance go2rtc + API de gestion ; host network pour P2P LAN</li>
</ul>

### 🏷️ Annotation intelligente par LLM : décrire le métier, entraîner un petit modèle dédié

L'annotation classique se limite souvent à « personne », « véhicule » ou « casque » et exprime mal les règles réelles du terrain. EasyAIoT ajoute un flux indépendant fondé sur <strong>HARNESS</strong> : l'utilisateur décrit la scène en langage naturel ; le LLM comprend objets, actions, relations, conditions et exclusions, puis produit des annotations structurées. Après validation humaine, la plateforme enchaîne automatiquement entraînement, publication, liaison et réannotation par un petit modèle YOLO.

- <strong>Plus fidèle qu'une étiquette</strong> : le langage naturel décrit lieu, action, relation, condition et exception.
- <strong>Démarrage à froid sur mesure</strong> : aucun détecteur mature ni grand corpus annoté n'est requis avant le premier apprentissage.
- <strong>Compréhension et efficacité</strong> : le LLM traite la sémantique complexe ; le petit modèle assure ensuite une inférence rapide, économique et compatible edge.
- <strong>Boucle traçable</strong> : description → candidats LLM → validation → entraînement → publication et liaison → réannotation en masse.

<strong>Différence avec SAM3 :</strong> SAM3 localise ou segmente les objets correspondant à une courte invite visuelle. Le LLM détermine, à partir d'une description métier complète, quelle cible doit être annotée et sous quelles conditions. SAM3 convient aux objets génériques ; le LLM aux actions, relations, conditions, exceptions et à la sémantique métier.

### 🔌 EDGE : Runtime de collecte edge C# — « collecter avec précision, remonter efficacement » sur le terrain industriel

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Sur les sites industriels et de bâtiment, PLC, compteurs et capteurs sont souvent branchés sur RS-485 ou Ethernet, tandis que la plateforme cloud exige encore une stack d'acquisition séparée — protocoles écrits au cas par cas, chaque changement de configuration nécessitant une visite sur site. Chaînes d'accès longues, exploitation fragmentée, écarts cloud-edge sur les métriques. EasyAIoT ajoute un <strong>module EDGE</strong> dédié (C#) comme <strong>runtime de collecte edge déployable indépendamment</strong> : collecteurs multi-protocoles pluginnables, planification locale, analyse pilotée par configuration et intégration MQTT avec la plateforme cloud EasyAIoT — remontant les points Modbus RTU/TCP, OPC UA et autres vers un modèle d'objet unifié, avec push de configuration cloud et écriture de propriétés exécutés sur site.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
<strong>Différence avec la « passerelle » de la gestion des appareils :</strong> Dans la gestion des appareils, la passerelle est un type produit/appareil cloud (topologie GATEWAY + sous-appareils SUBSET) pour l'enregistrement, le shadow, la liaison et le downlink. EDGE n'a pas de page appareil dédiée — c'est le processus sur site qui <strong>joue le rôle de cette passerelle</strong> ; les données remontées s'affichent dans la même gestion des appareils. Une autre voie est le <strong>polling cloud-side iot-sink</strong> Modbus/OPC UA (la plateforme doit atteindre les équipements sur site) ; EDGE collecte sur site et ne remonte que via MQTT — adapté à l'isolation OT et au RS-485. Remontée/descente propriétés passerelle, proxy propriétés sous-appareils et push config sont déjà alignés pour servir de passerelle industrielle sur site ; déclaration proactive de topologie, passthrough événements/services sous-appareils, OTA et la surface protocolaire complète de la passerelle sont encore en évolution.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
<strong>Pourquoi C# pour l'acquisition IoT edge ?</strong>
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Affinité terrain industriel</strong> : C# dispose d'un écosystème mature en automatisation, SCADA et supervision — bibliothèques de protocoles et pratiques d'ingénierie riches pour Modbus, OPC UA, communication série, etc. ; faible coût d'adoption pour intégrateurs et ingénieurs automation</li>
  <li><strong>Typage fort + ingénierie structurée</strong> : mapping de points, analyse de registres et validation de configuration détectés à la compilation — plus stable et testable que les langages script pour maintenir des collecteurs multi-protocoles sur le long terme</li>
  <li><strong>Concurrence asynchrone sans blocage</strong> : <code>async/await</code> convient au polling multi-appareils et à l'I/O série/réseau concurrent — une passerelle peut planifier des dizaines de sous-appareils sans les goulots d'étranglement de chemins interprétés comme le GIL Python en polling haute fréquence</li>
  <li><strong>Stabilité de service longue durée</strong> : le runtime .NET convient aux processus 7×24 sur passerelles edge, avec mémoire et GC prévisibles ; injection de dépendances et architecture plugin permettent le hot-swap des collecteurs sans redémarrer tout le site</li>
  <li><strong>Livrabilité multiplateforme</strong> : le même code C# se publie sur PC industriels Linux x86_64 / ARM64 et boîtiers edge — déploiement monofichier/autonome sans virtualenv Python ni JVM sur site</li>
  <li><strong>Division claire avec la plateforme cloud</strong> : le edge se concentre sur collecter—analyser—publier ; DEVICE gère modèles d'objet et cycle de vie des appareils — C# ne porte pas la logique métier lourde ni l'inférence IA, reste léger et tourne indépendamment côté bus RS-485 ou sur passerelles peu puissantes</li>
</ul>

<table style="width: 100%; border-collapse: collapse; margin: 12px 0 20px; font-size: 14px;">
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50; width: 18%;">Collecteur</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50;">Protocole / scénario</td>
</tr>
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;"><code>modbus-rtu</code></td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">Modbus RTU (RS485/série) — compteurs, instruments, PLC côté bus</td>
</tr>
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;"><code>modbus-tcp</code></td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">Modbus TCP — équipements industriels Ethernet, variateurs, passerelles</td>
</tr>
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;"><code>opc-ua</code></td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">OPC UA — interconnexion contrôle industriel moderne et systèmes de supervision</td>
</tr>
</table>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Architecture de collecte pluginnée</strong> : implémenter <code>ICollector</code> pour étendre de nouveaux protocoles ; le Host gère enregistrement, planification et remontée — logique de collecte découplée du runtime</li>
  <li><strong>Double canal de configuration</strong> : <code>device-jobs.json</code> local pour fonctionnement hors ligne ; MQTT cloud <code>config/downstream/push</code> peut écraser les tâches de collecte à distance — plus besoin d'envoyer quelqu'un sur site pour changer la config</li>
  <li><strong>MQTT cloud-edge intégré</strong> : rejoint en tant que GATEWAY plateforme — remontée propriétés passerelle, proxy propriétés sous-appareils, écriture propriétés descendante via EMQX vers DEVICE/<strong>iot-sink</strong> ; création auto des sous-appareils et persistance shadow ; données affichées dans la gestion des appareils</li>
  <li><strong>Packaging autonome</strong> : <code>pack_linux.sh</code> produit des paquets Linux x86_64 / ARM64 pour PC industriels et passerelles edge — découplé de la stack principale</li>
  <li><strong>Intégration E2E prête à l'emploi</strong> : <code>bash EDGE/demo/run_e2e.sh</code> valide la chaîne complète — collecte → uplink MQTT → persistance cloud</li>
</ul>

### 🛰️ SENTINEL : sentinelle de nœuds — intégrer prêt, ordonnancer selon la vraie capacité

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
L’extension fédérée bute souvent sur « la machine est entrée, mais personne ne sait si elle peut prendre du travail » — analyse vidéo, relais de flux et entraînement exigent des disponibilités différentes ; les tâches n’arrivent que pour découvrir des manques d’environnement, et les sites remontent sans cesse les serveurs pour installer des dépendances jusqu’à ce que l’acceptance bloque sur « installé mais ne démarre pas ». EasyAIoT ajoute un <strong>module SENTINEL</strong> dédié, <strong>sentinelle de disponibilité métier</strong> qui suit chaque nœud ordonnancable : il vérifie en continu si la machine peut vraiment prendre les métiers cochés, agrège la capacité ordonnancable dans la console, et peut demander le complément d’environnement — moins de connexions serveur, moins de tâches mortes, acceptance le jour même de l’extension.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Capacité selon le métier choisi</strong> : analyse vidéo, relais, live, entraînement, grands modèles, annotation intelligente — ce qui est coché est ce que l’on surveille ; plus de conjectures par rôle</li>
  <li><strong>Surveillance dès l’intégration</strong> : après intégration, la sentinelle démarre toute seule — voir « peut-elle prendre du travail ? » le jour même</li>
  <li><strong>Ordonnancement sur vraie capacité</strong> : seuls les nœuds réellement prêts entrent dans le pool — moins de retouches « dispatché mais ne démarre pas »</li>
  <li><strong>Complément d’environnement en libre-service</strong> : en cas de manque, la plateforme peut être sollicitée pour compléter — moins d’installations manuelles sur site</li>
  <li><strong>Extension sans Internet public</strong> : sites isolés ou restreints peuvent intégrer hors ligne et synchroniser l’environnement</li>
  <li><strong>Acceptance d’un coup d’œil</strong> : santé des composants et fonctions ordonnancables sur le même écran — un langage de livraison unique</li>
</ul>


### 🧭 POST : jugement personnalisé — transformer la « détection » en événements métier exploitables

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Les projets vision butent souvent sur « le modèle a déjà encadré personnes/véhicules/objets, mais les alertes sont inutilisables » — passages hors zone qui alertent, travail normal qui alerte, alors que le client veut franchissement, séjour prolongé ou dépassement d’effectif, et l’équipe ne peut que réentraîner, arrêter les tâches et attendre le développement. EasyAIoT ajoute un <strong>service de jugement personnalisé POST</strong> dédié, qui sépare <strong>perception visuelle</strong> et <strong>jugement métier</strong> : la détection continue de « voir », le jugement orchestre par tâche « faut-il alerter et quoi rapporter » — changer les règles sans réentraîner, sans arrêter l’analyse, pour que les alertes collent enfin aux standards de chantier, campus, trafic et usine.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Orchestrer le jugement par tâche</strong> : chaque tâche algorithmique configure ses étapes de post-traitement — filtrage par zones de détection puis alerte standard ; scripts métier ou plugins sectoriels pour comptage, franchissement, séjour prolongé, présence en zone et alertes composites — une chaîne prête pour le terrain, réutilisable</li>
  <li><strong>N’alerter que là où le métier s’en soucie</strong> : lié à la « détection de zone » appareil, les cibles hors zone sont filtrées — plus de flood ; sans zone dessinée, les alertes ne sont pas bloquées. L’attention se concentre sur zones interdites, passages et postes ; fausses alertes et revue manuelle baissent nettement</li>
  <li><strong>Scripts métier et chaînes de règles coexistent</strong> : les scripts de la config de base expriment le jugement en langage terrain ; la page règles gère filtrage et ordre des étapes. Les deux capacités sont indépendantes et peuvent tourner ensemble — pas de choix forcé « script ou étapes »</li>
  <li><strong>Logique sectorielle enfichable</strong> : jugements différenciés campus/chantier/trafic sans toucher le noyau. Intégrateurs et éditeurs de solutions enregistrent, démarrent/arrêtent leurs capacités et les attachent par tâche — un même modèle de détection sert plusieurs clients</li>
  <li><strong>Essai avant mise en production</strong> : rejouer les règles en ligne avec des événements d’exemple ou réels — voir passer/rejeter et si une alerte part. L’acceptance répond « qu’a vraiment bloqué cette règle »</li>
  <li><strong>Changement de règles à effet immédiat</strong> : sauvegarder les règles d’une tâche en cours adopte le nouveau standard — sans arrêter l’analyse ni republier la vidéo</li>
  <li><strong>Perception et jugement ne se freinent pas</strong> : la surveillance continue d’analyser ; le jugement s’étend à la demande. En échec : « sauter l’étape et continuer » ou « préférer ne pas alerter qu’alerter à tort ». Inclus par défaut en standard/full ; les standalone légers peuvent d’abord boucler détection-alerte puis monter de niveau</li>
  <li><strong>Quatre plugins de jugement intégrés (sans enregistrement)</strong> : <strong><code>line_cross</code></strong> (franchissement de ligne avec lignes <code>line</code> + suivi), <strong><code>region_enter_exit</code></strong> (entrée/sortie de zone), <strong><code>dwell_timer</code></strong> (séjour prolongé / timeout), <strong><code>headcount_gate</code></strong> (seuil d’effectif) — composables avec porte de zone, passage, scripts métier et plugins sectoriels en chaînes prêtes pour le terrain</li>
</ul>

### 📱 ANDROID / IOS / HARMONYOS : un front-end, trois coques natives — un seul App pour tous les téléphones

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
La livraison mobile bute souvent sur la couverture des plateformes : une App qui ne tourne que sur un seul système cloue le personnel de terrain au téléphone fourni par l'entreprise, et chaque code natif supplémentaire double les coûts tout en faisant dériver les fonctionnalités. Le mobile d'EasyAIoT est <strong>un front-end uni-app + trois coques natives</strong> : les mêmes pages <strong>APP</strong> sont compilées en applications installables <strong>ANDROID</strong> (runtime hors ligne DCloud + Gradle → APK), <strong>IOS</strong> (coque WKWebView + xcodebuild → .app / .ipa) et <strong>HARMONYOS</strong> (coque ArkWeb + hvigor → HAP) — une seule logique métier, des installateurs natifs sur tous les systèmes de téléphone courants, sans maintenir trois codebases.
</p>

<table style="width: 100%; border-collapse: collapse; margin: 12px 0 20px; font-size: 14px;">
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 14%;">Plateforme</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 34%;">Technologie de coque</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 30%;">Artefact de build</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600;">Script en une commande</td>
</tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>ANDROID</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Runtime hors ligne uni-app DCloud + Gradle</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>easyaiot-&lt;version&gt;-&lt;env&gt;-android.apk</code></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>ANDROID/make-apk.sh</code> / <code>make-apk.bat</code></td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>IOS</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Coque WKWebView + xcodebuild (Xcode 16+)</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>.app</code> (simulateur, sans signature) / <code>.ipa</code> (appareil)</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>IOS/make-ipa.sh</code></td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>HARMONYOS</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Coque ArkWeb + hvigor (DevEco Studio)</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>easyaiot-&lt;version&gt;-&lt;env&gt;-harmonyos.hap</code></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>HARMONYOS/make-hap.sh</code></td></tr>
</table>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Un seul code, zéro divergence</strong> : Les trois coques partagent les mêmes pages APP et la même admin-api — gestion des appareils, aperçu en direct, relais de flux, tâches algorithmiques, centre d'alertes, inférence/entraînement de modèles — avec la même parité fonctionnelle que la console PC sur Android, iOS et HarmonyOS ; les différences de capacités natives du front-end sont isolées par compilation conditionnelle, un seul changement s'applique aux trois plateformes</li>
  <li><strong>Rendu natif système sur chaque plateforme</strong> : Android exécute le runtime hors ligne uni-app pour une expérience App native ; iOS sert le build H5 via le schéma personnalisé <code>easyiot://</code> pour que les pages s'exécutent comme un vrai site Web (ES Modules, localStorage et requêtes cross-origin vers admin-api se comportent comme en déploiement réel) ; HarmonyOS mappe les ressources rawfile sur l'hôte virtuel <code>http://appassets.local/</code> dans ArkWeb — aucun moteur tiers, pas de limitations file://, aucun fork de comportement</li>
  <li><strong>Un script de packaging par plateforme</strong> : <code>make-apk.sh</code> / <code>make-ipa.sh</code> (simulateur .app ou appareil .ipa) / <code>make-hap.sh</code> enchaînent contrôle de cohérence des versions → build du front-end → synchronisation des ressources → compilation native → artefact nommé ; les environnements prod / test / dev produisent des packages indépendants qui ne s'écrasent jamais</li>
  <li><strong>Point d'entrée de gestion unifié</strong> : <code>.scripts/docker/mobile.sh</code> couvre les trois plateformes — <code>status</code> (cohérence des versions + disponibilité des toolchains + artefacts existants), <code>build android|ios|harmonyos|all</code>, <code>bump</code>, <code>artifacts</code> et <code>clean</code> — les opérations courantes ne nécessitent pas d'entrer dans chaque module</li>
  <li><strong>Une commande pour aligner les cinq champs de version</strong> : manifest APP + build.gradle Android + <code>dcloud_control.xml</code> + pbxproj iOS (Debug/Release) + <code>app.json5</code> HarmonyOS — <code>.scripts/docker/mobile.sh bump 1.0.1 101</code> met à jour chaque copie puis relit pour vérifier ; chaque script de packaging refuse de produire un build quand les copies divergent — une version incohérente ne sort jamais</li>
  <li><strong>Nommage des artefacts standardisé</strong> : kebab-case en minuscules <code>easyaiot-&lt;version&gt;-&lt;env&gt;-&lt;plateforme&gt;.&lt;format&gt;</code> — tri stable pour l'archivage, idéal pour le stockage objet / CDN et la collecte d'artefacts CI ; <code>mobile.sh artifacts/clean/status</code> reconnaît les noms anciens et nouveaux</li>
  <li><strong>Pipeline CI découpé</strong> : n'importe quel runner Linux peut exécuter <code>--skip-native</code> pour builder et synchroniser les ressources front-end, puis remettre le projet préparé à un runner macOS (iOS) ou un runner DevEco auto-hébergé (HarmonyOS) pour la compilation native — une seule pipeline, trois plateformes, sans toolchain de plateforme sur chaque machine</li>
  <li><strong>Signature et distribution prêtes</strong> : Android signe avec le <code>iot.jks</code> intégré (AppKey DCloud enregistré) ; les builds simulateur iOS ne nécessitent aucun compte, tandis que les builds appareil / App Store utilisent la signature automatique avec un Team ID ; HarmonyOS génère automatiquement les signatures de débogage dans DevEco et prend en charge la signature de distribution via AppGallery Connect</li>
  <li><strong>Documentation et dépannage par module</strong> : chaque module livre son propre README couvrant la préparation de l'environnement (JDK / Xcode 16+ / DevEco), la gestion des versions, la signature et un tableau FAQ ; le guide unifié des trois plateformes vit dans <a href="MOBILE.md" style="color: #3498db; text-decoration: none; font-weight: 600;">MOBILE.md</a></li>
</ul>

### 🎯 Quatre profils matériels, une plateforme

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Beaucoup de projets IoT intelligents butent au déploiement : <strong>les fonctionnalités complètes ne tiennent pas sur de petites machines ; pour les faire tenir, on réduit les capacités, on scinde les versions et on maintient plusieurs packages de déploiement.</strong> EasyAIoT résout ce dilemme avec une seule plateforme — du <strong>standalone edge ultra-léger</strong> au <strong>boîtier edge pour l'intelligence ponctuelle, caméra tout-en-un IA pour l'analyse au mur, tout-en-un full-stack AIoT pour la chaîne complète en une seule boîte</strong>. Choisissez parmi les quatre classes de matériel terrain courantes ; le même logiciel couvre « juste démarrer », le pilote mono-site, la couverture d'un bâtiment et la livraison full-stack — sans versions séparées.
</p>

| Niveau | Matériel typique (exemples) | RAM recommandée | Ce que vous pouvez faire | Vérifié |
| :-- | :-- | :--: | :-- | :--: |
| **edge** Edge Standalone | <strong>Standalone edge léger</strong> (PC industriel 2 Go, vieux laptop, plus petite VM cloud, boîte d'essai magasin) | ≥ 2 Go | <strong>Une machine ferme d'abord la boucle</strong> (mode autonome) : WEB + VIDEO + RUNTIME ; accès caméras, analyse temps réel, alertes ; zéro DEVICE, login mené par VIDEO ; en mode cluster, seul le nœud de calcul est installé et rejoint un centre | ~**1,02 Go**, presque 1 Go de marge |
| **mini** Edge Lite | <strong>Boîtier edge</strong> (PC industriel 8 GB, tout-en-un sécurité magasin, passerelle de site) | ≥ 8 GB | <strong>Intelligence à un point</strong> : accès caméras, analyse temps réel, alertes intelligentes, inférence ; plan événements identique à standard/full (Gateway + iot-sink + EMQX) | ~4–6 GB utilisés, marge confortable |
| **standard** Standard | <strong>Caméra tout-en-un IA</strong> (terminal caméra intelligent, caméra de surveillance IA avec calcul, analyseur IA multi-capteurs) | ≥ 16 GB | <strong>Chaque caméra est un nœud intelligent</strong> : plusieurs caméras au mur couvrent un étage/campus ; appareils, règles et calcul orchestrés ensemble ; <strong>jugement personnalisé POST</strong> pour des alertes conformes au terrain | ~10 GB, stable avec marge |
| **full** Complet (défaut) | <strong>Tout-en-un full-stack AIoT</strong> (tout-en-un pilotage full-stack entreprise, hôte IoT full-stack sectoriel, plateforme intelligente cloud-bord-périphérique) | ≥ 20 GB | <strong>IoT + vidéo + IA en une boîte</strong> : gestion des appareils, accès massif, analyse intelligente, commandement unifié — capacités complètes à long terme ; inclut <strong>jugement personnalisé POST</strong> et flux métier externe | ~14 GB, pleine capacité avec marge |

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
Pour les commandes de déploiement autonome et en cluster, consultez la section de déploiement edge ci-dessus et les sections de chaque runtime.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>Sélection du niveau et conformité des ressources (vérifié) :</strong>
</p>

| | |
|:---:|:---:|
| ![Standalone edge](.image/deploy-profile-edge.png) | ![Boîtier edge mini](.image/deploy-profile-mini.png) |
| ![Caméra tout-en-un IA standard](.image/deploy-profile-standard.png) | ![Tout-en-un full-stack full](.image/deploy-profile-full.png) |

#### 🧠 Capacités d'IA

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Couche d’exécution haute vitesse RUNTIME</strong> : Sort « regarder / calculer / pousser » des chaînes interprétées vers un <strong>binaire natif</strong> qui porte <strong>pull → décodage → inférence → callback d’alerte → push à cadres</strong>. Face aux chemins Python, il évite le GIL et le coût multi-processus — sur le même matériel : <strong>plus de canaux par boîtier, latence bout-en-bout plus basse, moins de CPU/mémoire</strong>. Temps réel / capture / patrouille et relais multi-canal brut partagent la même capacité ; défaut <code>executor=cpp</code>. En pratique : d’abord des dizaines de canaux NVR clairs, puis l’IA seulement sur les canaux critiques ; basculer aperçu brut et jugement à cadres sans qu’un chemin n’écrase l’autre ; VIDEO/WEB gardent orchestration, archivage et droits, RUNTIME se concentre sur débit et latence — monter en canaux sans changer toute la machine</li>
  <li><strong>Relais de flux haute performance</strong> : Conçu pour « remplir d’abord le mur / l’écran partagé, sans activer l’IA sur chaque canal » — canaux NVR et points bâtiment en un clic. Chemin par défaut : <strong>RUNTIME</strong> haute performance (mode compatibilité toujours possible) pour garder le multi-canal brut à moindre coût. Vision brute et jugement IA peuvent coexister ; au démarrage/arrêt des tâches algo, la politique de relais suit automatiquement. Prévisualisation côte à côte pour comparer latence et cadres à l’acceptance</li>
  <li><strong>Personnalisation du nom et du logo sur tous les points de contact</strong> : Une fois EasyAIoT déployé sur site, les utilisateurs doivent voir « leur » plateforme, et non un nom de produit générique. Le tableau de bord de monitoring intègre un panneau visuel « Identité de la plateforme » permettant aux administrateurs de remplacer l'image de marque depuis l'interface — nom et logo de la console d'administration (barre latérale, titre du navigateur) ; titre indépendant du tableau de commandement ; page de connexion avec nom, logo, titre du formulaire et images de fond claires/sombres. Trois points de contact unifiés, effet immédiat, sauvegarde et réinitialisation en un clic.
    <ul style="margin: 5px 0; padding-left: 20px;">
      <li><strong>Pour les intégrateurs système et éditeurs de solutions</strong> : suppression des coûts de reskin frontend, de développement sur mesure et de cycles de release ; bascule rapide entre démo PoC et livraison client, une même base de code pour plusieurs clients, cycles de paiement raccourcis et meilleure réutilisation des solutions</li>
      <li><strong>Pour les utilisateurs finaux (administrations, campus, hôpitaux, etc.)</strong> : page de connexion, grand écran de commandement et console quotidienne affichent le nom et l'identité de l'organisation — plus d'appropriation et de crédibilité lors des visites de direction et du déploiement interne, conforme aux exigences d'image de marque des organismes publics et grandes entreprises</li>
      <li><strong>Pour les équipes de déploiement privé et d'exploitation</strong> : configuration sur site le jour de l'installation pour validation immédiate, sans attente de planning développement ; restauration en un clic après démos multi-clients ou phases pilotes, réduisant les coûts de bascule et de redéploiement</li>
    </ul>
  </li>
  <li><strong>Détection d'objets YOLO26 nouvelle génération</strong> : Détection d'objets de dernière génération intégrée à la plateforme, prête à l'emploi pour l'analyse en temps réel et la reconnaissance sur captures. Sur le même matériel, connectez davantage de caméras avec une réponse plus rapide et moins de fausses alertes. Couvre la boucle complète de la collecte de données, de l'annotation et de l'entraînement jusqu'au déploiement et à l'inférence, permettant d'itérer à moindre coût des modèles de détection sur mesure et de couvrir rapidement les scénarios courants de sécurité et industriels (port du casque, intrusion, risque d'incendie, etc.), pour que « voir juste, calculer vite, évoluer facilement » devienne la norme</li>
  <li><strong>Analyse de pose humaine YOLO26</strong> : Au-delà de la détection d'objets, ajoute l'analyse des points clés du corps et de la pose squelettique, prête à l'emploi, avec trois modes d'entrée : images, vidéos et flux caméra en temps réel. Le mode image produit simultanément annotations de squelette et comptage de personnes ; le mode vidéo prend en charge le suivi de progression et le téléchargement des résultats ; le mode caméra se connecte aux flux RTSP/RTMP en temps réel et superpose les résultats de pose sur le flux relayé pour la surveillance à distance et l'analyse comportementale. La page d'inférence de modèle permet de basculer en un clic entre « Analyse de pose » et « Détection d'objets », adaptée aux normes de travail sur chantier, l'évaluation des mouvements sportifs, la perception des rassemblements de foule et autres scénarios nécessitant de « voir clairement la structure et la forme du corps humain », faisant évoluer la plateforme de « encadrer les cibles » vers « comprendre la pose »</li>
  <li><strong>Support d'accès multi-protocole pour caméras</strong> : Support complet des deux principaux protocoles de vidéosurveillance GB28181 et ONVIF, permettant un accès et une gestion standardisés des appareils. GB28181, en tant que norme nationale chinoise, s'adapte parfaitement aux équipements de vidéosurveillance domestiques principaux ; ONVIF, en tant que norme universelle internationale, est largement compatible avec les principales marques de caméras mondiales. Grâce au support double protocole, la plateforme s'intègre de manière transparente aux systèmes de vidéosurveillance existants, réalisant un accès plug-and-play, une découverte automatique et une gestion unifiée, réduisant considérablement les barrières d'accès, améliorant la compatibilité et l'évolutivité, et fournissant une base technique solide pour le déploiement à grande échelle de caméras. En outre, ajout du scan, de l'enregistrement et de la gestion unifiée en masse des NVR sur le même sous-réseau et entre sous-réseaux, couvrant Hikvision, Dahua, Huawei, Ezviz, Xiaomi et autres marques majeures — découverte par sous-réseau, enregistrement en un clic et importation groupée des canaux via les protocoles natifs des appareils. Pour les caméras grand public sans RTSP comme Mi Home, le <strong>module RTC (pont go2rtc)</strong> les intègre à la même plateforme, réduisant davantage les coûts d'intégration et d'exploitation</li>
  <li><strong>Accès vue aérienne dock / drone DJI</strong> : Dépasse la limite des caméras fixes « sol uniquement, difficile de couvrir de larges zones » ; intègre les images aériennes des docks et drones du système DJI FlightHub dans la boucle unifiée vidéo et jugement IA. Le module streaming offre « Connexion live DJI » avec <strong>démarrage live via API FlightHub</strong> et <strong>source live manuelle</strong> — le mode API lance en un clic le flux live fabricant et enregistre automatiquement l'appareil ; le mode manuel accepte directement RTSP / RTMP / HTTP-FLV / HLS. Une fois connectées, les images aériennes peuvent être co-gérées à l'écran avec les points GB28181/ONVIF ; les responsables consultent l'état des docks et des appareils comme pour des caméras fixes, puis y raccordent l'analyse IA temps réel, les alarmes et la conservation de preuves — couvrant rapidement patrouille à large zone, reconnaissance d'urgence et comblement de périmètre que les points fixes peinent à atteindre, raccourcissant la chaîne « détecter — localiser — agir » et faisant passer la sécurité intelligente d'un déploiement plan à une perception collaborative ciel–terre.</li>
  <li><strong>Pont P2P RTC caméras grand public</strong> : Une intégration pour <strong>Tapo, Tuya, Ring/Nest, Xiaomi Mi Home, Wyze, DoorBird, GoPro et Roborock</strong> — neuf marques sans RTSP standard. Le module RTC sur go2rtc fournit pont P2P et API unifiée. Console Web « Connecter caméra RTC » avec formulaires par marque ou OAuth ; après pont, caméras grand public et pro GB28181/ONVIF <strong>même écran, mêmes tâches IA et alertes</strong></li>
  <li><strong>Interphonie en temps réel et contrôle PTZ à distance</strong> : Dépasse la limite traditionnelle de la vidéosurveillance « voir sans agir ». Les opérateurs peuvent effectuer l'annonce vocale et le contrôle PTZ sur le même écran de prévisualisation en temps réel — sans changer de système ni se rendre sur place. Communication à distance, guidage d'évacuation ou interdiction d'actes illicites : la réponse passe de « envoyer quelqu'un sur site » à « parler et agir immédiatement ». Le contrôle PTZ permet d'orienter, zoomer et focaliser la caméra à volonté — en cas d'urgence, viser rapidement la zone concernée et agrandir les détails, formant une boucle de gestion sur site intégrée « voir clairement, viser précisément, parler et toucher ». Pleinement compatible avec les appareils GB28181 et ONVIF, tire parti des actifs de vidéosurveillance existants sans achat d'équipement d'interphonie ou de logiciels tiers, donnant instantanément aux caméras déployées des capacités de communication à distance et de dispatch flexible, réduisant significativement les silos système et les coûts de surveillance</li>
  <li><strong>Jugement personnalisé POST (post-traitement orchestrable)</strong> : Dépasse le goulot « détecter sans pouvoir juger » grâce au service dédié <strong>POST</strong> comme couche de jugement métier — perception visuelle transformée en événements exploitables, traçables et mesurables. Dans chaque tâche, orchestrez une chaîne : filtrage par zones puis alerte, scripts métier et plugins sectoriels pour comptage, franchissement, séjour, présence en zone et alertes composites — sans retoucher les modèles. Essayez les règles avant mise en production ; les changements sur une tâche en cours prennent effet immédiatement. Perception et jugement en parallèle — moins de fausses alertes, revue manuelle réduite ; du « voir » au « juger clairement, piloter et utiliser »</li>
  <li><strong>Cluster fédéré multi-nœuds centraux × multi-nœuds de travail</strong> : Conçu pour les déploiements inter-régionaux, multi-salles et cloud-bord, la plateforme adopte une architecture fédérée « N nœuds centraux + N nœuds de travail » — les nœuds centraux assurent l'orchestration unifiée, les nœuds de travail portent l'exécution calcul et média, avec extension horizontale. Chaque nœud central gère les nœuds de travail de son domaine, avec distribution à distance et déploiement en un clic des capacités de streaming, transcodage audio-vidéo, analyse vidéo, inférence et entraînement de modèles ; plusieurs nœuds centraux peuvent s'interconnecter et se synchroniser. La vue en couloirs du cluster présente intuitivement la topologie « central — travail » et les niveaux de ressources. Tâches algorithmiques, pipelines d'annotation automatique et relais de flux sont planifiés intelligemment selon le rôle des nœuds et les capacités GPU — ingestion massive de flux, inférence à haute concurrence et entraînement distribué coexistent dans un même cluster : « intégration fluide, planification claire, extension ouverte, gouvernance complète »</li>
  <li><strong>Sentinelle de nœuds SENTINEL</strong> : Pour l’extension fédérée et les pools de calcul multi-salles — résout la douleur « machine intégrée, capacité inconnue ». Révèle en continu la disponibilité et la capacité ordonnancable par métier, ne dispatch que sur les machines vraiment prêtes ; peut demander le complément d’environnement, et permet l’intégration hors ligne sur sites sans Internet public — « intégrer clairement, reconnaître juste, dispatcher juste, moins monter sur les serveurs »</li>

  <li><strong>Pipeline d'orchestration d'annotation automatique SAM à démarrage zéro</strong> : Conçu pour les scénarios de démarrage à froid sans échantillons annotés ni modèle de détection utilisable, la plateforme intègre la segmentation SAM à vocabulaire ouvert et fournit un pipeline d'annotation sans surveillance en un clic. Selon la stratégie configurée, le système enchaîne automatiquement l'extraction d'images depuis les caméras, l'annotation initiale par invites textuelles, le fine-tuning YOLO déclenché une fois les seuils atteints, l'inférence YOLO à haute vitesse en phase de production avec bascule intelligente vers SAM pour les détections manquées, l'entraînement itératif périodique et l'export automatique des jeux de données — bouclant la chaîne complète « capture — annotation — entraînement — export ». Prend en charge la pause/reprise et la planification élastique sur files locales ou cluster, avec configuration visuelle des stratégies et journaux d'exécution, pour faire émerger une capacité de détection sur mesure à partir de zéro échantillon et zéro modèle — « définir les catégories en mots, laisser le modèle se construire » devient le chemin par défaut pour constituer des jeux de données</li>
  <li><strong>Cluster de calcul élastique à dizaines de milliers de nœuds et pool d'extension horizontale</strong> : Conçu pour les charges de travail IA et vidéo à très grande échelle, la plateforme constitue une base de calcul distribuée cloud-bord-périphérique qui regroupe tâches algorithmiques, relais de flux, services algorithmiques, entraînement et inférence de modèles dans un même cadre d'équilibrage de charge horizontal et d'élasticité. Chaque nouveau serveur intégré en un clic rejoint immédiatement le pool de calcul programmable ; le planificateur répartit automatiquement les tâches selon les niveaux de ressources et la pression métier, permettant une montée en charge linéaire — de quelques centaines à des dizaines de milliers de caméras, d'une machine unique à un cluster de dizaines de milliers de nœuds — sans redéploiement ni réglage manuel. Ingestion massive de flux, inférence à haute concurrence et entraînement distribué coexistent dans un même pool : « extension à la demande, exécution stable, gouvernance maîtrisée »</li>
  <li><strong>Pilote de stockage distribué (découplage double cluster calcul + stockage)</strong> : Au-delà de l'ancien modèle de montage de répertoires locaux par nœud, de chemins figés et de reconfiguration à chaque montée en charge, la plateforme remplace les pilotes de répertoires locaux par une approche <strong>pilotée par événements de cluster</strong> — disponibilité Export, montage client, bascule maître/esclave et ponts multi-clusters sont perçus et propagés sous forme d'événements ; captures, enregistrements, preuves d'alerte et actifs modèles convergent vers un cluster NFS distribué sans que les couches métier ne gèrent les chemins de montage. Calcul et stockage forment <strong>deux domaines indépendamment extensibles</strong> : le calcul s'appuie pleinement sur la chaîne d'exécution haute vitesse <strong>C++ RUNTIME</strong>, tandis que le stockage construit un pool de clusters NFS extensible horizontalement sans limite — calcul et stockage évoluent selon leurs propres niveaux de charge, sans couplage forcé. Couloirs de cluster, vues topologiques et synchronisation par pont multi-clusters inclus : chaque nouveau nœud rejoint le domaine stockage en un clic, faisant avancer en parallèle « calcul suffisant » et « stockage suffisant » sous ingestion massive de flux — « calcul et stockage séparés, extension indépendante, coordination par événements, gouvernance unifiée, expansion illimitée »</li>
  <li><strong>Visualisation spatiale Tianditu et analyse sur carte</strong> : Intégration avec la carte nationale chinoise Tianditu pour rassembler caméras, alertes et reconnaissance personnes/véhicules sur une seule carte, faisant passer la surveillance de « regarder les flux » à « voir l'ensemble ». Les modules média en streaming et alertes proposent une vue « Distribution cartographique » avec arborescence des appareils pour un focus régional, offrant une visibilité immédiate sur la disposition des points de contrôle et l'état en ligne. Clic sur carte, recherche de lieu et import par lot de coordonnées permettent de géolocaliser rapidement les canaux GB, NVR et caméras directes, afin que chaque flux ait un contexte spatial clair. Les alertes sont automatiquement positionnées via les coordonnées des caméras ; filtres par heure, type d'événement, tâche et étiquettes métier, avec accès aux captures et enregistrements en un clic — pour passer rapidement de « où cela s'est-il produit » à l'action. Combiné aux bibliothèques faciales et de plaques, les correspondances sur plusieurs sites forment des fils spatiaux — <strong>recherche de traces par personne</strong> pour reconstituer trajets et présence dans la zone surveillée ; <strong>recherche de traces par véhicule</strong> pour relier les passages et localiser itinéraires et zones d'arrêt, pour retrouver personnes/véhicules, déployer la patrouille et analyser après incident. Les appareils mobiles supportent aussi la relecture de trajectoires sur une frise chronologique. Basculement libre entre fond vectoriel et imagerie satellite avec ajustement automatique de la vue, pour que les responsables utilisent la carte comme levier de détection, ciblage et coordination</li>
  <li><strong>Déploiement multi-GPU Qwen / DeepSeek</strong> : Prend en charge le déploiement de grands modèles de langage tels que Qwen et DeepSeek en parallèle sur plusieurs GPU. Les ressources GPU peuvent être planifiées de manière flexible au niveau du cluster et des Workers, permettant la mise à l'échelle élastique et l'équilibrage de charge des instances de modèles pour fournir une inférence stable en cas de forte concurrence et de contextes longs</li>
  <li><strong>Compréhension intelligente des grands modèles visuels</strong> : Intégré avec le grand modèle visuel QwenVL3, prend en charge le raisonnement visuel profond et la compréhension sémantique des images vidéo en temps réel, capable d'effectuer une analyse intelligente et une compréhension de scène du contenu des images, fournissant des capacités cognitives visuelles plus riches, réalisant un saut de la perception au niveau des pixels à la compréhension au niveau sémantique</li>
  <li><strong>Analyse IA en temps réel des flux vidéo des caméras</strong> : Pour les flux RTSP/RTMP, pipeline complet pull/décodage → inférence → sortie structurée → alertes ; par défaut via <strong>RUNTIME</strong> (même exécuteur que capture/patrouille), réponse en millisecondes, et <strong>push par défaut du flux de détection à cadres</strong> pour bascule opérateur. Vision (brut) et algorithme (détection) indépendants ; résultats liés aux zones, périodes, visage/plaque et post-traitement orchestrable</li>
  <li><strong>Patrouille intelligente des caméras</strong> : Pour les scénarios de surveillance à grand nombre de caméras et effectifs limités, la plateforme offre des patrouilles multi-écrans et par lot depuis l'arborescence des appareils, réalisant une analyse IA en rotation sur de larges parcs caméras avec un nombre limité de connexions simultanées. Trois modes de planification : rotation, pool de connexions et hybride — capture automatique à intervalle défini, exécution des modèles de détection et liaison avec alertes et reconnaissance faciale/plaques ; en mode hybride, les flux prioritaires restent en surveillance permanente tandis que les flux secondaires tournent en pool, conciliant ciblage et couverture globale. Progression en temps réel, archivage automatique des captures, lancement en un clic de sessions de patrouille sur des centaines de caméras depuis l'écran partagé ou le catalogue — « moins de connexions, plus de couverture, détection rapide », pour passer d'une surveillance manuelle écran par écran à une patrouille automatisée intelligente</li>
  <li><strong>Tableau de bord unifié de surveillance et d'alerte algorithmique cloud-bord-périphérique</strong> : Fournit un tableau de bord unifié de surveillance et d'alerte algorithmique à intégration cloud-bord-périphérique, affichant en temps réel les informations clés telles que l'état des appareils, l'exécution des tâches algorithmiques, les statistiques d'événements d'alerte, les résultats d'analyse des flux vidéo, etc. Prend en charge la visualisation de données multidimensionnelles, réalisant une surveillance et une gestion unifiées du cloud, du bord et des périphériques, offrant aux décideurs un centre de commande de surveillance intelligent avec une vue globale.</li>
  <li><strong>Reconnaissance faciale et gestion de la base de visages</strong> : Prend en charge l'activation flexible de la reconnaissance faciale dans les tâches caméra, avec gestion de la base de visages et des caractéristiques faciales — ajout, consultation, mise à jour, suppression et recherche efficace des échantillons/caractéristiques. Prend en charge la comparaison faciale et la recherche d'identité sur les images capturées, tout en enregistrant de façon complète les résultats de correspondance, les captures, la localisation de la caméra et le contexte de l'appareil, afin de faciliter le suivi de trajectoire des personnes, l'investigation de sécurité et l'analyse statistique multidimensionnelle.</li>
  <li><strong>Reconnaissance de plaques d'immatriculation et gestion de base de plaques</strong> : Activez la reconnaissance de plaques en un clic dans les tâches de surveillance. Le système lit automatiquement les plaques des véhicules en passage et les compare en temps réel à vos bases de plaques. Gérez librement listes blanches, listes noires et étiquettes métier ; déclenchez des alertes instantanées lorsqu'un véhicule correspond aux règles — contrôle d'accès aux entrées/sorties, surveillance de véhicules ciblés, gestion visiteurs/véhicules enregistrés. Enregistre automatiquement les nouvelles plaques détectées et conserve l'historique complet des captures et correspondances pour les recherches a posteriori, la vérification de trajets et la conservation de preuves. La reconnaissance s'exécute en parallèle de l'analyse vidéo existante sans affecter la stabilité ni la réactivité de la surveillance et des alertes</li>
  <li><strong>Dessin de régions de détection d'appareils</strong> : Fournit un outil visuel de dessin de régions de détection d'appareils, prend en charge le dessin de régions de détection rectangulaires et polygonales sur les images instantanées des appareils, prend en charge la configuration flexible d'association entre les régions et les modèles algorithmiques, prend en charge la gestion visuelle, l'édition et la suppression des régions, prend en charge les raccourcis clavier pour améliorer l'efficacité du dessin, permettant une configuration précise de la détection de régions et fournissant des définitions précises de la plage de détection pour les tâches algorithmiques.</li>
  <li><strong>Mécanisme d'alerte liée intelligente</strong> : Prend en charge un mécanisme de triple liaison entre les régions de détection, les périodes de défense et les alertes d'événements. Le système détermine intelligemment si un événement détecté satisfait simultanément la plage de région de détection spécifiée, se trouve dans la période de défense et correspond au type d'alerte d'événement. Les alertes ne sont déclenchées que lorsque les trois conditions sont simultanément remplies, réalisant un filtrage conditionnel spatio-temporel précis, réduisant considérablement les taux de faux positifs et améliorant la précision et la praticité du système d'alerte.</li>
  <li><strong>Bons de travail d'alerte (boucle fermée de responsabilité IA)</strong> : Fait passer « l'IA a remonté une alerte » à « quelqu'un est responsable, un processus suit, le résultat est traçable ». Dès qu'une alerte est persistée, elle est mise en correspondance automatiquement avec les <strong>règles de routage</strong> (combinaison de conditions : objet / événement / tâche / dispositif / nœud périphérique) ; en cas de correspondance, un <strong>bon de travail d'alerte</strong> est généré automatiquement et un processus de traitement démarre — sans dispatching manuel, la responsabilité revient directement à une personne. Les bons de travail s'appuient sur l'<strong>orchestration de processus</strong> intégrée à la plateforme (concepteur de flux visuel : approbation, contre-signature, copie, branches conditionnelles, branches parallèles, rappels de dépassement, etc.), avec les actions approuver / rejeter / renvoyer / déléguer / transférer / ajouter une signature et des notifications dans la messagerie / l'app (liens profonds directs vers le détail d'approbation). Le statut de traitement, le responsable actuel et la durée de chaque alerte restent entièrement consignés, formant une boucle complète « alerte → bon de travail → traitement → vérification » ; les alertes existantes peuvent aussi être promues manuellement en bon de travail, pour ne rien laisser passer.</li>
  <li><strong>Gestion de caméras à grande échelle</strong> : Prend en charge la connexion de centaines de caméras, fournissant des services complets pour la collecte, l'annotation, l'entraînement, le raisonnement, l'exportation, l'analyse, l'alerte, l'enregistrement, le stockage et le déploiement.</li>
  <li><strong>Gestion des tâches algorithmiques</strong> : Prend en charge la création et la gestion de tâches en temps réel, de capture et de patrouille. Chaque tâche peut être liée de manière flexible à un extracteur d'images et un trieur pour une extraction précise des images vidéo et un tri des résultats.
    <ul style="margin: 5px 0; padding-left: 20px;">
            <li><strong>Tâches algorithmiques en temps réel</strong> : Analyse live RTSP/RTMP ; backend par défaut <code>executor=cpp</code> (démarre <strong>RUNTIME</strong>, push AI à cadres + alertes/heartbeats), chemin <code>python</code> de compatibilité optionnel</li>
      <li><strong>Tâches algorithmiques de capture d'images</strong> : Analyse d'images capturées ; peut aussi utiliser <code>executor=cpp</code> (RUNTIME SnapScheduler / Cron)</li>
      <li><strong>Tâches algorithmiques de patrouille</strong> : Rotation multi-flux / pool ; peut aussi utiliser <code>executor=cpp</code> (RUNTIME PatrolScheduler)</li>
    </ul>
  </li>
  <li><strong>Annotation de jeux de données et gestion multi-formats</strong> : Fournit un espace de travail d'annotation d'images visuel, prenant en charge l'annotation par rectangles et polygones, la gestion des catégories et le suivi de progression ; prend en charge l'importation et l'exportation flexibles des formats de jeux de données courants (YOLO, COCO, ImageFolder, etc.), avec intégration aux jeux de données sur plateforme cloud pour l'importation en un clic et l'exportation synchronisée, assurant la continuité du pipeline complet : collecte de données, annotation, entraînement et déploiement.</li>
  <li><strong>Entraînement multi-GPU, reprise depuis point de contrôle et déploiement côté nœud</strong> : Surmonte les goulots d'étranglement de l'entraînement — « GPU présents mais inutilisés, tâches difficilement maîtrisables, résultats perdus en cas d'interruption » — en reliant de façon systémique l'exploitation multi-GPU, l'ordonnancement contrôlable des tâches et le déploiement côté nœud, pour que la puissance GPU sur site soit réellement exploitable et que les jobs d'entraînement soient réellement maîtrisables. La plateforme détecte et planifie automatiquement l'ensemble des GPU serveur ; l'utilisateur peut choisir une ou plusieurs cartes sur la page d'entraînement. Compatible avec de nombreux formats de jeux de données courants, elle prend en charge le téléversement de jeux locaux volumineux et conserve les données d'origine après un échec pour une nouvelle tentative rapide. La progression est entièrement visible, les tâches peuvent être arrêtées et reprises ; les ordonnanceurs locaux et distants se rétractent aussi rapidement en cas d'échec avec un retour clair, pour une boucle « entraîner — publier — utiliser » plus fluide et fiable.</li>
  <li><strong>Redirection de flux</strong> : Regarder le live caméra sans activer l’IA ; push par lots et création auto des tâches canaux NVR prêts à l’emploi. Chemin par défaut <strong>RUNTIME</strong> haute performance — « remplir le mur d’abord, IA sur les canaux clés » ; sites particuliers : mode compatibilité Python/FFmpeg</li>
  <li><strong>Détection GPU, répartition de charge et coopération multi-GPU</strong> : La plateforme détecte les GPU disponibles et alloue intelligemment l'encodage/décodage vidéo et l'inférence algorithmique selon la charge en temps réel de chaque carte, avec exécution parallèle sur plusieurs GPU lorsque c'est pertinent, afin d'augmenter le débit multi-flux et l'utilisation des ressources tout en préservant la stabilité et la coordination encodage–inférence en configuration multi-cartes.</li>
  <li><strong>Transport intelligent et tirage de flux hautement fiable</strong> : Sur les chemins RTSP et assimilés, le système peut choisir automatiquement le mode de transport adapté au scénario pour concilier latence et stabilité. En cas d'écrans gris, d'erreurs de décodage ou de blocage d'image, une reconnexion et une restauration de liaison sont déclenchées automatiquement afin de limiter l'impact des artefacts prolongés ou du gel d'image sur l'activité.</li>
  <li><strong>Double voie vision et jugement</strong> : Séparer « mur / split en image brute » et « résultats algo » — côté permanence, clarté et fluidité d’abord ; côté jugement, cadres en sortie indépendante, sans se voler la bande passante. Une même caméra peut garder live et analyse ; l’échelle des canaux n’oblige plus à choisir entre « voir clair » et « analyser assez »</li>
  <li><strong>Raisonnement en cluster de services de modèles</strong> : Prend en charge un cluster distribué de services de raisonnement de modèles, réalisant un équilibrage de charge intelligent, une bascule automatique en cas de défaillance et une haute disponibilité, améliorant considérablement le débit de raisonnement et la stabilité du système.</li>
  <li><strong>Gestion des plages horaires de surveillance</strong> : Prend en charge deux stratégies de surveillance : mode de surveillance complète et mode de surveillance partielle. Permet de configurer de manière flexible les règles de surveillance pour différentes périodes, réalisant une surveillance et des alertes intelligentes et précises selon les horaires.</li>
  <li><strong>OCR et reconnaissance vocale</strong> : Fournit une reconnaissance de texte haute précision et la conversion de la parole en texte, avec prise en charge multilingue.</li>
  <li><strong>Grand modèle visuel multimodal</strong> : Prend en charge diverses tâches visuelles comme la reconnaissance d'objets et la reconnaissance de texte, offrant des capacités puissantes de compréhension d'image et d'analyse de scène.</li>
  <li><strong>Grand modèle linguistique (LLM)</strong> : Prend en charge l'analyse et la compréhension intelligentes de divers formats d'entrée tels que les flux RTSP, la vidéo, l'image, l'audio et le texte, réalisant une compréhension de contenu multimodal.</li>
  <li><strong>Déploiement et gestion de version des modèles</strong> : Prend en charge le déploiement rapide et la gestion de version des modèles d'IA, permettant la mise en ligne en un clic, le retour à une version antérieure et la publication progressive.</li>
  <li><strong>Gestion multi-instances</strong> : Prend en charge l'exécution simultanée et l'ordonnancement des ressources de plusieurs instances de modèles, améliorant l'utilisation du système et l'efficacité des ressources.</li>
  <li><strong>Capture d'images par caméra</strong> : Prend en charge la fonction de capture d'images instantanées par caméra en temps réel. Permet de configurer des règles de capture et des conditions de déclenchement pour une capture intelligente et un enregistrement d'événements.</li>
  <li><strong>Gestion de l'espace de stockage des captures</strong> : Fournit une gestion de l'espace de stockage pour les images capturées, prenant en charge les quotas d'espace et les stratégies de nettoyage, assurant une utilisation rationnelle des ressources de stockage.</li>
  <li><strong>Gestion de l'espace de stockage des enregistrements</strong> : Fournit une gestion de l'espace de stockage pour les fichiers d'enregistrement vidéo, prenant en charge le nettoyage et l'archivage automatiques, réalisant une gestion intelligente des ressources de stockage.</li>
  <li><strong>Gestion des images capturées</strong> : Prend en charge la gestion complète du cycle de vie des images capturées (visualisation, recherche, téléchargement, suppression, etc.), offrant des fonctionnalités pratiques de gestion d'images.</li>
  <li><strong>Gestion du répertoire des appareils</strong> : Fournit une gestion en arborescence du répertoire des appareils, prenant en charge le regroupement, la gestion hiérarchique et le contrôle des autorisations, permettant une organisation ordonnée et une gestion fine des appareils.</li>
  <li><strong>Enregistrement vidéo d'alerte</strong> : Prend en charge la fonction d'enregistrement vidéo automatique déclenché par les événements d'alerte. Enregistre automatiquement les séquences vidéo pertinentes lors de la détection d'événements anormaux, fournissant une chaîne de preuves complète pour les alertes. Prend en charge la visualisation, le téléchargement et la gestion des enregistrements d'alerte.</li>
  <li><strong>Événements d'alerte</strong> : Fournit une fonctionnalité complète de gestion des événements d'alerte, prenant en charge la notification en temps réel, la consultation historique, l'analyse statistique, le traitement des événements et le suivi de l'état, réalisant une gestion du cycle de vie complet des alertes.</li>
  <li><strong>Relecture des enregistrements</strong> : Prend en charge la recherche rapide et la relecture des enregistrements historiques. Offre des opérations pratiques comme la navigation par timeline, la lecture à vitesse variable, le saut vers les images clés. Prend en charge la relecture synchronisée de multiples flux vidéo, répondant aux besoins de revue et d'analyse d'événements.</li>
  <li><strong>Vérification des alertes et analyse de la galerie par IA</strong> — Grâce aux prises de vue périodiques du boîtier, les opérateurs peuvent retrouver les images qui précèdent et suivent une alerte par caméra et par heure, retracer le trajet d’une personne ou d’un véhicule et exporter les clichés utiles comme preuves. Pour repérer un incident passé inaperçu, ils peuvent filtrer la galerie par appareil et par période, puis confier l’analyse du lot à l’IA pour réduire le nombre d’images à examiner manuellement.</li>
</ul>

#### 🌐 Capacités IoT

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
Beaucoup de projets réduisent l'IoT à un « registre d'appareils + relais de messages » : on se connecte, mais on ne gouverne pas ; on remonte des données, mais on ne déclenche rien ; on alerte, mais on ne voit pas le terrain ; on a des chiffres, mais pas d'écran ni de synoptique de processus. EasyAIoT positionne l'IoT comme le nerf d'exécution de la boucle <strong>perception — compréhension — décision — exécution</strong> : capteurs et actionneurs fournissent les « chiffres », caméras et IA fournissent les « images », grands écrans de visualisation et synoptiques de processus Web transforment les « chiffres » en situation de commandement, règles et ombres tressent le tout en actions métier opérables — pour que la plateforme ne se contente pas de « voir », mais sache aussi « afficher en écran, comprendre le processus, gouverner, piloter juste et scaler ».
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Gestion de la visualisation</strong> : Si points de mesure, alertes et indicateurs métier restent dans des listes et des messages, la direction ne voit pas l'ensemble, la garde ne lit pas clairement et les rapports exigent encore des PPT — la valeur des données reste bloquée à « on collecte mais on n'affiche pas ». La plateforme regroupe projets de visualisation, centre de modèles, bibliothèque de ressources, sources de données et déploiement de services : glisser-déposer des données IoT pour composer des grands écrans opérables de situation de campus, KPI de ligne, exploitation d'équipements, etc. ; brouillon modifiable, version mature publiable, publication diffusable — l'IoT passe de « des chiffres en coulisse » à « un écran en façade », sans outil de grand écran externe pour le commandement et la présentation</li>
  <li><strong>Cycle de vie complet des projets de visualisation</strong> : Si les grands écrans vivent sur des PC personnels et des liens temporaires, les passations se désorganisent, les versions se perdent et la mise en production devient conflictuelle. La plateforme gère de bout en bout la création, l'édition, l'aperçu, la publication et la mise hors ligne ; vues tableau/carte pour inventorier ; publiés et non publiés distinguables d'un coup d'œil — qui travaille, où en est-on, peut-on projeter : état de projet traçable, transmissible et acceptable ; « faire un écran » devient un actif de livraison opérable</li>
  <li><strong>Centre de modèles de visualisation</strong> : Repartir d'une toile vierge à chaque projet allonge forcément délais de conception et d'intégration. Des modèles matures — vue d'ensemble de campus, situation d'usine, tableau de bord d'équipements — se capitalisent et se réutilisent ; nouveau projet en un clic puis ajustements — moins de dessin from scratch pour des scénarios similaires, PoC et copies multi-projets plus rapides et homogènes ; « savoir le faire une fois » devient « livrer plusieurs fois »</li>
  <li><strong>Gouvernance des ressources et sources de données de visualisation</strong> : Icônes, fonds et vidéos cachés par projet, interfaces de données réécrites écran par écran — styles incohérents et champs qui ne correspondent plus. Bibliothèque centralisée d'actifs visuels réutilisables ; sources de données raccordées uniformément aux appareils et interfaces métier — même style, même définition de champs pour plusieurs grands écrans ; modifier une fois profite à plusieurs, moins de construction en double et de disputes sur les définitions</li>
  <li><strong>Publication de visualisation et déploiement de services</strong> : Un grand écran terminé mais non diffusable reste inutile. Après validation, associer un déploiement de service et diffuser selon le scénario — centre de commandement, salle de garde ou vitrine externe ; aperçu et diffusion officielle sur le même projet — passage explicite de « mode édition » à « mode garde » ; acceptation et astreinte quotidienne sans liens temporaires ni accords verbaux</li>
  <li><strong>Gestion des synoptiques de processus</strong> : Sur le terrain industriel et tertiaire, la crainte est « plein de valeurs, processus illisible » — compteurs, vannes, niveaux de cuve ont des lectures, mais la garde ne les relie ni aux conduites ni aux étapes ; les anomalies se devinent à l'oral et à l'expérience. La plateforme propose des synoptiques de processus Web : points de mesure liés à des vues d'ensemble d'usine d'eau, tableaux de ligne, réseaux d'usine, surveillance électrique de salle de distribution ; édition et aperçu au même endroit, publication prête pour la garde — les « chiffres » retournent sur le « schéma », l'état du processus se lit d'un coup d'œil ; la garde passe de feuilleter des tableaux à juger et agir sur le synoptique</li>
  <li><strong>Surveillance et contrôle limité en temps réel sur synoptique de processus</strong> : Une liste seule « voit les points, pas le flux » — localisation lente, passation difficile, formation au petit bonheur. L'exécution du synoptique anime cuves, vannes, moteurs et interrupteurs ; tendances et états se rafraîchissent sur le même écran ; démarrage/arrêt, reset, etc. depuis le synoptique si besoin — les nouveaux prennent en main plus vite, l'équipe suivante voit la même image ; l'anomalie passe de « trouver le point » à « lire le processus » — le terrain industriel entre vraiment dans une exploitation quotidienne surveillable, transmissible et extensible</li>
  <li><strong>Gestion des modèles de produit</strong> : Le coût le plus élevé de l'IoT n'est souvent pas l'achat d'appareils, mais de reconfigurer une fiche à chaque nouvelle classe. La plateforme prend le produit comme modèle pour des appareils similaires — création, activation/arrêt, recherche et vues tableau/carte ; scénario, fabricant et modèle se configurent une fois — l'extension réutilise ensuite le modèle produit sans tout remplir appareil par appareil ; une fiche pour une classe, réutilisable à grande échelle, transforme le coût d'accès d'une croissance linéaire en actif reproductible</li>
  <li><strong>Modélisation multi-types de produits</strong> : Quand coexistent terminaux directs, passerelles edge, sous-appareils de passerelle et appareils vidéo, forcer un seul chemin d'accès brouille la topologie et casse les protocoles. La plateforme crée des produits selon quatre formes — connexion directe, passerelle, sous-appareil de passerelle et vidéo — chaque morphologie garde son propre chemin — topologie non mélangée, protocoles non mal câblés, squelette produit correct pour une gouvernance à l'échelle</li>
  <li><strong>Protocole d'accès et authentification au niveau produit</strong> : Negocier protocole et auth appareil par appareil est le foyer des retouches d'intégration. Au niveau produit, on fige une fois protocole (MQTT / TCP / HTTP / Modbus-TCP / Modbus-RTU / OPC UA), format de données, mode d'authentification et stratégie de chiffrement/déchiffrement ; les appareils enfants héritent automatiquement du même contrat — plus d'accords auth/format au cas par cas ; la norme d'accès passe du « oral transmis » au « contrat héritables au niveau produit »</li>
  <li><strong>Accès Ethernet industriel Modbus-TCP</strong> : Pour compteurs, PLC, variateurs côté Ethernet, la plateforme intègre une capacité d'acquisition Modbus-TCP maître — configurer les paramètres d'accès et les points de mesure au niveau produit/appareil suffit pour la mise en service ; les lectures alimentent automatiquement l'ombre d'appareil et l'état en ligne, les écritures et le downlink de propriétés sont reliés — les points industriels rejoignent le modèle d'objet IoT, le moteur de règles et les alarmes dans la même boucle, sans outil d'acquisition séparé.</li>
  <li><strong>Accès terrain série Modbus-RTU</strong> : Beaucoup d'instruments restent sur RS-485 ; si seul le passage par passerelle TCP est possible, coûts et points de panne doublent. La plateforme prend en charge l'acquisition Modbus-RTU série maître, adaptée aux ports virtuels et réels — les appareils bus sont aussi intégrés à la gouvernance unifiée et au contrôle montée/descente, comblant le vide « Ethernet inaccessible, série non gérée ».</li>
  <li><strong>Accès interconnectivité industrielle OPC UA</strong> : Pour les scénarios d'interconnexion industrielle moderne et de systèmes de supervision, la plateforme prend en charge l'accès client OPC UA avec configuration d'abonnement/lecture/écriture — les modèles d'appareils complexes peuvent être mappés en propriétés du modèle d'objet plateforme ; acquisition montante et écriture descendante s'intègrent à l'ombre d'appareil, aux chaînes de règles et aux notifications — les actifs OPC UA entrent dans un AIoT « visible, contrôlable, interconnectable ».</li>
  <li><strong>Runtime de collecte edge EDGE C#</strong> : Module de collecte edge déployable indépendamment pour sites industriels — collecteurs C# pluginnables pour Modbus RTU, Modbus TCP, OPC UA et plus ; acquisition planifiée locale et analyse pilotée par configuration ; intégration MQTT avec DEVICE/<strong>iot-sink</strong> sur la plateforme cloud. Il correspond au rôle GATEWAY dans la gestion des appareils (pas une page appareil séparée) : agrégation sur site, gouvernance dans le cloud ; remontée/descente propriétés passerelle/sous-appareils et push config couverts ; topologie et passthrough événements/services sous-appareils encore en évolution. Packagable pour PC industriels Linux x86_64 / ARM64 et passerelles edge — boucle cloud-edge « précis sur site, gouverné dans le cloud »</li>
  <li><strong>Définition des propriétés du modèle d'objet</strong> : Si écrans, règles et alertes inventent chacun leurs noms de points, ils finissent par ne plus se comprendre. La plateforme fixe d'abord les points reportables/lisibles-écritables, modèles standard ou personnalisés ; brouillon puis publication — écrans, règles et alertes partagent un même jeu de champs ; « ce que l'on peut observer » a une sémantique unifiée, et les retouches dues aux noms divergents disparaissent à la racine</li>
  <li><strong>Définition des services du modèle d'objet</strong> : Si chaque démarrage/arrêt ou reset produit une API ponctuelle, le plan de contrôle se fragmente. La plateforme formalise en contrat les services invocables à distance avec paramètres d'entrée/sortie ; brouillon puis publication — « ce que l'on peut faire à distance » se remplit selon le contrat, sans empiler d'API jetables ; la capacité de contrôle devient réutilisable et auditable</li>
  <li><strong>Définition des événements du modèle d'objet</strong> : Sans accord préalable sur les événements métier remontés, le vocabulaire d'alerte diverge. La plateforme convient d'abord des types d'événements ; après publication du brouillon, ils s'appliquent uniformément — journaux d'événements et déclencheurs de règles partagent la même sémantique ; « ce qui peut arriver » a un langage commun, les alertes ne se contredisent plus</li>
  <li><strong>Contrôle de publication du modèle d'objet</strong> : Pousser une modification de modèle directement sur les appareils en ligne peut impacter toute une flotte d'un faux geste. Les changements partent d'abord en brouillon et n'atteignent le côté appareil qu'après confirmation et publication — tampon avant impact ; les changements non validés ne frappent pas le terrain en ligne, risque d'erreur nettement réduit</li>
  <li><strong>Adaptation par scripts de protocole</strong> : Le plus dur sur le terrain n'est pas le MQTT standard, mais les trames propriétaires et les boîtes noires « débogables seulement en local ». Les trames standard marchent hors boîte ; pour un protocole privé, on écrit l'encodage/décodage montée/descente avec modèles, validation, débogage immédiat et rechargement à chaud — l'intégration passe de « modifier le firmware / attendre le fournisseur » à « configurer un script, effet à chaud » ; les stocks multi-fournisseurs rejoignent le modèle unifié sans changer le firmware</li>
  <li><strong>Guide d'accès produit</strong> : Si l'intégration des nouveaux repose sur l'oral des experts sur site, la cadence de livraison est bloquée sur les personnes. La fiche produit intègre paramètres d'intégration, authentification, messages et notes d'acceptance — suivre la page suffit pour accepter — chaque produit livre son playbook standard ; moins de dépendance à l'oral, PoC et acceptance plus rapides et stables</li>
  <li><strong>Vue des appareils liés au produit</strong> : Ops et acceptance se disputent souvent « combien cette flotte couvre-t-elle vraiment, quel est le taux en ligne ? ». Ouvrir le produit montre la liste des appareils et leur état en ligne — taux en ligne et couverture d'un coup d'œil ; ops et acceptance ont chacun leur périmètre, frontières de responsabilité claires</li>
  <li><strong>Gestion des fiches appareils</strong> : Des appareils éparpillés dans tableurs, chats et mémoires terrain rendent inventaire et transfert incontrôlables. CRUD complet, recherche par produit/identifiant/état en ligne, bascule tableau/carte — les terminaux dispersés deviennent un registre searchable ; inventaire, transfert et extension passent par une seule entrée</li>
  <li><strong>État en ligne et d'activation</strong> : Les appareils problématiques se noient dans « tous les appareils », la garde ne peut que fouiller à l'aveugle. Listes et détails affichent connexion, activation, heure d'activation et dernière mise en ligne — hors ligne et non activés remontent en priorité ; l'énergie ops se concentre d'abord sur les vrais anomalies</li>
  <li><strong>Enregistrement d'appareils par produit</strong> : Resélectionner protocole et auth à chaque extension est le plus grand frottement du go-live à l'échelle. À la création, lier le produit parent hérite protocole et scénario — l'enregistrement attache le bon modèle ; scaler en clonant le produit, sans rechoisir protocole ni re-remplir l'auth</li>
  <li><strong>Configuration d'accès collecte industrielle</strong> : Si compteurs et capteurs exigent encore un outil de collecte séparé, le terrain vit en double système. À l'enregistrement d'un appareil de collecte industrielle, configurer hôte, points et période — les points terrain sont archivés une fois ; plus besoin de basculer vers un autre outil, collecte industrielle et gouvernance plateforme en un geste</li>
  <li><strong>Fiche d'informations de base</strong> : Remplacement, responsabilité et rapprochement qui reposent sur un « qui est-ce ? » oral cassent la chaîne de responsabilité. Nom, identifiant, SN, produit, version, IP et autres champs un-appareil-une-fiche — ouvrir la fiche confirme l'identité ; moins de confirmation orale et de chasse sur site</li>
  <li><strong>Guide d'accès appareil</strong> : Si l'intégration terrain reste une chasse aux gros documents et aux experts, le cycle de mise en service s'allonge. Par type : commandes recommandées, paramètres d'intégration, auth, messages et notes d'acceptance ; commandes copiables après modification des paramètres — l'intégration passe de la doc à l'acceptance par copie de commandes ; go-live et PoC plus serrés</li>
  <li><strong>État d'exécution en temps réel</strong> : Si la garde doit se connecter à l'appareil et lire les trames brutes pour juger un point, le coût de surveillance explose. Les valeurs live des propriétés s'étalent selon le modèle d'objet ; vues tableau/carte et actualisation — sans se connecter ni lire le brut, juger d'un coup d'œil si les points clés sont normaux maintenant</li>
  <li><strong>Prédiction de données flottantes des capteurs</strong> : Si les points clés ne se consultent qu'a posteriori sur des courbes historiques, les anomalies restent souvent invisibles jusqu'au franchissement. La plateforme prédit les tendances des propriétés flottantes des capteurs, transformant les lectures passées en trajectoires anticipées — l'exploitation passe de « regarder les chiffres après coup » à « anticiper », pour gagner du temps d'action</li>
  <li><strong>Seuils des attributs d'état d'exécution</strong> : Si les frontières de santé vivent dans le code ou des accords oraux, chaque nouveau modèle ou scénario impose une reprise. Configurer des seuils haut/bas des attributs d'état selon le modèle d'objet — frontières définissables, réutilisables et affinables ; la « plage normale » de l'appareil devient un actif gouvernable, plus un savoir tribal dispersé</li>
  <li><strong>Alertes et règles de seuil</strong> : Des seuils sans alerte ni liaison ne sont que décoratifs. Le dépassement déclenche automatiquement une alerte et peut alimenter des règles d'action — « savoir dès le franchissement, pouvoir agir dès qu'on sait », pour boucler les frontières de santé en exploitation</li>
  <li><strong>Maîtrise sur un écran des sous-appareils liés à l'équipement central</strong> : Si la santé des subordonnés se consulte appareil par appareil, inspection et réponse aux incidents retardent toujours. Depuis l'équipement central, parcourir d'un coup d'œil l'état d'exécution des sous-appareils liés — sans bascule appareil par appareil ; inspection terrain et localisation d'anomalies nettement plus rapides, pour que le côté équipements boucle vraiment « voir les chiffres, gouverner les bornes, lever les alertes et saisir le global »</li>
  <li><strong>Comparaison d'ombre d'appareil</strong> : Le pire du diagnostic classique est de ne pas distinguer « ce qu'on veut » et « ce qui est ». État reporté, état désiré et écarts côte à côte, JSON complet conservé — le diagnostic passe du guesswork à la comparaison ; cohérence désir/réel d'un coup d'œil</li>
  <li><strong>Envoi des propriétés désirées</strong> : Se déplacer pour un seul paramètre est le gaspillage typique de l'ops à l'échelle. Modifier en lot les valeurs désirées des propriétés écrites et pousser en un clic ; suivre en cours/succès/échec — réglages à distance avec accusé de réception ; plus de déplacement pour un paramètre, moins de sorties inutiles</li>
  <li><strong>Invocation de services du modèle d'objet</strong> : Démarrer/arrêter ou reset sans confirmer l'exécution ne laisse que la réconciliation orale. Remplir les paramètres des services publiés et invoquer ; suivre les accusés — après l'ordre, confirmer l'exécution ; la disposition devient auditable, du « on a dit que c'était contrôlé » à une boucle avec réception</li>
  <li><strong>File d'attente hors ligne</strong> : Sur réseau faible ou brève déconnexion, les commandes perdues obligent à tout refaire. Hors ligne temporairement, les commandes écrivent l'ombre désirée ; à la reconnexion, tirage ou réception selon le protocole — l'intention de contrôle survit au jitter ; rattrapage à la reprise, une opération en moins à refaire</li>
  <li><strong>Contrôle proxy sous-appareils via passerelle</strong> : Exiger que chaque terminal edge se connecte directement à la plateforme fait exploser complexité d'accès et gestion des certificats. Le contrôle des sous-appareils passe par la passerelle parente — les terminaux edge sont télécommandés sans lien direct ; complexité d'accès réduite, la passerelle devient vraiment une face d'agrégation opérable</li>
  <li><strong>Caméras liées</strong> : Une alerte capteur sans vue du terrain force la garde à « écouter des chiffres et deviner ». Les appareils IoT peuvent lier des caméras du catalogue ; points de mesure et points vidéo se correspondent — dès l'anomalie, savoir quelle voie ouvrir ; du « un chiffre remonté » au « une image trouvée »</li>
  <li><strong>Supervision multi-écrans et liaison IA</strong> : Différence clé d'EasyAIoT face à l'IoT pur — l'IoT pur « voit les chiffres sans le terrain », la vidéo pure « voit le terrain sans piloter les appareils ». Dans l'invocation de fonctions, basculer en aperçu 1/4/9 des caméras liées et lancer l'analyse IA — paramétrer et commander en regardant le site ; « chiffres » et « images » vérifiés et traités sur le même écran ; moins de bascules de système, moins de ratés, vraie valeur de la fusion AI + IoT</li>
  <li><strong>Journaux d'événements</strong> : Un pop-up d'alerte disparaît, la rétrospective ne repose plus que sur la mémoire et les disputes. Info/avertissement/erreur remontés sont agrégés ; filtre par type, nom et heure — la rétrospective lit le flux d'événements bruts ; « que s'est-il passé sur site » a des preuves, pas seulement un flash</li>
  <li><strong>Journaux de commandes</strong> : Le pire de l'intégration est le « he-said-she-said » : la commande est-elle partie, l'appareil l'a-t-il acceptée ? En cours/succès/échec des réglages de propriétés et appels de services laissent une trace complète — fin de la réconciliation orale ; la chaîne de commande est vérifiable et imputable</li>
  <li><strong>Journaux d'appareils</strong> : Localiser firmware et anomalies métier en se connectant pour lire des fichiers locaux bloque l'efficacité derrière réseau et droits terrain. Les journaux multi-niveaux côté appareil remontent au cloud ; recherche par mot-clé et heure — localiser l'anomalie dans le cloud, sans se reconnecter pour fouiller les logs locaux</li>
  <li><strong>Liaison sous-appareils de passerelle</strong> : En industrie et bâtiment, « une passerelle porte des dizaines ou des centaines de sous-appareils » ; une topologie orale rend extension et isolation de panne incontrôlables. Liaison/déliaison en lot des sous-appareils — qui accroche qui est limpide ; frontières nettes lors d'extension, remplacement de passerelle ou isolation</li>
  <li><strong>Inventaire des capacités Topic</strong> : Si R&D et intégration ont chacun leur contrat de canaux, l'intégration se retouche pour divergences. Par appareil : canaux montée/descente config, ombre, propriétés, services, événements, OTA, sync d'horloge, etc. — s'intégrer contre le même catalogue ; moins de retouches liées aux contrats de canal divergents</li>
  <li><strong>Gestion des paquets OTA</strong> : Copier correctifs et firmwares clé USB par USB rend l'upgrade à l'échelle quasi impossible. Upload et archivage centralisés des paquets logiciels/firmware avec version, téléchargement, édition, suppression et double vue — correctifs et firmwares réutilisables au même endroit ; plus de copie de média appareil par appareil, le firmware devient un actif de livraison gouvernable</li>
  <li><strong>Stratégie de mise à niveau OTA</strong> : Manquer une montée laisse des failles ; monter n'importe comment crée des risques de compatibilité — dilemme classique de l'ops à l'échelle. Marquer les versions critiques ; mode forcé ou non forcé — les correctifs urgents atteignent la cible, les versions courantes ne se montent pas en chaos ; risques de manques et de compatibilité sous contrôle</li>
  <li><strong>Gestion des chaînes de règles</strong> : Des règles de liaison éparpillées, impossibles à activer/arrêter centralement, multiplient faux déclenchements et chaînes dormantes. Création, activation/arrêt, suppression en lot ; gestion liste/carte — interrupteur central des liaisons métier ; règles inutiles coupées à tout moment, moins de faux déclenchements</li>
  <li><strong>Orchestration visuelle des chaînes de règles</strong> : Le métier terrain change chaque jour — seuils à ajuster, liaisons à ajouter — attendre un développement figé retarde toujours d'un temps. Sur le canevas en chaîne, relier flux de données, conditions et actions aval selon l'intention — un changement de scénario se dépose en glisser-déposer ; plus d'attente de sprint, « que faire des données une fois entrées » se configure par le métier</li>
  <li><strong>Import/export de règles</strong> : Des règles matures qu'on ne peut pas emporter obligent chaque projet à tout réécrire. Import/export — migration multi-environnements et réutilisation multi-projets en partant avec ; les règles matures deviennent des actifs de livraison reproductibles</li>
  <li><strong>Configuration des messages</strong> : Changer de canal ou de compte en touchant encore le code métier bloque l'ops derrière le développement. Canaux de notification et réglages de base maintenus au même endroit — changer de canal ou de compte ne touche que la config, pas le code métier</li>
  <li><strong>Modèles de messages</strong> : Des formulations d'alerte improvisées se trompent et divergent. E-mail, SMS, Enterprise WeChat, DingTalk, Feishu, Webhook, etc. ont chacun leurs modèles — rédaction une fois, réutilisation partout ; formulations unifiées, moins d'erreurs de collage improvisé</li>
  <li><strong>Envoi de messages</strong> : La détection la plus juste et l'événement le plus complet valent zéro s'ils restent bloqués dans le système à attendre qu'on les ouvre. Créer des tâches de push par canal ; tester puis démarrer — alertes et événements métier atterrissent dans les outils quotidiens des responsables ; plus bloqués dans le système</li>
  <li><strong>Historique des envois</strong> : Sans trace d'émission ni d'atteinte, audit et optimisation ne sont que des conjectures. Revoir les enregistrements de push par canal — émis ou non, atteint ou non, preuves à l'appui ; audit et optimisation de la stratégie de touch ont un socle</li>
  <li><strong>Utilisateurs et groupes de notification</strong> : Diffuser les alertes critiques à tout le monde crée de la fatigue ; ne pas atteindre les bonnes personnes crée des manques. Maintenir utilisateurs et groupes pour un ciblage précis par rôle/équipe — les bonnes personnes reçoivent ; moins de fatigue d'alerte « à tous » ; la boucle « perception — jugement — notification — disposition » se ferme vraiment jusqu'à la personne</li>
  <li><strong>TRANSFORM — flux métier multidirectionnel</strong> : Si alertes, événements appareil et résultats métier restent enfermés dans EasyAIoT, brancher MES / ERP / CRM / WMS impose encore des API sur mesure par projet — délais et retouches explosent. TRANSFORM transforme « à qui envoyer, selon quelles règles, comment mapper les champs, est-ce arrivé » en capacité configurable : destinations, règles de transfert et modèles de mapping une fois, puis réutilisation ; la livraison est monitorable et rejouable — l'intégration multi-systèmes passe de « une API custom par partenaire » à « brancher par contrat, accepter par trace », pour que les données plateforme entrent vraiment dans la boucle métier du client</li>
</ul>

#### 📱 APP mobile

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Accès multi-canal</strong> : Disponible sur téléphone, mini-programme et App — l'exploitation et la gestion ne sont plus liées au poste de travail ; agir sur le terrain en temps réel</li>
  <li><strong>Parité des capacités</strong> : Les mêmes fonctions métier que la console PC ; changez d'appareil sans perdre le contrôle</li>
  <li><strong>Gestion des appareils</strong> : Tous les modes d'accès unifiés ; listes et canaux en un coup d'œil, aperçu en direct en un clic — restez informé en tournée</li>
  <li><strong>Relais de flux</strong> : Créez et arrêtez le relais à tout moment ; suivez nœuds et canaux ; le multi-canal brut peut monter efficacement à l’écran — même hors du bureau</li>
  <li><strong>Tâches algorithmiques</strong> : Démarrez et arrêtez les tâches temps réel et instantané en mobilité ; suivez les résultats sans attendre le retour au bureau</li>
  <li><strong>Centre d'alertes</strong> : Recherchez les alertes instantanément ; captures et enregistrements en un clic — vérifiez et suivez en astreinte mobile</li>
  <li><strong>Gestion des modèles</strong> : Statut de déploiement visible d'un coup d'œil ; progressez en toute confiance</li>
  <li><strong>Inférence de modèles</strong> : Envoyez une image sur le terrain et obtenez le résultat immédiatement — contrôles ponctuels sans retourner au PC</li>
  <li><strong>Entraînement de modèles</strong> : Suivez la progression à tout moment ; arrêtez à distance si besoin pour éviter le gaspillage de calcul</li>
  <li><strong>Centre personnel</strong> : Compte, locataire et préférences centralisés — pratique sur tous les terminaux</li>
  <li><strong>Visionnage fluide</strong> : Flux en direct et enregistrements d'alerte fluides sur mobile — faible latence, sans saccades, expérience d'astreinte préservée</li>
  <li><strong>Connexion continue</strong> : Session maintenue automatiquement, moins de reconnexions — le contrôle intelligent cloud-bord-périphérique atteint téléphone et mini-programme</li>
</ul>

#### 💻 IDEA IDE en ligne

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Développer dans le navigateur</strong> : IDE en ligne style VS Code sur code-server ; clone le dépôt EasyAIoT complet par défaut — les contributeurs éditent, valident au niveau module et ouvrent des PR sans d'abord configurer un environnement local</li>
  <li><strong>Portail autonome et multi-utilisateurs</strong> : Console d'ops sur <code>:9300</code>, découplée de l'admin WEB ; un espace Docker par personne ; plage de ports 13338–13437 pour plusieurs sessions simultanées ; bille flottante de la console vers le portail</li>
  <li><strong>Chaîne d'outils six langages alignée sur l'hôte</strong> : <strong>JDK 21</strong>, Node 22, Python, Go, CMake/C++ et .NET 8 préinstallés — lecture, retouches et validations module pour WEB / DEVICE / AI / RUNTIME / EDGE</li>
  <li><strong>Co-création IA</strong> : GitHub Copilot préinstallé (connexion avec votre compte GitHub ; la plateforme ne détient jamais les clés) ; sans abonnement Copilot, apportez une clé API compatible OpenAI via Continue ; la barre d'outils ouvre l'assistant HARNESS en écran partagé — glissez des fichiers pour <code>@</code> auto tout en éditant</li>
  <li><strong>Publication locale</strong> : Suggère les modules d'après le diff du workspace, build et remplacement des conteneurs locaux en un clic — rafraîchir l'instance pour valider, raccourcir le cycle « modifier → voir »</li>
  <li><strong>OAuth et récupération d'inactivité</strong> : Connexion Gitee / GitHub (peut être obligatoire), un compte par espace ; arrêt auto après 8 h d'inactivité par défaut ; le heartbeat et l'ouverture de l'IDE rafraîchissent l'activité pour éviter le gaspillage de calcul</li>
  <li><strong>Boucle de contribution</strong> : Lier votre fork → branche → éditer → pousser vers le fork → ouvrir une PR vers l'officiel</li>
</ul>

### 🔌 Passerelle LLM unifiée — un protocole, tous les grands fournisseurs de LLM

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
La plateforme converge tous les grands fournisseurs de LLM vers un protocole unique compatible OpenAI (<code>/v1/chat/completions</code>). Un seul modèle est actif à la fois — toutes les capacités IA intégrées (compréhension image/vidéo, étiquetage automatique, chat) basculent instantanément. Ajouter un fournisseur est sans code : une entrée dans le registre de modèles. Les données de modèles prédéfinis sont initialisées automatiquement au premier déploiement (clés placeholder <code>sk-placeholder-*</code>, inactives) ; saisissez une vraie clé API dans l'éditeur pour l'activer — l'interface guide tout le processus.
</p>

| Fournisseur | Clé de modèle | Identifiants de modèles (suggestions) | Remarques |
| :-- | :-- | :-- | :-- |
| DeepSeek | `deepseek` | deepseek-v4-flash, deepseek-v4-pro, deepseek-v4-flash-vision-exp | Contexte 1M ; API officielle |
| Bailian (Alibaba Cloud) | `dashscope` | qwen3.8-max, qwen3.7-max/plus/flash, qwen3.6-plus/flash, qwen3.5-plus/flash, qwen3.5-omni-plus/flash, qwen3-vl-plus/flash, qwen-vl-max | Point de terminaison compatible OpenAI |
| Zhipu GLM | `zhipu` | glm-5.3, glm-5.2, glm-5.1, glm-5-turbo, glm-5, glm-4.7, glm-4.7-flash, glm-4.5-flash, glm-4-plus/flash/air, glm-4v-plus/flash, glm-ocr | Point de terminaison v4 |
| OpenAI | `openai` | gpt-5.6-sol, gpt-5.6, gpt-5.6-sol-pro, gpt-5.6-terra, gpt-5.6-luna, gpt-5.5, gpt-5.4-mini, gpt-4.1-mini | Compatibilité max_completion_tokens auto |
| Kimi (Moonshot) | `kimi` | kimi-k2.6, kimi-k2.7-code | K2 impose temperature=1 |
| Claude (Anthropic) | `claude` | claude-opus-4-7/4-6/4-5, claude-sonnet-4-6/4-5, claude-haiku-4-5 | API Messages native — connexion via relais compatible OpenAI |
| Anthropic compatible | `anthropic` | — | Renseigner un relais compatible OpenAI |
| Personnalisé | `custom` | — | Tout point de terminaison compatible OpenAI |

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Modèles prédéfinis</strong> : 6 modèles (DeepSeek / Bailian / GLM / OpenAI / Kimi / Claude) initialisés au déploiement neuf ; activation et test bloqués tant qu'une vraie clé API ne remplace pas le placeholder</li>
  <li><strong>Pour d'autres services</strong> : le modèle actif est exposé comme point de terminaison compatible OpenAI (<code>POST /v1/chat/completions</code>, <code>GET /v1/models</code>) — tout SDK OpenAI peut l'appeler avec un jeton Bearer</li>
  <li><strong>Résilience</strong> : repli paramétré ordonné (temperature → max_completion_tokens), SSE streaming, délais d'attente par fournisseur</li>
</ul>

### 🤖 Base de connaissances RAG et agents IA

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
Construite sur la passerelle LLM unifiée, la plateforme transforme vos documents métier en <strong>connaissances interrogeables</strong> encapsulées dans des <strong>agents IA conversationnels</strong> — une seule chaîne, de la curation des connaissances aux réponses sourcées, jusqu'aux assistants intégrés aux pages et à l'IDE.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Documents → segments → ensembles</strong> : importez des fichiers TXT / Markdown / CSV / JSON / LOG (UTF-8, ≤ 10 Mo) ; chaque document est découpé automatiquement en segments indexés en vecteurs dans Milvus — segments modifiables, activables/désactivables individuellement dans la recherche, et composables entre documents en ensembles réutilisables</li>
  <li><strong>Experts RAG (agents)</strong> : combinez plusieurs ensembles, définissez une consigne de rôle et un message d'accueil, puis discutez — les réponses citent <code>【Source N】</code>, refusent d'inventer quand le matériel est insuffisant, et retombent en mode recherche seule si le modèle est injoignable</li>
  <li><strong>Recherche hybride</strong> : recherche vectorielle (Milvus) fusionnée avec un score de mots-clés type BM25 ; le repli d'embedding <code>local-hash</code> hors ligne garde toute la chaîne démontrable sans clé externe</li>
  <li><strong>Assistant IA</strong> : un assistant flottant répond sur les pages métier ; l'assistant conversationnel HARNESS vit dans l'IDE cloud IDEA — glissez des fichiers pour <code>@</code>-mentionner automatiquement, co-créez en écran partagé — et les mêmes capacités <code>easyaiot_*</code> sont exposées via MCP + Cursor Skill à Cursor et autres IDE</li>
</ul>

### 🧠 Post-traitement LLM des alertes (jugement LLM) — du « détecté » au « fiable »

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
Les algorithmes de vision traditionnels ont résolu le « voir », mais laissent le « croire ou non » à l'humain — les boîtes de détection des casques, franchissements de ligne, flammes nues ou postes de sommeil défilent chaque jour ; la supervision doit ouvrir chaque image pour une vérification manuelle, les fausses alertes noient les vraies, et les vraies risquent d'être manquées. EasyAIoT branche la <strong>compréhension sémantique des grands modèles sur la chaîne d'alertes</strong> : une tâche algorithmique peut configurer des <strong>règles de post-traitement LLM</strong> ; les alertes qui correspondent entrent automatiquement dans une file de jugement dédiée, où un grand modèle multimodal examine chaque alerte sur l'image du site (ou une courte vidéo) et produit <strong>une conclusion « confirmé / jugé fausse alerte », un niveau de confiance et une justification</strong>, réécrits sur l'alerte — la supervision passe de « scruter image par image » à « lire uniquement les conclusions », et les fausses alertes fréquentes sont bloquées avant la notification.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>File de jugement asynchrone dédiée</strong> : après correspondance de règle, l'alerte est déposée via Kafka et exécutée en asynchrone ; un jugement lent ou un modèle instable ne bloquent jamais l'enregistrement de l'alerte ni la chaîne de notification ; un échec de jugement n'est que journalisé, sans jamais faire tomber le flux principal</li>
  <li><strong>Échantillonnage et limitation pour maîtriser les coûts</strong> : les alertes correspondantes entrent dans la file LLM selon un <strong>taux d'échantillonnage</strong> (ex. 10 % = 1 alerte sur 10), cumulé avec un <strong>intervalle minimal de jugement par tâche</strong> pour éviter les appels répétés sur les événements à haute fréquence ; les alertes non échantillonnées ou limitées sont automatiquement marquées « non échantillonné / limité » — le coût LLM est découplé du volume d'alertes, quel que soit le volume</li>
  <li><strong>Double jugement image / vidéo</strong> : par défaut, jugement sur image ; commutable sur courte vidéo avec fenêtre avant/après l'événement et durée de coupe maximale configurables ; repli automatique sur l'image si l'enregistrement manque — la chaîne ne casse jamais</li>
  <li><strong>Notification à porte (double vérification)</strong> : sur les tâches sensibles aux fausses alertes, <strong>la notification n'est envoyée que si le grand modèle confirme l'événement ; un jugement « fausse alerte » la supprime directement</strong> — la « tempête d'alertes » devient une « alerte précise », le téléphone de garde n'est plus bombardé</li>
  <li><strong>Stratégie d'échec selon le terrain</strong> : en cas d'échec d'appel au modèle, choisir <code>skip</code> (ne pas modifier le résultat d'origine) / <code>confirm</code> (laisser passer la notification) / <code>reject</code> (supprimer la notification) — entre les non-détections et les fausses alertes, selon le risque du site, à vous de décider</li>
  <li><strong>Agents et modèles liables</strong> : le jugement peut s'appuyer sur un expert RAG (réponse avec le contexte de la base de connaissances), ou spécifier un grand modèle dédié, écraser la consigne de jugement, forcer une sortie JSON structurée — et basculer de fournisseur en un clic via la passerelle LLM unifiée</li>
  <li><strong>Conclusion complète réécrite et affichée</strong> : statut du jugement (confirmé / fausse alerte / en cours / échec / non échantillonné…), niveau de confiance, justification et attributs structurés sont tous réécrits sur l'alerte ; les listes d'alertes WEB et APP portent des étiquettes de statut et filtrent par « échantillonné / non échantillonné / chaque conclusion », et le détail du jugement s'affiche en une seule fenêtre : image, conclusion, justification et informations d'exécution</li>
</ul>

### 📦 Modèles IA intégrés

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
La plateforme est prête à l'emploi, avec plusieurs modèles pré-entraînés intégrés pour la surveillance de sécurité, les sites industriels, les transports intelligents et d'autres scénarios. Sélectionnez-les directement dans les tâches d'algorithme pour un déploiement et une inférence rapides, sans formation à partir de zéro pour couvrir les besoins courants de détection visuelle.
</p>

| Nom du modèle | Format d'inférence | Modèle de base | Capacité |
| :-- | :--: | :--: | :-- |
| Modèle casque de sécurité | ONNX | YOLOv8 | Détecter si les travailleurs portent un casque de sécurité |
| Modèle sommeil en service | PyTorch | YOLOv8 | Détecter le sommeil en service, l'abandon de poste et autres comportements anormaux |
| Modèle détection de personnes | PyTorch | YOLOv8 | Détection humaine générale pour identifier et localiser les personnes dans l'image |
| Modèle de plaques | ONNX | YOLOv8 | Reconnaître les informations des plaques d'immatriculation |
| Modèle gilet réfléchissant | PyTorch | YOLOv8 | Détecter si les travailleurs portent un gilet réfléchissant |
| Modèle flamme | PyTorch | YOLOv8 | Détecter les flammes nues et les risques d'incendie |
| Modèle détection de tabagisme | PyTorch | YOLOv8 | Détecter le comportement de tabagisme |
| Modèle appel téléphonique | ONNX | YOLOv8 | Détecter les appels téléphoniques et l'utilisation du téléphone mobile |
| Modèle eau sur route | ONNX | YOLOv8 | Détecter l'accumulation d'eau sur la route et les inondations de surface |
| Modèle masque facial | ONNX | YOLOv8 | Détecter si les personnes portent correctement un masque |
| Modèle détection de chute | ONNX | YOLOv8 | Détecter les chutes et autres postures anormales |
| Modèle détection de visage | ONNX | YOLOv8 | Détecter les positions des visages dans l'image pour soutenir les flux de reconnaissance faciale |

### 💡 Philosophie technique

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
Nous pensons qu'aucun langage de programmation n'excelle en toute chose. EasyAIoT utilise six langages de programmation en mixte par scénario : Java pour l'architecture de plateforme, Python pour les algorithmes IA et la conversion de modèles, C++ pour l'exécution vidéo, Go pour la passerelle de protocoles, TypeScript pour l'interface de gestion, C# pour l'acquisition industrielle edge — gestion cloud, algorithmes, exécution, protocoles, interface et acquisition sur site chacun à sa place, formant une boucle technique cloud-edge-device complète.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
Java excelle pour construire une architecture de plateforme stable et fiable, mais convient mal à la programmation réseau et à l'IA ; Python excelle en programmation réseau et en algorithmes d'IA, mais bute sur le GIL et le coût multi-processus dès qu'il s'agit d'exécution frame haute densité / basse latence ; C++ excelle pour l'exécution haute performance, mais convient mal à l'architecture de plateforme et à l'orchestration algorithmique ; Go excelle en réseau à haute concurrence et en implémentation de protocoles, mais convient mal au plan de contrôle plateforme et aux algorithmes d'IA ; TypeScript excelle pour des interactions front-end complexes et des interfaces industrialisées à typage sûr, mais convient mal au calcul backend haute performance et à l'inférence IA ; C# excelle en acquisition de protocoles industriels et en orchestration de runtime edge, avec typage fort garantissant un mapping de points et un parsing de protocoles fiables, <code>async/await</code> supportant le polling concurrent multi-appareils, publication cross-platform .NET adaptée aux sites industriels x86/ARM, écosystème industriel/SCADA mature et intégrateurs qui montent vite en compétence, mais convient mal au cœur métier cloud et aux algorithmes d'IA. Six langages jouent chacun à ses forces et évitent leurs faiblesses — une réalisation ambitieuse, mais une utilisation extrêmement simple.</p>

![Architecture technique et répartition des rôles par langage dans EasyAIoT](.image/iframe2.jpg)

<a name="architecture-data-flow"></a>

### 🔄 Flux de données entre modules

![Flux de données entre modules](.image/iframe3.jpg)

<a name="architecture-labeling"></a>

### 🤖 Technologie d'annotation à échantillon zéro

SAM3 propose des cadres ou des masques pour un premier lot d’images à partir de mots décrivant les cibles. HARNESS fait appel à un modèle visuel et à une description en langage naturel pour proposer des cadres selon les actions, les relations et les conditions. Après correction et validation d’un échantillon, AI peut entraîner un modèle YOLO et le lier au jeu de données. Lorsque le relais est activé, ce modèle annote les images restantes par lots.

![Annotation sans exemple et relais par YOLO](.image/iframe4.jpg)

<a name="architecture-model-delivery"></a>

### 📦 Livraison de modèles pour plusieurs types de puces

AI gère les exports asynchrones et rattache chaque fichier produit au modèle source et à la puce cible. Chaque environnement de compilation se déploie indépendamment. VIDEO sélectionne les poids et les classes adaptés au runtime lors de la préparation d’une tâche d’analyse.

![Livraison de modèles pour plusieurs types de puces](.image/easyaiot-model-delivery-architecture.png)

[Correspondance entre puces, environnements d’exécution et modèles](.image/easyaiot-runtime-architecture.png)

<a name="architecture-deployment"></a>

### 🏗️ Caractéristiques de l'architecture du projet

En mode edge autonome, un seul hôte gère la vidéo, l’inférence, les alertes et la lecture. Le profil mini fournit une plateforme légère pour un site. En standard et full, iot-node gère les nœuds de calcul à partir des rapports de SENTINEL, tandis que VIDEO vérifie le runtime et les poids nécessaires à la tâche. Un stockage NFS partagé peut héberger les médias séparément.

**Envoi à un serveur GPU.** Au centre, utilisez `standard` ou `full`. Enregistrez le serveur et vérifiez que SENTINEL est en ligne. Installez `RUNTIME-NVIDIA` et préparez un moteur adapté au GPU et à la version de TensorRT. Dans la console WEB centrale, créez une tâche C++ en temps réel, sélectionnez **NVIDIA** et le **nœud cible**, puis vérifiez le runtime et le modèle avant de démarrer. La sélection automatique utilise le `RUNTIME` générique et peut privilégier les nœuds GPU. Vérifiez que le nombre d’images traitées augmente dans les [métriques](RUNTIME-NVIDIA/README.md).

**Remontées d’un boîtier autonome.** Gérez localement les flux, les modèles et le service. Pour les signaux de vie, dirigez `heartbeat_url` (`/video/algorithm/heartbeat/realtime`) vers VIDEO et utilisez le `task_id` d’une [tâche existante](VIDEO/app/blueprints/algorithm_task.py#L329). Selon le module, les alertes passent par HTTP ou MQTT et la vidéo annotée peut être envoyée à SRS. Sur les boîtiers Rockchip, l’agent MQTT de télémétrie est facultatif et distinct du suivi des tâches. [NVIDIA INI](RUNTIME-NVIDIA/config/config.example.ini)

![Déploiement cloud-edge et planification des tâches](.image/easyaiot-edge-deployment-architecture.png)

<div style="margin: 30px 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white;">

<p style="font-size: 16px; line-height: 1.8; margin: 0; font-weight: 500;">
🌟 Le vrai open source n'est pas facile. Si ce projet vous est utile, merci de lui attribuer une étoile (Star) avant de partir, ce serait le plus grand soutien pour moi !<br>
<small style="font-size: 14px; opacity: 0.9;">(À une époque où le faux open source est répandu, ce projet est une exception, fonctionnant uniquement par passion.)</small>
</p>

</div>

### 🌍 Support de localisation

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT répond activement à la stratégie de localisation, prenant pleinement en charge les matériels et systèmes d'exploitation locaux, offrant aux utilisateurs des solutions AIoT sûres et contrôlables. Le déploiement et les paquets PANEL couvrent déjà des OS locaux tels que <strong>Kylin (麒麟) / openEuler (欧拉)</strong>.
</p>

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0;">

<div style="padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🖥️ Support côté serveur</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Compatibilité parfaite avec les processeurs d'architecture x86 Hygon (Haiguang)</li>
  <li>Support des plateformes matérielles de serveurs locaux</li>
  <li>Solutions d'optimisation des performances adaptées</li>
  <li>Assure un fonctionnement stable pour les applications d'entreprise</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">📱 Support côté edge (périphérie)</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Les cartes de développement ordinaires peuvent assurer la veille intelligente sur site</li>
  <li><strong>EDGE</strong> collecte edge C# déployable indépendamment sur PC industriels et sites RS485</li>
  <li>Déploiement léger sur le terrain, sans empiler de lourds stockages à chaque site</li>
  <li>Intelligence prête à l'emploi, cycle de mise en service edge raccourci</li>
  <li>Puissance de calcul déployée point par point, alertes et preuves agrégées automatiquement vers le cloud</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🖱️ Support des systèmes d'exploitation</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Compatibilité avec <strong>Kylin (麒麟) / openEuler (欧拉)</strong></li>
  <li>Support des distributions Linux locales comme Founder (Fangde)</li>
  <li>Adaptation aux systèmes d'exploitation locaux mainstream comme Tongxin UOS</li>
  <li>Fournit des solutions de déploiement localisées complètes</li>
</ul>
</div>

</div>

## 🎯 Scénarios d'application

<img src=".image/适用场景.png" alt="Scénarios d'application" style="max-width: 100%; height: auto; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">

## 🧩 Structure du projet

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT comprend notamment WEB, APP, DEVICE, EDGE, SENTINEL, VIDEO, RTC, AI, MODEL-CONVERTER, RUNTIME, POST, VISUALIZE, TWIN, TRANSFORM, PANEL, IDEA, HARNESS, SITE et TERMINAL, avec COMPILE pour le packaging et la livraison multiplateformes :
</p>

<table style="width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 14px;">
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50; width: 20%;">Module</td>
<td style="padding: 15px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50;">Description</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module SITE</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Entrée officielle</strong> : Site officiel indépendant pour visiteurs, intégrateurs et clients finaux — expliquer clairement l'intégration cloud-bord-périphérie, puis guider vers le téléchargement et le déploiement</li>
    <li><strong>Parcours plus court</strong> : Fonctionnalités, quatre niveaux matériels, installateurs et documentation sur un même site — moins de recherche dans le dépôt et d'explications orales</li>
    <li><strong>Aide au choix de niveau</strong> : edge / mini / standard / full pour standalone léger, boxes edge, caméras IA et appliances full-stack — choisir le bon niveau dès le départ</li>
    <li><strong>De l'intérêt à l'installation</strong> : Site, démo, dépôts open source et Releases forment une boucle — comprendre → essayer → télécharger → installer</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module WEB</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Interface unifiée</strong> : Frontend de gestion avec UX cohérente</li>
    <li><strong>Assistant multi-protocole</strong> : IPC / NVR / GB28181 / RTC ; ONVIF, scan inter-sous-réseaux, RTSP, live DJI, P2P grand public</li>
    <li><strong>Accès RTC</strong> : « Connecter caméra RTC » pour <strong>Tapo / Tuya / Ring / Nest / Xiaomi / Wyze / DoorBird / GoPro / Roborock</strong> ; OAuth via WebUI go2rtc</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module APP</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Accès multi-canal</strong> : Un seul développement, plusieurs terminaux — téléphone, mini-programme et App</li>
    <li><strong>Parité des capacités</strong> : Mêmes fonctions métier que la console PC, avec changement de locataire</li>
    <li><strong>Gestion des appareils</strong> : Caméras directes, GB28181, NVR et caméras RTC grand public unifiés ; statut en ligne, navigation des canaux et aperçu en direct en un clic</li>
    <li><strong>Relais de flux</strong> : Création/démarrage/arrêt des tâches, état des nœuds et vision multi-canal ; bascule haute performance / compatibilité selon le site</li>
    <li><strong>Tâches algorithmiques</strong> : Liste temps réel/instantané, contrôle démarrage/arrêt et statistiques de détection/trames</li>
    <li><strong>Centre d'alertes</strong> : Recherche d'alertes, aperçu des captures et relecture VOD des enregistrements d'alerte</li>
    <li><strong>Modèles & IA</strong> : Liste et statut de déploiement, atelier d'inférence d'images mobile, suivi et arrêt des tâches d'entraînement</li>
    <li><strong>Profil</strong> : Informations personnelles, sécurité du compte, FAQ, retours et paramètres de l'application</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module ANDROID / IOS / HARMONYOS</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Un front-end, trois coques natives</strong> : les pages uni-app de l'APP sont empaquetées en applications installables Android (runtime hors ligne DCloud + Gradle → APK), iOS (coque WKWebView + xcodebuild → .app / .ipa) et HarmonyOS (coque ArkWeb + hvigor → HAP) — la même logique métier sur tous les systèmes de téléphone courants</li>
    <li><strong>Packaging en une commande</strong> : <code>make-apk.sh</code> / <code>make-ipa.sh</code> / <code>make-hap.sh</code> avec contrôle de cohérence des versions ; les environnements prod / test / dev produisent des artefacts indépendants</li>
    <li><strong>Gestion unifiée</strong> : <code>.scripts/docker/mobile.sh</code> pour status / build / bump / artifacts / clean ; <code>bump</code> aligne les cinq champs de version d'un coup et le packaging refuse les versions incohérentes</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module DEVICE</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Gestion des appareils</strong> : Enregistrement, authentification, surveillance d'état, gestion du cycle de vie des appareils.</li>
    <li><strong>Gestion des produits</strong> : Définition de produit, gestion des modèles d'appareils, configuration des produits.</li>
    <li><strong>Support des protocoles</strong> : MQTT, TCP, HTTP, Modbus-TCP, Modbus-RTU, OPC UA et autres protocoles IoT et industriels.</li>
    <li><strong>Authentification des appareils</strong> : Enregistrement dynamique, authentification d'identité, connexion sécurisée.</li>
    <li><strong>Moteur de règles</strong> : Règles de flux de données, routage des messages, transformation des données.</li>
    <li><strong>Collecte de données</strong> : Collecte, stockage, requête et analyse des données des appareils.</li>
    <li><strong>Ordonnancement des nœuds</strong> : Gestion des nœuds de calcul/média, tests de connectivité, ordonnancement des charges de travail et allocation du pool de nœuds média.</li>
    <li><strong>Backend de visualisation</strong> : Gestion unifiée des projets grands écrans/synoptiques de processus, modèles, ressources, sources de données et déploiements de services — métadonnées de projet et capacités de publication pour l'éditeur VISUALIZE et les synoptiques de processus Web.</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module EDGE</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Pourquoi C#</strong> : Mapping de points typé fort, polling concurrent multi-appareils asynchrone, stabilité 7×24 longue durée, publication cross-platform Linux x86/ARM autonome — écosystème industriel mature, intégrateurs qui montent vite</li>
    <li><strong>Runtime de collecte edge C#</strong> : Service de collecte edge déployable indépendamment — collecteurs pluginnables + planification locale + analyse pilotée par configuration</li>
    <li><strong>Collecteurs multi-protocoles</strong> : Collecteurs intégrés Modbus RTU (RS485/série), Modbus TCP, OPC UA ; extension via plugins <code>ICollector</code> par tâche</li>
    <li><strong>Intégration MQTT cloud-edge</strong> : rejoint en tant que GATEWAY de la gestion des appareils — remontée propriétés, proxy propriétés sous-appareils, push config cloud (<code>config/downstream/push</code>) et écriture propriétés descendante — intégré avec DEVICE/<strong>iot-sink</strong> ; données dans la même gestion des appareils, complémentaire au polling industriel cloud-side (plateforme accède directement aux équipements sur site) — EDGE convient à l'isolation OT et aux sites RS-485</li>
    <li><strong>Double canal de configuration</strong> : <code>device-jobs.json</code> local et push config MQTT cloud pilotent tous deux les tâches de collecte</li>
    <li><strong>Packaging Linux</strong> : <code>pack_linux.sh</code> produit des paquets de déploiement autonomes x86_64 / ARM64 pour PC industriels et passerelles edge</li>
    <li><strong>Intégration prête à l'emploi</strong> : Démo E2E intégrée pour valider collecte → uplink MQTT → persistance cloud ; intégration plateforme cloud incluse</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module SENTINEL</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Sentinelle de disponibilité métier</strong> : Suit chaque nœud ordonnancable et vérifie en continu s’il peut vraiment prendre les métiers cochés</li>
    <li><strong>Surveillance dès l’intégration</strong> : Inspection automatique après intégration — acceptance de disponibilité le jour même</li>
    <li><strong>Agrégation de capacité ordonnancable</strong> : Affiche en console « ce nœud peut-il porter ce métier ? » pour un dispatch selon la vraie capacité</li>
    <li><strong>Complément en libre-service</strong> : Demande le complément d’environnement en cas de manque — moins d’installations sur site</li>
    <li><strong>Extension amicale hors ligne</strong> : Intégration hors ligne et sync d’environnement sans Internet public</li>
    <li><strong>Langage de livraison unique</strong> : Santé des composants et fonctions ordonnancables sur un même écran</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module VIDEO</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Traitement des flux multimédias</strong> : Prend en charge le traitement et la transmission en temps réel des flux RTSP/RTMP.</li>
    <li><strong>Accès multi-protocole</strong> : GB28181, ONVIF, scan NVR, live DJI FlightHub et caméras RTC grand public</li>
    <li><strong>API intégration RTC</strong> : <code>/register/device/rtc-live</code> — enregistrement go2rtc et appareil ; nettoyage auto à la suppression</li>
    <li><strong>Gestion des tâches algorithmiques</strong> : Temps réel / capture / patrouille ; exécution haute performance par défaut avec vues de jugement à cadres ; mode compatibilité disponible</li>
    <li><strong>Orchestration du relais de flux</strong> : Mur multi-canal brut en haute performance par défaut ; sites particuliers en compatibilité ; démarrage/arrêt et politiques suivent automatiquement pour moins de retouches manuelles</li>
    <li><strong>Extracteurs d'images et Trieurs</strong> : Prend en charge des stratégies flexibles d'extraction d'images et des mécanismes de tri des résultats. Chaque tâche peut être liée à un extracteur et un trieur indépendants.</li>
    <li><strong>Plages horaires de surveillance</strong> : Prend en charge la configuration par périodes des modes de surveillance complète et partielle.</li>
    <li><strong>Orchestration vs exécution</strong> : VIDEO gère orchestration, aperçu brut, archivage d’alertes et démarrage/arrêt ; le lourd travail va à <strong>RUNTIME</strong> (inférence et relais haute performance) — « gouverné » et « rapide » séparés, pour que canaux et latence ne soient pas freinés par l’orchestration Python</li>
    <li><strong>Liaison avec le jugement POST</strong> : les tâches algorithmiques peuvent configurer des règles de post-traitement — les détections n’entrent en alerte standard qu’après jugement personnalisé ; changer les règles sans arrêter l’analyse</li>
    <li><strong>Prévisualisation d’acceptance</strong> : Vue côte à côte brut vs jugement pour vérifier plus vite latence et qualité des cadres sur site</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module RTC</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>go2rtc</strong> : Basé sur <a href="https://github.com/AlexxIT/go2rtc">go2rtc</a> ; vendor via script install</li>
    <li><strong>Pont P2P neuf marques</strong> : Tapo, Tuya, Ring, Nest, Xiaomi, Wyze, DoorBird, GoPro, Roborock</li>
    <li><strong>API de gestion unifiée</strong> : Registre plateformes, construction URL, proxy REST go2rtc ; ports 6100 / 1984 / 8554</li>
    <li><strong>Chaîne VIDEO complète</strong> : P2P → RTSP → SRS → Web + IA</li>
    <li><strong>Docker tout-en-un</strong> : go2rtc + service Python ; host network pour P2P LAN</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module AI</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Analyse intelligente</strong> : Responsable de l'analyse vidéo et de l'exécution des algorithmes d'IA.</li>
    <li><strong>Cluster de services de modèles</strong> : Prend en charge les services de raisonnement de modèles distribués, réalisant l'équilibrage de charge et la haute disponibilité.</li>
    <li><strong>Raisonnement en temps réel</strong> : Fournit des capacités d'analyse intelligente en temps réel avec réponse en millisecondes.</li>
    <li><strong>Gestion des modèles</strong> : Prend en charge le déploiement, la gestion de version et l'ordonnancement multi-instances des modèles.</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module MODEL-CONVERTER</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  AI appelle la chaîne d’outils indépendante de la cible sélectionnée. Le module couvre RK3588, D-Robotics RDK X5 (Sunrise 5), BM1684, BM1688, Ascend 310B, 310P1, Atlas 300V et Atlas 300I DUO, HiSilicon Hi3519DV500/Hi3516DV500, NVIDIA et OpenVINO. VIDEO sélectionne les poids enregistrés compatibles avec le runtime de la puce.
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module RUNTIME</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
    <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Exécution native haute performance</strong> : Un binaire porte pull, décodage, inférence ONNX, callbacks alerte/heartbeat et push à cadres ; défaut <code>executor=cpp</code> — plus de canaux par boîtier, latence plus basse, ressources plus légères que les chemins Python</li>
    <li><strong>Quatre formes terrain</strong> : Surveillance temps réel, capture planifiée, patrouille rotative et relais brut seul — choisir selon le métier pour ne pas payer le coût IA complet quand on veut seulement regarder</li>
    <li><strong>Double vue brut + jugement</strong> : Les tâches temps réel sortent par défaut un flux de détection à cadres, présenté séparément de l’aperçu brut VIDEO — les chemins ne se volent pas la bande</li>
    <li><strong>Mur multi-canal brut économe</strong> : Le relais utilise par défaut le chemin haute performance pour que « beaucoup de canaux en brut, peu d’IA » coexiste sur sites NVR</li>
    <li><strong>Alertes &amp; état vers le centre</strong> : Alertes et état d’exécution agrégés vers VIDEO pour persistance et notification ; pas de données métier empilées sur le nœud</li>
    <li><strong>Préserver le temps réel sous charge</strong> : Quand le calcul est saturé, prioriser l’image courante et la fraîcheur des alertes — éviter « plus on est chargé, plus on rate »</li>
    <li><strong>Accélération d’abord, repli sans arrêt</strong> : Utiliser l’accélérateur s’il est là ; continuer automatiquement sinon — les tâches ne s’arrêtent pas</li>
    <li><strong>Distribution en un clic</strong> : WEB « distribution de runtime métier » ou scripts d’install en lot ; l’install VIDEO du centre monte automatiquement l’exécuteur local</li>
    <li><strong>Plan d’événements MQTT</strong> : Alertes/captures/post-traitement via le bus algo EMQX ; <strong>iot-sink</strong> persiste, archive et enrichit les notifications</li>
    <li><strong>Plan de gestion heartbeat HTTP</strong> : La vivacité des tâches remonte à VIDEO ; démarrage/arrêt et table des tâches gérés par VIDEO</li>
    <li><strong>Racine média NFS</strong> : Images d’alerte et DVR SRS unifiés vers la <strong>racine média NFS partagée</strong> (<code>EASYAIOT_MEDIA_ROOT</code>, défaut <code>/mnt/easyaiot-media</code> ; repli sur <code>$HOME/easyaiot/media</code> sans sudo) ; MQTT ne transporte que les chemins ; <strong>iot-sink</strong> lit le disque et archive vers RustFS</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module POST</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Jugement personnalisé</strong> : jugement métier indépendant au-dessus de la détection — « cibles encadrées » devient « faut-il alerter et selon quel standard »</li>
    <li><strong>Règles par tâche</strong> : filtrage de zones, passage, scripts métier et plugins sectoriels en chaînes pour chantiers, campus, trafic…</li>
    <li><strong>Moins de fausses alertes, prêt à accepter</strong> : hors zone sans flood ; essai des règles avant mise en production</li>
    <li><strong>Changer le standard sans arrêter l’analyse</strong> : sauvegarde à chaud sur tâche en cours</li>
    <li><strong>Perception et jugement découplés</strong> : l’analyse continue ; la logique métier s’étend à la demande ; capacités sectorielles enfichables</li>
    <li><strong>Plugins intégrés</strong> : <code>line_cross</code> franchissement de ligne, <code>region_enter_exit</code> entrée/sortie de zone, <code>dwell_timer</code> timeout de séjour, <code>headcount_gate</code> seuil d’effectif — sélection directe dans les règles de post-traitement des tâches algorithmiques, sans enregistrement ; franchissement, entrée/sortie et séjour requièrent le suivi des cibles (<code>track_id</code>)</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module VISUALIZE</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Éditeur de grands écrans glisser-déposer</strong> : Éditeur de visualisation low-code haute performance, centré sur l'édition et l'aperçu du canevas</li>
    <li><strong>Intégration avec WEB</strong> : Création de projet, modèles, ressources, sources de données, publication et diffusion dans le menu « Visualisation » de la console ; « Ouvrir l'éditeur » bascule vers le canevas</li>
    <li><strong>Livraison de grands écrans</strong> : Graphiques, indicateurs et mise en page par glisser-déposer ; composants raccordables aux sources de données plateforme et points IoT — situation de campus, KPI de ligne, exploitation d'équipements, énergie, etc.</li>
    <li><strong>Complémentarité avec les synoptiques de processus</strong> : Grands écrans (dashboard) via ce module ; synoptiques de processus via les capacités Web de synoptique ; métadonnées de projet unifiées sous le backend de visualisation DEVICE</li>
    <li><strong>Forme de déploiement</strong> : Capacité full comme APP ; mini / standard peuvent être omis selon le matériel terrain pour alléger le déploiement edge</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module TWIN</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;"><ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Jumeaux numériques multisectoriels</strong> : quatre scènes Three.js intégrées pour parc industriel, campus intelligent, port intelligent et base énergétique zéro carbone</li>
    <li><strong>Navigation 3D et localisation spatiale</strong> : rotation, zoom, transitions fluides entre vues prédéfinies, avec mise en évidence coordonnée des positions, états et alertes en temps réel</li>
    <li><strong>Exploitation par bâtiment et étage</strong> : ciblage d'un bâtiment, changement d'étage, isolation des équipements et comptage des appareils en ligne, en alerte ou non liés</li>
    <li><strong>Liaison appareils-données</strong> : en mode édition, liaison des objets 3D aux capteurs, caméras, PLC / passerelles edge via MQTT, Modbus TCP, OPC UA, GB28181 ou ONVIF</li>
    <li><strong>Couches modèle et données remplaçables</strong> : le MVP utilise des scènes procédurales et des données simulées ; le mappage stable des ID permet d'adopter ensuite des actifs Blender / GLB et EasyAIoT API, MQTT over WebSocket ou WebSocket backend</li>
  </ul></td>
</tr><tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module TRANSFORM</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Flux métier multidirectionnel</strong> : Livre alertes, événements appareil et résultats métier vers MES / ERP / CRM / WMS selon contrat, franchissant le dernier kilomètre « la plateforme a des données → les systèmes métier les utilisentent »</li>
    <li><strong>Intégration configurable</strong> : Destinations, règles de transfert et mappages de champs configurés une fois et réutilisables — moins de « API sur mesure pour chaque client »</li>
    <li><strong>Livraison vérifiable</strong> : Clusters d'exécution et traces de livraison monitorables et rejouables ; l'intégration et la recette répondent à « est-ce arrivé, où ça bloque » — moins de réconciliation orale</li>
    <li><strong>Extension horizontale</strong> : Avec le trafic, étendre consommation et livraison selon le contrat métier — multi-lignes, multi-usines, multi-systèmes en parallèle</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module PANEL</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Entrée livraison & permanence</strong> : Indépendant de la console métier : installer, réceptionner et tenir dès l'arrivée — raccourcir la recette, réduire le coût de présence et de support distant</li>
    <li><strong>Boucle le jour même</strong> : Installation par niveau via interface, progrès et résultats visibles sur place ; monter et livrer l'appliance même avant la console métier</li>
    <li><strong>Diagnostic en autonomie</strong> : Santé des conteneurs, niveau des ressources, journaux de tâches et readiness des images d'un coup d'œil — start/stop, pull et nettoyage de cache courants sans attendre les commandes développeur</li>
    <li><strong>Réutilisation multi-sites</strong> : Une même entrée pour plusieurs appliances et salles machines — PoC et livraison série partagent le même référentiel</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module IDEA</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>IDE communautaire en ligne</strong> : Ouvrez un espace VS Code dans le navigateur, clone le dépôt complet par défaut ; un espace Docker par personne, publication locale et récupération d'inactivité — passer de « configurer d'abord l'environnement » à « ouvrir et éditer »</li>
    <li><strong>Assistant IA en écran partagé</strong> : barre d'outils ouvre HARNESS à droite ; glisser pour <code>@</code> auto ; deep-link <code>?file=&harness=1</code></li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module HARNESS</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Assistant conversationnel</strong> : santé, architecture, localisation — dépannage et PoC plus courts, moins de dépendance fournisseur</li>
    <li><strong>Tiroir flottant in-page</strong> : discuter sans quitter les pages métier ; inclus par défaut en <code>mini / standard / full</code></li>
    <li><strong>Liaison IDEA en écran partagé</strong> : assistant à droite de l'éditeur ; glisser-<code>@</code>, deep links et saut bidirectionnel</li>
    <li><strong>MCP / Skill</strong> : console et IDE partagent la sémantique plateforme ; Skills réutilisables entre projets</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Module TERMINAL</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Terminal tout-en-un (終端 / Terminal)</strong> : intégré et renommé depuis l’open-source <code>uniTerm</code> ; terminal distant SSH / Telnet / Mosh, terminaux local et série, authentification par mot de passe / clé, et redirection de ports par tunnel SSH</li>
    <li><strong>Exploitation à distance multi-protocoles</strong> : transfert de fichiers SFTP / SCP / FTP / SMB / WebDAV / S3 (navigation double volet et <code>rz</code>/<code>sz</code>), bureau à distance RDP / VNC / SPICE / X11, clients de bases de données MySQL / PostgreSQL / Oracle / SQL Server / Redis / MongoDB</li>
    <li><strong>Conteneurs &amp; supervision</strong> : accès conteneurs Kubernetes / Docker / Podman / nerdctl et supervision temps réel CPU / mémoire / disque / réseau / processus</li>
    <li><strong>Agent IA intégré</strong> : planifie et exécute de façon autonome des commandes shell en plusieurs tours ; chat latéral avec LLM compatibles Anthropic / OpenAI, complétion intelligente et conversations persistantes</li>
    <li><strong>Livraison desktop multiplateforme</strong> : construit avec Wails v3 (Go + Vue 3) ; artefacts pour Windows / macOS / Linux, exécution aussi en mode <code>server</code> HTTP pur</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>Packaging COMPILE</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Artefacts multiplateformes</strong> : Empaqueter PANEL et capacités associées en installateurs ou binaires pour Ubuntu / Debian, CentOS / RHEL <strong>7–9</strong> (x86 + <strong>CentOS ARM</strong>, paquets el7/el8/el9), Windows, macOS et cibles ARM / <strong>Kylin (麒麟) / openEuler (欧拉)</strong> — installation client sans compilation source sur site</li>
    <li><strong>Chaîne de livraison courte</strong> : L'intégrateur prend le paquet adapté pour déployer et mettre à jour — chemins d'install, start/stop et désinstall unifiés, moins d'écarts cross-OS</li>
    <li><strong>Associé à PANEL</strong> : Les artefacts posent directement l'entrée d'ops terrain, reliant « empaqueter » et « installer et tenir à l'arrivée » sur une même chaîne</li>
  </ul>
</td>
</tr>
</table>

## 🖥️ Avantages du déploiement multiplateforme

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT prend en charge le déploiement sur les trois principaux systèmes d'exploitation : Linux, Mac et Windows, offrant aux utilisateurs des solutions de déploiement flexibles et pratiques dans différents environnements ; avec <strong>COMPILE</strong> pour produire installateurs et binaires par OS cible, et <strong>PANEL</strong> pour l'installation sur site et la permanence quotidienne :
</p>

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0;">

<div style="padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🐧 Avantages du déploiement Linux</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Adapté aux environnements de production, stable et fiable, faible consommation de ressources.</li>
  <li>Prend en charge le déploiement conteneurisé Docker, démarrage de tous les services en un clic.</li>
  <li>Adaptation parfaite aux serveurs et aux appareils de calcul edge (comme les appareils ARM RK3588).</li>
  <li>Fournit des scripts d'installation automatisés complets pour simplifier le processus de déploiement.</li>
  <li>Couvre les distributions serveur mainstream : Ubuntu, CentOS/RHEL <strong>7–9</strong> (dont <strong>CentOS ARM</strong>), <strong>Kylin (麒麟) / openEuler (欧拉)</strong></li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🍎 Avantages du déploiement Mac</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Adapté aux environnements de développement et de test, intégration profonde avec le système macOS.</li>
  <li>Prend en charge le développement et le débogage locaux pour une validation rapide des fonctionnalités.</li>
  <li>Fournit des scripts d'installation pratiques, supporte les gestionnaires de paquets comme Homebrew.</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🪟 Avantages du déploiement Windows</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Adapté aux environnements serveurs Windows, réduisant la courbe d'apprentissage.</li>
  <li>Prend en charge les scripts d'automatisation PowerShell pour simplifier les opérations de déploiement.</li>
  <li>Compatibilité avec Windows Server et les versions desktop de Windows.</li>
  <li>Fournit un assistant d'installation graphique, convivial pour l'utilisateur.</li>
</ul>
</div>

</div>


<p style="font-size: 14px; line-height: 1.8; color: #2c3e50; font-weight: 500; margin: 20px 0; padding: 15px; background-color: #e8f4f8; border-left: 4px solid #3498db; border-radius: 4px;">
<strong>Expérience unifiée</strong> : Quel que soit le système d'exploitation choisi, EasyAIoT fournit des scripts d'installation et une documentation de déploiement cohérents, garantissant une expérience de déploiement multiplateforme uniforme.
</p>

## ☁️ EasyAIoT = IA + IoT = Solution d'intégration cloud-bord-périphérique

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Prend en charge des milliers de scénarios verticaux, le développement sur mesure des modèles d'IA et des algorithmes d'IA, avec une intégration profonde.
</p>

<div style="background-color: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #3498db;">
<h3 style="color: #2c3e50; margin-top: 0;">Doter tous les objets d'une vision intelligente : EasyAIoT</h3>
<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 10px 0;">
Nous construisons un réseau efficace de connexion et de contrôle des appareils IoT (en particulier des caméras en masse). Nous intégrons profondément la technologie de transmission en temps réel des flux multimédias et l'intelligence artificielle (IA) de pointe pour créer un cœur de services unifié. Cette solution permet non seulement l'interconnexion d'appareils hétérogènes, mais intègre aussi profondément les flux vidéo haute définition avec de puissants moteurs d'analyse IA, donnant aux systèmes de surveillance des "yeux intelligents" – réalisant avec précision la reconnaissance faciale, l'analyse comportementale anormale, le contrôle des personnes à risque et la détection d'intrusion périmétrique.
</p>
<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 10px 0;">
Sur le runtime générique, les tâches en temps réel, de capture et de patrouille utilisent par défaut la <strong>couche d’exécution haute vitesse RUNTIME</strong> (<code>executor=cpp</code>) — binaire natif pour pull longue durée, décodage, inférence YOLO et callbacks ; temps réel avec <strong>push de flux AI à cadres par défaut</strong> ; capture Cron ; patrouille multi-flux ; le relais peut aussi emprunter le même chemin haute performance pour un mur brut économe. Face au backend Python de compatibilité, RUNTIME tient mieux la densité de canaux et la basse latence. Alertes et heartbeats reviennent à VIDEO. La gestion des tâches garde extraction/tri flexibles ; l’inférence cluster des services de modèles assure réponse millisecondes et haute disponibilité. Deux stratégies de surveillance (complète / partielle) permettent des règles précises par périodes.
</p>
<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 10px 0;">
Concernant la gestion des appareils IoT, EasyAIoT fournit des capacités complètes de gestion du cycle de vie des appareils, prenant en charge plusieurs protocoles IoT et industriels (MQTT, TCP, HTTP, Modbus-TCP, Modbus-RTU, OPC UA). Les passerelles dans la gestion des appareils sont une topologie GATEWAY / sous-appareils cloud-side ; le runtime de collecte edge <strong>EDGE</strong> C# joue ce rôle de passerelle sur site, prenant en charge l'acquisition de protocoles industriels et l'intégration MQTT cloud-edge, les données revenant dans la même gestion des appareils — permettant une connexion rapide, une authentification sécurisée, une surveillance en temps réel et un contrôle intelligent. Le moteur de règles permet un flux et un traitement intelligents des données des appareils. Combiné aux capacités d'IA pour une analyse approfondie des données des appareils, il réalise une automatisation complète du processus allant de la connexion des appareils, la collecte de données, l'analyse intelligente à l'exécution des décisions, atteignant véritablement l'interconnexion et le contrôle intelligent de toutes choses.
</p>
</div>

<a name="architecture-alert-evidence"></a>

### Alertes et éléments de preuve

![Alertes et éléments de preuve](.image/iframe1.jpg)

## ⚠️ Clause de non-responsabilité

EasyAIoT est un projet d'apprentissage open source, sans lien avec des activités commerciales. Les utilisateurs doivent respecter les lois et règlements lors de l'utilisation de ce projet et ne pas mener d'activités illégales. Si EasyAIoT découvre que des utilisateurs ont des comportements illégaux, il coopérera avec les autorités concernées pour enquêter et signalera aux agences gouvernementales. Toute responsabilité légale découlant d'actes illégaux des utilisateurs sera assumée par l'utilisateur lui-même. En cas de dommages causés à des tiers par l'utilisation de l'utilisateur, l'utilisateur devra les indemniser conformément à la loi. L'utilisation de toutes les ressources associées à EasyAIoT est aux risques et périls de l'utilisateur.

## 📚 Documentation de déploiement

- [Documentation de déploiement de la plateforme](.doc/部署文档/平台部署文档_fr.md) — Guide Linux (Ubuntu / CentOS·RHEL **7–9** / **CentOS ARM** / ARM / **Kylin (麒麟) / openEuler (欧拉)**) / Mac / Windows
- [Déploiement image macOS](.doc/部署文档/平台macOS部署文档_fr.md) — Pull one-click d'images préconstruites (Docker Desktop)
- [Déploiement image Windows](.doc/部署文档/平台Windows部署文档_fr.md) — Entrée recommandée `install_windows.ps1`
- [Bonnes pratiques de déploiement](.doc/部署文档/部署最佳实践_fr.md) — Profils, prérequis, déploiement one-click (dont CentOS **7–9** / **CentOS ARM** / **Kylin (麒麟) / openEuler (欧拉)**), dépannage et production

## 📘 Manuel d'exploitation

Pour la livraison, la veille opérationnelle et les opérations métier : organisé par **chaînes d'opération** (objectif → prérequis → étapes → critères d'acceptation). La plateforme est supposée déjà déployée et disponible. (Contenu actuellement en chinois simplifié.)

- Manuel d'exploitation (sommaire) — Lecture, boucle courte et index
- [Vue d'ensemble des chaînes](.doc/操作手册/00-操作链总览.md) — Carte globale, menus, checklist PoC
- [Connexion et préparation](.doc/操作手册/01-登录与基础准备.md) — Comptes, organisation, droits, notifications
- [Accès des équipements vidéo](.doc/操作手册/02-视频设备接入.md) — ONVIF / NVR / GB28181 / RTC / DJI → prévisualisation et push
- [Boucle des tâches d'algorithme IA](.doc/操作手册/03-AI算法任务闭环.md) — Annotation/modèles → tâches → alertes
- [Accès des équipements IoT](.doc/操作手册/04-物联网设备接入.md) — Produit / modèle → appareils → EDGE / acquisition industrielle
- [Alertes, notifications et intégrations](.doc/操作手册/05-告警通知与对外联动.md) — Traitement des alertes, notifications, TRANSFORM
- [Tableaux de visualisation](.doc/操作手册/06-可视化大屏.md) — Édition, publication et diffusion des écrans
- [Veille mobile APP](.doc/操作手册/07-APP移动值守.md) — Correspondance des capacités APP / WEB

## 🎮 Environnement de démonstration

- URL de démo : http://36.111.47.113:8888/
- Compte : admin
- Mot de passe : admin123

## 🎬 Vidéo de démonstration

- Bilibili : https://www.bilibili.com/video/BV1Kkaw6NE1B/?vd_source=2f810014df44025e0bcef187560a91c4

## ⚙️ Dépôts du projet

- Gitee: https://gitee.com/soaring-xiongkulu/easyaiot
- Github: https://github.com/soaring-xiongkulu/easyaiot
- GitCode: <https://gitcode.com/soaring-xiongkulu/easyaiot>

## 📸 Captures d'écran

<div>
  <img src=".image/banner/banner-video1000.gif" alt="Démo" width="49%" style="margin-right: 10px">
  <img src=".image/banner/banner-video1001.gif" alt="Démo" width="49%">
</div>

#### 🖥️ Grand écran de surveillance

| | | |
|:---:|:---:|:---:|
| ![Situation](.image/banner/banner1001.png) | ![Vue d'ensemble](.image/banner/banner1076.jpg) | ![Alertes](.image/banner/banner1074.jpg) |
| ![Tableau de bord](.image/banner/banner1075.jpg) | ![Multidimensionnel](.image/banner/banner1095.jpg) | ![Complet](.image/banner/banner1096.jpg) |
| ![Surveillance](.image/banner/banner1078.jpg) | ![Temps réel](.image/banner/banner1077.jpg) |  |

#### 📺 Visualisation des synoptiques de processus

| | | |
|:---:|:---:|:---:|
| ![Projet](.image/banner/banner1185.png) | ![Synoptique](.image/banner/banner1186.png) | ![Éditeur](.image/banner/banner1187.png) |
| ![Aperçu](.image/banner/banner1188.png) | ![Composants](.image/banner/banner1189.png) | ![Source de données](.image/banner/banner1190.png) |
| ![Publication](.image/banner/banner1191.png) | ![Exécution](.image/banner/banner1192.png) | ![Modèle](.image/banner/banner1193.png) |
| ![Actifs](.image/banner/banner1194.png) | ![Grand écran](.image/banner/banner1195.png) | ![Affichage](.image/banner/banner1196.png) |
| ![Jumeau numérique](.image/banner/banner1258.png) | ![Vue éclatée](.image/banner/banner1259.png) | ![Vue d'étage](.image/banner/banner1260.png) |
| ![Jumeau numérique](.image/banner/banner1261.png) | ![Vue éclatée](.image/banner/banner1262.png) | ![Vue d'étage](.image/banner/banner1263.png) |
| ![Jumeau numérique](.image/banner/banner1264.png) | ![Vue éclatée](.image/banner/banner1265.png) | ![Vue d'étage](.image/banner/banner1266.png) |
| ![Jumeau numérique](.image/banner/banner1267.png) | ![Vue éclatée](.image/banner/banner1268.png) | ![Vue d'étage](.image/banner/banner1269.png) |

#### 📹 Vidéosurveillance

| | | |
|:---:|:---:|:---:|
| ![Vidéosurveillance](.image/banner/banner1255.png) | ![Vidéosurveillance](.image/banner/banner1256.png) | ![Vidéosurveillance](.image/banner/banner1257.png) |
| ![Vidéosurveillance](.image/banner/banner1237.png) | ![Vidéosurveillance](.image/banner/banner1238.png) | ![Vidéosurveillance](.image/banner/banner1239.png) |
| ![Vidéosurveillance](.image/banner/banner1225.png) | ![Vidéosurveillance](.image/banner/banner1226.png) | ![Vidéosurveillance](.image/banner/banner1227.png) |
| ![Vidéosurveillance](.image/banner/banner1228.png) | ![Vidéosurveillance](.image/banner/banner1229.png) | ![Vidéosurveillance](.image/banner/banner1230.png) |
| ![Vidéosurveillance](.image/banner/banner1219.png) | ![Vidéosurveillance](.image/banner/banner1220.png) | ![Vidéosurveillance](.image/banner/banner1221.png) |
| ![Vidéosurveillance](.image/banner/banner1222.png) | ![Vidéosurveillance](.image/banner/banner1223.png) | ![Vidéosurveillance](.image/banner/banner1224.png) |
| ![Détection de zone](.image/banner/banner1213.png) | ![Détection de zone](.image/banner/banner1214.png) | ![Détection de zone](.image/banner/banner1218.png) |
| ![Chaîne de règles post-traitement](.image/banner/banner1216.png) | ![Chaîne de règles post-traitement](.image/banner/banner1217.png) | ![Chaîne de règles post-traitement](.image/banner/banner1215.png) |
| ![Direct](.image/banner/banner1145.jpg) | ![Aperçu](.image/banner/banner1146.jpg) | ![Caméra](.image/banner/banner1051.jpg) |
| ![Liste](.image/banner/banner1053.jpg) | ![Push flux](.image/banner/banner1083.jpg) | ![Relais](.image/banner/banner1084.jpg) |
| ![Stockage](.image/banner/banner1121.png) | ![Capture](.image/banner/banner1122.png) | ![Enregistrement](.image/banner/banner1123.png) |
| ![Configuration](.image/banner/banner1124.png) | ![Capacité](.image/banner/banner1125.png) | ![Lecture](.image/banner/banner1126.png) |
| ![Capture](.image/banner/banner1117.png) | ![Fichiers](.image/banner/banner1118.png) | ![Politique](.image/banner/banner1119.png) |
| ![Quota](.image/banner/banner1120.png) | ![Galerie](.image/banner/banner1057.jpg) | ![Archive](.image/banner/banner1058.jpg) |
| ![Surveillance](.image/banner/banner1068.jpg) | ![Statistiques](.image/banner/banner1069.jpg) | ![Carte](.image/banner/banner1113.png) |
| ![Localisation](.image/banner/banner1114.png) | ![Distribution](.image/banner/banner1115.png) | ![Points](.image/banner/banner1116.png) |
| ![Vue live](.image/banner/banner1026.jpg) | ![Multi-flux](.image/banner/banner1028.jpg) | ![Push flux](.image/banner/banner1103.png) |
| ![Aperçu](.image/banner/banner1104.png) | ![Accès](.image/banner/banner1105.png) | ![NVR](.image/banner/banner1106.png) |
| ![Vue live](.image/banner/banner1183.jpg) | ![Carte](.image/banner/banner1184.jpg) |  |

#### 🤖 Base de connaissances RAG et agents IA

| | | |
|:---:|:---:|:---:|
| ![Passerelle LLM](.image/banner/banner1240.png) | ![Gestion des modèles LLM](.image/banner/banner1241.png) | ![Configuration LLM](.image/banner/banner1242.png) |
| ![Modèles LLM](.image/banner/banner1243.png) | ![Fournisseur LLM](.image/banner/banner1244.png) | ![Appel LLM](.image/banner/banner1245.png) |
| ![Base de connaissances](.image/banner/banner1246.png) | ![Documents de connaissances](.image/banner/banner1247.png) | ![Segments de connaissances](.image/banner/banner1248.png) |
| ![Ensembles de connaissances](.image/banner/banner1249.png) | ![Expert RAG](.image/banner/banner1250.png) | ![Q&R RAG](.image/banner/banner1251.png) |
| ![Assistant IA](.image/banner/banner1252.png) | ![Dialogue agent IA](.image/banner/banner1253.png) | ![Test d'effet agent](.image/banner/banner1254.png) |
| ![Connexion IDEA](.image/banner/banner1203.png) | ![Espace IDEA](.image/banner/banner1204.png) | ![Développement IDEA](.image/banner/banner1205.png) |
| ![Dialogue Assistant IA](.image/banner/banner1210.png) | ![Analyse Assistant IA](.image/banner/banner1211.png) | ![Collaboration Assistant IA](.image/banner/banner1212.png) |

#### 🧠 Modèles IA

| | | |
|:---:|:---:|:---:|
| ![Sync multi-clusters](.image/banner/banner1200.png) | ![Topologie cluster NFS](.image/banner/banner1198.png) | ![Gestion cluster NFS](.image/banner/banner1197.png) |
| ![Gestion des nœuds](.image/banner/banner1199.png) | ![Répertoire fichiers NFS](.image/banner/banner1201.png) | ![Navigation répertoire NFS](.image/banner/banner1202.png) |
| ![Qwen](.image/banner/banner1093.jpg) | ![Modèle vision](.image/banner/banner1094.jpg) | ![Liste](.image/banner/banner1099.png) |
| ![Configuration](.image/banner/banner1100.png) | ![Détails](.image/banner/banner1101.png) | ![Appel](.image/banner/banner1102.png) |
| ![Entraînement](.image/banner/banner1019.jpg) | ![Tâche](.image/banner/banner1020.jpg) | ![Liste](.image/banner/banner1023.jpg) |
| ![Progression](.image/banner/banner1024.jpg) | ![Paramètres](.image/banner/banner1017.jpg) | ![Évaluation](.image/banner/banner1018.jpg) |
| ![Détails](.image/banner/banner1021.png) | ![Journaux](.image/banner/banner1022.jpg) | ![Gestion](.image/banner/banner1097.png) |
| ![Dépôt](.image/banner/banner1098.png) | ![Version](.image/banner/banner1039.jpg) | ![Actifs](.image/banner/banner1061.jpg) |
| ![Inférence](.image/banner/banner1040.jpg) | ![Configuration](.image/banner/banner1042.jpg) | ![Résultats](.image/banner/banner1043.jpg) |
| ![En ligne](.image/banner/banner1044.jpg) | ![Lot](.image/banner/banner1047.jpg) | ![Surveillance](.image/banner/banner1048.jpg) |
| ![Service](.image/banner/banner1045.jpg) | ![Déploiement](.image/banner/banner1046.jpg) | ![Cluster](.image/banner/banner1049.jpg) |
| ![Appel](.image/banner/banner1050.jpg) | ![Poids](.image/banner/banner1111.png) | ![Téléchargement](.image/banner/banner1112.png) |
| ![Pose](.image/banner/banner1147.jpg) | ![Reconnaissance](.image/banner/banner1148.jpg) | ![Tâche](.image/banner/banner1085.jpg) |
| ![Configuration](.image/banner/banner1086.jpg) | ![Détails](.image/banner/banner1087.jpg) | ![Exécution](.image/banner/banner1088.jpg) |
| ![Zone](.image/banner/banner1079.jpg) | ![Boîte de détection](.image/banner/banner1080.jpg) | ![Défense](.image/banner/banner1081.jpg) |
| ![Aperçu](.image/banner/banner1082.jpg) | ![Algorithme](.image/banner/banner1062.jpg) | ![Créer](.image/banner/banner1063.png) |
| ![Image](.image/banner/banner1064.jpg) | ![Analyse](.image/banner/banner1065.jpg) | ![Résultats](.image/banner/banner1066.jpg) |
| ![Relecture](.image/banner/banner1067.jpg) | ![Vue live](.image/banner/banner1052.jpg) | ![Intelligent](.image/banner/banner1054.jpg) |

#### 📦 Jeux de données

| | | |
|:---:|:---:|:---:|
| ![Gestion](.image/banner/banner1015.png) | ![Liste](.image/banner/banner1010.jpg) | ![Annotation](.image/banner/banner1027.png) |
| ![Tâche](.image/banner/banner1016.jpg) | ![Outils](.image/banner/banner1059.jpg) | ![Aperçu](.image/banner/banner1060.jpg) |
| ![Détails](.image/banner/banner1107.png) | ![Import](.image/banner/banner1108.png) | ![Projet](.image/banner/banner1109.png) |
| ![Revue](.image/banner/banner1110.png) | ![Créer](.image/banner/banner1007.jpg) | ![Échantillons](.image/banner/banner1008.jpg) |

#### 🔌 IoT

| | | |
|:---:|:---:|:---:|
| ![Modèle objet](.image/banner/banner1149.jpg) | ![Définition](.image/banner/banner1150.jpg) | ![Produit](.image/banner/banner1151.jpg) |
| ![Détails](.image/banner/banner1152.jpg) | ![Appareil](.image/banner/banner1153.jpg) | ![Détails](.image/banner/banner1154.jpg) |
| ![État](.image/banner/banner1155.jpg) | ![Propriétés](.image/banner/banner1156.jpg) | ![Service](.image/banner/banner1157.jpg) |
| ![Événements](.image/banner/banner1158.jpg) | ![Ombre](.image/banner/banner1159.jpg) | ![Topologie](.image/banner/banner1160.jpg) |
| ![Sous-appareils](.image/banner/banner1161.jpg) | ![Groupes](.image/banner/banner1162.jpg) | ![Contrôle](.image/banner/banner1163.jpg) |
| ![Télémétrie](.image/banner/banner1164.jpg) | ![Historique](.image/banner/banner1165.jpg) | ![Protocole](.image/banner/banner1166.jpg) |
| ![Connexion](.image/banner/banner1167.jpg) | ![Authentification](.image/banner/banner1168.jpg) | ![Débogage](.image/banner/banner1169.jpg) |
| ![Fonctions](.image/banner/banner1170.jpg) | ![Lecture/Écriture](.image/banner/banner1171.jpg) | ![Service](.image/banner/banner1172.jpg) |
| ![Abonnement](.image/banner/banner1173.jpg) | ![Journaux](.image/banner/banner1174.jpg) | ![En ligne](.image/banner/banner1175.jpg) |
| ![Statistiques](.image/banner/banner1176.jpg) | ![Vue d'ensemble](.image/banner/banner1177.jpg) | ![Tableau de bord](.image/banner/banner1178.jpg) |
| ![Produit](.image/banner/banner1006.jpg) | ![Appareil](.image/banner/banner1009.jpg) | ![OTA](.image/banner/banner1179.jpg) |
| ![Firmware](.image/banner/banner1180.jpg) | ![Tâche](.image/banner/banner1181.jpg) | ![Progression](.image/banner/banner1182.jpg) |
| ![Règles](.image/banner/banner1013.jpg) | ![Orchestration](.image/banner/banner1014.png) | ![Transfert](.image/banner/banner1206.png) |
| ![Exécution](.image/banner/banner1209.png) | ![Destination](.image/banner/banner1207.png) | ![Livraison](.image/banner/banner1208.png) |

#### 🖥️ Cluster

| | | |
|:---:|:---:|:---:|
| ![Vue d'ensemble](.image/banner/banner1127.jpg) | ![Puissance de calcul](.image/banner/banner1128.jpg) | ![Nœud](.image/banner/banner1129.jpg) |
| ![Détails](.image/banner/banner1130.jpg) | ![Surveillance](.image/banner/banner1131.jpg) | ![Planification](.image/banner/banner1132.jpg) |
| ![Liste](.image/banner/banner1133.jpg) | ![État](.image/banner/banner1134.jpg) | ![Configuration](.image/banner/banner1135.jpg) |
| ![Allocation](.image/banner/banner1136.jpg) |  |  |

#### 🔔 Événements d'alerte

| | | |
|:---:|:---:|:---:|
| ![Événements](.image/banner/banner1089.jpg) | ![Traitement](.image/banner/banner1090.jpg) | ![Notification](.image/banner/banner1029.jpg) |
| ![Configuration](.image/banner/banner1030.jpg) | ![Liste](.image/banner/banner1072.jpg) | ![Détails](.image/banner/banner1031.jpg) |
| ![Traitement](.image/banner/banner1070.jpg) | ![Statistiques](.image/banner/banner1071.jpg) |  |

#### 📋 Bons de travail d'alerte

| | | |
|:---:|:---:|:---:|
| ![Conception de flux](.image/banner/banner1231.png) | ![Configuration de nœud](.image/banner/banner1232.png) | ![Sélection des approbateurs](.image/banner/banner1233.png) |
| ![Branches conditionnelles](.image/banner/banner1234.png) | ![Règles de condition](.image/banner/banner1235.png) | ![Branches parallèles](.image/banner/banner1236.png) |

#### ⚙️ Système

| | | |
|:---:|:---:|:---:|
| ![Identité](.image/banner/banner1143.jpg) | ![Réinitialiser](.image/banner/banner1144.jpg) | ![Utilisateurs](.image/banner/banner1003.png) |
| ![Permissions](.image/banner/banner1004.png) | ![Menu](.image/banner/banner1005.png) | ![Configuration](.image/banner/banner1002.png) |

#### 📱 APP

| | | |
|:---:|:---:|:---:|
| ![Capture APP](.image/banner/app/app_1008.jpg) | ![Capture APP](.image/banner/app/app_1009.jpg) | ![Capture APP](.image/banner/app/app_1010.jpg) |
| ![Capture APP](.image/banner/app/app_1011.jpg) | ![Capture APP](.image/banner/app/app_1012.jpg) | ![Capture APP](.image/banner/app/app_1013.jpg) |
| ![Capture APP](.image/banner/app/app_2023.png) | ![Capture APP](.image/banner/app/app_2024.png) | ![Capture APP](.image/banner/app/app_2025.png) |
| ![Capture APP](.image/banner/app/app_2026.png) | ![Capture APP](.image/banner/app/app_2027.png) | ![Capture APP](.image/banner/app/app_2028.png) |
| ![Capture APP](.image/banner/app/app_1014.jpg) | ![Capture APP](.image/banner/app/app_1015.jpg) | ![Capture APP](.image/banner/app/app_1016.jpg) |
| ![Capture APP](.image/banner/app/app_1017.jpg) | ![Capture APP](.image/banner/app/app_1018.jpg) | ![Capture APP](.image/banner/app/app_1019.jpg) |
| ![Capture APP](.image/banner/app/app_1020.jpg) | ![Capture APP](.image/banner/app/app_1021.jpg) | ![Capture APP](.image/banner/app/app_1022.jpg) |
| ![Capture APP](.image/banner/app/app_2029.jpg) | ![Capture APP](.image/banner/app/app_2030.jpg) | ![Capture APP](.image/banner/app/app_2031.jpg) |

## 📞 Contact

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
Veuillez d'abord suivre le compte officiel ci-dessous, puis nous contacter via le groupe d'échange technique ou WeChat.
</p>

## 👥 Compte officiel (WeChat)

<div>
  <img src=".image/公众号.jpg" alt="Compte officiel" width="30%">
</div>

## 💬 Groupe d'échange technique

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
Après avoir suivi le compte officiel, scannez le code QR ci-dessous avec WeChat pour rejoindre le groupe d'échange technique EasyAIoT.
</p>

<div>
  <img src=".image/交流群3群.jpg" alt="Groupe d'échange technique EasyAIoT" width="30%">
</div>

## 💬 Contact WeChat

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
Après avoir suivi le compte officiel, scannez le code QR ci-dessous pour nous ajouter en ami WeChat pour une communication individuelle.
</p>

<div>
  <img src=".image/微信联系方式.jpg" alt="Contact WeChat" width="200">
</div>

## 🪐 Planète du savoir (Zhishi Xingqiu) :

<p>
  <img src=".image/知识星球.jpg" alt="Planète du savoir" width="30%">
</p>

## 💰 Soutien / Don

<div>
    <img src=".image/微信支付.jpg" alt="Paiement WeChat" width="30%" height="30%">
    <img src=".image/支付宝支付.jpg" alt="Paiement Alipay" width="30%" height="10%">
</div>

## 🤝 Guide de contribution

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Nous accueillons toutes les formes de contributions ! Que vous soyez développeur de code, rédacteur de documentation ou rapporteur de problèmes, votre contribution aidera à améliorer EasyAIoT. Voici les principales façons de contribuer :
</p>

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0;">

<div style="padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">💻 Contribution au code</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Forkez le projet sur votre compte GitHub/Gitee</li>
  <li>Créez une branche de fonctionnalité (git checkout -b feature/AmazingFeature)</li>
  <li>Commitez vos modifications (git commit -m 'Add some AmazingFeature')</li>
  <li>Poussez vers la branche (git push origin feature/AmazingFeature)</li>
  <li>Ouvrez une Pull Request</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">📚 Contribution à la documentation</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Améliorez le contenu de la documentation existante</li>
  <li>Ajoutez des exemples d'utilisation et des meilleures pratiques</li>
  <li>Fournissez des traductions multilingues</li>
  <li>Corrigez les erreurs de documentation</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🌟 Autres façons de contribuer</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Signalez et corrigez les bugs</li>
  <li>Suggérez des améliorations de fonctionnalités</li>
  <li>Participez aux discussions de la communauté et aidez les autres développeurs</li>
  <li>Partagez vos expériences d'utilisation et des études de cas</li>
</ul>
</div>

</div>

## 🌟 Contributeurs majeurs

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Voici les contributeurs exceptionnels qui ont apporté une contribution significative au projet EasyAIoT. Leurs contributions ont joué un rôle clé dans la promotion du développement du projet. Nous exprimons notre gratitude la plus sincère !
</p>

<table style="width: 100%; table-layout: fixed; border-collapse: collapse; margin: 20px 0; font-size: 14px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
<thead>
<tr style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
<th style="padding: 15px; text-align: left; font-weight: 600; border: 1px solid #e0e0e0; width: 32%; min-width: 9rem;">Contributeur</th>
<th style="padding: 15px; text-align: left; font-weight: 600; border: 1px solid #e0e0e0;">Contribution</th>
</tr>
</thead>
<tbody>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>℡夏别</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">A contribué à la documentation de déploiement Windows pour le projet EasyAIoT, fournissant un guide de déploiement complet pour les utilisateurs de la plateforme Windows, réduisant considérablement la difficulté de déploiement dans les environnements Windows et permettant à plus d'utilisateurs d'utiliser facilement la plateforme EasyAIoT.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>YiYaYiYaho</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">A contribué au script de déploiement en un clic de conteneurs Mac pour le projet EasyAIoT, fournissant une solution de déploiement automatisé pour les utilisateurs de la plateforme Mac, simplifiant considérablement le processus de déploiement dans les environnements Mac et améliorant l'expérience de déploiement pour les développeurs et les utilisateurs.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>山寒</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">A contribué au script de déploiement de conteneurs Linux pour le projet EasyAIoT, fournissant une solution de déploiement conteneurisé pour les utilisateurs de la plateforme Linux, réalisant un déploiement de conteneurs rapide et fiable, et fournissant des garanties importantes pour un fonctionnement stable dans les environnements de production.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>玖零。</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">A contribué au script de déploiement de conteneurs Linux pour le projet EasyAIoT, améliorant davantage la solution de déploiement conteneurisé pour les plateformes Linux, fournissant plus d'options pour les utilisateurs de différentes distributions Linux et promouvant les capacités de déploiement multiplateforme du projet.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>爱吃小柚子</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT vers un entraînement qui démarre vraiment, reste stable et reste simple à piloter, a systématiquement livré l'entraînement multi-GPU, la reprise sur point de contrôle et le déploiement côté nœud, afin que la puissance de calcul sur site soit pleinement utilisable et que les tâches d'entraînement restent maîtrisables : les serveurs détectent et utilisent automatiquement tous les GPU, et l'utilisateur peut choisir une ou plusieurs cartes sur la page d'entraînement au lieu d'être limité à une seule GPU visible ; formats et structures de jeux de données courants pris en charge, upload de grands jeux locaux, conservation des données d'origine après un échec pour réessayer rapidement — ce qui réduit fortement le coût de préparation et des allers-retours ; progression visible, tâches arrêtables et reprenables, évitant la perte de résultats après interruption ou un « stop » qui laisse encore tourner des processus en arrière-plan, avec repli et retour d'information clairs en cas d'échec d'ordonnancement local ou distant ; a aussi amélioré la sélection GPU, la reprise et l'affichage de l'état d'arrêt côté frontend, et corrigé les faux échecs de publication, l'écrasement des images d'aperçu personnalisées, la recherche de modèles par nom/version inopérante, ainsi que les timeouts et conflits de synchronisation des jeux de données — pour un cycle entraîner–publier–utiliser plus fluide et fiable. Auparavant, a également dirigé les tests d'intégration bout en bout GB28181 et flux métier IA ainsi que l'évaluation dédiée de la netteté d'image, fournissant une base solide pour un accès norme nationale fiable et une meilleure expérience visuelle.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>Dark</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">A contribué à l'intégration de bout en bout de GB28181 pour EasyAIoT en vidéosurveillance selon la norme nationale, avec lecture vidéo et commande PTZ (panoramique / inclinaison), rendant l'accès des équipements réellement exploitable pour la prévisualisation en direct et le pilotage à distance.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>machh</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">A contribué au projet EasyAIoT-Edge en menant à bien la validation de bout en bout de l'intégration des caméras et des fonctions IA, et en reliant ces capacités pour former une chaîne fonctionnelle sur l'edge.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>遗忘的星空</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">A contribué au développement de l'intégration directe des appareils EasyAIoT en fournissant un inventaire multi-marques des caméras IP et un scanner de sous-réseaux, avec découverte en masse des IPC et NVR Hikvision ; amélioration de la recherche en masse et de l'enregistrement en un clic pour les appareils connectés directement, sur le même sous-réseau ou entre sous-réseaux. L'accès s'effectue via les protocoles natifs des appareils, contournant le SDK Hikvision et réduisant la dépendance à la plateforme Hikvision — posant les bases d'une intégration ouverte et maîtrisée des caméras à grande échelle.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>阿龙</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans la visualisation cartographique et l'analyse spatiale, a contribué de manière indépendante à l'implémentation complète des capacités de visualisation spatiale Tianditu, couvrant l'intégration de la carte de base Tianditu nationale, le positionnement des caméras et des dispositifs d'alarme, les vues de répartition cartographique, la recherche de lieux et l'importation par lot de coordonnées, la cartographie automatique des événements d'alarme, la recherche de trajectoires par personne/véhicule et la relecture des trajectoires des appareils mobiles — faisant passer la capacité « visualisation spatiale Tianditu et analyse par carte » de la conception à une forme exploitable en production. Fort de cette base, il a également contribué de manière prospective un code de référence pour « dessiner des trajectoires de suivi le long des routes réelles » — répondant directement au problème récurrent de l'analyse de trajectoires selon lequel les connexions directes entre points de capture traversent en ligne droite bâtiments et étendues d'eau et ne correspondent pas aux itinéraires réels. Il a proposé une approche technique consistant à prendre des points de capture consécutifs comme points de départ et d'arrivée, à interroger segment par segment le service de calcul d'itinéraire de la carte pour faire correspondre les routes praticables (stratégie de conduite pour les véhicules, stratégie de marche pour les personnes) puis à superposer le rendu, tout en consolidant des références d'implémentation clés telles que l'analyse des résultats de planification d'itinéraire et la dégradation des segments non résolus. Cela fait passer les trajectoires des personnes et des véhicules d'une « simple ligne reliant deux points » à une « reconstitution le long des rues », rapprochant les conclusions de l'analyse spatio-temporelle des itinéraires réels et améliorant nettement leur lisibilité, leur fiabilité et leur valeur opérationnelle. Son partage désintéressé d'une implémentation de référence réutilisable a également levé les obstacles techniques pour la communauté et considérablement abaissé le seuil de reproduction de capacités similaires.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>雨落流殇</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans la diffusion multimédia à très grande échelle, a contribué aux idées de déploiement et d'ordonnancement de clusters de serveurs multimédia hétérogènes, proposant des solutions évolutives incluant la coordination multi-pools de nœuds, le découplage du plan de contrôle multimédia et de la couche métier, ainsi que l'enregistrement et l'ordonnancement des nœuds — posant des bases architecturales importantes pour permettre à la plateforme de prendre en charge l'accès concurrent à des dizaines de milliers de flux caméra avec une diffusion stable et une montée en charge élastique.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>常康</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans le transport intelligent et la gestion des véhicules, a contribué de manière indépendante à l'algorithme de reconnaissance de plaques d'immatriculation et à son implémentation complète, couvrant la détection et la localisation de plaques, la reconnaissance du numéro et de la couleur, la fusion de plaques à double rangée et la correction d'inclinaison/perspective, la gestion de bases de plaques et le matching séquentiel multi-bases, l'intégration en un clic aux tâches algorithmiques et la comparaison asynchrone — avec prise en charge des plaques bleues, jaunes, vertes, blanches et des véhicules à énergie nouvelle — faisant passer la capacité « reconnaissance de plaques et gestion de bases » de la planification à une application de production en boucle fermée.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>Li</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans la construction de la communauté de jeunes développeurs et l'écosystème collaboratif, a fait preuve d'un remarquable leadership organisationnel et d'un grand pouvoir de mobilisation en conduisant l'ensemble des étudiants du campus à participer activement à la co-construction du projet, rassemblant les talents de la jeunesse et la force collective du groupe pour insuffler à EasyAIoT un élan de développement continu et durable ; a également apporté une contribution majeure et irremplaçable à la promotion du projet, à sa mise en œuvre concrète et à la formation des futures générations de contributeurs.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>陈家林</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans l’interopérabilité IoT, l’accès aux protocoles industriels et la fusion vidéo air–sol, a rendu possible la boucle fermée commandes/état afin que la plateforme puisse réellement « envoyer, voir et contrôler » ; a contribué de façon systémique à l’accès Modbus-TCP, Modbus-RTU et OPC UA — acquisition unifiée des équipements industriels Ethernet et série et des nœuds OPC UA, lecture/écriture registres/points et mapping modèle d’objet — permettant d’agréger, surveiller et lier compteurs, capteurs, PLC, contrôleurs ; a également contribué à l’intégration dock/drone DJI FlightHub, intégrant l’inspection aérienne au système unifié vidéo/alarmes, élargissant la valeur pour l’acquisition industrielle, le pilotage de ligne, la patrouille large zone, la reconnaissance d’urgence et la perception ciel–terre.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>空空</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans la connexion directe des caméras, de « détectable » à « déployable en production », a comblé les lacunes critiques en authentification, synchronisation des canaux, modification de configuration et flux multi-marques, rendant la plateforme livrable sur des sites NVR / multi-fabricants réels : authentification fiable pour que les appareils en connexion directe puissent vraiment « se connecter et rester gérés » ; modèle de tirage de flux amélioré après synchronisation NVR pour que les flux synchronisés en masse soient lisibles et scalables ; paramètres d'accès maintenables dans la durée ; bibliothèque de règles d'URL pour les marques de vidéosurveillance courantes et règles de marque personnalisées ouvertes, permettant aux appareils hétérogènes d'assembler les flux en un clic sans essais manuels — faisant passer la connexion directe de « on peut scanner les appareils » à « on se connecte, la sync est exacte, on peut reconfigurer, et les flux multi-marques passent », posant une base solide pour les contrôles PTZ et zoom ultérieurs.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>狗娃</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT vers « des données IoT affichables en écran », a proposé en amont l'idée produit d'un module Board (tableau glisser-déposer) : les grands écrans traditionnels exigent souvent du SQL écrit à la main pour chaque écran et composant — livraison lente, modification coûteuse, quasi impossible pour le métier en autonomie. Le schéma Board confie graphiques, indicateurs et mise en page à un canevas glisser-déposer, avec variables de composants raccordées directement aux points IoT — valeurs temps réel et historiques depuis les appareils sans requête dédiée par tableau. Situation de campus, KPI de ligne, exploitation d'équipements, etc. passent de « l'écran nécessite du SQL développeur » à « choisir un point, glisser un composant, écran prêt » — cycle de livraison visualisation raccourci, « des chiffres en coulisse » devient « un écran en façade » opérable. Auparavant, a aussi contribué à la prédiction de données flottantes des capteurs, aux seuils haut/bas des attributs d'état, aux alertes et règles de seuil, et à l'affichage sur un écran de l'état des sous-appareils liés à l'équipement central — boucle « prédire — borner — alerter — régler — maîtriser sur un écran », pour que le côté équipements puisse « voir les chiffres, gouverner les bornes, lever les alertes et saisir le global ».</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>大老刘</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans la communication externe et la présentation de solutions, a contribué au support illustré <em>Plateforme d'analyse de vidéosurveillance IA</em>, structurant de façon systématique le panorama des capacités et la valeur terrain de la plateforme en scénarios d'analyse vidéo IA, afin que utilisateurs, intégrateurs et partenaires comprennent rapidement le positionnement et les points clés — améliorant nettement l'efficacité de la diffusion et des échanges commerciaux.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>刘兆中ᯤ⁵ᴳ</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT vers le déploiement en un clic sur macOS, a été parmi les premiers à contribuer une partie des scripts de déploiement Mac en un clic, ouvrant pour l'essentiel le chemin principal — tirage d'images, orchestration de conteneurs et contrôles préalables d'environnement — de sorte que le travail suivant n'avait plus qu'à combler le « dernier kilomètre ». Son exploration a clarifié pour l'équipe les nœuds critiques et les risques de la chaîne de déploiement Mac, raccourcissant nettement la voie vers la finalisation d'ingénierie ; contribution fondatrice indispensable pour faire passer le déploiement macOS de zéro à un état utilisable.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>添旺</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans l'ingestion vidéo collaborative cloud-périphérie et l'analyse IA, il a livré de manière indépendante plusieurs capacités clés qui répondent aux points de douleur essentiels du déploiement réel en périphérie — « caméras impossibles à intégrer, ordonnancement approximatif, exécution illusoire, passé introuvable » : pionnier de l'accès des caméras en périphérie avec l'affinité des nœuds d'algorithme — les IPC/NVR peuvent désigner un nœud de périphérie en ligne comme « nœud d'ingestion », la découverte d'appareils, le balayage de sous-réseaux, la sonde ONVIF et l'énumération des canaux NVR s'exécutent localement sur ce nœud, et les flux sources sont renvoyés vers le service média du plan de contrôle pour une distribution et une lecture unifiées ; ainsi, les caméras des sites distants ou de réseaux privés/inter-segments n'ont plus besoin d'une connectivité directe avec la plateforme centrale pour être intégrées et diffusées, tandis que chaque tâche d'algorithme est automatiquement attachée au nœud d'ingestion de ses caméras, éliminant par construction les missions envoyées sur des nœuds incapables d'atteindre le flux source et laissant la puissance de calcul s'orchestrer au plus près des caméras. Il a ensuite diagnostiqué et corrigé le défaut critique où plusieurs tâches algorithmiques ou pipelines multi-modèles sur une même caméra ne laissaient qu'un seul canal effectif — grâce à l'isolation des chaînes d'inférence par identités de flux propres à chaque tâche, à la réutilisation d'un décodage partagé entre tâches concurrentes via un service dédié de source caméra, et à la propagation de l'identité de tâche dans les alertes et statuts d'exécution de bout en bout —, une même caméra peut désormais porter en parallèle plusieurs tâches algorithmiques et une détection multi-modèles (visage + véhicule dans la même image), comportement protégé durablement par un service de source dédié et des tests de régression. Il a enfin contribué au stockage hiérarchisé des enregistrements en périphérie avec relecture unifiée des événements — enregistrements conservés localement par niveau tandis que les événements d'alerte et les preuves vidéo restent recherchables et rejouables depuis une entrée cloud-périphérie unique, refermant la boucle probatoire de « l'événement survenu » à « la preuve en main ». Ces travaux renforcent nettement la certitude de livraison de la plateforme dans des environnements réseau réels complexes et la fiabilité de ses résultats d'analyse IA.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>临海轩</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans la direction de sa solution de boîtier périphérique (edge box), a généreusement offert un boîtier de calcul de périphérie RK3588, apportant un soutien matériel décisif à la validation de la solution côté périphérie, à l'évaluation des performances et à l'adaptation aux scénarios réels : la solution edge box a ainsi pu mener de bout en bout validation et évaluation de performances sur une véritable base de calcul NPU haut de gamme, faisant passer les questions « est-ce que ça tourne, à quel niveau de performance, pour quels scénarios » du stade des hypothèses à celui de conclusions d'ingénierie étayées, accélérant nettement son passage de la validation à une forme réplicable et livrable, et apportant une valeur importante à l'achèvement et à l'avancement des capacités périphériques du projet. Son esprit open source — soutenir le projet par du matériel réel et incarner le partage par l'action — est particulièrement précieux. Nos plus sincères remerciements !</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>松香接地走</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans la validation et le déploiement réels de sa solution périphérique RK3588, a activement promu les tests sur matériel réel et le retour des problèmes rencontrés sur RK3588, a participé à la vérification du déploiement sur appareil et au dépannage, et a contribué à ouvrir la chaîne de bout en bout sur matériel réel, du déploiement de l'environnement et de l'ingestion vidéo jusqu'à l'exécution de l'inférence — faisant passer la solution périphérique RK3588 de « elle peut fonctionner » à « elle fonctionne de manière fiable » sur un appareil réel et apportant un précieux retour d'expérience terrain pour la mise en production et l'amélioration continue des capacités de calcul en périphérie du projet.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>墨者</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT sur les plateformes de calcul périphérique nationales, a fourni des environnements de test sur matériel réel BM1684, Ascend 310B et Ascend 310B1 et mené en continu la validation sur appareil. Côté BM1684, a participé en profondeur à l'intégration de bout en bout de la conversion de modèles, de l'exécution de l'inférence et du déploiement de la plateforme, a activement remonté les problèmes rencontrés en environnement réel et aidé à les localiser et à les résoudre — ouvrant la chaîne complète sur matériel réel, du déploiement de l'environnement et de l'ingestion vidéo jusqu'aux alertes d'inférence, et faisant passer la solution périphérique BM1684 de la validation technique au déploiement dans de véritables scénarios métier. Côté Ascend, a contribué à la mise en service et à l'installation des RUNTIME Ascend 310B et 310B1 sur matériel réel : les deux voies ont parcouru toute la chaîne décodage matériel DVPP → inférence NPU → rappel HTTP, avec zéro erreur de décodage et de rappel, et les alertes et battements de cœur émis par l'appareil réel ont été validés par relecture via l'interface VIDEO, marquant le déploiement stable de la solution périphérique Ascend en environnement réel. Son travail de test rigoureux sur le terrain et ses retours continus ont fait passer l'intelligence en périphérie sur plateforme de calcul nationale de « elle peut fonctionner » à « elle est stable et utilisable », apportant un soutien pratique précieux à la mise en production, à l'adaptation aux scénarios métier et à la livraison des capacités de calcul en périphérie du projet. En outre, a généreusement fourni un environnement de test réel NVIDIA GeForce RTX 3090 24 Go, permettant à l'équipe de mener à bien la mise en service et la validation de bout en bout de RUNTIME-NVIDIA sur la RTX 3090 (Ampere · SM 8.6) : installation de CUDA 12.9, TensorRT 10.16 et FFmpeg NVDEC, compilation du runtime et construction de l'engine FP16 ; validation d'un flux RTSP 720p30 unique et de deux flux RTSP 1080p30 simultanés (H.264 + H.265) sans perte en file ni erreur, le test double flux de 30 s ayant décodé 1 835 images et inféré 1 834 images ; et validation de l'installation du service systemd ainsi que des points de contrôle /metrics et /stop — établissant une base d'acceptation reproductible et livrable pour RUNTIME-NVIDIA sur les GPU Ampere 24 Go de classe desktop/serveur.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>Nukez</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans le domaine du calcul périphérique BM1688, a généreusement fourni un serveur réel BM1688 comme environnement de test sur appareil, ce soutien matériel décisif ayant permis à la solution périphérique BM1688 de mener à bien son déploiement sur appareil et sa validation de bout en bout : le RUNTIME BM1688 a été déployé sur matériel réel et a passé la recette de la chaîne complète d'inférence vidéo ; les entrées RTSP H.264 et H.265 ont suivi un décodage matériel VPU et un prétraitement BMCV ; YOLOv8n a produit des résultats de détection de personnes sur les cœurs TPU 0 et 1, avec validation des captures d'alerte et des rappels de heartbeat ; et la vidéo H.264 1080p poussée vers SRS a été récupérée et décodée avec succès. Cette validation sur appareil réel a ouvert la chaîne de bout en bout BM1688 — de l'ingestion vidéo et du décodage/prétraitement matériel à l'inférence TPU double cœur, puis à la remontée des alertes et au transfert vidéo — faisant passer la solution périphérique BM1688 de « elle peut fonctionner » à « stable, utilisable et livrable » sur matériel réel, et accélérant efficacement le passage des solutions de calcul périphérique nationales de la validation technique au déploiement en scénario métier réel et à la livraison à grande échelle, ce qui présente une valeur importante pour l'amélioration du système de capacités de calcul en périphérie du projet.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>小满藏舟</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser le déploiement stable d'EasyAIoT sur le calcul périphérique Ascend 310B, a fourni des environnements réels Ascend 310B tels qu'Orange Pi AIpro 20T et participé en continu aux tests sur appareil, aidant le projet à livrer plusieurs améliorations clés de stabilité : ajout d'un repli automatique vers le décodage logiciel FFmpeg lorsque VDEC est indisponible (nouvelle option decoder=auto|dvpp|ffmpeg ; les images NV12 décodées logiciellement passent toujours par DVPP VPC et l'inférence NPU AscendCL, et preflight/--check-device détecte désormais VDEC avec des conseils de configuration), corrigeant les échecs de mappage mémoire du firmware VDEC sur certains noyaux d'image ; et correction des échecs de démarrage systemd dus à l'absence de la variable HOME, provoquant une erreur d'initialisation aclrtSetDevice (ACL_ERROR_RT_DEV_SETUP_ERROR), garantissant un démarrage et un fonctionnement fiables d'Ascend 310B sur matériel réel. Cette validation sur appareil réel a fait passer la solution Ascend 310B de « fonctionne dans des environnements spécifiques » à « stable, utilisable et déployable dans divers environnements », réduisant sensiblement les coûts de déploiement et de dépannage sur site et apportant un précieux retour d'expérience terrain pour la mise en production, l'adaptation des équipements et la livraison métier sur plateforme de calcul périphérique Ascend du projet.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>子非渔</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">A mis une carte graphique NVIDIA GeForce RTX 5060 Ti à la disposition de l’équipe EasyAIoT pour tester RUNTIME-NVIDIA sur matériel réel, de la réception du flux RTSP à l’envoi des alertes HTTP, en passant par le décodage matériel NVDEC, le prétraitement CUDA et l’inférence TensorRT. Lors d’un essai de 65 secondes sur un flux vidéo de 640×480 à 10 images/s diffusé en boucle, le système a décodé et analysé 624 images avec YOLOv8n, sans perte ni erreur signalée. En reproduisant ce test avant le déploiement, les équipes peuvent repérer les incompatibilités entre pilotes et logiciels d’inférence, choisir la carte adaptée au client et définir avec lui les critères de réception, ce qui limite les interventions et les reprises sur site.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>simon</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">A mis une carte graphique NVIDIA GeForce RTX 4090 D à la disposition de l’équipe EasyAIoT pour tester RUNTIME-NVIDIA sur un serveur équipé de plusieurs GPU. L’équipe a pu résoudre un problème qui empêchait le décodage matériel NVDEC alors que le conteneur détectait bien le seul GPU qui lui était attribué. En 60 secondes, YOLOv8n a traité les 600 images d’un flux RTSP de test à 10 images par seconde, sans perte d’image ni erreur. Un récepteur HTTP local a reçu 20 alertes et 22 signaux de vie. Les équipes de déploiement peuvent reproduire ce test avec la configuration du client pour vérifier le décodage, la détection et la réception des alertes avant d’intervenir sur site, ce qui réduit le temps de dépannage et les risques de retard. Par ailleurs, simon a fourni un boîtier Ascend 310B4 pour les tests de RUNTIME-ASCEND-310B et soumis plusieurs commits d’adaptation et de validation pour 310B4. Sur un Ascend310B4 (Orange Pi AIpro, CANN 7.0.0), les travaux ont couvert la pré-vérification (ASCEND_PREFLIGHT_OK Ascend310B4 VDEC_OK), la conversion de YOLOv8n en OM ciblant exactement le SoC et la validation de bout en bout du décodage matériel DVPP VDEC à l’inférence NPU AscendCL via DVPP VPC/AIPP jusqu’aux points de terminaison de contrôle HTTP. Les 269 images d’une vidéo H.264 1080p ont toutes été décodées et inférées sans erreur de décodage, avec environ 13,9 ms par image, et les véhicules ont été détectés. Ces essais ont aussi validé les canaux VDEC 127 et la sélection automatique, le repli sur le décodage logiciel FFmpeg et le cycle d’installation/démarrage/arrêt systemd, et corrigé le code HTTP 400 renvoyé par POST /stop avec un corps vide. Ces résultats sur matériel réel font de la mise en service Ascend 310B4 une boucle reproductible, de la détection du SoC et de la conversion du modèle à l’acceptation du déploiement, offrant aux équipes de livraison une base concrète pour repérer en amont les problèmes de compatibilité propres au 310B4 et réduire le débogage et les reprises sur site.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>core</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">A mis un boîtier NVIDIA Jetson AGX Orin à la disposition de l’équipe EasyAIoT pour adapter RUNTIME-NVIDIA à Jetson et le tester sur le matériel cible. L’équipe a vérifié le décodage matériel NVDEC, le prétraitement CUDA et l’inférence TensorRT en FP16 sur deux flux RTSP 1080p simultanés à 30 images par seconde chacun, l’un en H.264 et l’autre en H.265. En 30 secondes, le logiciel n’a signalé aucune erreur ni aucune perte d’image dans les files d’attente. Grâce à la carte graphique NVIDIA GeForce RTX 2080 Ti également fournie par core, l’équipe a pu construire un moteur YOLOv8n en FP16 et tester deux flux RTSP en parallèle. Sur 25 secondes de lecture, la cadence moyenne d’inférence a atteint 29,96 images par seconde en H.264 (1280×720) et 10 en H.265 (640×480). Le logiciel n’a signalé aucune perte d’image dans les files d’attente ni aucune erreur sur les deux flux. Le serveur HTTP de test local a reçu au total 25 alertes et 19 signaux de présence. core a également fourni un boîtier Atlas 300V (Phytium D2000, Kylin V10 ARM64, SoC Ascend310P4) afin que l’équipe valide sur matériel réel la prise en charge partagée d’Atlas 300V par RUNTIME-ASCEND-310P. L’équipe a réalisé la compilation du runtime et les tests de contrat, converti YOLOv8n en modèle OM avec ATC, puis vérifié sur l’appareil le décodage matériel DVPP VDEC, l’inférence AscendCL, la gestion du service systemd et le point de contrôle /health. Le test de validation a décodé et traité 984 images sans aucune erreur de décodage ni d’inférence, et le précontrôle a renvoyé VDEC_OK. core a également fourni un boîtier edge AI RK3576 (HZ-RK3576B38-CM, Rockchip RK3576), permettant à l’équipe de développer et valider sur matériel réel le module autonome RUNTIME-RK3576. L’équipe a vérifié le décodage matériel MPP, le prétraitement RGA et l’inférence INT8 sur les deux cœurs RKNPU avec deux flux RTSP simultanés à environ 15 images par seconde chacun, sans erreur d’inférence NPU ni perte d’image dans les files d’attente. Le benchmark YOLOv8n INT8 a atteint 93,90 images par seconde sur les deux cœurs NPU. core a également fourni un boîtier Atlas 300I Duo (Hygon 3350, Kylin V10 x86, deux puces Ascend310P3) afin que l’équipe puisse construire et valider sur matériel réel le module autonome RUNTIME-ASCEND-300I-DUO. L’équipe a réalisé la compilation du runtime et les tests de contrat, converti YOLOv8n en modèle OM avec ATC, puis vérifié le décodage matériel DVPP VDEC, l’inférence AscendCL, le fonctionnement simultané des deux puces, le repli sur le décodage logiciel FFmpeg, le point de contrôle /health et le point de contrôle /stop. Lors du test de validation à deux puces, chaque puce a décodé et traité 984 images sans aucune erreur de décodage ni d’inférence, et le précontrôle a renvoyé VDEC_OK sur les deux puces.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>智能化弱电-叶生</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans le domaine des plateformes de calcul périphérique RK3568, a généreusement offert un boîtier de calcul périphérique RK3568 comme environnement de validation sur matériel réel pour le module autonome RUNTIME-RK3568. Sur ce boîtier, l'équipe a adapté RKNN Runtime 2.3.2 au RKNPU monocœur et validé toute la chaîne de décodage matériel MPP → prétraitement RGA → inférence RKNN INT8, puis a fait fonctionner deux flux RTSP simultanés 640×360 à 15 images/s avec supervision systemd et contrôles de santé : chaque flux a tourné de manière stable à environ 15 images/s, les erreurs d'inférence NPU sont restées à 0 et le benchmark YOLOv8n INT8 a atteint 24,8 images/s pour une cible de 10 images/s. Ce boîtier a fourni un soutien matériel clé pour le déploiement de bout en bout, l'évaluation des performances et la validation du runtime RK3568 autonome, offrant au projet une boucle de validation reproductible et livrable sur une plateforme de calcul périphérique nationale de milieu de gamme et renforçant de manière significative la couverture de son offre edge computing.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>刘帅</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans l'adaptation de l'écosystème matériel AMD et l'élargissement de sa couverture de calcul hétérogène, a contribué de zéro à l'implémentation complète de deux runtimes d'inférence matériels AMD (les modules autonomes RUNTIME-AMD-GPU et RUNTIME-AMD-NPU) : une chaîne vidéo accélérée matériellement de bout en bout « flux RTSP → décodage matériel VAAPI → prétraitement GPU HIP → inférence ONNX Runtime → encodage matériel H.264 VAAPI → publication RTMP », avec l'EP MIGraphX côté GPU et l'EP VitisAI NPU côté NPU ; échec rapide en cas d'absence de la chaîne matérielle, sans repli sur un traitement logiciel CPU, et exclusion mutuelle au sein du processus entre l'inférence GPU et l'encodage VAAPI pour éviter les conflits de concurrence MIGraphX/VAAPI ; a également contribué aux scripts de préparation des dépendances, de pré-vérification de l'environnement, de compilation/installation et au service systemd, à la sélection de la cible de runtime côté cloud VIDEO ainsi qu'aux tests de régression de déploiement par module, et a réalisé la validation de bout en bout des deux chaînes GPU et NPU sur une machine de référence AMD Ryzen AI Max+ 395 (Strix Halo) (inférence YOLO11n image entière à 25 images/s sur un flux NPU, ~10,5 ms par image, zéro erreur), faisant de la plateforme l'une des rares solutions open source de vidéo IA couvrant à la fois l'iGPU AMD et le NPU XDNA et élargissant considérablement le paysage de calcul hétérogène du projet.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>哒宰~🐾</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Pour faire progresser EasyAIoT dans l'analyse vidéo périphérique sur les puces nationales HiSilicon, a contribué de zéro à l'implémentation complète des deux runtimes HiSilicon Hi3519DV500 / Hi3516DV500 SVP (les modules autonomes RUNTIME-HI3519DV500 et RUNTIME-HI3516DV500, fusionnés via la PR !117, 88 fichiers et plus de 9 300 lignes) : une chaîne vidéo accélérée matériellement de bout en bout « flux RTSP → décodage matériel MPP VDEC → VPSS letterbox + AIPP → inférence SVP ACL OM → encodage matériel MPP VENC H.264 → publication RTMP », l'inférence s'appuyant sur des modèles .om convertis par la chaîne d'outils ATC HiSilicon (entrée YUV420SP AIPP avec opérateurs personnalisés fusionnés DecBBox → Filter → Sort → NMS) ; en mode strict, échec rapide lorsque la chaîne matérielle est absente, sans repli sur l'inférence CPU ou l'encodage logiciel ; a également contribué les chaînes de conversion de modèles pour les deux cibles HiSilicon dans MODEL-CONVERTER, la reconnaissance des cibles de runtime et l'orchestration de déploiement côté cloud VIDEO, l'adaptation WEB de configuration des tâches et de supervision edge, les tests de régression de déploiement, et a réalisé la validation sur matériel réel des cartes Hi3519DV500 et Hi3516DV500 (décodage, inférence, encodage et diffusion RTMP fonctionnant de bout en bout sans erreur), comblant le manque de prise en charge de la voie de calcul SVP HiSilicon par la plateforme et élargissant considérablement sa matrice de calcul edge nationale. En outre, 哒宰~🐾 a fourni du matériel physique D-Robotics RDK X5 (Sunrise 5) pour l'adaptation et l'intégration, permettant directement la mise en service de bout en bout et la validation de scénarios métier du runtime Sunrise 5, de la conversion de modèles et des chaînes VIDEO/WEB/DEVICE ; ce soutien matériel clé a permis à la plateforme de compléter son portefeuille de calcul edge IA national et de proposer une solution métier RDK X5 concrète, apportant une contribution majeure au développement commercial et à l'écosystème du projet.</td>
</tr>
</tbody>
</table>

<p style="font-size: 14px; line-height: 1.8; color: #2c3e50; font-weight: 500; margin: 20px 0; padding: 15px; background-color: #e8f4f8; border-left: 4px solid #3498db; border-radius: 4px;">
<strong>Remerciements spéciaux</strong> : Les contributeurs ci-dessus ont fait avancer EasyAIoT sur la documentation et les scripts de déploiement multiplateforme, les fondations et l'exploration du déploiement en un clic sur macOS, la mise en œuvre vidéo norme nationale et les tests d'intégration IA, l'utilisabilité de l'entraînement multi-GPU et la reprise sur point de contrôle, la découverte directe multi-marques et l'intégration en masse des caméras, la visualisation spatiale Tianditu complète, le déploiement et l'ordonnancement de clusters multimédia hétérogènes, la reconnaissance de plaques et son implémentation complète, l'intégration EasyAIoT-Edge de bout en bout, l'organisation de la communauté de jeunes développeurs, la boucle fermée IoT montante/descendante et l'accès vue aérienne DJI FlightHub, Modbus-TCP / Modbus-RTU / OPC UA, la connexion directe caméra de la découverte à la connexion/synchronisation/configuration/flux multi-marques, la conception Board avec intégration directe des points IoT temps réel/historique, la prédiction flottante des capteurs avec alertes de seuil et l'affichage sur un écran des sous-appareils, ainsi que les supports illustrés de présentation de la plateforme d'analyse de vidéosurveillance IA, l'accès des caméras en périphérie avec affinité des nœuds d'algorithme, l'isolation des inférences multi-tâches/multi-modèles sur une même caméra et le stockage hiérarchisé des enregistrements en périphérie avec relecture unifiée des événements, les tests sur matériel réel RK3588 et les retours de problèmes ayant contribué à ouvrir le déploiement sur appareil de bout en bout, les tests sur matériel réel BM1684 et la validation du déploiement en scénario métier, le soutien matériel décisif d'un serveur réel BM1688 fourni et son appui à la validation de bout en bout, le déploiement sur matériel réel et la validation de bout en bout d'Ascend 310B/310B1, les environnements réels Ascend 310B fournis et la validation des améliorations de stabilité, le soutien matériel décisif d'un boîtier de calcul RK3588 offert pour la solution edge box et la mise à disposition de cartes RTX 5060 Ti et RTX 4090 D pour les essais de bout en bout de RUNTIME-NVIDIA ainsi que du boîtier Jetson AGX Orin et de la carte RTX 2080 Ti fournis par core pour les essais de décodage et d’inférence sur deux flux simultanés, du boîtier Atlas 300V (Phytium D2000, Kylin V10 ARM64, Ascend310P4) fourni par core pour la validation sur matériel réel de la prise en charge partagée Ascend 310P / Atlas 300V, du boîtier edge AI RK3576 fourni par core pour la validation sur matériel réel du module autonome RUNTIME-RK3576, du boîtier Atlas 300I Duo (Hygon 3350, Kylin V10 x86, double Ascend310P3) fourni par core pour la validation de bout en bout de RUNTIME-ASCEND-300I-DUO, y compris le fonctionnement simultané des deux puces, et du boîtier Ascend 310B4 fourni par simon avec ses multiples commits d’adaptation et de validation 310B4, du boîtier RK3568 fourni par 智能化弱电-叶生 pour la validation de bout en bout sur deux flux simultanés du runtime autonome RUNTIME-RK3568, ainsi que de la carte graphique NVIDIA GeForce RTX 3090 et du serveur réel fournis par 墨者 pour la validation de bout en bout de RUNTIME-NVIDIA sur RTX 3090 (SM 8.6), et de l'implémentation complète des runtimes d'inférence matériels AMD GPU et Ryzen AI NPU fournie par 刘帅 avec validation de bout en bout des chaînes GPU/NPU sur une machine de référence Strix Halo, et de l'implémentation complète des runtimes matériels HiSilicon Hi3519DV500/Hi3516DV500 SVP fournie par 哒宰~🐾 avec validation de bout en bout sur matériel réel des deux cartes, ainsi que du matériel physique RDK X5 (Sunrise 5) fourni pour l'intégration et la validation métier de bout en bout de Sunrise 5 — leur professionnalisme et leur dévouement méritent respect et reconnaissance. Encore une fois, notre gratitude la plus sincère à ces contributeurs exceptionnels ! 🙏</p>

## 💝 Gardiens de l'open source

Le maintien d'un projet open source ne repose pas uniquement sur le code et la documentation. Dans les moments où les ressources de calcul d'EasyAIoT étaient les plus tendues et où le projet frôlait l'impasse, les personnes ci-dessous sont intervenues avec un soutien financier concret qui a permis au projet de garder le cap. Vous n'avez peut-être jamais soumis une seule ligne de code, mais chaque geste de confiance et de soutien a aidé EasyAIoT à franchir ses obstacles les plus difficiles et à continuer d'évoluer. Tant qu'il y aura des utilisateurs et des soutiens, l'écosystème open source mérite d'aller plus loin ; ce qu'EasyAIoT a accompli aujourd'hui n'aurait pas été possible sans ces compagnons de route venus en aide aux moments critiques. Nous leur adressons notre respect et notre gratitude les plus sincères ! Le classement suivant est établi sans ordre particulier :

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

## 🏆 Meilleurs praticiens

Ce sont les pionniers qui font passer EasyAIoT de « utilisable » à « facile à utiliser et bien utilisé » — les personnes suivantes ont déployé le projet EasyAIoT ou mis en œuvre des scénarios métier. Leurs explorations et réalisations constituent des références reproductibles pour la communauté. Nous leur adressons notre plus profond respect et nos félicitations les plus sincères ! L'ordre ci-dessous n'est pas hiérarchique :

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

## 🙏 Remerciements

Nous remercions les personnes suivantes pour leur soutien à ce projet, sous forme de contributions de code, de retours sur problèmes, de dons financiers, etc. ! L'ordre ci-dessous n'est pas hiérarchique :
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

## 💡 Attentes

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Vos suggestions pour améliorer EasyAIoT sont les bienvenues.
</p>

## 📄 Licence

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
翱翔的雄库鲁/easyaiot est publié sous la licence open source <a href="https://gitee.com/soaring-xiongkulu/easyaiot/blob/main/LICENSE" style="color: #3498db; text-decoration: none; font-weight: 600;">MIT LICENSE</a>. Nous nous engageons à promouvoir la diffusion et le développement de la technologie IA, afin que davantage de personnes puissent utiliser librement et bénéficier de cette technologie.
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
<strong>Licence d'utilisation</strong> : Particuliers et entreprises peuvent l'utiliser gratuitement à 100 %, sans obligation de conserver les informations sur l'auteur ou le copyright. Nous croyons que la valeur de la technologie réside dans son usage large et son innovation continue, et non dans les contraintes du droit d'auteur. Nous espérons que vous pourrez librement utiliser, modifier et distribuer ce projet, pour que la technologie IA profite réellement à chacun.
</p>
