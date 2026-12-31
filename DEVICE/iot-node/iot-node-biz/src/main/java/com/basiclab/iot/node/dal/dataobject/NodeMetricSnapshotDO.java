package com.basiclab.iot.node.dal.dataobject;

import com.baomidou.mybatisplus.annotation.KeySequence;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import com.baomidou.mybatisplus.extension.handlers.JacksonTypeHandler;
import com.basiclab.iot.common.core.dataobject.BaseDO;
import lombok.*;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

@TableName(value = "node_metric_snapshot", autoResultMap = true)
@KeySequence("node_metric_snapshot_id_seq")
@Data
@EqualsAndHashCode(callSuper = true)
@ToString(callSuper = true)
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class NodeMetricSnapshotDO extends BaseDO {

    @TableId
    private Long id;

    private Long nodeId;

    private BigDecimal cpuPercent;

    private BigDecimal memPercent;

    private Long memUsedBytes;

    private Long memTotalBytes;

    private BigDecimal diskPercent;

    private Long diskUsedBytes;

    private Long diskTotalBytes;

    @TableField(typeHandler = JacksonTypeHandler.class)
    private List<Map<String, Object>> gpuInfo;

    /** 媒体栈版本与自检快照，随心跳留存用于历史趋势 */
    @TableField(typeHandler = JacksonTypeHandler.class)
    private Map<String, Object> mediaStack;

    private Integer activeTasks;

    private BigDecimal bandwidthMbps;

    /** 带宽结构化指标（容量/实发/应用层整形额度/补传积压），随心跳留存用于负载监控 */
    @TableField(typeHandler = JacksonTypeHandler.class)
    private Map<String, Object> bandwidth;

    private LocalDateTime collectedAt;

}
