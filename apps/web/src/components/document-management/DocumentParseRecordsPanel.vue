<script setup lang="ts">
import { computed, h, ref } from 'vue'
import { NButton, NDataTable, NDescriptions, NDescriptionsItem, NSelect, NTag, type DataTableColumns } from 'naive-ui'

import type { Artifact, ParseJob, ParseRoutingOverride, QualityLevel } from '../../api/types'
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
  routingOverride: [override: ParseRoutingOverride]
}>()

const routingMode = ref<'auto' | 'document_type' | 'profile' | 'parser_profile'>('auto')
const documentType = ref<'generic' | 'job_guide'>('generic')
const profile = ref<'generic' | 'job-guide'>('generic')
const parserId = ref<'docx' | 'markdown' | 'text'>('docx')
const latestRouting = computed(() => props.row.parseJobs[0]?.routing_snapshot ?? null)
const latestQuality = computed(() => props.row.parseJobs[0]?.quality_report ?? null)
const latestError = computed(() => props.row.parseJobs[0]?.pipeline_error ?? null)

const routingModeOptions = [
  { label: '自动识别', value: 'auto' },
  { label: '覆盖文档类型', value: 'document_type' },
  { label: '覆盖 Profile', value: 'profile' },
  { label: '指定 Parser + Profile', value: 'parser_profile' },
]
const documentTypeOptions = [
  { label: '通用文档', value: 'generic' },
  { label: '作业指导书', value: 'job_guide' },
]
const profileOptions = [
  { label: 'generic', value: 'generic' },
  { label: 'job-guide', value: 'job-guide' },
]
const parserOptions = [
  { label: 'docx', value: 'docx' },
  { label: 'markdown', value: 'markdown' },
  { label: 'text', value: 'text' },
]

const qualityLabels: Record<QualityLevel, string> = {
  ok: '正常',
  warning: '警告',
  degraded: '降级',
  failed: '不可用',
}

const userActionLabels: Record<string, string> = {
  none: '无需操作',
  reupload_file: '重新上传文件',
  change_profile: '更换 Profile 后重试',
  reduce_file_size: '缩小文件后重试',
  check_file_encoding: '检查文件编码',
  contact_admin: '联系管理员',
  retry_later: '稍后重试',
}

function userActionLabel(action: string): string {
  return userActionLabels[action] ?? '联系管理员'
}

function submitRoutingOverride() {
  const override: ParseRoutingOverride = {}
  if (routingMode.value === 'document_type') {
    override.document_type = documentType.value
  } else if (routingMode.value === 'profile') {
    override.profile = profile.value
  } else if (routingMode.value === 'parser_profile') {
    override.parser_id = parserId.value
    override.profile = profile.value
  }
  emit('routingOverride', override)
}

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
  {
    title: '质量',
    key: 'quality',
    width: 90,
    render(row) {
      const level = row.quality_report?.quality_level
      if (!level) return '-'
      const tone: Tone = level === 'ok' ? 'success' : level === 'warning' ? 'warning' : 'error'
      return renderToneTag(qualityLabels[level], tone)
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

    <NDescriptions v-if="latestQuality" label-placement="left" :column="2" bordered size="small">
      <NDescriptionsItem label="解析质量">
        {{ qualityLabels[latestQuality.quality_level] }}
      </NDescriptionsItem>
      <NDescriptionsItem label="Checker 版本">{{ latestQuality.checker_version }}</NDescriptionsItem>
      <NDescriptionsItem label="内容指标">
        {{ latestQuality.metrics.block_count }} 块 / {{ latestQuality.metrics.text_character_count }} 字符
      </NDescriptionsItem>
      <NDescriptionsItem label="质量提示">
        {{ [...latestQuality.warnings, ...latestQuality.failed_checks].join('、') || '无' }}
      </NDescriptionsItem>
    </NDescriptions>

    <NDescriptions v-if="latestError" label-placement="left" :column="2" bordered size="small">
      <NDescriptionsItem label="失败阶段">{{ latestError.stage }}</NDescriptionsItem>
      <NDescriptionsItem label="可重试">{{ latestError.retryable ? '是' : '否' }}</NDescriptionsItem>
      <NDescriptionsItem label="建议操作">{{ userActionLabel(latestError.user_action) }}</NDescriptionsItem>
      <NDescriptionsItem label="错误代码">{{ latestError.code }}</NDescriptionsItem>
    </NDescriptions>

    <NDescriptions v-if="latestRouting" label-placement="left" :column="2" bordered size="small">
      <NDescriptionsItem label="物理格式">{{ latestRouting.format }}</NDescriptionsItem>
      <NDescriptionsItem label="自动分类">
        {{ latestRouting.classification_result.document_type }}
        ({{ latestRouting.classification_result.source }})
      </NDescriptionsItem>
      <NDescriptionsItem label="Parser/Profile">
        {{ latestRouting.routing_decision.parser_id }} / {{ latestRouting.routing_decision.profile }}
      </NDescriptionsItem>
      <NDescriptionsItem label="路由来源/覆盖">
        {{ latestRouting.routing_decision.source }} /
        {{ latestRouting.routing_decision.override_mode }}
      </NDescriptionsItem>
    </NDescriptions>

    <div class="routing-controls">
      <NSelect v-model:value="routingMode" :options="routingModeOptions" />
      <NSelect
        v-if="routingMode === 'document_type'"
        v-model:value="documentType"
        :options="documentTypeOptions"
      />
      <NSelect
        v-if="routingMode === 'profile' || routingMode === 'parser_profile'"
        v-model:value="profile"
        :options="profileOptions"
      />
      <NSelect
        v-if="routingMode === 'parser_profile'"
        v-model:value="parserId"
        :options="parserOptions"
      />
      <NButton type="primary" @click="submitRoutingOverride">按所选路由重新解析</NButton>
    </div>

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

.routing-controls {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 10px;
  align-items: center;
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
