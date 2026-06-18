<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

import {
  artifactDownloadUrl,
  createIndexingRecord,
  createParseJob,
  DocFlowApiError,
  fetchArtifactText,
  getDocument,
  getParseJob,
  listIndexingRecords,
  listArtifacts,
  listDocuments,
  retryIndexingRecord,
  retryParseJob,
  uploadDocument,
} from './api/client'
import type { Artifact, DocumentDetail, DocumentListItem, IndexingRecord, ParseJob } from './api/types'
import { useParseJobPolling } from './composables/useParseJobPolling'

const documents = ref<DocumentListItem[]>([])
const selectedDocument = ref<DocumentDetail | null>(null)
const currentJob = ref<ParseJob | null>(null)
const indexingRecords = ref<IndexingRecord[]>([])
const artifacts = ref<Artifact[]>([])
const markdownPreview = ref('')
const fileInput = ref<HTMLInputElement | null>(null)

const isLoadingDocuments = ref(false)
const isUploading = ref(false)
const isDragActive = ref(false)
const isLoadingArtifacts = ref(false)
const isLoadingIndexing = ref(false)
const isSubmittingIndexing = ref(false)
const uploadProgress = ref<number | null>(null)
const errorMessage = ref('')
const noticeMessage = ref('')
const indexingPollTimer = ref<number | null>(null)
const indexingPollAttempts = ref(0)

const { isPolling, startPolling, stopPolling } = useParseJobPolling(
  getParseJob,
  handlePolledJob,
  showError,
)

const markdownArtifact = computed(() =>
  artifacts.value.find((artifact) => artifact.artifact_kind === 'markdown'),
)
const downloadableArtifacts = computed(() =>
  artifacts.value.filter((artifact) => artifact.artifact_kind !== 'markdown'),
)
const selectedVersion = computed(() => selectedDocument.value?.latest_version ?? null)
const currentIndexingRecord = computed(
  () =>
    indexingRecords.value.find((record) => record.is_current && record.status !== 'superseded') ??
    indexingRecords.value[indexingRecords.value.length - 1] ??
    null,
)
const canStartParse = computed(
  () => selectedDocument.value !== null && currentJob.value?.status !== 'parsing' && !isPolling.value,
)
const canRetry = computed(() => currentJob.value?.status === 'failed')
const canStartIndexing = computed(
  () =>
    selectedVersion.value !== null &&
    selectedDocument.value?.status === 'parsed' &&
    !isSubmittingIndexing.value &&
    !isIndexingActive(currentIndexingRecord.value?.status),
)
const canRetryIndexing = computed(
  () =>
    currentIndexingRecord.value?.status === 'failed' &&
    !isSubmittingIndexing.value &&
    !isIndexingPolling(),
)
const selectedDocumentDisplayStatus = computed(() =>
  documentDisplayStatus(selectedDocument.value),
)

onMounted(() => {
  void refreshDocuments()
})

onBeforeUnmount(() => {
  stopIndexingPolling()
})

async function refreshDocuments(selectId?: string) {
  isLoadingDocuments.value = true
  try {
    const page = await listDocuments(1, 50)
    documents.value = page.items
    const nextId = selectId ?? selectedDocument.value?.id ?? page.items[0]?.id
    if (nextId !== undefined) {
      await selectDocument(nextId)
    } else {
      selectedDocument.value = null
      artifacts.value = []
      indexingRecords.value = []
      markdownPreview.value = ''
    }
  } catch (error) {
    showError(error)
  } finally {
    isLoadingDocuments.value = false
  }
}

async function selectDocument(documentId: string) {
  stopPolling()
  stopIndexingPolling()
  try {
    selectedDocument.value = await getDocument(documentId)
    currentJob.value = null
    await loadArtifacts(documentId)
    await loadIndexingRecords()
  } catch (error) {
    showError(error)
  }
}

function openFilePicker() {
  fileInput.value?.click()
}

async function handleFileInput(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (file !== undefined) {
    await handleUpload(file)
  }
}

async function handleDrop(event: DragEvent) {
  isDragActive.value = false
  const file = event.dataTransfer?.files[0]
  if (file !== undefined) {
    await handleUpload(file)
  }
}

async function handleUpload(file: File) {
  clearMessages()
  if (!file.name.toLowerCase().endsWith('.docx')) {
    errorMessage.value = '请选择 DOCX 文件'
    return
  }
  isUploading.value = true
  uploadProgress.value = 0
  try {
    const document = await uploadDocument(file, (progress) => {
      uploadProgress.value = progress.percent
    })
    noticeMessage.value = '上传完成'
    await refreshDocuments(document.id)
  } catch (error) {
    showError(error)
  } finally {
    isUploading.value = false
    uploadProgress.value = null
  }
}

async function startParse() {
  if (selectedDocument.value === null) {
    return
  }
  clearMessages()
  try {
    const job = await createParseJob(selectedDocument.value.id)
    currentJob.value = job
    startPolling(job.id)
  } catch (error) {
    showError(error)
  }
}

async function retryCurrentJob() {
  if (currentJob.value === null) {
    return
  }
  clearMessages()
  try {
    const job = await retryParseJob(currentJob.value.id)
    currentJob.value = job
    startPolling(job.id)
  } catch (error) {
    showError(error)
  }
}

async function handlePolledJob(job: ParseJob) {
  currentJob.value = job
  if (job.status === 'parsed' && selectedDocument.value !== null) {
    noticeMessage.value = '解析完成'
    await refreshDocuments(selectedDocument.value.id)
    await loadArtifacts(selectedDocument.value.id)
    await loadIndexingRecords()
  }
  if (job.status === 'failed') {
    errorMessage.value = job.error_message ?? '解析失败'
  }
}

async function loadArtifacts(documentId: string) {
  isLoadingArtifacts.value = true
  markdownPreview.value = ''
  artifacts.value = []
  try {
    artifacts.value = await listArtifacts(documentId)
    const preview = artifacts.value.find((artifact) => artifact.artifact_kind === 'markdown')
    if (preview !== undefined) {
      markdownPreview.value = await fetchArtifactText(preview.id)
    }
  } catch (error) {
    if (error instanceof DocFlowApiError && error.code === 'document_not_found') {
      showError(error)
    }
  } finally {
    isLoadingArtifacts.value = false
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
    indexingRecords.value = await listIndexingRecords(versionId)
  } catch (error) {
    showError(error)
  } finally {
    isLoadingIndexing.value = false
  }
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

async function retryCurrentIndexing() {
  const recordId = currentIndexingRecord.value?.id
  if (recordId === undefined) {
    return
  }
  clearMessages()
  isSubmittingIndexing.value = true
  try {
    const record = await retryIndexingRecord(recordId)
    upsertIndexingRecord(record)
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
  if (status === 'ready') {
    noticeMessage.value = '知识库入库完成'
    stopIndexingPolling()
  }
  if (status === 'failed') {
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
    return
  }
  indexingRecords.value.push(record)
}

function isIndexingPolling() {
  return indexingPollTimer.value !== null
}

function isIndexingActive(status?: string) {
  return status === 'pending' || status === 'submitting' || status === 'parsing' || status === 'indexing'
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

function formatBytes(bytes?: number) {
  if (bytes === undefined) {
    return '0 KB'
  }
  if (bytes < 1024 * 1024) {
    return `${Math.max(1, Math.round(bytes / 1024))} KB`
  }
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

function statusLabel(status?: string) {
  const labels: Record<string, string> = {
    uploaded: '已上传',
    parsing: '解析中',
    parsed: '已解析',
    indexed: '已入库',
    failed: '失败',
  }
  return labels[status ?? ''] ?? '待处理'
}

function documentDisplayStatus(document?: DocumentListItem | DocumentDetail | null) {
  if (document === undefined || document === null) {
    return undefined
  }
  if (
    document.id === selectedDocument.value?.id &&
    currentIndexingRecord.value?.status === 'ready'
  ) {
    return 'indexed'
  }
  return document.status
}

function indexingStatusLabel(status?: string) {
  const labels: Record<string, string> = {
    pending: '待提交',
    submitting: '提交中',
    parsing: '解析中',
    indexing: '索引中',
    ready: '已入库',
    failed: '入库失败',
    superseded: '已替换',
  }
  return labels[status ?? ''] ?? '未入库'
}
</script>

<template>
  <div class="shell">
    <aside class="sidebar">
      <a class="brand" href="#documents" aria-label="DocFlow AI 首页">
        <span class="brand-mark">D</span>
        <span>DocFlow AI</span>
      </a>

      <nav class="nav" aria-label="主导航">
        <a class="nav-item active" href="#documents">文档工作台</a>
        <a class="nav-item" href="#artifacts">解析产物</a>
        <a class="nav-item" href="#indexing">知识库入库</a>
        <a class="nav-item" href="#status">任务状态</a>
      </nav>

      <div class="sidebar-foot">
        <span class="service-dot"></span>
        API /api
      </div>
    </aside>

    <main class="workspace" id="documents">
      <header class="topbar">
        <div>
          <p class="eyebrow">DOCUMENT OPERATIONS</p>
          <h1>文档工作台</h1>
        </div>
        <button class="primary-action" type="button" @click="openFilePicker" :disabled="isUploading">
          上传 DOCX
        </button>
      </header>

      <section
        class="upload-zone"
        :class="{ dragging: isDragActive }"
        aria-label="上传文档"
        @dragover.prevent="isDragActive = true"
        @dragleave.prevent="isDragActive = false"
        @drop.prevent="handleDrop"
      >
        <input
          ref="fileInput"
          class="visually-hidden"
          type="file"
          accept=".docx"
          @change="handleFileInput"
        />
        <div class="upload-copy">
          <span class="step-number">01</span>
          <div>
            <h2>上传 DOCX 并创建文档记录</h2>
            <p>选择或拖入 DOCX 文件，上传后可创建后台解析任务并查看产物。</p>
          </div>
        </div>
        <div class="upload-actions">
          <span v-if="uploadProgress !== null" class="upload-progress">{{ uploadProgress }}%</span>
          <button class="secondary-action" type="button" @click="openFilePicker" :disabled="isUploading">
            选择文件
          </button>
        </div>
      </section>

      <p v-if="errorMessage" class="message error" role="alert">{{ errorMessage }}</p>
      <p v-if="noticeMessage" class="message success" role="status">{{ noticeMessage }}</p>

      <section class="workspace-grid">
        <div class="document-list" aria-label="文档列表">
          <div class="section-heading compact">
            <div>
              <p class="eyebrow">DOCUMENTS</p>
              <h2>文档列表</h2>
            </div>
            <button class="text-action" type="button" @click="refreshDocuments()" :disabled="isLoadingDocuments">
              刷新
            </button>
          </div>

          <p v-if="isLoadingDocuments" class="empty-state">正在加载文档...</p>
          <p v-else-if="documents.length === 0" class="empty-state">暂无文档，先上传一个 DOCX。</p>
          <button
            v-for="document in documents"
            v-else
            :key="document.id"
            class="document-row"
            :class="{ selected: document.id === selectedDocument?.id }"
            type="button"
            @click="selectDocument(document.id)"
          >
            <span>
              <strong>{{ document.title }}</strong>
              <small>{{ document.latest_version?.original_filename ?? '无版本' }}</small>
            </span>
            <em>{{ statusLabel(documentDisplayStatus(document)) }}</em>
          </button>
        </div>

        <section class="detail-panel" aria-label="文档详情">
          <div class="section-heading compact">
            <div>
              <p class="eyebrow">SELECTED DOCUMENT</p>
              <h2>{{ selectedDocument?.title ?? '未选择文档' }}</h2>
            </div>
            <span class="job-id">{{ statusLabel(selectedDocumentDisplayStatus) }}</span>
          </div>

          <div v-if="selectedDocument" class="detail-body">
            <dl class="metadata">
              <div>
                <dt>文件名</dt>
                <dd>{{ selectedVersion?.original_filename }}</dd>
              </div>
              <div>
                <dt>大小</dt>
                <dd>{{ formatBytes(selectedVersion?.file_size_bytes) }}</dd>
              </div>
              <div>
                <dt>版本</dt>
                <dd>v{{ selectedVersion?.version_number }}</dd>
              </div>
            </dl>

            <div class="job-panel" id="status">
              <div>
                <p class="eyebrow">PARSE JOB</p>
                <strong>{{ currentJob ? statusLabel(currentJob.status) : '尚未创建任务' }}</strong>
                <span v-if="currentJob">进度 {{ currentJob.progress_percent }}%</span>
              </div>
              <div class="job-actions">
                <button
                  class="primary-action"
                  type="button"
                  @click="startParse"
                  :disabled="!canStartParse"
                >
                  开始解析
                </button>
                <button
                  class="secondary-action"
                  type="button"
                  @click="retryCurrentJob"
                  :disabled="!canRetry"
                >
                  重试
                </button>
              </div>
            </div>

            <div class="job-panel indexing-panel" id="indexing">
              <div>
                <p class="eyebrow">RAGFLOW INDEXING</p>
                <strong>{{ indexingStatusLabel(currentIndexingRecord?.status) }}</strong>
                <span v-if="currentIndexingRecord">
                  知识库 {{ currentIndexingRecord.ragflow_dataset_id }} · 重试
                  {{ currentIndexingRecord.retry_count }} 次
                </span>
                <span v-else>{{ isLoadingIndexing ? '正在加载入库状态' : '当前版本尚未提交入库' }}</span>
                <small v-if="currentIndexingRecord?.external_status" class="status-note">
                  远端状态 {{ currentIndexingRecord.external_status }}
                </small>
                <small v-if="currentIndexingRecord?.error_message" class="status-note error-text">
                  {{ currentIndexingRecord.error_message }}
                </small>
              </div>
              <div class="job-actions">
                <button
                  class="primary-action"
                  type="button"
                  @click="startIndexing"
                  :disabled="!canStartIndexing"
                >
                  提交入库
                </button>
                <button
                  class="secondary-action"
                  type="button"
                  @click="retryCurrentIndexing"
                  :disabled="!canRetryIndexing"
                >
                  重试入库
                </button>
              </div>
            </div>
          </div>
          <p v-else class="empty-state">从左侧选择文档查看详情。</p>
        </section>
      </section>

      <section class="artifacts" id="artifacts" aria-label="解析产物">
        <div class="section-heading">
          <div>
            <p class="eyebrow">ARTIFACTS</p>
            <h2>预览与下载</h2>
          </div>
          <span class="job-id">{{ artifacts.length }} 项</span>
        </div>

        <p v-if="isLoadingArtifacts" class="empty-state">正在加载产物...</p>
        <p v-else-if="artifacts.length === 0" class="empty-state">解析完成后会显示 Markdown 和下载项。</p>
        <div v-else class="artifact-layout">
          <article class="markdown-preview">
            <div class="preview-heading">
              <strong>{{ markdownArtifact?.filename ?? 'Markdown 预览' }}</strong>
              <a
                v-if="markdownArtifact"
                class="text-action"
                :href="artifactDownloadUrl(markdownArtifact.id)"
                target="_blank"
                rel="noreferrer"
              >
                打开
              </a>
            </div>
            <pre>{{ markdownPreview || '暂无 Markdown 内容' }}</pre>
          </article>

          <div class="download-list">
            <a
              v-for="artifact in downloadableArtifacts"
              :key="artifact.id"
              class="download-row"
              :href="artifactDownloadUrl(artifact.id)"
            >
              <span>
                <strong>{{ artifact.filename }}</strong>
                <small>{{ artifact.artifact_kind }} · {{ formatBytes(artifact.file_size_bytes) }}</small>
              </span>
              <em>下载</em>
            </a>
          </div>
        </div>
      </section>

      <footer class="workspace-foot">
        <span>API · Worker · Local Storage</span>
        <span>v0.2 RAGFlow 入库闭环</span>
      </footer>
    </main>
  </div>
</template>
