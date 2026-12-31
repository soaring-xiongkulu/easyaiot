package com.basiclab.iot.node.dal.pgsql;

import com.basiclab.iot.common.core.mapper.BaseMapperX;
import com.basiclab.iot.common.core.query.LambdaQueryWrapperX;
import com.basiclab.iot.node.dal.dataobject.EdgeBandwidthMetricDO;
import org.apache.ibatis.annotations.Mapper;

import java.time.LocalDateTime;
import java.util.List;

@Mapper
public interface EdgeBandwidthMetricMapper extends BaseMapperX<EdgeBandwidthMetricDO> {

    /** 取某节点自 since 起的带宽采样点（升序，供曲线） */
    default List<EdgeBandwidthMetricDO> selectByNodeIdSince(Long nodeId, LocalDateTime since) {
        if (nodeId == null) {
            return List.of();
        }
        return selectList(new LambdaQueryWrapperX<EdgeBandwidthMetricDO>()
                .eq(EdgeBandwidthMetricDO::getNodeId, nodeId)
                .ge(EdgeBandwidthMetricDO::getCollectedAt, since)
                .orderByAsc(EdgeBandwidthMetricDO::getCollectedAt));
    }

    /** 取某节点最近一条带宽采样（详情卡片展示容量/档位） */
    default EdgeBandwidthMetricDO selectLatestByNodeId(Long nodeId) {
        return selectOne(new LambdaQueryWrapperX<EdgeBandwidthMetricDO>()
                .eq(EdgeBandwidthMetricDO::getNodeId, nodeId)
                .orderByDesc(EdgeBandwidthMetricDO::getCollectedAt)
                .last("LIMIT 1"));
    }

}
