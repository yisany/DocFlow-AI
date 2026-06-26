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
  gap: 6px;
  width: 100%;
  padding: 10px 12px;
  color: inherit;
  text-align: left;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 9px;
  transition: background-color 160ms ease, border-color 160ms ease;
}

.citation-card.active {
  border-color: #cfe5ff;
  background: #f5f9ff;
}

.citation-card p,
.citation-card small {
  margin: 0;
  color: #4e5969;
  font-size: 12px;
  line-height: 1.45;
}

.citation-meta {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  color: var(--muted);
  font-size: 11px;
}
</style>
