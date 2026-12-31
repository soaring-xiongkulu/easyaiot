package com.basiclab.iot.node.domain.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import javax.validation.constraints.Max;
import javax.validation.constraints.Min;
import javax.validation.constraints.NotNull;

@Schema(description = "节点带宽负载曲线查询 Request VO")
@Data
public class NodeBandwidthTrendReqVO {

    @Schema(description = "节点 ID", requiredMode = Schema.RequiredMode.REQUIRED, example = "1001")
    @NotNull
    private Long nodeId;

    @Schema(description = "回溯分钟数", example = "60")
    @Min(1)
    @Max(1440)
    private Integer minutes = 60;

    @Schema(description = "最多返回的数据点数", example = "120")
    @Min(10)
    @Max(500)
    private Integer maxPoints = 120;

}
