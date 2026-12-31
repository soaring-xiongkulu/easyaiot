package com.basiclab.iot.node.service;

import com.basiclab.iot.node.domain.vo.NodeMediaStackHistoryVO;
import com.basiclab.iot.node.domain.vo.NodeSentinelProbeReqVO;
import com.basiclab.iot.node.domain.vo.NodeSentinelRemediateLogRespVO;
import com.basiclab.iot.node.domain.vo.NodeSentinelRemediateReportReqVO;
import com.basiclab.iot.node.domain.vo.NodeSentinelRemediateReqVO;
import com.basiclab.iot.node.domain.vo.NodeSentinelRespVO;

import java.util.List;
import java.util.Map;

public interface NodeSentinelService {

    void ingestHeartbeat(Long nodeId, Map<String, Object> sentinelPayload);

    /** 落库媒体栈（方案 A）快照：版本、基线比对、status/verify 自检结果。 */
    void ingestMediaStack(Long nodeId, Map<String, Object> mediaStack);

    /** 只读：按节点取媒体栈历史（来自 node_metric_snapshot 时序），倒序返回。 */
    List<NodeMediaStackHistoryVO> listMediaStackHistory(Long nodeId, Integer limit);

    NodeSentinelRespVO getSnapshot(Long nodeId);

    NodeSentinelRespVO probe(NodeSentinelProbeReqVO reqVO);

    NodeSentinelRespVO resync(Long nodeId);

    Map<String, Object> getRegistry();

    Map<String, Boolean> getSchedulableMap(Long nodeId);

    boolean isCapabilitySchedulable(Long nodeId, String capability);

    Map<String, Object> remediate(NodeSentinelRemediateReqVO reqVO);

    Map<String, Object> reportRemediation(NodeSentinelRemediateReportReqVO reqVO);

    List<NodeSentinelRemediateLogRespVO> listRemediateLogs(Long nodeId);

    void validateBeforeDeploy(Long nodeId, String workloadType, Map<String, Object> requirements);
}
