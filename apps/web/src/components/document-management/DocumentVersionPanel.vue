<script setup lang="ts">
import { h } from 'vue'
import { NButton, NDataTable, NDescriptions, NDescriptionsItem, NSpace, type DataTableColumns } from 'naive-ui'

import type { DocumentVersion } from '../../api/types'
import type { DocumentManagementRow } from './types'

const props = defineProps<{
  row: DocumentManagementRow
  formatBytes: (bytes?: number) => string
  formatDateTime: (value: string) => string
}>()

const emit = defineEmits<{
  viewVersion: [filename: string]
  downloadVersion: [versionId: string]
  setCurrentVersion: [versionId: string]
}>()

const versionColumns: DataTableColumns<DocumentVersion> = [
  { title: '版本 ID', key: 'id', minWidth: 150 },
  { title: '版本号', key: 'version_number', width: 90, render: (row) => `v${row.version_number}` },
  { title: '文件名称', key: 'original_filename', minWidth: 180 },
  {
    title: '文件大小',
    key: 'file_size_bytes',
    width: 100,
    render: (row) => props.formatBytes(row.file_size_bytes),
  },
  {
    title: '是否当前版本',
    key: 'current',
    width: 110,
    render: (row) => row.id === props.row.detail?.latest_version?.id ? '是' : '否',
  },
  {
    title: '创建时间',
    key: 'created_at',
    minWidth: 150,
    render: (row) => props.formatDateTime(row.created_at),
  },
  {
    title: '操作',
    key: 'actions',
    width: 230,
    render(row) {
      return h(NSpace, { size: 6 }, () => [
        h(NButton, { size: 'small', tertiary: true, onClick: () => emit('viewVersion', row.original_filename) }, () => '查看版本'),
        h(NButton, { size: 'small', tertiary: true, onClick: () => emit('downloadVersion', row.id) }, () => '下载版本'),
        h(
          NButton,
          {
            size: 'small',
            tertiary: true,
            disabled: row.id === props.row.detail?.latest_version?.id,
            onClick: () => emit('setCurrentVersion', row.id),
          },
          () => '设为当前',
        ),
      ])
    },
  },
]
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

    <div class="drawer-section-heading">
      <h3>版本列表</h3>
      <p>下载会返回对应原始文件；设为当前版本会复制该版本为最新版本。</p>
    </div>
    <NDataTable
      :columns="versionColumns"
      :data="row.detail?.versions ?? []"
      :pagination="false"
      :scroll-x="900"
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
