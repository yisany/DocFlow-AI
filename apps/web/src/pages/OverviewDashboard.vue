<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { NButton, NCard } from 'naive-ui'
import { useRouter } from 'vue-router'

import { DocFlowApiError, listConversations, listDocuments } from '../api/client'
import type { Conversation, DocumentListItem } from '../api/types'
import ErrorNotice from '../components/common/ErrorNotice.vue'
import MetricCard from '../components/dashboard/MetricCard.vue'
import RecentDocuments from '../components/dashboard/RecentDocuments.vue'
import TodoPanel from '../components/dashboard/TodoPanel.vue'
import { documentDisplayStatus, documentStatusLabel, documentStatusTone } from '../utils/display'

const router = useRouter()

const documents = ref<DocumentListItem[]>([])
const conversations = ref<Conversation[]>([])
const isLoading = ref(false)
const errorMessage = ref('')

const metrics = computed(() => {
  const total = documents.value.length
  const parsed = documents.value.filter((document) => document.status === 'parsed').length
  const indexed = documents.value.filter((document) => document.status === 'completed').length
  const failed = documents.value.filter((document) => isDocumentFailed(document.status)).length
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
      detail: failed > 0 ? '优先处理解析或入库失败的文档。' : '当前没有失败任务。',
      tone: failed > 0 ? ('error' as const) : ('success' as const),
    },
  ]
})

const recentDocuments = computed(() =>
  [...documents.value]
    .sort((left, right) => Date.parse(right.updated_at) - Date.parse(left.updated_at))
    .slice(0, 5)
    .map((document) => ({
      id: document.id,
      title: document.title,
      subtitle: document.latest_version?.original_filename ?? '无版本信息',
      statusLabel: documentStatusLabel(documentDisplayStatus(document)),
      statusTone: documentStatusTone(documentDisplayStatus(document)),
    })),
)

const todoItems = computed(() => {
  const items: Array<{
    key: string
    title: string
    detail: string
    actionLabel: string
    actionView: string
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

  if (documents.value.some((document) => isDocumentFailed(document.status))) {
    items.push({
      key: 'retry-failed',
      title: '失败任务',
      detail: '存在失败文档，需要回到文档工作台查看错误信息并重试。',
      actionLabel: '处理失败',
      actionView: 'documents',
      tone: 'error',
    })
  }

  if (documents.value.some((document) => document.status === 'completed') || conversations.value.length > 0) {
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
  void refreshOverview()
})

async function refreshOverview() {
  isLoading.value = true
  errorMessage.value = ''
  try {
    const [documentPage, conversationPage] = await Promise.all([
      listDocuments(1, 50),
      listConversations(1, 50),
    ])
    documents.value = documentPage.items
    conversations.value = conversationPage.items
  } catch (error) {
    if (error instanceof DocFlowApiError) {
      errorMessage.value = error.message
    } else {
      errorMessage.value = '总览数据加载失败，请稍后重试'
    }
  } finally {
    isLoading.value = false
  }
}

function navigate(view: string) {
  const routeMap: Record<string, string> = {
    overview: '/',
    documents: '/documents',
    publishing: '/publishing',
    chat: '/chat',
  }
  void router.push(routeMap[view] ?? '/')
}

function openUpload() {
  void router.push({ name: 'documents', query: { upload: '1' } })
}

function openDocument(documentId: string) {
  void router.push({ name: 'documents', query: { documentId } })
}

function isDocumentFailed(status: string) {
  return status === 'upload_fail' || status === 'parse_fail' || status === 'process_fail'
}
</script>

<template>
  <section class="overview-dashboard">
    <ErrorNotice
      v-if="errorMessage"
      :message="errorMessage"
      retry-label="刷新总览"
      @retry="refreshOverview"
    />
    <p v-if="errorMessage" class="visually-hidden" role="alert">{{ errorMessage }}</p>

    <div class="metrics-grid" :class="{ loading: isLoading }">
      <MetricCard
        v-for="metric in metrics"
        :key="metric.label"
        :label="metric.label"
        :value="metric.value"
        :detail="metric.detail"
        :tone="metric.tone"
      />
    </div>

    <NCard class="process-card" :bordered="false">
      <div class="process-card-head">
        <div>
          <h2>文档知识库主流程</h2>
          <p>顶部导航保留全局切换，流程卡片帮助用户理解当前阶段与下一步。</p>
        </div>
        <NButton type="primary" @click="openUpload">从上传开始</NButton>
      </div>
      <ol class="process-steps" aria-label="文档知识库主流程">
        <li class="done"><span>1</span><strong>上传</strong><small>选择 DOCX 文件</small></li>
        <li class="done"><span>2</span><strong>解析</strong><small>生成 Markdown</small></li>
        <li class="warn"><span>3</span><strong>预览</strong><small>确认产物可用</small></li>
        <li class="warn"><span>4</span><strong>入库</strong><small>提交 RAGFlow</small></li>
        <li><span>5</span><strong>问答</strong><small>创建会话提问</small></li>
        <li class="fail"><span>!</span><strong>引用追溯</strong><small>识别答案来源</small></li>
      </ol>
    </NCard>

    <div class="overview-columns">
      <RecentDocuments :documents="recentDocuments" @open="openDocument" />
      <TodoPanel :items="todoItems" @navigate="navigate" />
    </div>
  </section>
</template>

<style scoped>
.overview-dashboard {
  display: grid;
  gap: 24px;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.metrics-grid.loading {
  opacity: 0.68;
}

.process-card {
  color: #eff6ff;
  background: linear-gradient(135deg, #0f172a, #21304e);
}

.process-card :deep(.n-card__content) {
  display: grid;
  gap: 18px;
}

.process-card-head {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
}

.process-card-head h2 {
  margin-bottom: 6px;
  color: #fff;
}

.process-card-head p {
  margin: 0;
  color: rgba(239, 246, 255, 0.82);
  font-size: 13px;
  line-height: 1.5;
}

.process-steps {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 8px;
  padding: 0;
  margin: 0;
  list-style: none;
}

.process-steps li {
  display: grid;
  gap: 8px;
  min-height: 92px;
  padding: 14px 10px;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 14px;
}

.process-steps span {
  display: grid;
  width: 26px;
  height: 26px;
  place-items: center;
  color: var(--brand-2);
  background: #dbeafe;
  border-radius: 50%;
  font-size: 12px;
  font-weight: 800;
}

.process-steps strong {
  color: #fff;
  font-size: 14px;
}

.process-steps small {
  color: #c7d4ee;
  font-size: 12px;
}

.process-steps .done span {
  color: var(--green);
  background: var(--green-soft);
}

.process-steps .warn span {
  color: var(--orange);
  background: var(--orange-soft);
}

.process-steps .fail span {
  color: var(--red);
  background: var(--red-soft);
}

.overview-columns {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(320px, 0.9fr);
  gap: 24px;
}

@media (max-width: 980px) {
  .metrics-grid,
  .overview-columns,
  .process-steps {
    grid-template-columns: 1fr;
  }

  .metrics-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .process-steps {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .metrics-grid,
  .process-steps {
    grid-template-columns: 1fr;
  }

  .process-card-head {
    flex-direction: column;
  }
}
</style>
