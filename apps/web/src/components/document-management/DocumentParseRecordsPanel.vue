<script setup lang="ts">
import { h } from 'vue'
import { NButton, NDataTable, NDescriptions, NDescriptionsItem, NTag, type DataTableColumns } from 'naive-ui'

import type { Artifact, ParseJob } from '../../api/types'
import type { Tone } from '../../utils/display'
import type { DocumentManagementRow, ParseDisplayStatus } from './types'

const props = defineProps<{
  row: DocumentManagementRow
  formatBytes: (bytes?: number) => string
  formatDateTime: (value: string) => string
  formatDuration: (start: string, end: string, active: boolean) => string
  parseStatusLabel: (status: ParseDisplayStatus) => string
  parseStatusTone: (status: ParseDisplayStatus) => Tone
}>()

const emit = defineEmits<{
  parseAction: [job: ParseJob]
  downloadArtifact: [artifactId: string]
}>()

const parseColumns: DataTableColumns<ParseJob> = [
  { title: '解析任务 ID', key: 'id', minWidth: 150 },
  {
    title: '解析状态',
    key: 'status',
    width: 110,
    render(row) {
      const status = toParseDisplayStatusFromJob(row.status)
      return renderToneTag(props.parseStatusLabel(status), props.parseStatusTone(status))
    },
  },
  { title: '开始时间', key: 'created_at', minWidth: 150, render: (row) => props.formatDateTime(row.created_at) },
  { title: '结束时间', key: 'updated_at', minWidth: 150, render: (row) => row.status === 'parsing' ? '-' : props.formatDateTime(row.updated_at) },
  { title: '耗时', key: 'duration', width: 90, render: (row) => props.formatDuration(row.created_at, row.updated_at, row.status === 'parsing') },
  { title: '错误信息', key: 'error_message', minWidth: 220, ellipsis: { tooltip: true }, render: (row) => row.error_message ?? '-' },
  {
    title: '操作',
    key: 'actions',
    width: 130,
    render(row) {
      return h(NButton, { size: 'small', tertiary: true, onClick: () => emit('parseAction', row) }, () =>
        row.status === 'fail' ? '查看错误' : '重新解析',
      )
    },
  },
]

const artifactColumns: DataTableColumns<Artifact> = [
  { title: '产物 ID', key: 'id', minWidth: 150, ellipsis: { tooltip: true } },
  { title: '产物类型', key: 'artifact_kind', width: 110 },
  { title: '产物名称', key: 'filename', minWidth: 180, ellipsis: { tooltip: true } },
  { title: '文件大小', key: 'file_size_bytes', width: 100, render: (row) => props.formatBytes(row.file_size_bytes) },
  { title: '创建时间', key: 'created_at', minWidth: 150, render: (row) => props.formatDateTime(row.created_at) },
  {
    title: '操作',
    key: 'actions',
    width: 110,
    render(row) {
      return h(NButton, { size: 'small', tertiary: true, onClick: () => emit('downloadArtifact', row.id) }, () => '下载产物')
    },
  },
]

function toParseDisplayStatusFromJob(status: string): ParseDisplayStatus {
  const map: Record<string, ParseDisplayStatus> = {
    uploaded: 'uploaded',
    parsing: 'parsing',
    cancel: 'fail',
    done: 'done',
    fail: 'fail',
  }
  return map[status] ?? 'uploaded'
}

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

    <div class="drawer-section-heading">
      <h3>最近解析任务状态</h3>
      <p>{{ parseStatusLabel(row.parseStatus) }}。</p>
    </div>
    <NDataTable
      :columns="parseColumns"
      :data="row.parseJobs"
      :pagination="false"
      :scroll-x="980"
    />
    <div class="drawer-section-heading">
      <h3>解析产物列表</h3>
      <p v-if="row.artifacts.length === 0">parse_artifacts 为空，暂无解析产物。</p>
    </div>
    <NDataTable
      :columns="artifactColumns"
      :data="row.artifacts"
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
