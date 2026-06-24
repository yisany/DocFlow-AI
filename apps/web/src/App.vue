<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { NButton, NCard, NProgress } from 'naive-ui'

import {
  artifactDownloadUrl,
  createConversation,
  createIndexingRecord,
  createParseJob,
  DocFlowApiError,
  fetchArtifactText,
  getConversation,
  getDocument,
  getParseJob,
  listArtifacts,
  listConversations,
  listDocuments,
  listIndexingRecords,
  retryIndexingRecord,
  retryParseJob,
  streamChatAnswer,
  uploadDocument,
} from './api/client'
import EmptyState from './components/common/EmptyState.vue'
import ErrorNotice from './components/common/ErrorNotice.vue'
import LoadingBlock from './components/common/LoadingBlock.vue'
import StatusBadge from './components/common/StatusBadge.vue'
import AppProvider from './components/providers/AppProvider.vue'
import AppShell from './components/layout/AppShell.vue'
import PageHeader from './components/layout/PageHeader.vue'
import { useParseJobPolling } from './composables/useParseJobPolling'
import type { NavItem } from './components/layout/SideNav.vue'
import OverviewDashboard from './pages/OverviewDashboard.vue'
import type {
  Artifact,
  ChatCitation,
  ChatMessage,
  ChatSseEvent,
  Conversation,
  ConversationDetail,
  DocumentDetail,
  DocumentListItem,
  IndexingRecord,
  ParseJob,
} from './api/types'

type WorkspaceView = 'overview' | 'documents' | 'publishing' | 'chat'

const navItems: NavItem[] = [
  { key: 'overview', label: '工作台总览' },
  { key: 'documents', label: '文档解析' },
  { key: 'publishing', label: '知识库发布' },
  { key: 'chat', label: '知识库问答' },
]

const activeView = ref<WorkspaceView>('overview')
const documents = ref<DocumentListItem[]>([])
const selectedDocument = ref<DocumentDetail | null>(null)
const currentJob = ref<ParseJob | null>(null)
const indexingRecords = ref<IndexingRecord[]>([])
const artifacts = ref<Artifact[]>([])
const markdownPreview = ref('')
const conversations = ref<Conversation[]>([])
const selectedConversation = ref<ConversationDetail | null>(null)
const chatDraft = ref('')
const streamingMessageId = ref<string | null>(null)
const fileInput = ref<HTMLInputElement | null>(null)

const isLoadingDocuments = ref(false)
const isLoadingConversations = ref(false)
const isLoadingMessages = ref(false)
const isUploading = ref(false)
const isDragActive = ref(false)
const isLoadingArtifacts = ref(false)
const isLoadingIndexing = ref(false)
const isSubmittingIndexing = ref(false)
const isCreatingConversation = ref(false)
const isSendingQuestion = ref(false)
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

const currentViewLabel = computed(() => {
  const item = navItems.find((entry) => entry.key === activeView.value)
  return item?.label ?? '工作台'
})

const pageHeaderMeta = computed(() => {
  if (activeView.value === 'overview') {
    return {
      eyebrow: 'OVERVIEW DASHBOARD',
      title: '从一个总览页进入整条文档知识链路',
      description: '聚合文档、解析、发布和问答状态，减少用户在多个工程区块之间来回跳转。',
    }
  }
  if (activeView.value === 'documents') {
    return {
      eyebrow: 'DOCUMENT WORKBENCH',
      title: '上传、解析并预览 Markdown 产物',
      description: '围绕单个文档的上传、解析、预览与后续入库动作，保留现有接口与轮询行为。',
    }
  }
  if (activeView.value === 'publishing') {
    return {
      eyebrow: 'PUBLISHING CENTER',
      title: '查看可发布文档与入库状态',
      description: '先从统一入口查看当前文档是否可提交入库、入库是否失败，以及下一步是否可以进入问答。',
    }
  }
  return {
    eyebrow: 'KNOWLEDGE CHAT',
    title: '在统一工作区内发起知识库问答',
    description: '保留现有 SSE 问答链路，并为后续引用证据面板和会话工作台改造预留布局空间。',
  }
})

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
const canSendQuestion = computed(
  () =>
    selectedConversation.value !== null &&
    chatDraft.value.trim().length > 0 &&
    !isSendingQuestion.value,
)

const overviewMetrics = computed(() => {
  const total = documents.value.length
  const parsed = documents.value.filter((document) => document.status === 'parsed').length
  const indexed = documents.value.filter((document) => document.status === 'indexed').length
  const failed = documents.value.filter((document) => document.status === 'failed').length
  return [
    {
      label: '文档总数',
      value: String(total),
      detail: total === 0 ? '先上传一个 DOCX 建立第一条记录。' : '当前工作区可见的文档记录总数。',
      tone: 'neutral' as const,
    },
    {
      label: '已解析',
      value: String(parsed),
      detail: 'Markdown 产物可预览，可继续进入知识库发布阶段。',
      tone: 'success' as const,
    },
    {
      label: '已入库',
      value: String(indexed),
      detail: '已具备进入知识库问答的前置条件。',
      tone: 'info' as const,
    },
    {
      label: '异常任务',
      value: String(failed),
      detail: failed > 0 ? '优先处理解析或入库失败的文档。' : '当前没有失败任务。' ,
      tone: failed > 0 ? ('error' as const) : ('success' as const),
    },
  ]
})

const overviewRecentDocuments = computed(() =>
  [...documents.value]
    .sort((left, right) => Date.parse(right.updated_at) - Date.parse(left.updated_at))
    .slice(0, 5)
    .map((document) => ({
      id: document.id,
      title: document.title,
      subtitle: document.latest_version?.original_filename ?? '无版本信息',
      statusLabel: statusLabel(documentDisplayStatus(document)),
      statusTone: documentStatusTone(documentDisplayStatus(document)),
    })),
)

const overviewTodoItems = computed(() => {
  const items: Array<{
    key: string
    title: string
    detail: string
    actionLabel: string
    actionView: WorkspaceView
    tone: 'neutral' | 'info' | 'success' | 'warning' | 'error'
  }> = []

  if (documents.value.some((document) => document.status === 'uploaded')) {
    items.push({
      key: 'parse-uploaded',
      title: '待解析文档',
      detail: '存在已上传但尚未解析的 DOCX，建议先进入文档解析工作台创建任务。',
      actionLabel: '继续解析',
      actionView: 'documents',
      tone: 'info',
    })
  }

  if (documents.value.some((document) => document.status === 'parsed')) {
    items.push({
      key: 'publish-ready',
      title: '可发布文档',
      detail: '已有 Markdown 产物可以进入知识库发布中心，提交 RAGFlow 入库。',
      actionLabel: '提交入库',
      actionView: 'publishing',
      tone: 'success',
    })
  }

  if (documents.value.some((document) => document.status === 'failed')) {
    items.push({
      key: 'retry-failed',
      title: '失败任务',
      detail: '存在失败文档，需要回到文档工作台查看错误信息并重试。',
      actionLabel: '处理失败',
      actionView: 'documents',
      tone: 'error',
    })
  }

  if (documents.value.some((document) => document.status === 'indexed') || conversations.value.length > 0) {
    items.push({
      key: 'enter-chat',
      title: '知识库问答',
      detail: '已存在可问答的数据集，可以直接进入会话工作区发起提问。',
      actionLabel: '进入问答',
      actionView: 'chat',
      tone: 'neutral',
    })
  }

  return items.slice(0, 4)
})

onMounted(() => {
  void refreshDocuments()
  void refreshConversations()
})

onBeforeUnmount(() => {
  stopIndexingPolling()
})

function setActiveView(view: string) {
  activeView.value = view as WorkspaceView
}

function openUploadFromOverview() {
  activeView.value = 'documents'
  openFilePicker()
}

function openDocumentFromOverview(documentId: string) {
  activeView.value = 'documents'
  void selectDocument(documentId)
}

async function refreshConversations(selectId?: string) {
  isLoadingConversations.value = true
  try {
    const page = await listConversations(1, 50)
    conversations.value = page.items
    const nextId = selectId ?? selectedConversation.value?.id ?? page.items[0]?.id
    if (nextId !== undefined) {
      await selectConversation(nextId)
    } else {
      selectedConversation.value = null
    }
  } catch (error) {
    showError(error)
  } finally {
    isLoadingConversations.value = false
  }
}

async function startConversation() {
  clearMessages()
  isCreatingConversation.value = true
  try {
    const conversation = await createConversation('知识库问答')
    noticeMessage.value = '会话已创建'
    activeView.value = 'chat'
    await refreshConversations(conversation.id)
  } catch (error) {
    showError(error)
  } finally {
    isCreatingConversation.value = false
  }
}

async function selectConversation(conversationId: string) {
  isLoadingMessages.value = true
  try {
    selectedConversation.value = await getConversation(conversationId)
  } catch (error) {
    showError(error)
  } finally {
    isLoadingMessages.value = false
  }
}

async function sendQuestion() {
  const conversation = selectedConversation.value
  const question = chatDraft.value.trim()
  if (conversation === null || question.length === 0) {
    return
  }
  clearMessages()
  isSendingQuestion.value = true
  chatDraft.value = ''
  const userMessage = optimisticMessage(conversation.id, 'user', question, 'completed')
  selectedConversation.value = {
    ...conversation,
    messages: [...conversation.messages, userMessage],
  }
  try {
    await streamChatAnswer(conversation.id, question, handleChatEvent)
    await selectConversation(conversation.id)
  } catch (error) {
    showError(error)
  } finally {
    isSendingQuestion.value = false
    streamingMessageId.value = null
  }
}

function handleChatEvent(event: ChatSseEvent) {
  if (selectedConversation.value === null || event.conversation_id !== selectedConversation.value.id) {
    return
  }
  const messageId = event.message_id ?? streamingMessageId.value
  if (event.event_type === 'start' && event.message_id !== null) {
    streamingMessageId.value = event.message_id
    upsertChatMessage(
      optimisticMessage(event.conversation_id, 'assistant', '', 'streaming', event.message_id),
    )
  }
  if (event.event_type === 'delta') {
    appendAssistantDelta(messageId, event.delta ?? '')
  }
  if (event.event_type === 'citation' && event.citation !== null) {
    appendAssistantCitation(messageId, event.citation)
  }
  if (event.event_type === 'done' && messageId !== null) {
    upsertChatMessage(
      optimisticMessage(
        event.conversation_id,
        'assistant',
        event.answer ?? '',
        'completed',
        messageId,
      ),
    )
    noticeMessage.value = '回答完成'
  }
  if (event.event_type === 'error' && messageId !== null) {
    upsertChatMessage(
      optimisticMessage(
        event.conversation_id,
        'assistant',
        '',
        'failed',
        messageId,
        event.error_message ?? '回答失败',
      ),
    )
    errorMessage.value = event.error_message ?? '回答失败'
  }
}

function upsertChatMessage(message: ChatMessage) {
  if (selectedConversation.value === null) {
    return
  }
  const messages = [...selectedConversation.value.messages]
  const index = messages.findIndex((item) => item.id === message.id)
  if (index >= 0) {
    const previous = messages[index]
    messages.splice(index, 1, {
      ...previous,
      ...message,
      citations: message.citations.length > 0 ? message.citations : previous.citations,
    })
  } else {
    messages.push(message)
  }
  selectedConversation.value = { ...selectedConversation.value, messages }
}

function appendAssistantDelta(messageId: string | null, delta: string) {
  if (selectedConversation.value === null || messageId === null || delta.length === 0) {
    return
  }
  const messages = selectedConversation.value.messages.map((message) =>
    message.id === messageId
      ? { ...message, content: `${message.content}${delta}`, status: 'streaming' }
      : message,
  )
  selectedConversation.value = { ...selectedConversation.value, messages }
}

function appendAssistantCitation(messageId: string | null, citation: ChatCitation) {
  if (selectedConversation.value === null || messageId === null) {
    return
  }
  const messages = selectedConversation.value.messages.map((message) =>
    message.id === messageId
      ? { ...message, citations: [...message.citations, citation] }
      : message,
  )
  selectedConversation.value = { ...selectedConversation.value, messages }
}

function optimisticMessage(
  conversationId: string,
  role: ChatMessage['role'],
  content: string,
  status: string,
  id = `local-${role}-${Date.now()}`,
  error: string | null = null,
): ChatMessage {
  const now = new Date().toISOString()
  return {
    id,
    conversation_id: conversationId,
    role,
    content,
    status,
    error_message: error,
    citations: [],
    created_at: now,
    updated_at: now,
  }
}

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
    activeView.value = 'documents'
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
    activeView.value = 'publishing'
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
  if (document.id === selectedDocument.value?.id && currentIndexingRecord.value?.status === 'ready') {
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

function messageRoleLabel(role: string) {
  const labels: Record<string, string> = {
    user: '用户',
    assistant: '助手',
    system: '系统',
  }
  return labels[role] ?? role
}

function messageStatusLabel(status?: string) {
  const labels: Record<string, string> = {
    pending: '等待中',
    streaming: '生成中',
    completed: '完成',
    failed: '失败',
    cancelled: '已取消',
  }
  return labels[status ?? ''] ?? '未知'
}

function citationTitle(citation: ChatCitation) {
  return citation.document_title ?? citation.section_title ?? citation.chunk_id ?? '未命名来源'
}

function documentStatusTone(status?: string) {
  const toneMap: Record<string, 'neutral' | 'info' | 'success' | 'warning' | 'error'> = {
    uploaded: 'neutral',
    parsing: 'info',
    parsed: 'success',
    indexed: 'success',
    failed: 'error',
  }
  return toneMap[status ?? ''] ?? 'warning'
}

function indexingStatusTone(status?: string) {
  const toneMap: Record<string, 'neutral' | 'info' | 'success' | 'warning' | 'error'> = {
    pending: 'neutral',
    submitting: 'info',
    parsing: 'info',
    indexing: 'info',
    ready: 'success',
    failed: 'error',
    superseded: 'warning',
  }
  return toneMap[status ?? ''] ?? 'warning'
}

function messageStatusTone(status?: string) {
  const toneMap: Record<string, 'neutral' | 'info' | 'success' | 'warning' | 'error'> = {
    pending: 'neutral',
    streaming: 'info',
    completed: 'success',
    failed: 'error',
    cancelled: 'warning',
  }
  return toneMap[status ?? ''] ?? 'warning'
}
</script>

<template>
  <AppProvider>
    <AppShell :nav-items="navItems" :active-view="activeView" :current-view-label="currentViewLabel" @navigate="setActiveView">
      <PageHeader
        :eyebrow="pageHeaderMeta.eyebrow"
        :title="pageHeaderMeta.title"
        :description="pageHeaderMeta.description"
      >
        <template #actions>
          <NButton v-if="activeView === 'overview' || activeView === 'documents'" type="primary" round @click="openFilePicker" :disabled="isUploading">
            上传 DOCX
          </NButton>
          <NButton v-else-if="activeView === 'publishing'" secondary round @click="refreshDocuments()" :disabled="isLoadingDocuments">
            刷新状态
          </NButton>
          <NButton v-else type="primary" round @click="startConversation" :disabled="isCreatingConversation">
            新建会话
          </NButton>
        </template>
      </PageHeader>

      <ErrorNotice
        v-if="errorMessage"
        :message="errorMessage"
        retry-label="刷新文档"
        @retry="refreshDocuments()"
      />
      <p v-if="errorMessage" class="visually-hidden" role="alert">{{ errorMessage }}</p>
      <p v-if="noticeMessage" class="message success" role="status">{{ noticeMessage }}</p>

      <OverviewDashboard
        v-if="activeView === 'overview'"
        :metrics="overviewMetrics"
        :recent-documents="overviewRecentDocuments"
        :todo-items="overviewTodoItems"
        @navigate="setActiveView"
        @open-upload="openUploadFromOverview"
        @open-document="openDocumentFromOverview"
      />

      <template v-else-if="activeView === 'documents'">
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
            <NButton secondary round @click="openFilePicker" :disabled="isUploading">
              选择文件
            </NButton>
          </div>
        </section>

        <section class="workspace-grid">
          <NCard class="document-list" aria-label="文档列表" :bordered="false">
            <div class="section-heading compact">
              <div>
                <p class="eyebrow">DOCUMENTS</p>
                <h2>文档列表</h2>
              </div>
              <button class="text-action" type="button" @click="refreshDocuments()" :disabled="isLoadingDocuments">
                刷新
              </button>
            </div>

            <LoadingBlock v-if="isLoadingDocuments" title="正在加载文档" :lines="4" compact />
            <EmptyState
              v-else-if="documents.length === 0"
              title="暂无文档"
              description="先上传一个 DOCX，开始解析与知识库流程。"
              action-label="上传文档"
              @action="openFilePicker"
            />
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
              <StatusBadge
                :label="statusLabel(documentDisplayStatus(document))"
                :tone="documentStatusTone(documentDisplayStatus(document))"
                strong
              />
            </button>
          </NCard>

          <NCard class="detail-panel" aria-label="文档详情" :bordered="false">
            <div class="section-heading compact">
              <div>
                <p class="eyebrow">SELECTED DOCUMENT</p>
                <h2>{{ selectedDocument?.title ?? '未选择文档' }}</h2>
              </div>
              <StatusBadge
                v-if="selectedDocumentDisplayStatus"
                :label="statusLabel(selectedDocumentDisplayStatus)"
                :tone="documentStatusTone(selectedDocumentDisplayStatus)"
                strong
              />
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
                  <NProgress
                    v-if="currentJob"
                    class="inline-progress"
                    type="line"
                    :show-indicator="false"
                    :percentage="currentJob.progress_percent"
                  />
                </div>
                <div class="job-actions">
                  <NButton class="primary-action" type="primary" round @click="startParse" :disabled="!canStartParse">
                    开始解析
                  </NButton>
                  <NButton class="secondary-action" secondary round @click="retryCurrentJob" :disabled="!canRetry">
                    重试
                  </NButton>
                </div>
              </div>
            </div>
            <EmptyState v-else title="未选择文档" description="从左侧列表选择一个文档查看详情。" />
          </NCard>
        </section>

        <NCard class="artifacts workspace-section" id="artifacts" aria-label="解析产物" :bordered="false">
          <div class="section-heading">
            <div>
              <p class="eyebrow">ARTIFACTS</p>
              <h2>预览与下载</h2>
            </div>
            <span class="job-id">{{ artifacts.length }} 项</span>
          </div>

          <LoadingBlock v-if="isLoadingArtifacts" title="正在加载产物" :lines="5" />
          <EmptyState
            v-else-if="artifacts.length === 0"
            title="暂无解析产物"
            description="文档解析完成后，这里会显示 Markdown 预览和下载文件。"
          />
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
                <StatusBadge label="下载" tone="info" />
              </a>
            </div>
          </div>
        </NCard>
      </template>

      <section v-else-if="activeView === 'publishing'" class="publishing-layout" id="indexing" aria-label="知识库入库">
        <NCard class="publishing-stage" :bordered="false">
          <div class="section-heading compact">
            <div>
              <p class="eyebrow">CURRENT DOCUMENT</p>
              <h2>{{ selectedDocument?.title ?? '尚未选择可发布文档' }}</h2>
            </div>
            <StatusBadge
              v-if="currentIndexingRecord"
              :label="indexingStatusLabel(currentIndexingRecord.status)"
              :tone="indexingStatusTone(currentIndexingRecord.status)"
              strong
            />
          </div>

          <div v-if="selectedDocument" class="detail-body">
            <div class="job-panel indexing-panel">
              <div>
                <p class="eyebrow">RAGFLOW INDEXING</p>
                <strong>{{ indexingStatusLabel(currentIndexingRecord?.status) }}</strong>
                <span v-if="currentIndexingRecord">
                  知识库 {{ currentIndexingRecord.ragflow_dataset_id }} · 重试 {{ currentIndexingRecord.retry_count }} 次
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
                <NButton class="primary-action" type="primary" round @click="startIndexing" :disabled="!canStartIndexing">
                  提交入库
                </NButton>
                <NButton class="secondary-action" secondary round @click="retryCurrentIndexing" :disabled="!canRetryIndexing">
                  重试入库
                </NButton>
                <NButton tertiary round @click="setActiveView('chat')" :disabled="currentIndexingRecord?.status !== 'ready'">
                  进入问答
                </NButton>
              </div>
            </div>
          </div>
          <EmptyState
            v-else
            title="先选择一个文档"
            description="从文档解析工作台选择或上传文档后，再查看是否可以提交知识库发布。"
            action-label="前往文档解析"
            @action="setActiveView('documents')"
          />
        </NCard>

        <NCard class="publishing-stage" :bordered="false">
          <div class="section-heading compact">
            <div>
              <p class="eyebrow">INDEXING RECORDS</p>
              <h2>最近入库记录</h2>
            </div>
            <span class="job-id">{{ indexingRecords.length }} 项</span>
          </div>

          <LoadingBlock v-if="isLoadingIndexing" title="正在加载入库记录" :lines="4" />
          <EmptyState
            v-else-if="indexingRecords.length === 0"
            title="暂无入库记录"
            description="提交 Markdown 产物后，这里会显示对应的 RAGFlow 入库状态。"
          />
          <div v-else class="record-stack">
            <article v-for="record in indexingRecords" :key="record.id" class="record-row">
              <div>
                <strong>{{ record.ragflow_dataset_id }}</strong>
                <p>
                  {{ indexingStatusLabel(record.status) }}
                  <span v-if="record.external_status">· 远端 {{ record.external_status }}</span>
                </p>
              </div>
              <StatusBadge :label="indexingStatusLabel(record.status)" :tone="indexingStatusTone(record.status)" />
            </article>
          </div>
        </NCard>
      </section>

      <NCard v-else class="chat-workspace" id="chat" aria-label="知识库问答" :bordered="false">
        <div class="chat-layout">
          <aside class="conversation-list" aria-label="会话列表">
            <div class="chat-subheading">
              <strong>会话</strong>
              <button
                class="text-action"
                type="button"
                @click="refreshConversations()"
                :disabled="isLoadingConversations"
              >
                刷新
              </button>
            </div>
            <LoadingBlock v-if="isLoadingConversations" title="正在加载会话" :lines="3" compact />
            <EmptyState
              v-else-if="conversations.length === 0"
              title="暂无会话"
              description="先创建一个会话，再基于当前知识库提问。"
            />
            <button
              v-for="conversation in conversations"
              v-else
              :key="conversation.id"
              class="conversation-row"
              :class="{ selected: conversation.id === selectedConversation?.id }"
              type="button"
              @click="selectConversation(conversation.id)"
            >
              <span>{{ conversation.title ?? '知识库问答' }}</span>
              <small>{{ conversation.ragflow_dataset_id }}</small>
            </button>
          </aside>

          <div class="chat-panel">
            <div class="chat-thread" aria-live="polite">
              <LoadingBlock v-if="isLoadingMessages" title="正在加载消息" :lines="4" />
              <EmptyState
                v-else-if="selectedConversation === null"
                title="选择一个会话"
                description="选择或创建会话后开始提问。"
              />
              <EmptyState
                v-else-if="selectedConversation.messages.length === 0"
                title="当前会话暂无消息"
                description="发送一个问题，系统会通过知识库流式生成回答。"
              />
              <article
                v-for="message in selectedConversation?.messages ?? []"
                v-else
                :key="message.id"
                class="chat-message"
                :class="message.role"
              >
                <header class="message-meta">
                  <strong>{{ messageRoleLabel(message.role) }}</strong>
                  <StatusBadge :label="messageStatusLabel(message.status)" :tone="messageStatusTone(message.status)" />
                </header>
                <p class="message-content">
                  {{ message.content || (message.status === 'streaming' ? '正在生成...' : '暂无内容') }}
                </p>
                <p v-if="message.error_message" class="chat-error">{{ message.error_message }}</p>
                <div v-if="message.citations.length > 0" class="citation-list">
                  <div v-for="citation in message.citations" :key="`${message.id}-${citation.rank}-${citation.chunk_id}`">
                    <strong>{{ citationTitle(citation) }}</strong>
                    <small v-if="citation.section_title">{{ citation.section_title }}</small>
                    <p v-if="citation.excerpt">{{ citation.excerpt }}</p>
                  </div>
                </div>
              </article>
            </div>

            <form class="chat-composer" @submit.prevent="sendQuestion">
              <label class="visually-hidden" for="chat-question">输入问题</label>
              <textarea
                id="chat-question"
                v-model="chatDraft"
                rows="3"
                placeholder="基于当前知识库提问"
                :disabled="selectedConversation === null || isSendingQuestion"
              ></textarea>
              <div class="composer-actions">
                <span>{{ streamingMessageId ? '正在接收流式回答' : 'SSE /api' }}</span>
                <NButton class="primary-action" type="primary" round attr-type="submit" :disabled="!canSendQuestion">
                  发送问题
                </NButton>
              </div>
            </form>
          </div>
        </div>
      </NCard>
    </AppShell>
  </AppProvider>
</template>
