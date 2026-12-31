package com.basiclab.iot.node.domain.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;
import java.util.List;

@Schema(description = "节点带宽负载曲线 Response VO")
@Data
public class NodeBandwidthTrendRespVO {

    @Schema(description = "节点 ID")
    private Long nodeId;

    @Schema(description = "节点名称")
    private String nodeName;

    @Schema(description = "主机地址")
    private String host;

    @Schema(description = "上行网卡名")
    private String uplinkDev;

    @Schema(description = "波形内最新上行容量 kbps（tc root rate）")
    private Integer uplinkTotalKbps;

    @Schema(description = "最新采样：实际发送 kbps")
    private Integer txKbps;

    @Schema(description = "最新采样：应用层可用额度 kbps")
    private Integer availableKbps;

    @Schema(description = "最新采样：档位总池 kbps")
    private Integer poolKbps;

    @Schema(description = "最新采样：整形档位")
    private Integer tier;

    @Schema(description = "最新采样：档位名称")
    private String tierName;

    @Schema(description = "最新采样：P3 补传速率 kbps")
    private Integer p3RateKbps;

    @Schema(description = "最新采样：补传积压字节")
    private Long backfillBytes;

    @Schema(description = "最新采样时间")
    private LocalDateTime collectedAt;

    @Schema(description = "曲线数据点（按时间升序）")
    private List<NodeBandwidthTrendPointRespVO> points;

}
