package com.basiclab.iot.node.dal.dataobject;

import com.baomidou.mybatisplus.annotation.KeySequence;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import com.basiclab.iot.common.core.dataobject.BaseDO;
import lombok.*;

import java.time.LocalDateTime;

/**
 * 端侧上行带宽指标窄表（每节点 60 秒一条）。
 * <p>
 * 与 {@link NodeMetricSnapshotDO} 的关系：后者 10 秒一条且带宽存 jsonb，
 * 直查画曲线代价高；本表只保留带宽维度、固定 60 秒抽稀，供节点详情曲线使用。
 */
@TableName("edge_bandwidth_metric")
@KeySequence("edge_bandwidth_metric_id_seq")
@Data
@EqualsAndHashCode(callSuper = true)
@ToString(callSuper = true)
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class EdgeBandwidthMetricDO extends BaseDO {

    @TableId
    private Long id;

    private Long nodeId;

    private LocalDateTime collectedAt;

    /** 上行容量 kbps（tc root rate） */
    private Integer uplinkTotalKbps;

    /** 上行网卡名 */
    private String uplinkDev;

    /** 实际发送 kbps（网卡 tx_bytes 差分，含所有业务） */
    private Integer txKbps;

    /** 应用层可用额度 kbps */
    private Integer availableKbps;

    /** 当前档位总池 kbps */
    private Integer poolKbps;

    /** 整形档位（五档阶梯 0~4） */
    private Integer tier;

    private String tierName;

    /** P2 突发桶 60 秒滑窗平均码率 kbps */
    private Integer p2MeanKbps;

    /** P3 补传当前速率 kbps */
    private Integer p3RateKbps;

    /** 补传积压字节（spool 未上传） */
    private Long backfillBytes;

}
