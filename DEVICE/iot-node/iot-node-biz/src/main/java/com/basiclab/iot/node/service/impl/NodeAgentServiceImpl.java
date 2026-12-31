package com.basiclab.iot.node.service.impl;

import cn.hutool.core.util.StrUtil;
import com.basiclab.iot.node.dal.dataobject.ComputeNodeDO;
import com.basiclab.iot.node.dal.dataobject.EdgeBandwidthMetricDO;
import com.basiclab.iot.node.dal.dataobject.NodeMetricSnapshotDO;
import com.basiclab.iot.node.dal.pgsql.ComputeNodeMapper;
import com.basiclab.iot.node.dal.pgsql.EdgeBandwidthMetricMapper;
import com.basiclab.iot.node.dal.pgsql.NodeMetricSnapshotMapper;
import com.basiclab.iot.node.domain.vo.NodeAgentHeartbeatReqVO;
import com.basiclab.iot.node.domain.vo.NodeAgentRegisterReqVO;
import com.basiclab.iot.node.enums.NodeStatusEnum;
import com.basiclab.iot.node.service.EdgeNodeService;
import com.basiclab.iot.node.service.NodeAgentService;
import com.basiclab.iot.node.service.NodeClusterMetricsBroadcaster;
import com.basiclab.iot.node.service.NodeSentinelService;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.TransactionSynchronization;
import org.springframework.transaction.support.TransactionSynchronizationManager;
import org.springframework.validation.annotation.Validated;

import javax.annotation.Resource;
import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.TimeUnit;

import static com.basiclab.iot.common.exception.util.ServiceExceptionUtil.exception;
import static com.basiclab.iot.node.enums.ErrorCodeConstants.AGENT_CAPACITY_MISMATCH;
import static com.basiclab.iot.node.enums.ErrorCodeConstants.AGENT_HOST_MISMATCH;
import static com.basiclab.iot.node.enums.ErrorCodeConstants.AGENT_TOKEN_INVALID;
import static com.basiclab.iot.node.enums.ErrorCodeConstants.COMPUTE_NODE_NOT_EXISTS;

@Service
@Validated
@Slf4j
public class NodeAgentServiceImpl implements NodeAgentService {

    private static final String HEARTBEAT_KEY_PREFIX = "node:heartbeat:";
    /** 已绑定的内存容量指纹，用于拦截同 NODE_ID 下两套硬件交叉上报 */
    private static final String CAPACITY_KEY_PREFIX = "node:agent:cap:";
    private static final long HEARTBEAT_TTL_SECONDS = 60;
    /** 带宽窄表采样间隔：心跳 10 秒一条，窄表固定 60 秒抽稀一条 */
    private static final long BANDWIDTH_SAMPLE_INTERVAL_MS = 60_000L;
    /** 容量差异超过该比例视为冲突（宿主机 61G vs 容器 30G ≈ 50%） */
    private static final double CAPACITY_MISMATCH_RATIO = 0.20;
    /**
     * iot-node10.sql 演示库容量指纹。真实宿主机常为更小内存（如 46G），
     * 若仍按「仅更大容量可抢绑」会拒绝心跳，导致 GPU/显存永远写不进指标。
     */
    private static final long DEMO_SEED_MEM_TOTAL_BYTES = 66_009_735_168L;
    private static final String DEMO_SEED_HOSTNAME = "demo-node";
    private static final String TAG_AGENT_HOSTNAME = "agent_hostname";
    private static final String TAG_AGENT_MEM_TOTAL = "agent_mem_total_bytes";

    @Resource
    private ComputeNodeMapper computeNodeMapper;
    @Resource
    private NodeMetricSnapshotMapper nodeMetricSnapshotMapper;
    @Resource
    private EdgeBandwidthMetricMapper edgeBandwidthMetricMapper;
    /** nodeId -> 上次带宽窄表采样时间（毫秒），仅本实例内存态，多副本最多重复采样 */
    private final Map<Long, Long> lastBandwidthSampleAt = new ConcurrentHashMap<>();
    @Resource
    private StringRedisTemplate stringRedisTemplate;
    @Resource
    private NodeClusterMetricsBroadcaster nodeClusterMetricsBroadcaster;

    @Resource
    private EdgeNodeService edgeNodeService;

    @Resource
    private NodeSentinelService nodeSentinelService;

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void register(NodeAgentRegisterReqVO reqVO) {
        ComputeNodeDO node = validateAgent(reqVO.getNodeId(), reqVO.getAgentToken());
        node.setStatus(NodeStatusEnum.ONLINE.getStatus());
        node.setLastHeartbeatAt(LocalDateTime.now());
        // 显式 register 仅在原 Agent 心跳过期时允许换绑主机名
        bindOrValidateAgentHostname(node, reqVO.getHostname(), true, null, null);
        if (reqVO.getCapabilities() != null && !reqVO.getCapabilities().isEmpty()) {
            Map<String, Boolean> caps = node.getCapabilities() != null
                    ? new HashMap<>(node.getCapabilities()) : new HashMap<>();
            caps.putAll(reqVO.getCapabilities());
            if (ComputeNodeServiceImpl.isPlatformNode(node)) {
                caps.put("platform", true);
            }
            node.setCapabilities(caps);
        }
        computeNodeMapper.updateById(node);
        touchHeartbeat(node.getId());
        // 注册只推单节点状态，避免全量 snapshot 清空前端已合并的容量字段
        nodeClusterMetricsBroadcaster.broadcastNodeUpdate(node, null);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void heartbeat(NodeAgentHeartbeatReqVO reqVO) {
        ComputeNodeDO node = validateAgent(reqVO.getNodeId(), reqVO.getAgentToken());
        bindOrValidateAgentHostname(node, reqVO.getHostname(), false,
                reqVO.getMemTotalBytes(), reqVO.getDiskTotalBytes());
        // 即使 hostname 相同/缺失，也要按内存总量指纹拦截两套硬件交叉上报
        bindOrValidateAgentCapacity(node, reqVO.getMemTotalBytes(), reqVO.getDiskTotalBytes(), false);
        node.setStatus(NodeStatusEnum.ONLINE.getStatus());
        node.setLastHeartbeatAt(LocalDateTime.now());
        syncGpuCountFromHeartbeat(node, reqVO.getGpuInfo());
        syncNfsMountFromHeartbeat(node, reqVO);
        computeNodeMapper.updateById(node);
        // 边缘运行时节点：刷新 edge_node 管理表心跳/Ceph 状态
        if (node.getTags() != null && ("true".equalsIgnoreCase(node.getTags().get("edge_runtime"))
                || "edge".equalsIgnoreCase(node.getTags().get("node_tier")))) {
            try {
                edgeNodeService.syncEdgeNodeRecord(node, null);
            } catch (Exception ignored) {
                // 管理表失败不影响心跳主链路
            }
        }

        NodeMetricSnapshotDO snapshot = NodeMetricSnapshotDO.builder()
                .nodeId(node.getId())
                .cpuPercent(reqVO.getCpuPercent())
                .memPercent(reqVO.getMemPercent())
                .memUsedBytes(reqVO.getMemUsedBytes())
                .memTotalBytes(reqVO.getMemTotalBytes())
                .diskPercent(reqVO.getDiskPercent())
                .diskUsedBytes(reqVO.getDiskUsedBytes())
                .diskTotalBytes(reqVO.getDiskTotalBytes())
                .bandwidthMbps(reqVO.getBandwidthMbps())
                .bandwidth(reqVO.getBandwidth())
                .activeTasks(reqVO.getActiveTasks())
                .gpuInfo(reqVO.getGpuInfo())
                .mediaStack(reqVO.getMediaStack())
                .collectedAt(LocalDateTime.now())
                .build();
        nodeMetricSnapshotMapper.insert(snapshot);
        sampleBandwidthIfDue(node.getId(), reqVO.getBandwidth());
        touchHeartbeat(node.getId());
        nodeSentinelService.ingestHeartbeat(node.getId(), reqVO.getSentinel());
        // 媒体栈版本与自检结果：与 sentinel 快照同表落库，供节点详情展示与巡检
        nodeSentinelService.ingestMediaStack(node.getId(), reqVO.getMediaStack());
        nodeClusterMetricsBroadcaster.broadcastNodeUpdate(node, snapshot);
    }

    private ComputeNodeDO validateAgent(Long nodeId, String agentToken) {
        ComputeNodeDO node = computeNodeMapper.selectById(nodeId);
        if (node == null) {
            throw exception(COMPUTE_NODE_NOT_EXISTS);
        }
        if (StrUtil.isBlank(agentToken) || !agentToken.equals(node.getAgentToken())) {
            throw exception(AGENT_TOKEN_INVALID);
        }
        return node;
    }

    private void touchHeartbeat(Long nodeId) {
        stringRedisTemplate.opsForValue().set(
                HEARTBEAT_KEY_PREFIX + nodeId,
                String.valueOf(System.currentTimeMillis()),
                HEARTBEAT_TTL_SECONDS,
                TimeUnit.SECONDS);
    }

    /**
     * 带宽窄表 60 秒抽稀写入。
     * <p>
     * 事务提交后再写：窄表与心跳主链路解耦，插入失败不会污染心跳事务（PG 语句失败会使整个事务中止）。
     */
    private void sampleBandwidthIfDue(Long nodeId, Map<String, Object> bandwidth) {
        if (bandwidth == null || bandwidth.isEmpty()) {
            return;
        }
        long now = System.currentTimeMillis();
        Long last = lastBandwidthSampleAt.get(nodeId);
        if (last != null && now - last < BANDWIDTH_SAMPLE_INTERVAL_MS) {
            return;
        }
        lastBandwidthSampleAt.put(nodeId, now);
        EdgeBandwidthMetricDO metric = toBandwidthMetric(nodeId, bandwidth);
        Runnable insertTask = () -> {
            try {
                edgeBandwidthMetricMapper.insert(metric);
            } catch (Exception ex) {
                log.warn("带宽窄表写入失败: nodeId={}, err={}", nodeId, ex.getMessage());
            }
        };
        if (TransactionSynchronizationManager.isSynchronizationActive()) {
            TransactionSynchronizationManager.registerSynchronization(new TransactionSynchronization() {
                @Override
                public void afterCommit() {
                    insertTask.run();
                }
            });
        } else {
            insertTask.run();
        }
    }

    private EdgeBandwidthMetricDO toBandwidthMetric(Long nodeId, Map<String, Object> bandwidth) {
        return EdgeBandwidthMetricDO.builder()
                .nodeId(nodeId)
                .collectedAt(LocalDateTime.now())
                .uplinkTotalKbps(toInteger(bandwidth.get("uplinkTotalKbps")))
                .uplinkDev(toText(bandwidth.get("uplinkDev")))
                .txKbps(toInteger(bandwidth.get("txKbps")))
                .availableKbps(toInteger(bandwidth.get("availableKbps")))
                .poolKbps(toInteger(bandwidth.get("poolKbps")))
                .tier(toInteger(bandwidth.get("tier")))
                .tierName(toText(bandwidth.get("tierName")))
                .p2MeanKbps(toInteger(bandwidth.get("p2MeanKbps")))
                .p3RateKbps(toInteger(bandwidth.get("p3RateKbps")))
                .backfillBytes(toLong(bandwidth.get("backfillBytes")))
                .build();
    }

    private Integer toInteger(Object value) {
        if (value instanceof Number) {
            return ((Number) value).intValue();
        }
        if (value == null) {
            return null;
        }
        try {
            return Integer.valueOf(String.valueOf(value).trim());
        } catch (NumberFormatException ex) {
            return null;
        }
    }

    private Long toLong(Object value) {
        if (value instanceof Number) {
            return ((Number) value).longValue();
        }
        if (value == null) {
            return null;
        }
        try {
            return Long.valueOf(String.valueOf(value).trim());
        } catch (NumberFormatException ex) {
            return null;
        }
    }

    private String toText(Object value) {
        if (value == null) {
            return null;
        }
        String text = String.valueOf(value).trim();
        return text.isEmpty() ? null : text;
    }

    /**
     * 绑定或校验 Agent 主机名。
     * <p>
     * - heartbeat：容量指纹一致时允许同机改名；
     * - register：仅心跳过期时允许换绑（禁止「控制面直接刷新 hostname」，
     *   否则冲突 Agent 会通过 register 与本机来回抢绑）。
     */
    private void bindOrValidateAgentHostname(ComputeNodeDO node, String hostname,
                                             boolean allowRebindWhenStale,
                                             Long memTotalBytes, Long diskTotalBytes) {
        if (StrUtil.isBlank(hostname)) {
            return;
        }
        String reported = hostname.trim();
        Map<String, String> tags = node.getTags() != null
                ? new HashMap<>(node.getTags()) : new HashMap<>();
        String bound = tags.get(TAG_AGENT_HOSTNAME);
        if (StrUtil.isNotBlank(bound) && !bound.equalsIgnoreCase(reported)) {
            boolean staleTakeover = allowRebindWhenStale && !hasFreshHeartbeat(node.getId());
            // 同机改名：内存 + 磁盘指纹都接近时才允许（仅内存会把两台 ~32G 机器误判为同机）
            boolean sameMachineRename = memTotalBytes != null
                    && memTotalBytes > 0
                    && capacityMatchesBound(node, memTotalBytes, diskTotalBytes);
            // 演示库 hostname=demo-node：允许平台节点换绑到真实主机名，否则心跳被拒、GPU 不上报
            boolean seedHostnameTakeover = ComputeNodeServiceImpl.isPlatformNode(node)
                    && isDemoSeedHostname(bound);
            if (!staleTakeover && !sameMachineRename && !seedHostnameTakeover) {
                log.warn("拒绝冲突 Agent: nodeId={}, boundHostname={}, reportedHostname={}",
                        node.getId(), bound, reported);
                throw exception(AGENT_HOST_MISMATCH);
            }
            if (seedHostnameTakeover) {
                log.info("演示库主机名换绑: nodeId={}, {} -> {}", node.getId(), bound, reported);
            } else if (sameMachineRename) {
                log.info("同机主机名变更，允许换绑: nodeId={}, {} -> {}", node.getId(), bound, reported);
            } else {
                log.warn("原 Agent 心跳已过期，允许换绑主机名: nodeId={}, {} -> {}", node.getId(), bound, reported);
            }
        }
        tags.put(TAG_AGENT_HOSTNAME, reported);
        node.setTags(tags);
    }

    private boolean capacityMatchesBound(ComputeNodeDO node, long memTotalBytes, Long diskTotalBytes) {
        Long boundMem = readBoundMemTotal(node, CAPACITY_KEY_PREFIX + node.getId());
        if (boundMem == null || boundMem <= 0) {
            return false;
        }
        if (relativeDiff(boundMem, memTotalBytes) > CAPACITY_MISMATCH_RATIO) {
            return false;
        }
        Long boundDisk = readBoundDiskTotal(node);
        if (boundDisk != null && boundDisk > 0 && diskTotalBytes != null && diskTotalBytes > 0) {
            return relativeDiff(boundDisk, diskTotalBytes) <= CAPACITY_MISMATCH_RATIO;
        }
        return true;
    }

    private boolean capacityMatchesBound(ComputeNodeDO node, long memTotalBytes) {
        return capacityMatchesBound(node, memTotalBytes, null);
    }

    private Long readBoundDiskTotal(ComputeNodeDO node) {
        if (node.getTags() == null) {
            return null;
        }
        String raw = node.getTags().get("agent_disk_total_bytes");
        if (StrUtil.isBlank(raw)) {
            return null;
        }
        try {
            return Long.parseLong(raw.trim());
        } catch (NumberFormatException ex) {
            return null;
        }
    }

    private boolean isDemoSeedHostname(String hostname) {
        return StrUtil.isNotBlank(hostname) && DEMO_SEED_HOSTNAME.equalsIgnoreCase(hostname.trim());
    }

    private boolean isDemoSeedCapacity(Long boundMem, ComputeNodeDO node) {
        if (boundMem != null && boundMem == DEMO_SEED_MEM_TOTAL_BYTES) {
            return true;
        }
        if (node.getTags() == null) {
            return false;
        }
        String memTag = node.getTags().get(TAG_AGENT_MEM_TOTAL);
        if (StrUtil.isNotBlank(memTag) && String.valueOf(DEMO_SEED_MEM_TOTAL_BYTES).equals(memTag.trim())) {
            return true;
        }
        return isDemoSeedHostname(node.getTags().get(TAG_AGENT_HOSTNAME));
    }

    /**
     * 按内存总量指纹绑定 Agent，解决「同 hostname / 旧 Agent 不报 hostname」时两套硬件指标跳动。
     * <p>
     * 控制面节点特例：若新上报容量显著更大（宿主机 > 容器 cgroup），允许抢绑，稳定到真实宿主机容量。
     */
    private void bindOrValidateAgentCapacity(ComputeNodeDO node, Long memTotalBytes, Long diskTotalBytes,
                                            boolean allowRebindWhenStale) {
        if (memTotalBytes == null || memTotalBytes <= 0) {
            return;
        }
        String redisKey = CAPACITY_KEY_PREFIX + node.getId();
        Long boundMem = readBoundMemTotal(node, redisKey);

        if (boundMem != null && boundMem > 0 && relativeDiff(boundMem, memTotalBytes) > CAPACITY_MISMATCH_RATIO) {
            boolean platformLargerTakeover = ComputeNodeServiceImpl.isPlatformNode(node)
                    && memTotalBytes > boundMem * (1.0 + CAPACITY_MISMATCH_RATIO);
            // 演示库 61G 指纹 → 真实机更小内存：必须允许换绑，否则指标/GPU 永远停在样例快照
            boolean seedCapacityTakeover = ComputeNodeServiceImpl.isPlatformNode(node)
                    && isDemoSeedCapacity(boundMem, node);
            boolean staleTakeover = allowRebindWhenStale && !hasFreshHeartbeat(node.getId());
            if (seedCapacityTakeover) {
                log.warn("演示库容量指纹换绑: nodeId={}, boundMem={}, reportedMem={}",
                        node.getId(), boundMem, memTotalBytes);
            } else if (platformLargerTakeover) {
                log.warn("平台节点采纳更大容量上报: nodeId={}, boundMem={}, reportedMem={}",
                        node.getId(), boundMem, memTotalBytes);
            } else if (!staleTakeover) {
                log.warn("拒绝冲突容量上报: nodeId={}, boundMem={}, reportedMem={}, diskTotal={}",
                        node.getId(), boundMem, memTotalBytes, diskTotalBytes);
                throw exception(AGENT_CAPACITY_MISMATCH);
            } else {
                log.warn("原 Agent 心跳已过期，允许换绑容量: nodeId={}, {} -> {}",
                        node.getId(), boundMem, memTotalBytes);
            }
        }

        String fingerprint = memTotalBytes + ":" + (diskTotalBytes == null ? 0 : diskTotalBytes);
        stringRedisTemplate.opsForValue().set(redisKey, fingerprint, HEARTBEAT_TTL_SECONDS * 2, TimeUnit.SECONDS);

        Map<String, String> tags = node.getTags() != null
                ? new HashMap<>(node.getTags()) : new HashMap<>();
        tags.put(TAG_AGENT_MEM_TOTAL, String.valueOf(memTotalBytes));
        if (diskTotalBytes != null && diskTotalBytes > 0) {
            tags.put("agent_disk_total_bytes", String.valueOf(diskTotalBytes));
        }
        node.setTags(tags);
    }

    private Long readBoundMemTotal(ComputeNodeDO node, String redisKey) {
        String redisVal = stringRedisTemplate.opsForValue().get(redisKey);
        if (StrUtil.isNotBlank(redisVal)) {
            try {
                return Long.parseLong(redisVal.split(":")[0]);
            } catch (NumberFormatException ignored) {
                // fall through to tags
            }
        }
        if (node.getTags() != null && StrUtil.isNotBlank(node.getTags().get(TAG_AGENT_MEM_TOTAL))) {
            try {
                return Long.parseLong(node.getTags().get(TAG_AGENT_MEM_TOTAL));
            } catch (NumberFormatException ignored) {
                return null;
            }
        }
        return null;
    }

    private static double relativeDiff(long a, long b) {
        long max = Math.max(a, b);
        if (max <= 0) {
            return 0;
        }
        return Math.abs(a - b) * 1.0 / max;
    }

    private boolean hasFreshHeartbeat(Long nodeId) {
        Boolean exists = stringRedisTemplate.hasKey(HEARTBEAT_KEY_PREFIX + nodeId);
        return Boolean.TRUE.equals(exists);
    }

    /** GPU / 混合节点：根据 Agent 上报的 gpu_info 同步 maxGpuCount（含控制面 HYBRID 节点） */
    private void syncGpuCountFromHeartbeat(ComputeNodeDO node, java.util.List<java.util.Map<String, Object>> gpuInfo) {
        if (gpuInfo == null || gpuInfo.isEmpty()) {
            return;
        }
        int detected = gpuInfo.size();
        if (node.getMaxGpuCount() == null || node.getMaxGpuCount() < detected) {
            node.setMaxGpuCount(detected);
        }
    }

    /** 将 Agent 上报的 NFS 挂载状态写入节点 tags，供调度器与拓扑使用 */
    private void syncNfsMountFromHeartbeat(ComputeNodeDO node, NodeAgentHeartbeatReqVO reqVO) {
        Boolean readyFlag = reqVO.getNfsMountReady() != null
                ? reqVO.getNfsMountReady() : reqVO.getCephMountReady();
        String mountRoot = StrUtil.blankToDefault(reqVO.getNfsMountRoot(), reqVO.getCephMountRoot());
        if (readyFlag == null && StrUtil.isBlank(mountRoot)) {
            return;
        }
        Map<String, String> tags = node.getTags() != null
                ? new HashMap<>(node.getTags()) : new HashMap<>();
        if (readyFlag != null) {
            String ready = Boolean.TRUE.equals(readyFlag) ? "true" : "false";
            tags.put("nfs_mount_ready", ready);
            tags.put("ceph_mount_ready", ready);
        }
        if (StrUtil.isNotBlank(mountRoot)) {
            String root = mountRoot.trim();
            tags.put("nfs_mount_path", root);
            tags.put("media_mount_path", root);
            tags.put("ceph_mount_path", root);
        }
        if (reqVO.getClusterMode() != null) {
            tags.put("cluster_mode", Boolean.TRUE.equals(reqVO.getClusterMode()) ? "true" : "false");
        }
        node.setTags(tags);
    }

}
