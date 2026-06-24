<script setup lang="ts">
import { NButton } from "naive-ui";

import MetricCard from "../components/dashboard/MetricCard.vue";
import RecentDocuments from "../components/dashboard/RecentDocuments.vue";
import TodoPanel from "../components/dashboard/TodoPanel.vue";

// 总览页本身不维护状态，只负责把根组件整理好的摘要数据排成可跳转的入口。
interface MetricItem {
  label: string;
  value: string;
  detail: string;
  tone: "neutral" | "info" | "success" | "warning" | "error";
}

interface RecentDocument {
  id: string;
  title: string;
  subtitle: string;
  statusLabel: string;
  statusTone: "neutral" | "info" | "success" | "warning" | "error";
}

interface TodoItem {
  key: string;
  title: string;
  detail: string;
  actionLabel: string;
  actionView: string;
  tone: "neutral" | "info" | "success" | "warning" | "error";
}

defineProps<{
  metrics: MetricItem[];
  recentDocuments: RecentDocument[];
  todoItems: TodoItem[];
}>();

const emit = defineEmits<{
  navigate: [view: string];
  openUpload: [];
  openDocument: [documentId: string];
}>();
</script>

<template>
  <section class="overview-dashboard">
    <!-- 第一层显示全局指标，帮助用户先判断当前链路卡在哪个阶段。 -->
    <div class="metrics-grid">
      <MetricCard
        v-for="metric in metrics"
        :key="metric.label"
        :label="metric.label"
        :value="metric.value"
        :detail="metric.detail"
        :tone="metric.tone"
      />
    </div>

    <!-- 中间 Hero 区只提供高频入口，不重复承载详细状态。 -->
    <section class="overview-hero">
      <div>
        <p class="eyebrow">PIPELINE</p>
        <h2>上传、解析、发布、问答四段流程已收拢到一个工作台。</h2>
        <p>
          先上传DOCX，确认解析产物，再提交知识库入库，最后进入引用可追溯的问答区。
        </p>
        <div class="overview-hero-actions">
          <NButton type="primary" round @click="emit('openUpload')"
            >上传文档</NButton
          >
          <NButton secondary round @click="emit('navigate', 'documents')"
            >查看解析工作台</NButton
          >
          <NButton tertiary round @click="emit('navigate', 'chat')"
            >进入知识库问答</NButton
          >
        </div>
      </div>
    </section>

    <!-- 底部两列分别回答“最近做了什么”和“下一步该做什么”。 -->
    <div class="overview-columns">
      <RecentDocuments
        :documents="recentDocuments"
        @open="emit('openDocument', $event)"
      />
      <TodoPanel :items="todoItems" @navigate="emit('navigate', $event)" />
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

.overview-hero {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 24px;
  align-items: end;
  padding: 30px;
  background: linear-gradient(
    135deg,
    rgba(16, 35, 63, 0.95),
    rgba(37, 99, 235, 0.9)
  );
  color: #eff6ff;
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-strong);
}

.overview-hero h2 {
  margin-bottom: 12px;
  font-size: clamp(28px, 4vw, 42px);
}

.overview-hero p:last-child {
  margin: 0;
  max-width: 760px;
  color: rgba(239, 246, 255, 0.82);
  line-height: 1.7;
}

.overview-hero-actions {
  display: flex;
  gap: 12px;
  align-items: center;
  flex-wrap: wrap;
  justify-content: end;
}

.overview-columns {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(320px, 0.9fr);
  gap: 24px;
}

@media (max-width: 980px) {
  .metrics-grid,
  .overview-columns,
  .overview-hero {
    grid-template-columns: 1fr;
  }

  .metrics-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .metrics-grid {
    grid-template-columns: 1fr;
  }
}
</style>
