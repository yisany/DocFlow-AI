<script setup lang="ts">
import { h } from 'vue'
import { NButton, NDataTable, NDescriptions, NDescriptionsItem, NSpace, NTag, type DataTableColumns } from 'naive-ui'

import type { IndexingRecord } from '../../api/types'
import { indexingStatusLabel, indexingStatusTone, type Tone } from '../../utils/display'
import type { DocumentManagementRow } from './types'

const props = defineProps<{
  row: DocumentManagementRow
  latestRecord: IndexingRecord | undefined
  formatDateTime: (value: string) => string
  indexingStatusDisplayLabel: (status: string) => string
}>()

const emit = defineEmits<{
  syncIndexing: [recordId: string]
  retryIndexing: [recordId: string]
}>()

const indexingColumns: DataTableColumns<IndexingRecord> = [
  { title: '入库记录 ID', key: 'id', minWidth: 150, ellipsis: { tooltip: true } },
  { title: '知识库 ID', key: 'ragflow_dataset_id', minWidth: 130, ellipsis: { tooltip: true } },
  { title: '远端文档 ID', key: 'ragflow_document_id', minWidth: 130, render: (row) => row.ragflow_document_id ?? '-' },
  { title: '外部状态', key: 'external_status', width: 110, render: (row) => row.external_status ?? '-' },
  {
    title: '当前状态',
    key: 'status',
    width: 110,
    render(row) {
      return renderToneTag(indexingStatusLabel(row.status), indexingStatusTone(row.status))
    },
  },
  { title: '错误信息', key: 'error_message', minWidth: 180, ellipsis: { tooltip: true }, render: (row) => row.error_message ?? '-' },
  { title: '创建时间', key: 'created_at', minWidth: 150, render: (row) => props.formatDateTime(row.created_at) },
  { title: '更新时间', key: 'updated_at', minWidth: 150, render: (row) => props.formatDateTime(row.updated_at) },
  {
    title: '操作',
    key: 'actions',
    width: 150,
    fixed: 'right',
    render(row) {
      return h(NSpace, { size: 6, wrap: false }, () => [
        h(NButton, { size: 'small', tertiary: true, onClick: () => emit('syncIndexing', row.id) }, () => '同步状态'),
        h(NButton, { size: 'small', tertiary: true, disabled: row.status !== 'fail', onClick: () => emit('retryIndexing', row.id) }, () => '重试'),
      ])
    },
  },
]

function renderToneTag(label: string, tone: Tone) {
  const typeMap = {
    neutral: 'default',
    info: 'info',
    success: 'success',
    warning: 'warning',
    error: 'error',
  } as const
  return h(NTag, { type: typeMap[tone], bordered: false, size: 'small' }, () => label)
}
</script>

<template>
  <div class="drawer-stack">
    <NDescriptions label-placement="left" :column="1" bordered size="small">
      <NDescriptionsItem label="当前文档 ID">{{ row.id }}</NDescriptionsItem>
      <NDescriptionsItem label="当前文档名称">{{ row.title }}</NDescriptionsItem>
      <NDescriptionsItem label="当前版本号">
        v{{ row.detail?.latest_version?.version_number ?? row.document.latest_version?.version_number ?? '-' }}
      </NDescriptionsItem>
    </NDescriptions>

    <NDescriptions label-placement="left" :column="1" bordered size="small">
      <NDescriptionsItem label="知识库标识">
        {{ latestRecord?.ragflow_dataset_id ?? '暂无入库记录' }}
      </NDescriptionsItem>
      <NDescriptionsItem label="远端文档 ID">
        {{ latestRecord?.ragflow_document_id ?? '-' }}
      </NDescriptionsItem>
      <NDescriptionsItem label="外部状态">
        {{ latestRecord?.external_status ?? '-' }}
      </NDescriptionsItem>
      <NDescriptionsItem label="当前入库状态">
        {{ indexingStatusDisplayLabel(row.indexingStatus) }}
      </NDescriptionsItem>
      <NDescriptionsItem label="错误信息">
        {{ latestRecord?.error_message ?? '-' }}
      </NDescriptionsItem>
      <NDescriptionsItem label="更新时间">
        {{ latestRecord?.updated_at ? formatDateTime(latestRecord.updated_at) : '-' }}
      </NDescriptionsItem>
    </NDescriptions>
    <div class="drawer-section-heading">
      <h3>入库记录列表</h3>
      <p v-if="row.indexingRecords.length === 0">暂无入库记录。</p>
      <p v-else-if="row.indexingStatus === 'done'">入库完成，该文档可用于问答。</p>
    </div>
    <NDataTable
      :columns="indexingColumns"
      :data="row.indexingRecords"
      :pagination="false"
      :scroll-x="1200"
    />
  </div>
</template>

<style scoped>
.drawer-stack {
  display: grid;
  gap: 16px;
}

.drawer-section-heading {
  display: grid;
  gap: 6px;
}

.drawer-section-heading h3 {
  margin: 0;
  font-size: 15px;
}

.drawer-section-heading p {
  margin: 0;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.6;
}
</style>
