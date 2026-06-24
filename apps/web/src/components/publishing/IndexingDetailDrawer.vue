<script setup lang="ts">
import { NDescriptions, NDescriptionsItem, NDrawer, NDrawerContent } from 'naive-ui'

import EmptyState from '../common/EmptyState.vue'
import type { IndexingRecord } from '../../api/types'

defineProps<{
  visible: boolean
  record: IndexingRecord | null
  getStatusLabel: (status?: string) => string
}>()

const emit = defineEmits<{
  close: []
}>()
</script>

<template>
  <NDrawer :show="visible" width="420" @update:show="emit('close')">
    <NDrawerContent title="入库记录详情" closable>
      <EmptyState
        v-if="record === null"
        title="暂无可查看记录"
        description="选择一条入库记录后，这里会展示它的状态、错误信息和远端标识。"
      />
      <NDescriptions v-else label-placement="top" :column="1" bordered size="small">
        <NDescriptionsItem label="记录 ID">{{ record.id }}</NDescriptionsItem>
        <NDescriptionsItem label="状态">{{ getStatusLabel(record.status) }}</NDescriptionsItem>
        <NDescriptionsItem label="知识库 ID">{{ record.ragflow_dataset_id }}</NDescriptionsItem>
        <NDescriptionsItem label="远端文档 ID">
          {{ record.ragflow_document_id ?? '暂无' }}
        </NDescriptionsItem>
        <NDescriptionsItem label="远端状态">
          {{ record.external_status ?? '暂无' }}
        </NDescriptionsItem>
        <NDescriptionsItem label="重试次数">{{ String(record.retry_count) }}</NDescriptionsItem>
        <NDescriptionsItem label="当前记录">{{ record.is_current ? '是' : '否' }}</NDescriptionsItem>
        <NDescriptionsItem label="错误信息">
          {{ record.error_message ?? '暂无错误信息' }}
        </NDescriptionsItem>
        <NDescriptionsItem label="创建时间">{{ record.created_at }}</NDescriptionsItem>
        <NDescriptionsItem label="更新时间">{{ record.updated_at }}</NDescriptionsItem>
      </NDescriptions>
    </NDrawerContent>
  </NDrawer>
</template>
