<script setup lang="ts">
import type { ChatCitation } from '../../api/types'

defineProps<{
  citation: ChatCitation
  title: string
  active: boolean
}>()

const emit = defineEmits<{
  select: []
}>()
</script>

<template>
  <button class="citation-card" :class="{ active }" type="button" @click="emit('select')">
    <strong>{{ title }}</strong>
    <small v-if="citation.section_title">{{ citation.section_title }}</small>
    <p v-if="citation.excerpt">{{ citation.excerpt }}</p>
    <span class="citation-meta">
      <span v-if="citation.rank !== undefined">Rank {{ citation.rank }}</span>
      <span v-if="citation.document_title">{{ citation.document_title }}</span>
    </span>
  </button>
</template>

<style scoped>
.citation-card {
  display: grid;
  gap: 8px;
  width: 100%;
  padding: 16px;
  color: inherit;
  text-align: left;
  background: rgba(255, 255, 255, 0.86);
  border: 1px solid var(--line-soft);
  border-radius: 18px;
}

.citation-card.active {
  border-color: rgba(59, 130, 246, 0.4);
  background: rgba(219, 234, 254, 0.82);
}

.citation-card p,
.citation-card small {
  margin: 0;
  color: var(--ink-body);
  line-height: 1.6;
}

.citation-meta {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  color: var(--ink-muted);
  font-size: 12px;
}
</style>
