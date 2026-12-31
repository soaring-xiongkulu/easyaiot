<template>
  <div class="model-list-container">
    <BasicTable @register="registerTable" v-if="state.isTableMode">
      <template #toolbar>
        <Button type="primary" @click="openAddModal(true, { type: 'add' })">新增模型</Button>
        <Button type="default" @click="handleClickSwap" preIcon="ant-design:swap-outlined">
          切换视图
        </Button>
      </template>
      <template #bodyCell="{ column, record }">
        <template v-if="column.dataIndex === 'name'">
          <a class="model-name-link" @click="handleView(record)">{{ record.name }}</a>
          <Tag
            v-if="(record.family_size ?? 1) > 1"
            color="blue"
            class="family-size-tag"
            @click.stop="openFamilyDrawer(record)"
          >
            {{ record.family_size }} 个版本
          </Tag>
        </template>
        <template v-if="column.dataIndex === 'action'">
          <TableAction
            :actions="[
              {
                icon: 'ant-design:eye-filled',
                tooltip: {
                  title: '详情',
                  placement: 'top',
                },
                onClick: handleView.bind(null, record),
              },
              {
                icon: 'ant-design:apartment-outlined',
                tooltip: {
                  title: '版本管理',
                  placement: 'top',
                },
                onClick: openFamilyDrawer.bind(null, record),
              },
              {
                tooltip: {
                  title: '编辑',
                  placement: 'top',
                },
                icon: 'ant-design:edit-filled',
                onClick: openAddModal.bind(null, true, { isEdit: true, isView: false, record }),
              },
              {
                tooltip: {
                  title: '下载模型',
                  placement: 'top',
                },
                icon: 'ant-design:download-outlined',
                onClick: handleDownload.bind(null, record),
              },
              {
                tooltip: {
                  title: '删除',
                  placement: 'top',
                },
                icon: 'material-symbols:delete-outline-rounded',
                popConfirm: {
                  placement: 'topRight',
                  title: `删除后不可恢复，确认删除模型「${record.name}」？`,
                  confirm: handleDelete.bind(null, record),
                },
              }
            ]"
          />
        </template>
      </template>
    </BasicTable>
    <div v-else class="model-list-card-wrap">
      <ModelCardList
        :params="params"
        :api="getModelPage"
        @get-method="getMethod"
        @delete="handleDel"
        @view="handleView"
        @edit="handleEdit"
        @download="handleDownload"
        @family="openFamilyDrawer"
      >
      <template #header>
        <Button type="primary" @click="openAddModal(true, { isEdit: false, isView: false })">
          新增模型
        </Button>
        <Button type="default" @click="handleClickSwap" preIcon="ant-design:swap-outlined">
          切换视图
        </Button>
      </template>
      </ModelCardList>
    </div>
    <ModelModal @register="registerAddModel" @success="handleSuccess"/>
    <ModelFamilyDrawer @register="registerFamilyDrawer" @changed="handleSuccess"/>
    <DownloadFormatModal @register="registerDownloadModal" @download="handleDownloadConfirm"/>
  </div>
</template>

<script lang="ts" setup name="modelManagement">
import { nextTick, reactive } from 'vue';
import { BasicTable, TableAction, useTable } from '@/components/Table';
import { useMessage } from '@/hooks/web/useMessage';
import { getBasicColumns, getFormConfig } from "./data";
import ModelModal from "../ModelModal/index.vue";
import ModelFamilyDrawer from "../ModelFamilyDrawer/index.vue";
import { useDrawer } from '@/components/Drawer';
import { deleteModel, getModelPage } from "@/api/device/model";
import ModelCardList from "../ModelCardList/index.vue";
import DownloadFormatModal from "./DownloadFormatModal.vue";
import { useModal } from '@/components/Modal';
import { getModelFormatMeta, type ModelFormatKey } from '../../utils/modelFormatUtils';
import { Button } from '@/components/Button'
import { Tag } from 'ant-design-vue';
import { useGlobSetting } from '@/hooks/setting';
const { createMessage } = useMessage();
const { apiUrl } = useGlobSetting();

const [registerAddModel, { openDrawer: openAddModal }] = useDrawer();
const [registerFamilyDrawer, { openDrawer: openFamilyDrawerModal }] = useDrawer();
const [registerDownloadModal, { openModal: openDownloadModal }] = useModal();

function openFamilyDrawer(record) {
  openFamilyDrawerModal(true, { record });
}

defineOptions({ name: 'ModelList' })

const state = reactive({
  isTableMode: false,
});

// 默认按模型家族归并：同族多版本只展示生效版本（默认最高版本），点「版本管理」可查看/激活全部版本
const params = { family_grouped: 1 };
let cardListReload: (opts?: { resetPage?: boolean }) => void = () => {};

function getMethod(m: any) {
  cardListReload = m;
}

function handleView(record) {
  openAddModal(true, { isEdit: false, isView: true, record });
}

function handleEdit(record) {
  openAddModal(true, { isEdit: true, isView: false, record });
}

function handleDel(record) {
  handleDelete(record);
}

/** 刷新表格第 1 页；切换视图时可清空筛选，避免卡片可见的新模型被状态筛掉 */
async function reloadTableFirstPage(options?: { resetForm?: boolean }) {
  if (options?.resetForm) {
    try {
      const form = getForm();
      await form?.resetFields?.();
    } catch {
      // 表格尚未就绪时忽略
    }
  }
  try {
    await reload({ page: 1 });
  } catch (error) {
    console.warn('表格尚未注册，跳过刷新', error);
  }
}

async function handleClickSwap() {
  state.isTableMode = !state.isTableMode;
  await nextTick();
  if (state.isTableMode) {
    // 等 BasicTable 完成 register 后再拉数（与 DeployService 一致）
    await nextTick();
    await reloadTableFirstPage({ resetForm: true });
  } else {
    cardListReload({ resetPage: true });
  }
}

async function handleSuccess() {
  if (state.isTableMode) {
    await reloadTableFirstPage();
  } else {
    cardListReload({ resetPage: true });
  }
}

const [registerTable, { reload, getForm }] = useTable({
  canResize: true,
  showIndexColumn: false,
  title: '模型管理',
  api: getModelPage,
  columns: getBasicColumns(),
  useSearchForm: true,
  showTableSetting: false,
  pagination: true,
  formConfig: getFormConfig(),
  searchInfo: { family_grouped: 1 },
  fetchSetting: {
    listField: 'data',
    totalField: 'total',
  },
  rowKey: 'id',
});

const handleDelete = async (record) => {
  try {
    await deleteModel(record.id);
    createMessage.success('删除成功');
    handleSuccess();
  } catch (error) {
    console.error(error);
    createMessage.error('删除失败');
  }
};

/** 解析后端 Content-Disposition，优先取 UTF-8 文件名，避免中文名被剥掉 */
function parseDownloadFileName(contentDisposition: string, fallback: string): string {
  if (!contentDisposition) return fallback;
  const utf8Match = contentDisposition.match(/filename\*=UTF-8''([^;]+)/i);
  if (utf8Match && utf8Match[1]) {
    try {
      return decodeURIComponent(utf8Match[1]);
    } catch (e) {
      // 解码失败时回落到普通 filename
    }
  }
  const plainMatch = contentDisposition.match(/filename="?([^";]+)"?/i);
  return plainMatch && plainMatch[1] ? plainMatch[1].trim() : fallback;
}

// 下载模型：先选格式（.pt / .onnx / .engine ...），再走后端下载接口
const handleDownload = (record) => {
  openDownloadModal(true, { record });
};

const handleDownloadConfirm = async ({ record, format }: { record: any; format: ModelFormatKey }) => {
  try {
    const token = localStorage.getItem('jwt_token');
    const downloadUrl = `${String(apiUrl || '/dev-api').replace(/\/$/, '')}/model/${record.id}/download?format=${format}`;

    // 使用 fetch 下载文件（支持认证头）
    const response = await fetch(downloadUrl, {
      method: 'GET',
      headers: {
        'X-Authorization': 'Bearer ' + token,
      },
    });

    if (!response.ok) {
      // 后端失败可能是 JSON（{code,msg}）也可能是纯文本（minio_proxy 的 对象不存在: ...），
      // 先读文本再尝试解析，保证透出真实原因而不是泛化的“下载失败”
      const errorText = await response.text().catch(() => '');
      let errorMsg = '';
      try {
        errorMsg = JSON.parse(errorText)?.msg || '';
      } catch {
        errorMsg = errorText;
      }
      if (response.status === 404) {
        createMessage.warning(errorMsg || '该模型没有可下载的文件');
        return;
      }
      throw new Error(errorMsg || '下载失败: ' + response.statusText);
    }

    // 获取文件 blob
    const blob = await response.blob();

    // 文件名优先用响应头，其次按「模型名_版本.后缀」兜底
    const ext = getModelFormatMeta(format)?.ext || '';
    const fallbackName = `${record.name}_${record.version || '1.0.0'}${ext}`;
    const fileName = parseDownloadFileName(response.headers.get('Content-Disposition') || '', fallbackName);

    // 创建下载链接
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = fileName;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);

    createMessage.success('模型下载成功');
  } catch (error) {
    console.error('下载模型失败:', error);
    const message = error instanceof Error ? error.message : String(error || '未知错误');
    createMessage.error('下载模型失败: ' + message);
  }
};
</script>

<style lang="less" scoped>
.model-list-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 0;
}

.model-list-card-wrap {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 0;
  overflow: hidden;
}

.model-name-link {
  color: #266cfb;
  cursor: pointer;

  &:hover {
    color: #4d8afb;
  }
}

.family-size-tag {
  margin-left: 6px;
  cursor: pointer;
}
</style>
