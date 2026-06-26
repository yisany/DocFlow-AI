<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { NButton, NCard } from 'naive-ui'
import { useRoute, useRouter } from 'vue-router'

import {
  createIndexingRecord,
  DocFlowApiError,
  getDocument,
  listDocuments,
  listIndexingRecords,
  retryIndexingRecord,
} from '../api/client'
import type { DocumentDetail, DocumentListItem, IndexingRecord } from '../api/types'
import ErrorNotice from '../components/common/ErrorNotice.vue'
import IndexingDetailDrawer from '../components/publishing/IndexingDetailDrawer.vue'
import IndexingRecordList from '../components/publishing/IndexingRecordList.vue'
import IndexingStatusCard from '../components/publishing/IndexingStatusCard.vue'
import PublishableDocumentList from '../components/publishing/PublishableDocumentList.vue'
import {
  documentDisplayStatus,
  documentStatusLabel,
  documentStatusTone,
  indexingStatusLabel,
  indexingStatusTone,
  isIndexingActive,
} from '../utils/display'

const route = useRoute()
const router = useRouter()

const documents = ref<DocumentListItem[]>([])
const selectedDocument = ref<DocumentDetail | null>(null)
const indexingRecords = ref<IndexingRecord[]>([])
const indexingRecordsByVersionId = ref<Record<string, IndexingRecord[]>>({})
const selectedIndexingRecord = ref<IndexingRecord | null>(null)
const isLoadingDocuments = ref(false)
const isLoadingIndexing = ref(false)
const isSubmittingIndexing = ref(false)
const errorMessage = ref('')
const noticeMessage = ref('')
const indexingPollTimer = ref<number | null>(null)
const indexingPollAttempts = ref(0)

const selectedVersion = computed(() => selectedDocument.value?.latest_version ?? null)
const currentIndexingRecord = computed(
  () =>
    indexingRecords.value.find((record) => record.is_current && record.status !== 'cancel') ??
    indexingRecords.value[indexingRecords.value.length - 1] ??
    null,
)
const allIndexingRecords = computed(() => Object.values(indexingRecordsByVersionId.value).flat())

const publishingMetrics = computed(() => {
  const publishable = documents.value.filter((document) => {
    const record = currentIndexingRecordForDocument(document)
    return document.status === 'parsed' && record?.status !== 'done' && !isIndexingActive(record?.status)
  }).length
  const indexed = documents.value.filter(
    (document) => currentIndexingRecordForDocument(document)?.status === 'done',
  ).length
  const failedDocuments = documents.value.filter((document) => isDocumentFailed(document.status)).length
  const failedRecords = allIndexingRecords.value.filter((record) => record.status === 'fail').length
  const running = allIndexingRecords.value.filter((record) => isIndexingActive(record.status)).length
  const failed = Math.max(failedDocuments, failedRecords)
  return [
    {
      label: '可发布',
      value: String(publishable),
      detail: '已解析完成，可提交知识库入库。',
      tone: 'info' as const,
    },
    {
      label: '入库中',
      value: String(running),
      detail: '当前选中文档正在等待外部索引完成。',
      tone: 'warning' as const,
    },
    {
      label: '已发布',
      value: String(indexed),
      detail: '已可进入知识库问答工作区。',
      tone: 'success' as const,
    },
    {
      label: '失败任务',
      value: String(failed),
      detail: failed > 0 ? '优先重试失败记录或回到文档工作台排查。' : '当前没有失败任务。',
      tone: failed > 0 ? ('error' as const) : ('success' as const),
    },
  ]
})

const publishableDocuments = computed(() =>
  documents.value
    .filter((document) =>
      ['uploaded', 'upload_fail', 'parsed', 'parse_fail', 'processing', 'completed', 'process_fail'].includes(
        document.status,
      ),
    )
    .slice(0, 8)
    .map((document) => {
      const record = currentIndexingRecordForDocument(document)
      const isIndexed = record?.status === 'done'
      const isIndexing = isIndexingActive(record?.status)
      const displayStatus = documentDisplayStatus(document, isIndexed)
      return {
        id: document.id,
        title: document.title,
        subtitle: document.latest_version?.original_filename ?? '无版本信息',
        statusLabel: documentStatusLabel(displayStatus),
        statusTone: documentStatusTone(displayStatus),
        actionLabel: document.status === 'parsed' && !isIndexed && !isIndexing ? '提交入库' : '查看工作台',
        canPublish: document.status === 'parsed' && !isIndexed && !isIndexing,
        artifactReady: document.status === 'parsed' || isIndexed || isIndexing,
      }
    }),
)

onMounted(() => {
  void refreshDocuments(route.query.documentId?.toString())
})

onBeforeUnmount(stopIndexingPolling)

async function refreshDocuments(selectId?: string) {
  isLoadingDocuments.value = true
  try {
    const page = await listDocuments(1, 50)
    documents.value = page.items
    await loadDocumentIndexingRecords(page.items)
    const nextId = selectId ?? selectedDocument.value?.id ?? page.items[0]?.id
    if (nextId !== undefined) {
      await selectDocument(nextId)
    } else {
      selectedDocument.value = null
      indexingRecords.value = []
      indexingRecordsByVersionId.value = {}
      selectedIndexingRecord.value = null
    }
  } catch (error) {
    showError(error)
  } finally {
    isLoadingDocuments.value = false
  }
}

async function selectDocument(documentId: string) {
  stopIndexingPolling()
  try {
    selectedDocument.value = await getDocument(documentId)
    selectedIndexingRecord.value = null
    await loadIndexingRecords()
  } catch (error) {
    showError(error)
  }
}

async function loadIndexingRecords(silent = false) {
  const versionId = selectedVersion.value?.id
  if (versionId === undefined) {
    indexingRecords.value = []
    return
  }
  if (!silent) {
    isLoadingIndexing.value = true
  }
  try {
    const records = await listIndexingRecords(versionId)
    indexingRecords.value = records
    indexingRecordsByVersionId.value = {
      ...indexingRecordsByVersionId.value,
      [versionId]: records,
    }
    selectedIndexingRecord.value = null
  } catch (error) {
    showError(error)
  } finally {
    isLoadingIndexing.value = false
  }
}

async function startIndexingForDocument(documentId: string) {
  await selectDocument(documentId)
  await startIndexing()
}

async function startIndexing() {
  const versionId = selectedVersion.value?.id
  if (versionId === undefined) {
    return
  }
  clearMessages()
  isSubmittingIndexing.value = true
  try {
    const record = await createIndexingRecord(versionId)
    upsertIndexingRecord(record)
    noticeMessage.value = '入库任务已提交'
    if (isIndexingActive(record.status)) {
      startIndexingPolling()
    }
  } catch (error) {
    showError(error)
  } finally {
    isSubmittingIndexing.value = false
  }
}

async function retryIndexingRecordFromList(recordId: string) {
  clearMessages()
  isSubmittingIndexing.value = true
  try {
    const next = await retryIndexingRecord(recordId)
    upsertIndexingRecord(next)
    selectedIndexingRecord.value = next
    noticeMessage.value = '入库重试已提交'
    startIndexingPolling()
  } catch (error) {
    showError(error)
  } finally {
    isSubmittingIndexing.value = false
  }
}

function startIndexingPolling() {
  stopIndexingPolling()
  indexingPollAttempts.value = 0
  indexingPollTimer.value = window.setInterval(() => {
    void pollIndexingRecords()
  }, 2500)
}

function stopIndexingPolling() {
  if (indexingPollTimer.value !== null) {
    window.clearInterval(indexingPollTimer.value)
    indexingPollTimer.value = null
  }
}

async function pollIndexingRecords() {
  indexingPollAttempts.value += 1
  await loadIndexingRecords(true)
  const status = currentIndexingRecord.value?.status
  if (status === 'done') {
    noticeMessage.value = '知识库入库完成'
    stopIndexingPolling()
  }
  if (status === 'fail') {
    errorMessage.value = currentIndexingRecord.value?.error_message ?? '入库失败'
    stopIndexingPolling()
  }
  if (indexingPollAttempts.value >= 120) {
    stopIndexingPolling()
  }
}

function upsertIndexingRecord(record: IndexingRecord) {
  const index = indexingRecords.value.findIndex((item) => item.id === record.id)
  if (index >= 0) {
    indexingRecords.value.splice(index, 1, record)
  } else {
    indexingRecords.value.push(record)
  }
  indexingRecordsByVersionId.value = {
    ...indexingRecordsByVersionId.value,
    [record.document_version_id]: upsertRecord(
      indexingRecordsByVersionId.value[record.document_version_id] ?? [],
      record,
    ),
  }
}

async function loadDocumentIndexingRecords(items: DocumentListItem[]) {
  const entries = await Promise.all(
    items.map(async (document) => {
      const versionId = document.latest_version?.id
      if (versionId === undefined) {
        return null
      }
      const records = await listIndexingRecords(versionId)
      return [versionId, records] as const
    }),
  )
  indexingRecordsByVersionId.value = Object.fromEntries(
    entries.filter((entry): entry is readonly [string, IndexingRecord[]] => entry !== null),
  )
}

function currentIndexingRecordForDocument(document: DocumentListItem | DocumentDetail) {
  const versionId = document.latest_version?.id
  if (versionId === undefined) {
    return undefined
  }
  return currentIndexingRecordFromRecords(indexingRecordsByVersionId.value[versionId] ?? [])
}

function currentIndexingRecordFromRecords(records: IndexingRecord[]) {
  return (
    records.find((record) => record.is_current && record.status !== 'cancel') ??
    records[records.length - 1]
  )
}

function upsertRecord(records: IndexingRecord[], record: IndexingRecord) {
  const next = [...records]
  const index = next.findIndex((item) => item.id === record.id)
  if (index >= 0) {
    next.splice(index, 1, record)
    return next
  }
  next.push(record)
  return next
}

function openIndexingRecordDetail(recordId: string) {
  selectedIndexingRecord.value = indexingRecords.value.find((record) => record.id === recordId) ?? null
}

function closeIndexingRecordDetail() {
  selectedIndexingRecord.value = null
}

function openWorkbench(documentId: string) {
  void router.push({ name: 'documents', query: { documentId } })
}

function openChat() {
  void router.push({ name: 'chat' })
}

function isDocumentFailed(status: string) {
  return status === 'upload_fail' || status === 'parse_fail' || status === 'process_fail'
}

function showError(error: unknown) {
  if (error instanceof DocFlowApiError) {
    errorMessage.value = error.message
    return
  }
  errorMessage.value = '操作失败，请稍后重试'
}

function clearMessages() {
  errorMessage.value = ''
  noticeMessage.value = ''
}
</script>

<template>
  <section class="publishing-center">
    <ErrorNotice
      v-if="errorMessage"
      :message="errorMessage"
      retry-label="刷新状态"
      @retry="refreshDocuments()"
    />
    <p v-if="errorMessage" class="visually-hidden" role="alert">{{ errorMessage }}</p>
    <p v-if="noticeMessage" class="message success" role="status">{{ noticeMessage }}</p>

    <div class="publishing-metrics">
      <IndexingStatusCard
        v-for="metric in publishingMetrics"
        :key="metric.label"
        :label="metric.label"
        :value="metric.value"
        :detail="metric.detail"
        :tone="metric.tone"
      />
    </div>

    <div class="publishing-columns">
      <PublishableDocumentList
        :documents="publishableDocuments"
        @select="selectDocument"
        @submit="startIndexingForDocument"
        @open-workbench="openWorkbench"
      />
      <NCard class="publishing-detail-card" :bordered="false">
        <div class="card-hd">
          <div>
            <h2>任务详情</h2>
            <p>用于解释远端状态、错误信息和更新时间。</p>
          </div>
          <NButton tertiary type="primary" :loading="isLoadingIndexing" @click="loadIndexingRecords()">
            同步状态
          </NButton>
        </div>

        <div v-if="currentIndexingRecord" class="indexing-drawer">
          <dl class="kv-grid">
            <div><dt>知识库标识</dt><dd>{{ currentIndexingRecord.ragflow_dataset_id }}</dd></div>
            <div><dt>远端文档 ID</dt><dd>{{ currentIndexingRecord.ragflow_document_id ?? '-' }}</dd></div>
            <div><dt>外部状态</dt><dd>{{ currentIndexingRecord.external_status ?? '-' }}</dd></div>
            <div><dt>当前状态</dt><dd>{{ indexingStatusLabel(currentIndexingRecord.status) }}</dd></div>
            <div><dt>错误信息</dt><dd>{{ currentIndexingRecord.error_message ?? '-' }}</dd></div>
            <div><dt>更新时间</dt><dd>{{ currentIndexingRecord.updated_at }}</dd></div>
          </dl>
        </div>
        <div v-else class="publishing-notice">选择文档或提交入库后，这里会显示当前任务详情。</div>
        <div class="publishing-notice">
          当外部状态滞后时，优先提供“同步状态”；当入库失败时，展示失败原因并提供“重试入库”。
        </div>
      </NCard>
    </div>

    <IndexingRecordList
      :records="indexingRecords"
      :is-loading="isLoadingIndexing || isSubmittingIndexing || isLoadingDocuments"
      :get-status-label="indexingStatusLabel"
      :get-status-tone="indexingStatusTone"
      @retry="retryIndexingRecordFromList"
      @sync="loadIndexingRecords"
      @open-detail="openIndexingRecordDetail"
      @open-chat="openChat"
    />

    <IndexingDetailDrawer
      :visible="selectedIndexingRecord !== null"
      :record="selectedIndexingRecord"
      :get-status-label="indexingStatusLabel"
      @close="closeIndexingRecordDetail"
    />
  </section>
</template>

<style scoped>
.publishing-center {
  display: grid;
  gap: 18px;
}

.publishing-metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 18px;
}

.publishing-columns {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(360px, 0.82fr);
  gap: 18px;
}

.publishing-detail-card {
  min-width: 0;
}

.card-hd {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  margin-bottom: 16px;
}

.card-hd p {
  margin: 6px 0 0;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.5;
}

.indexing-drawer {
  padding: 14px;
  background: #fbfcff;
  border: 1px solid var(--line);
  border-radius: var(--radius);
}

.kv-grid {
  display: grid;
  grid-template-columns: 110px minmax(0, 1fr);
  gap: 8px 12px;
  margin: 0;
  font-size: 13px;
}

.kv-grid div {
  display: contents;
}

.kv-grid dt {
  color: var(--muted);
}

.kv-grid dd {
  margin: 0;
  min-width: 0;
  overflow-wrap: anywhere;
  font-weight: 700;
}

.publishing-notice {
  margin-top: 14px;
  padding: 12px 14px;
  color: #8a5800;
  background: #fff8ea;
  border: 1px solid #ffe2a8;
  border-radius: 14px;
  font-size: 13px;
  line-height: 1.6;
}

@media (max-width: 980px) {
  .publishing-metrics,
  .publishing-columns {
    grid-template-columns: 1fr;
  }
}
</style>
