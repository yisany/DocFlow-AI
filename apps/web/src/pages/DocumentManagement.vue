<script setup lang="ts">
import { computed, h, onMounted, ref } from 'vue'
import {
  NButton,
  NDataTable,
  NSpace,
  NTag,
  useMessage,
  type DataTableColumns,
  type DataTableRowKey,
  type UploadCustomRequestOptions,
} from 'naive-ui'

import {
  artifactDownloadUrl,
  createIndexingRecord,
  createParseJob,
  deleteDocument,
  DocFlowApiError,
  documentVersionDownloadUrl,
  getDocument,
  listArtifacts,
  listDocumentParseJobs,
  listDocuments,
  listIndexingRecords,
  oneClickDocumentWorkflow,
  retryIndexingRecord,
  setCurrentDocumentVersion,
  syncIndexingRecord,
  uploadDocument,
} from '../api/client'
import type {
  DocumentListItem,
  DocumentStatus,
  IndexingRecord,
  ParseJob,
  ParseRoutingOverride,
} from '../api/types'
import {
  formatBytes,
  indexingStatusLabel,
  indexingStatusTone,
  type Tone,
} from '../utils/display'
import DocumentIndexingStatusPanel from '../components/document-management/DocumentIndexingStatusPanel.vue'
import DocumentParseRecordsPanel from '../components/document-management/DocumentParseRecordsPanel.vue'
import DocumentVersionPanel from '../components/document-management/DocumentVersionPanel.vue'
import type {
  DocumentLifecycleStatus,
  DocumentManagementRow,
  DrawerType,
  ParseDisplayStatus,
} from '../components/document-management/types'

const message = useMessage()

const rows = ref<DocumentManagementRow[]>([])
const checkedRowKeys = ref<DataTableRowKey[]>([])
const isLoading = ref(false)
const isUploading = ref(false)
const isOneClickUploading = ref(false)
const isParsingSelected = ref(false)
const isIndexingSelected = ref(false)
const isDeletingSelected = ref(false)
const query = ref('')
const parseStatusFilter = ref<string | null>(null)
const indexingStatusFilter = ref<string | null>(null)
const drawerType = ref<DrawerType>('versions')
const drawerRow = ref<DocumentManagementRow | null>(null)
const isDrawerVisible = ref(false)
const isDrawerLoading = ref(false)
const errorMessage = ref('')

const parseStatusOptions = [
  { label: '全部解析状态', value: 'all' },
  { label: '未解析', value: 'uploaded' },
  { label: '解析中', value: 'parsing' },
  { label: '解析完成', value: 'done' },
  { label: '解析失败', value: 'fail' },
]

const indexingStatusOptions = [
  { label: '全部入库状态', value: 'all' },
  { label: '未入库', value: 'none' },
  { label: '待入库', value: 'unstart' },
  { label: '入库中', value: 'running' },
  { label: '入库完成', value: 'done' },
  { label: '入库失败', value: 'fail' },
]

const filteredRows = computed(() => {
  const keyword = query.value.trim().toLowerCase()
  return rows.value.filter((row) => {
    const matchesKeyword =
      keyword === '' ||
      row.id.toLowerCase().includes(keyword) ||
      row.title.toLowerCase().includes(keyword) ||
      (row.detail?.latest_version?.original_filename ?? row.document.latest_version?.original_filename ?? '').toLowerCase().includes(keyword)
    const matchesParse =
      parseStatusFilter.value === null ||
      parseStatusFilter.value === 'all' ||
      row.parseStatus === parseStatusFilter.value
    const matchesIndexing =
      indexingStatusFilter.value === null ||
      indexingStatusFilter.value === 'all' ||
      row.indexingStatus === indexingStatusFilter.value
    return matchesKeyword && matchesParse && matchesIndexing
  })
})

const selectedRows = computed(() =>
  rows.value.filter((row) => checkedRowKeys.value.includes(row.id)),
)

const selectedDeleteItems = computed(() =>
  selectedRows.value.map((row) => ({
    id: row.id,
    title: row.title,
    filename: row.detail?.latest_version?.original_filename ?? row.document.latest_version?.original_filename ?? '暂无版本文件',
  })),
)

function documentTableRowProps(row: DocumentManagementRow) {
  const selected = checkedRowKeys.value.includes(row.id)
  return {
    class: selected ? 'document-row-clickable document-row-selected' : 'document-row-clickable',
    onClick: (event: MouseEvent) => {
      if (isInteractiveTableTarget(event.target)) {
        return
      }
      toggleDocumentRowSelection(row.id)
    },
  }
}

function toggleDocumentRowSelection(rowKey: DataTableRowKey) {
  if (checkedRowKeys.value.includes(rowKey)) {
    checkedRowKeys.value = checkedRowKeys.value.filter((key) => key !== rowKey)
    return
  }
  checkedRowKeys.value = [...checkedRowKeys.value, rowKey]
}

function isInteractiveTableTarget(target: EventTarget | null) {
  if (!(target instanceof Element)) {
    return false
  }
  return target.closest('button, a, input, textarea, select, [role="button"], .n-checkbox, .n-button') !== null
}

const drawerTitle = computed(() => {
  const titles: Record<DrawerType, string> = {
    versions: '版本管理',
    parse: '解析记录',
    indexing: '入库状态',
  }
  return titles[drawerType.value]
})

const latestIndexingRecord = computed(() =>
  currentIndexingRecord(drawerRow.value?.indexingRecords ?? []),
)

const columns: DataTableColumns<DocumentManagementRow> = [
  { type: 'selection', fixed: 'left' },
  {
    title: '文档 ID',
    key: 'id',
    width: 180,
    render(row) {
      return h('span', { class: 'doc-id' }, row.id)
    },
  },
  {
    title: '文档名称',
    key: 'title',
    minWidth: 240,
    ellipsis: { tooltip: true },
    render(row) {
      return h('div', { class: 'doc-name-cell' }, [
        h('strong', row.detail?.latest_version?.original_filename ?? row.document.latest_version?.original_filename ?? row.title),
      ])
    },
  },
  {
    title: '文档状态',
    key: 'documentStatus',
    width: 110,
    render(row) {
      return renderToneTag(documentLifecycleStatusLabel(row.documentStatus), documentLifecycleStatusTone(row.documentStatus))
    },
  },
  {
    title: '解析状态',
    key: 'parseStatus',
    width: 120,
    render(row) {
      return renderToneTag(parseStatusLabel(row.parseStatus), parseStatusTone(row.parseStatus))
    },
  },
  {
    title: '入库状态',
    key: 'indexingStatus',
    width: 120,
    render(row) {
      return renderToneTag(indexingStatusDisplayLabel(row.indexingStatus), indexingStatusTone(row.indexingStatus))
    },
  },
  {
    title: '创建时间',
    key: 'createdAt',
    width: 170,
    render(row) {
      return formatDateTime(row.createdAt)
    },
  },
  {
    title: '操作',
    key: 'actions',
    width: 260,
    fixed: 'right',
    render(row) {
      return h(NSpace, { size: 6, wrap: false }, () => [
        h(NButton, { size: 'small', tertiary: true, onClick: () => openDrawer('versions', row) }, () => '版本管理'),
        h(NButton, { size: 'small', tertiary: true, type: row.parseStatus === 'fail' ? 'error' : 'default', onClick: () => openDrawer('parse', row) }, () => '解析记录'),
        h(NButton, { size: 'small', tertiary: true, type: row.indexingStatus === 'fail' ? 'error' : 'default', onClick: () => openDrawer('indexing', row) }, () => '入库状态'),
      ])
    },
  },
]

onMounted(refreshDocuments)

async function refreshDocuments() {
  isLoading.value = true
  errorMessage.value = ''
  try {
    const page = await listDocuments(1, 50)
    rows.value = page.items.map(toManagementRow)
  } catch (error) {
    showError(error)
  } finally {
    isLoading.value = false
  }
}

function toManagementRow(document: DocumentListItem): DocumentManagementRow {
  return {
    id: document.id,
    title: document.title,
    createdAt: document.created_at,
    documentStatus: toDocumentLifecycleStatus(document.status),
    parseStatus: toParseDisplayStatus(document.status),
    indexingStatus: toIndexingDisplayStatus(document.status),
    document,
    detail: null,
    parseJobs: [],
    artifacts: [],
    indexingRecords: [],
  }
}

async function handleUploadRequest(options: UploadCustomRequestOptions) {
  if (isUploading.value) {
    options.onError()
    return
  }
  const file = options.file.file
  if (file === null || file === undefined) {
    options.onError()
    return
  }
  if (!isSupportedDocumentFile(file.name)) {
    message.error('请选择 DOCX、Markdown 或 TXT 文件')
    options.onError()
    return
  }
  isUploading.value = true
  try {
    await uploadDocument(file, (progress) => {
      options.onProgress({ percent: progress.percent })
    })
    options.onFinish()
    message.success('上传完成')
    await refreshDocuments()
  } catch (error) {
    options.onError()
    showError(error)
  } finally {
    isUploading.value = false
  }
}

async function handleOneClickUploadRequest(options: UploadCustomRequestOptions) {
  if (isOneClickUploading.value) {
    options.onError()
    return
  }
  const file = options.file.file
  if (file === null || file === undefined) {
    options.onError()
    return
  }
  if (!isSupportedDocumentFile(file.name)) {
    message.error('请选择 DOCX、Markdown 或 TXT 文件')
    options.onError()
    return
  }
  isOneClickUploading.value = true
  try {
    const result = await oneClickDocumentWorkflow(file, (progress) => {
      options.onProgress({ percent: progress.percent })
    })
    options.onFinish()
    message.success('已完成上传并提交解析任务')
    message.info(`一键操作已进入“上传 → 解析”阶段，解析任务：${result.parse_job.id}；解析完成后可继续入库。`)
    await refreshDocuments()
  } catch (error) {
    options.onError()
    showError(error)
  } finally {
    isOneClickUploading.value = false
  }
}

async function parseSelectedDocuments() {
  if (isParsingSelected.value) {
    return
  }
  const selected = requireSelection('请先选择需要解析的文档')
  if (selected.length === 0) {
    return
  }
  const invalid = selected.filter((row) => !canParse(row))
  if (invalid.length > 0) {
    message.error(`以下文档不满足解析条件：${invalid.map((row) => row.title).join('、')}`)
    return
  }
  isParsingSelected.value = true
  try {
    await Promise.all(selected.map((row) => createParseJob(row.id)))
    message.success('解析任务已提交')
    await refreshDocuments()
  } catch (error) {
    showError(error)
  } finally {
    isParsingSelected.value = false
  }
}

async function indexSelectedDocuments() {
  if (isIndexingSelected.value) {
    return
  }
  const selected = requireSelection('请先选择需要入库的文档')
  if (selected.length === 0) {
    return
  }
  const invalid = selected.filter((row) => !canIndex(row))
  if (invalid.length > 0) {
    message.error(`仅解析完成且未入库中的文档可入库：${invalid.map((row) => row.title).join('、')}`)
    return
  }
  isIndexingSelected.value = true
  try {
    await Promise.all(
      selected.map((row) => createIndexingRecord(latestVersionId(row) ?? '')),
    )
    message.success('入库任务已提交')
    await refreshDocuments()
  } catch (error) {
    showError(error)
  } finally {
    isIndexingSelected.value = false
  }
}

async function deleteSelectedDocuments() {
  if (isDeletingSelected.value) {
    return
  }
  const selected = requireSelection('请先选择需要删除的文档')
  if (selected.length === 0) {
    return
  }
  isDeletingSelected.value = true
  try {
    await Promise.all(selected.map((row) => deleteDocument(row.id)))
    const selectedIds = new Set(selected.map((row) => row.id))
    rows.value = rows.value.filter((row) => !selectedIds.has(row.id))
    checkedRowKeys.value = checkedRowKeys.value.filter((key) => !selectedIds.has(String(key)))
    message.success('文档已删除')
  } catch (error) {
    showError(error)
  } finally {
    isDeletingSelected.value = false
  }
}

function requireSelection(tip: string) {
  if (selectedRows.value.length === 0) {
    message.warning(tip)
    return []
  }
  return selectedRows.value
}

function canParse(row: DocumentManagementRow) {
  return row.parseStatus === 'uploaded' || row.parseStatus === 'fail'
}

function canIndex(row: DocumentManagementRow) {
  const versionId = latestVersionId(row)
  return versionId !== undefined && row.parseStatus === 'done' && row.indexingStatus !== 'done' && row.indexingStatus !== 'running'
}

async function openDrawer(type: DrawerType, row: DocumentManagementRow) {
  drawerType.value = type
  drawerRow.value = row
  isDrawerVisible.value = true
  isDrawerLoading.value = true
  errorMessage.value = ''
  try {
    if (type === 'versions') {
      await loadDocumentDetail(row)
    } else if (type === 'parse') {
      await loadParseRecords(row)
    } else {
      await loadIndexingRecords(row)
    }
  } catch (error) {
    showError(error)
  } finally {
    isDrawerLoading.value = false
  }
}

function closeDrawer() {
  isDrawerVisible.value = false
}

async function setCurrentVersion(versionId: string) {
  try {
    await setCurrentDocumentVersion(versionId)
    message.success('当前版本已更新')
    if (drawerRow.value !== null) {
      await loadDocumentDetail(drawerRow.value)
    } else {
      await refreshDocuments()
    }
  } catch (error) {
    showError(error)
  }
}

function downloadVersion(versionId: string) {
  window.location.href = documentVersionDownloadUrl(versionId)
}

function downloadArtifact(artifactId: string) {
  window.location.href = artifactDownloadUrl(artifactId)
}

async function syncIndexing(recordId: string) {
  try {
    await syncIndexingRecord(recordId)
    message.success('同步状态任务已提交')
    if (drawerRow.value !== null) {
      await loadIndexingRecords(drawerRow.value)
    } else {
      await refreshDocuments()
    }
  } catch (error) {
    showError(error)
  }
}

async function retryIndexing(recordId: string) {
  try {
    await retryIndexingRecord(recordId)
    message.success('入库重试已提交')
    if (drawerRow.value !== null) {
      await loadIndexingRecords(drawerRow.value)
    } else {
      await refreshDocuments()
    }
  } catch (error) {
    showError(error)
  }
}

async function handleParseAction(job: ParseJob) {
  if (job.status === 'fail') {
    message.error(job.error_message ?? '解析失败')
    return
  }
  const row = drawerRow.value
  if (row === null) {
    return
  }
  try {
    await createParseJob(row.id)
    message.success('解析任务已提交')
    await loadParseRecords(row)
  } catch (error) {
    showError(error)
  }
}

function isSupportedDocumentFile(filename: string) {
  return /\.(docx|md|markdown|txt)$/i.test(filename)
}

async function handleRoutingOverride(override: ParseRoutingOverride) {
  const row = drawerRow.value
  if (row === null) {
    return
  }
  try {
    await createParseJob(row.id, override)
    message.success('解析任务已按所选路由提交')
    await loadParseRecords(row)
  } catch (error) {
    showError(error)
  }
}

async function loadDocumentDetail(row: DocumentManagementRow) {
  const detail = await getDocument(row.id)
  row.detail = detail
  row.document = {
    ...row.document,
    status: detail.status,
    latest_version: detail.latest_version,
    updated_at: detail.updated_at,
  }
  row.title = detail.title
  row.documentStatus = toDocumentLifecycleStatus(detail.status)
  row.parseStatus = toParseDisplayStatus(detail.status)
  if (row.indexingRecords.length === 0) {
    row.indexingStatus = toIndexingDisplayStatus(detail.status)
  }
}

async function loadParseRecords(row: DocumentManagementRow) {
  const [parseJobs, artifacts] = await Promise.all([
    listDocumentParseJobs(row.id),
    listArtifacts(row.id),
  ])
  row.parseJobs = parseJobs
  row.artifacts = artifacts
  const latestParseJob = parseJobs[0]
  row.parseStatus = latestParseJob === undefined
    ? toParseDisplayStatus(row.document.status)
    : toParseDisplayStatusFromJob(latestParseJob.status)
}

async function loadIndexingRecords(row: DocumentManagementRow) {
  const versionId = latestVersionId(row)
  if (versionId === undefined) {
    row.indexingRecords = []
    row.indexingStatus = toIndexingDisplayStatus(row.document.status)
    return
  }
  const records = await listIndexingRecords(versionId)
  const record = currentIndexingRecord(records)
  row.indexingRecords = records
  row.indexingStatus = record?.status ?? toIndexingDisplayStatus(row.document.status)
}

function latestVersionId(row: DocumentManagementRow) {
  return row.detail?.latest_version?.id ?? row.document.latest_version?.id
}

function showError(error: unknown) {
  const text = error instanceof DocFlowApiError ? error.message : '操作失败，请稍后重试'
  errorMessage.value = text
  message.error(text)
}

function currentIndexingRecord(records: IndexingRecord[]) {
  return records.find((record) => record.is_current && record.status !== 'cancel') ?? records[records.length - 1]
}

function toDocumentLifecycleStatus(status: DocumentStatus): DocumentLifecycleStatus {
  if (status === 'upload_fail' || status === 'parse_fail' || status === 'process_fail') {
    return 'error'
  }
  return 'active'
}

function toParseDisplayStatus(status: DocumentStatus): ParseDisplayStatus {
  const map: Partial<Record<DocumentStatus, ParseDisplayStatus>> = {
    uploaded: 'uploaded',
    upload_fail: 'uploaded',
    parsing: 'parsing',
    parsed: 'done',
    parse_fail: 'fail',
    processing: 'done',
    completed: 'done',
    process_fail: 'done',
  }
  return map[status] ?? 'uploaded'
}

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

function toIndexingDisplayStatus(status: DocumentStatus) {
  const map: Partial<Record<DocumentStatus, string>> = {
    processing: 'running',
    completed: 'done',
    process_fail: 'fail',
  }
  if (status === 'parsed') {
    return 'unstart'
  }
  return map[status] ?? 'none'
}

function documentLifecycleStatusLabel(status: DocumentLifecycleStatus) {
  const labels: Record<DocumentLifecycleStatus, string> = {
    active: '有效',
    deleted: '已删除',
    disabled: '禁用',
    error: '异常',
  }
  return labels[status]
}

function documentLifecycleStatusTone(status: DocumentLifecycleStatus): Tone {
  const tones: Record<DocumentLifecycleStatus, Tone> = {
    active: 'success',
    deleted: 'neutral',
    disabled: 'warning',
    error: 'error',
  }
  return tones[status]
}

function parseStatusLabel(status: ParseDisplayStatus) {
  const labels: Record<ParseDisplayStatus, string> = {
    uploaded: '未解析',
    parsing: '解析中',
    done: '解析完成',
    fail: '解析失败',
  }
  return labels[status]
}

function parseStatusTone(status: ParseDisplayStatus): Tone {
  const tones: Record<ParseDisplayStatus, Tone> = {
    uploaded: 'warning',
    parsing: 'info',
    done: 'success',
    fail: 'error',
  }
  return tones[status]
}

function indexingStatusDisplayLabel(status: string) {
  if (status === 'none') {
    return '未入库'
  }
  return indexingStatusLabel(status)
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

function formatDateTime(value: string) {
  if (value.trim() === '') {
    return '-'
  }
  return value.replace('T', ' ').slice(0, 16)
}

function formatDuration(start: string, end: string, active: boolean) {
  if (active) {
    return '进行中'
  }
  const startMs = Date.parse(start)
  const endMs = Date.parse(end)
  if (Number.isNaN(startMs) || Number.isNaN(endMs) || endMs < startMs) {
    return '-'
  }
  return `${Math.max(1, Math.round((endMs - startMs) / 1000))}s`
}
</script>

<template>
  <section class="document-management">
    <NCard :bordered="false" class="document-table-card">
      <div class="table-toolbar">
        <div class="toolbar-left">
          <NInput v-model:value="query" clearable placeholder="搜索文档 ID 或名称" />
          <NSelect
            v-model:value="parseStatusFilter"
            clearable
            :options="parseStatusOptions"
            placeholder="解析状态"
          />
          <NSelect
            v-model:value="indexingStatusFilter"
            clearable
            :options="indexingStatusOptions"
            placeholder="入库状态"
          />
        </div>
        <NSpace class="toolbar-actions">
          <NUpload
            accept=".docx,.md,.markdown,.txt"
            :show-file-list="false"
            :custom-request="handleUploadRequest"
            :disabled="isUploading"
          >
            <NButton type="primary" :loading="isUploading" :disabled="isUploading">上传文件</NButton>
          </NUpload>
          <NButton
            secondary
            type="primary"
            :loading="isParsingSelected"
            :disabled="isParsingSelected"
            @click="parseSelectedDocuments"
          >
            解析文件
          </NButton>
          <NButton
            secondary
            type="primary"
            :loading="isIndexingSelected"
            :disabled="isIndexingSelected"
            @click="indexSelectedDocuments"
          >
            入库文件
          </NButton>
          <NPopconfirm
            positive-text="确认删除"
            negative-text="取消"
            :positive-button-props="{ type: 'error', loading: isDeletingSelected, disabled: isDeletingSelected }"
            @positive-click="deleteSelectedDocuments"
          >
            <template #trigger>
              <NButton
                secondary
                type="error"
                :loading="isDeletingSelected"
                :disabled="isDeletingSelected"
              >
                删除文件
              </NButton>
            </template>
            <div class="delete-confirm">
              <strong>确认删除以下 {{ selectedDeleteItems.length }} 个文档？</strong>
              <p>删除后将移除文档记录及其版本、解析记录和入库记录。</p>
              <ul v-if="selectedDeleteItems.length > 0">
                <li v-for="item in selectedDeleteItems" :key="item.id">
                  <span class="doc-id">{{ item.id }}</span>
                  <span>{{ item.title }}</span>
                  <small>{{ item.filename }}</small>
                </li>
              </ul>
              <p v-else>请先勾选需要删除的文档。</p>
            </div>
          </NPopconfirm>
          <NUpload
            accept=".docx,.md,.markdown,.txt"
            :show-file-list="false"
            :custom-request="handleOneClickUploadRequest"
            :disabled="isOneClickUploading"
          >
            <NButton
              tertiary
              type="primary"
              :loading="isOneClickUploading"
              :disabled="isOneClickUploading"
            >
              一键操作
            </NButton>
          </NUpload>
        </NSpace>
      </div>

      <p v-if="errorMessage" class="management-error" role="alert">{{ errorMessage }}</p>

      <NSpin :show="isLoading">
        <NDataTable
          v-model:checked-row-keys="checkedRowKeys"
          :columns="columns"
          :data="filteredRows"
          :row-props="documentTableRowProps"
          :row-key="(row) => row.id"
          :scroll-x="1320"
          max-height="560"
          :pagination="{ pageSize: 10 }"
        >
          <template #empty>
            <NEmpty description="暂无文档">
              <template #extra>
                <span>上传 DOCX 后即可统一管理解析与入库状态。</span>
              </template>
            </NEmpty>
          </template>
        </NDataTable>
      </NSpin>
    </NCard>

    <NDrawer :show="isDrawerVisible" width="85%" placement="right" @update:show="closeDrawer">
      <NDrawerContent :title="drawerTitle" closable>
        <NSpin :show="isDrawerLoading">
          <DocumentVersionPanel
            v-if="drawerRow && drawerType === 'versions'"
            :row="drawerRow"
            :format-bytes="formatBytes"
            :format-date-time="formatDateTime"
            @view-version="(filename) => message.info(`版本文件：${filename}`)"
            @download-version="downloadVersion"
            @set-current-version="setCurrentVersion"
          />
          <DocumentParseRecordsPanel
            v-else-if="drawerRow && drawerType === 'parse'"
            :row="drawerRow"
            :format-bytes="formatBytes"
            :format-date-time="formatDateTime"
            :format-duration="formatDuration"
            :parse-status-label="parseStatusLabel"
            :parse-status-tone="parseStatusTone"
            @parse-action="handleParseAction"
            @routing-override="handleRoutingOverride"
            @download-artifact="downloadArtifact"
          />
          <DocumentIndexingStatusPanel
            v-else-if="drawerRow"
            :row="drawerRow"
            :latest-record="latestIndexingRecord"
            :format-date-time="formatDateTime"
            :indexing-status-display-label="indexingStatusDisplayLabel"
            @sync-indexing="syncIndexing"
            @retry-indexing="retryIndexing"
          />
        </NSpin>
      </NDrawerContent>
    </NDrawer>
  </section>
</template>

<style scoped>
.document-management {
  display: grid;
  gap: 18px;
}

.management-metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 18px;
}

.metric-card :deep(.n-card__content) {
  display: grid;
  gap: 8px;
}

.metric-card span {
  color: var(--muted);
  font-size: 13px;
}

.metric-card strong {
  font-size: 30px;
  line-height: 1;
}

.document-table-card,
.metric-card {
  min-width: 0;
}

.document-table-card :deep(.document-row-clickable) {
  cursor: pointer;
}

.document-table-card :deep(.document-row-selected td) {
  background: #f4f8ff;
}

.table-toolbar {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
  margin-bottom: 14px;
}

.toolbar-left {
  display: grid;
  grid-template-columns: minmax(220px, 1fr) 150px 150px;
  gap: 8px;
  min-width: 0;
}

.toolbar-actions {
  flex-wrap: wrap;
  justify-content: flex-end;
}

.delete-confirm {
  display: grid;
  gap: 8px;
  max-width: 420px;
}

.delete-confirm p {
  margin: 0;
  color: var(--muted);
  font-size: 13px;
}

.delete-confirm ul {
  display: grid;
  gap: 8px;
  max-height: 220px;
  padding: 0;
  margin: 0;
  overflow: auto;
  list-style: none;
}

.delete-confirm li {
  display: grid;
  gap: 3px;
  min-width: 0;
  padding: 8px;
  background: #fbfcff;
  border: 1px solid var(--line-soft);
  border-radius: 8px;
}

.delete-confirm li span,
.delete-confirm li small {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.delete-confirm li small {
  color: var(--muted);
  font-size: 12px;
}

.batch-bar {
  margin-bottom: 14px;
  padding: 10px 12px;
  color: #167744;
  background: #f7fcf9;
  border: 1px solid #b8e6ca;
  border-radius: 12px;
  font-size: 13px;
}

.management-error {
  margin: 0 0 14px;
  padding: 12px 14px;
  color: var(--red);
  background: var(--red-soft);
  border: 1px solid #ffd8df;
  border-radius: 12px;
  font-size: 13px;
}

.doc-id {
  color: #4e5969;
  font-family: ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
}

.doc-name-cell {
  display: grid;
  gap: 4px;
  min-width: 0;
}

.doc-name-cell strong,
.doc-name-cell small {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.doc-name-cell small {
  color: var(--muted);
  font-size: 12px;
}

@media (max-width: 980px) {
  .management-metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .table-toolbar {
    align-items: stretch;
    flex-direction: column;
  }

  .toolbar-left {
    grid-template-columns: 1fr;
  }

  .toolbar-actions {
    justify-content: flex-start;
  }
}

@media (max-width: 640px) {
  .management-metrics {
    grid-template-columns: 1fr;
  }
}
</style>
