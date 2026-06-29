<script setup lang="ts">
import { computed, nextTick, onMounted, watch, ref } from 'vue'
import { NCard } from 'naive-ui'
import { useRoute, useRouter } from 'vue-router'

import {
  artifactDownloadUrl,
  createParseJob,
  DocFlowApiError,
  fetchArtifactText,
  getDocument,
  getParseJob,
  listArtifacts,
  listDocuments,
  listIndexingRecords,
  retryParseJob,
  uploadDocument,
} from '../api/client'
import type { Artifact, DocumentDetail, DocumentListItem, IndexingRecord, ParseJob } from '../api/types'
import ErrorNotice from '../components/common/ErrorNotice.vue'
import DocumentDetailPanel from '../components/document/DocumentDetailPanel.vue'
import DocumentList from '../components/document/DocumentList.vue'
import MarkdownPreview from '../components/document/MarkdownPreview.vue'
import UploadPanel from '../components/document/UploadPanel.vue'
import { useParseJobPolling } from '../composables/useParseJobPolling'
import {
  documentDisplayStatus,
  documentStatusLabel,
  documentStatusTone,
  formatBytes,
} from '../utils/display'

const route = useRoute()
const router = useRouter()

const documents = ref<DocumentListItem[]>([])
const selectedDocument = ref<DocumentDetail | null>(null)
const currentJob = ref<ParseJob | null>(null)
const indexingRecords = ref<IndexingRecord[]>([])
const artifacts = ref<Artifact[]>([])
const markdownPreview = ref('')

const isLoadingDocuments = ref(false)
const isLoadingArtifacts = ref(false)
const isUploading = ref(false)
const uploadProgress = ref<number | null>(null)
const errorMessage = ref('')
const noticeMessage = ref('')

const { isPolling, startPolling, stopPolling } = useParseJobPolling(
  getParseJob,
  handlePolledJob,
  showError,
)

const selectedVersion = computed(() => selectedDocument.value?.latest_version ?? null)
const markdownArtifact = computed(() =>
  artifacts.value.find((artifact) => artifact.artifact_kind === 'markdown'),
)
const downloadableArtifacts = computed(() =>
  artifacts.value.filter((artifact) => artifact.artifact_kind !== 'markdown'),
)
const currentIndexingRecord = computed(
  () =>
    indexingRecords.value.find((record) => record.is_current && record.status !== 'cancel') ??
    indexingRecords.value[indexingRecords.value.length - 1] ??
    null,
)
const selectedDocumentDisplayStatus = computed(() =>
  documentDisplayStatus(selectedDocument.value, currentIndexingRecord.value?.status === 'done'),
)
const canStartParse = computed(
  () =>
    selectedDocument.value !== null &&
    ['uploaded', 'upload_fail', 'parse_fail'].includes(selectedDocumentDisplayStatus.value ?? '') &&
    currentJob.value?.status !== 'parsing' &&
    !isPolling.value,
)
const canRetry = computed(() => currentJob.value?.status === 'fail')

onMounted(() => {
  void refreshDocuments(route.query.documentId?.toString())
  if (route.query.upload === '1') {
    void nextTick(openFilePicker)
  }
})

watch(
  () => route.query.upload,
  (value) => {
    if (value === '1') {
      void nextTick(openFilePicker)
    }
  },
)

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
      currentJob.value = null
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
  document.getElementById('doc-upload-input')?.click()
}

async function handleFileInput(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (file !== undefined) {
    await handleUpload(file)
  }
}

async function handleUpload(file: File) {
  clearMessages()
  if (!isSupportedDocumentFile(file.name)) {
    errorMessage.value = '请选择 DOCX、Markdown 或 TXT 文件'
    return
  }
  isUploading.value = true
  uploadProgress.value = 0
  try {
    const document = await uploadDocument(file, (progress) => {
      uploadProgress.value = progress.percent
    })
    noticeMessage.value = '上传完成'
    await router.replace({ name: 'documents', query: { documentId: document.id } })
    await refreshDocuments(document.id)
  } catch (error) {
    showError(error)
  } finally {
    isUploading.value = false
    uploadProgress.value = null
  }
}

function isSupportedDocumentFile(filename: string) {
  return /\.(docx|md|markdown|txt)$/i.test(filename)
}

async function startParse() {
  if (selectedDocument.value === null || !canStartParse.value) {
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
  if (job.status === 'done' && selectedDocument.value !== null) {
    noticeMessage.value = '解析完成'
    await refreshDocuments(selectedDocument.value.id)
    await loadArtifacts(selectedDocument.value.id)
    await loadIndexingRecords()
  }
  if (job.status === 'fail') {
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
    showError(error)
  } finally {
    isLoadingArtifacts.value = false
  }
}

async function loadIndexingRecords() {
  const versionId = selectedVersion.value?.id
  if (versionId === undefined) {
    indexingRecords.value = []
    return
  }
  try {
    indexingRecords.value = await listIndexingRecords(versionId)
  } catch (error) {
    showError(error)
  }
}

function goPublishing() {
  void router.push({
    name: 'publishing',
    query: selectedDocument.value === null ? undefined : { documentId: selectedDocument.value.id },
  })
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
  <div class="document-workbench">
    <ErrorNotice
      v-if="errorMessage"
      :message="errorMessage"
      retry-label="刷新文档"
      @retry="refreshDocuments()"
    />
    <p v-if="errorMessage" class="visually-hidden" role="alert">{{ errorMessage }}</p>
    <p v-if="noticeMessage" class="message success" role="status">{{ noticeMessage }}</p>

    <section class="workspace-grid parser-grid">
      <NCard class="document-list" aria-label="文档列表" :bordered="false">
        <UploadPanel
          :is-uploading="isUploading"
          :upload-progress="uploadProgress"
          @open-picker="openFilePicker"
          @drop-file="handleUpload"
        >
          <template #input>
            <input
              id="doc-upload-input"
              class="visually-hidden"
              type="file"
              accept=".docx,.md,.markdown,.txt"
              @change="handleFileInput"
            />
          </template>
        </UploadPanel>

        <DocumentList
          class="document-list-stack"
          :documents="documents"
          :selected-document-id="selectedDocument?.id"
          :is-loading="isLoadingDocuments"
          :get-status-label="documentStatusLabel"
          :get-status-tone="documentStatusTone"
          :get-display-status="(document) => documentDisplayStatus(document)"
          @refresh="refreshDocuments()"
          @select="selectDocument"
          @upload="openFilePicker"
        />
      </NCard>

      <NCard class="detail-panel" aria-label="文档详情" :bordered="false">
        <DocumentDetailPanel
          :selected-document="selectedDocument"
          :selected-version="selectedVersion"
          :current-job="currentJob"
          :selected-document-display-status="selectedDocumentDisplayStatus"
          :can-start-parse="canStartParse"
          :can-retry="canRetry"
          :format-bytes="formatBytes"
          :get-status-label="documentStatusLabel"
          :get-status-tone="documentStatusTone"
          @start-parse="startParse"
          @retry-parse="retryCurrentJob"
          @go-publishing="goPublishing"
        />
      </NCard>
    </section>

    <NCard class="artifacts workspace-section" id="artifacts" aria-label="解析产物" :bordered="false">
      <MarkdownPreview
        :artifacts="artifacts"
        :markdown-artifact="markdownArtifact"
        :downloadable-artifacts="downloadableArtifacts"
        :markdown-preview="markdownPreview"
        :is-loading-artifacts="isLoadingArtifacts"
        :get-download-url="artifactDownloadUrl"
        :format-bytes="formatBytes"
      />
    </NCard>
  </div>
</template>

<style scoped>
.document-workbench {
  display: grid;
  gap: 18px;
}

.parser-grid :deep(.n-card__content) {
  display: grid;
  gap: 16px;
}

.document-list-stack {
  min-width: 0;
}
</style>
