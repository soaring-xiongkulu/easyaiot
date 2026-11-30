import { BasicColumn } from '@/components/Table';
import { Tag } from 'ant-design-vue';
import dayjs from 'dayjs';

export function getInferenceColumns(): BasicColumn[] {
  return [
    {
      title: '任务ID',
      dataIndex: 'id',
      width: 100,
      fixed: 'left',
    },
    {
      title: '模型名称',
      dataIndex: 'model_name',
      width: 150,
      customRender: ({ text }) => text || '--',
    },
    {
      title: '推理类型',
      dataIndex: 'inference_type',
      width: 100,
      customRender: ({ text }) => {
        const typeMap: Record<string, string> = {
          image: '图片',
          video: '视频',
        };
        return typeMap[text] || text;
      }
    },
    {
      title: '输入源',
      dataIndex: 'input_source',
      width: 200,
      customRender: ({ text }) => {
        if (!text) return '--';
        // 简化长路径/URL显示
        return text.length > 30
          ? `${text.substring(0, 15)}...${text.slice(-10)}`
          : text;
      }
    },
    {
      title: '状态',
      dataIndex: 'status',
      width: 100,
      customRender: ({ record }) => {
        const statusColor = {
          PROCESSING: 'blue',
          COMPLETED: 'green',
          FAILED: 'red',
          STOPPED: 'orange',
          CANCELLED: 'orange',
          WAITING: 'orange',
        }[record.status];

        const statusText = {
          PROCESSING: '处理中',
          COMPLETED: '已完成',
          FAILED: '失败',
          STOPPED: '已停止',
          CANCELLED: '已停止',
          WAITING: '等待',
        }[record.status] || record.status;

        return <Tag color={statusColor}>{statusText}</Tag>;
      }
    },
    {
      title: '处理帧数',
      dataIndex: 'processed_frames',
      width: 100,
      customRender: ({ text, record }) =>
        record.inference_type === 'video'
          ? text || '0'
          : '--'
    },
    {
      title: '开始时间',
      dataIndex: 'start_time',
      width: 150,
      customRender: ({ text }) =>
        text ? dayjs(text).format('YYYY-MM-DD HH:mm') : '--'
    },
    {
      title: '处理时长',
      dataIndex: 'processing_time',
      width: 100,
      customRender: ({ text }) =>
        text ? `${parseFloat(text).toFixed(2)}秒` : '--'
    },
    {
      title: '操作',
      dataIndex: 'action',
      width: 120,
      fixed: 'right',
    },
  ];
}

export function getInferenceFormConfig() {
  return {
    labelWidth: 80,
    baseColProps: {span: 6},
    schemas: [
      {
        field: 'model_name',
        label: '模型名称',
        component: 'Input',
        componentProps: {
          placeholder: '输入模型名称匹配查询',
        },
      },
      {
        field: 'inference_type',
        label: '推理类型',
        component: 'Select',
        componentProps: {
          options: [
            { label: '全部', value: '' },
            { label: '图片', value: 'image' },
            { label: '视频', value: 'video' },
          ],
        },
      },
      {
        field: 'status',
        label: '状态',
        component: 'Select',
        componentProps: {
          options: [
            { label: '全部', value: '' },
            { label: '处理中', value: 'PROCESSING' },
            { label: '已完成', value: 'COMPLETED' },
            { label: '失败', value: 'FAILED' },
            { label: '已停止', value: 'STOPPED' },
            { label: '等待', value: 'WAITING' },
          ],
        },
      },
    ],
  };
}
