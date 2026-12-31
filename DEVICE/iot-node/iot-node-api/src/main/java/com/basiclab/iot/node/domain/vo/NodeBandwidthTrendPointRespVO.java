package com.basiclab.iot.node.domain.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

@Schema(description = "节点带宽负载数据点")
@Data
public class NodeBandwidthTrendPointRespVO {

    @Schema(description = "采样时间")
    private LocalDateTime collectedAt;

    @Schema(description = "上行容量 kbps（tc root rate）")
    private Integer uplinkTotalKbps;

    @Schema(description = "实际发送 kbps")
    private Integer txKbps;

    @Schema(description = "应用层可用额度 kbps")
    private Integer availableKbps;

    @Schema(description = "当前档位总池 kbps")
    private Integer poolKbps;

    @Schema(description = "整形档位（0~4）")
    private Integer tier;

    @Schema(description = "整形档位名称")
    private String tierName;

    @Schema(description = "P2 滑窗平均码率 kbps")
    private Integer p2MeanKbps;

    @Schema(description = "P3 补传速率 kbps")
    private Integer p3RateKbps;

    @Schema(description = "补传积压字节")
    private Long backfillBytes;

}
