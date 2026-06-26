<script setup lang="ts">
import EmptyState from '../common/EmptyState.vue'
import CitationCard from './CitationCard.vue'
import type { ChatCitation } from '../../api/types'

// 证据面板只消费已经整理好的 citation 条目，不参与 citation 生成或筛选。
interface CitationEntry {
  key: string
  title: string
  citation: ChatCitation
}

defineProps<{
  citations: CitationEntry[]
  activeCitationKey: string | null
}>()

const emit = defineEmits<{
  selectCitation: [key: string]
}>()
</script>

<template>
  <aside class="citation-panel" aria-label="引用证据面板">
    <div class="chat-subheading">
      <strong>引用证据</strong>
      <small>{{ citations.length }} 条</small>
    </div>
    <EmptyState
      v-if="citations.length === 0"
      title="暂无引用"
      description="当前回答还没有返回 citations，或该会话尚未产生可追溯证据。"
    />
    <!-- 这里按列表渲染是为了保留后续扩展更多证据字段的空间。 -->
    <div v-else class="citation-card-list">
      <CitationCard
        v-for="entry in citations"
        :key="entry.key"
        :citation="entry.citation"
        :title="entry.title"
        :active="entry.key === activeCitationKey"
        @select="emit('selectCitation', entry.key)"
      />
    </div>
  </aside>
</template>

<style scoped>
.citation-panel {
  min-width: 0;
  padding: 18px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow);
}

.citation-card-list {
  display: grid;
  gap: 8px;
  padding-top: 12px;
}
</style>
