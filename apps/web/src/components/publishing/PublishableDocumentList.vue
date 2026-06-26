<script setup lang="ts">
import { h } from 'vue'
import { NButton, NDataTable, type DataTableColumns } from 'naive-ui'

import EmptyState from '../common/EmptyState.vue'
import StatusBadge from '../common/StatusBadge.vue'

interface PublishableDocument {
  id: string
  title: string
  subtitle: string
  statusLabel: string
  statusTone: 'neutral' | 'info' | 'success' | 'warning' | 'error'
  actionLabel: string
  canPublish: boolean
  artifactReady: boolean
}

defineProps<{
  documents: PublishableDocument[]
}>()

const emit = defineEmits<{
  select: [documentId: string]
  submit: [documentId: string]
  openWorkbench: [documentId: string]
}>()

function artifactLabel(document: PublishableDocument) {
  return document.artifactReady ? 'kb.md · 已生成' : '-'
}

const columns: DataTableColumns<PublishableDocument> = [
  {
    title: '文档',
    key: 'title',
    width: 300,
    render(row) {
      return h('span', { class: 'doc-cell' }, [
        h(
          'button',
          {
            type: 'button',
            class: 'doc-title',
            onClick: () => emit('select', row.id),
          },
          row.title,
        ),
        h('small', row.subtitle),
      ])
    },
  },
  {
    title: '解析产物',
    key: 'artifact',
    width: 160,
    render(row) {
      return h('span', { class: 'artifact-cell' }, artifactLabel(row))
    },
  },
  {
    title: '状态',
    key: 'status',
    width: 120,
    render(row) {
      return h(StatusBadge, {
        label: row.statusLabel,
        tone: row.statusTone,
      })
    },
  },
  {
    title: '操作',
    key: 'actions',
    width: 120,
    fixed: 'right',
    render(row) {
      if (row.canPublish) {
        return h(
          NButton,
          {
            size: 'small',
            type: 'primary',
            onClick: () => emit('submit', row.id),
          },
          { default: () => row.actionLabel },
        )
      }

      return h(
        NButton,
        {
          size: 'small',
          tertiary: true,
          type: 'primary',
          onClick: () => emit('openWorkbench', row.id),
        },
        { default: () => row.actionLabel },
      )
    },
  },
]
</script>

<template>
  <section class="publishable-card">
    <div class="card-hd">
      <div>
        <h2>可发布文档</h2>
        <p>仅展示已解析完成且具备入库条件的文档。</p>
      </div>
    </div>

    <div class="card-bd">
      <EmptyState
        v-if="documents.length === 0"
        title="暂无可发布文档"
        description="先在文档工作台完成解析，生成 Markdown 产物后再来发布。"
      />

      <NDataTable
        v-else
        class="publishable-data-table"
        :columns="columns"
        :data="documents"
        :row-key="(row) => row.id"
        :pagination="false"
        :bordered="false"
        :scroll-x="700"
        table-layout="fixed"
      />
    </div>
  </section>
</template>

<style scoped>
.publishable-card {
  overflow: hidden;
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
}

.card-hd {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  padding: 18px 20px 0;
}

.card-hd h2 {
  margin: 0;
  font-size: 16px;
}

.card-hd p {
  margin: 6px 0 0;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.5;
}

.card-bd {
  padding: 18px 20px 20px;
}

.publishable-data-table {
  font-size: 13px;
  border: 1px solid var(--line-soft);
  border-radius: 10px;
}

.doc-cell {
  display: grid;
  gap: 4px;
  min-width: 0;
}

.doc-title {
  min-width: 0;
  padding: 0;
  overflow: hidden;
  color: var(--text);
  text-align: left;
  text-overflow: ellipsis;
  white-space: nowrap;
  background: transparent;
  border: 0;
}

.doc-title:hover {
  color: var(--brand);
}

.doc-cell small,
.artifact-cell {
  overflow: hidden;
  color: var(--muted);
  text-overflow: ellipsis;
  white-space: nowrap;
}

@media (max-width: 760px) {
  .card-hd {
    flex-direction: column;
  }
}
</style>
