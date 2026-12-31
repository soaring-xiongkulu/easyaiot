package com.basiclab.iot.node.domain.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;
import java.util.Map;

@Schema(description = "节点媒体栈（方案 A）历史快照 Response VO")
@Data
public class NodeMediaStackHistoryVO {

    @Schema(description = "采集时间（心跳时间）")
    private LocalDateTime collectedAt;

    @Schema(description = "盒子上报的媒体栈版本")
    private String version;

    @Schema(description = "控制面基线版本")
    private String expectedVersion;

    @Schema(description = "版本是否与基线不一致（只告警不阻断）")
    private Boolean versionMismatch;

    @Schema(description = "deployer status 自检结果")
    private Boolean statusOk;

    @Schema(description = "deployer verify 自检结果")
    private Boolean verifyOk;

    @Schema(description = "盒子侧采集时间戳（秒）")
    private Long checkedAt;

    @Schema(description = "自检明细（verify 输出尾部）")
    private String detail;

    @Schema(description = "原始 mediaStack 载荷")
    private Map<String, Object> mediaStack;
}