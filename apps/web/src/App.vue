<script setup lang="ts">
import { computed } from 'vue'
import { NButton, NTag } from 'naive-ui'
import { RouterView, useRoute, useRouter } from 'vue-router'

import AppShell from './components/layout/AppShell.vue'
import PageHeader from './components/layout/PageHeader.vue'
import AppProvider from './components/providers/AppProvider.vue'

const route = useRoute()
const router = useRouter()

const pageHeaderMeta = computed(() => ({
  eyebrow: String(route.meta.eyebrow ?? 'DocFlow AI'),
  title: String(route.meta.title ?? '工作台'),
  description: String(route.meta.description ?? '文档知识库工作台'),
}))

function openGlobalUpload() {
  void router.push({ name: 'documents', query: { upload: '1' } })
}

function refreshPage() {
  router.go(0)
}
</script>

<template>
  <AppProvider>
    <AppShell @upload="openGlobalUpload">
      <PageHeader
        :eyebrow="pageHeaderMeta.eyebrow"
        :title="pageHeaderMeta.title"
        :description="pageHeaderMeta.description"
      >
        <template #actions>
          <NTag type="success" :bordered="false">服务正常</NTag>
          <NTag type="info" :bordered="false">{{ pageHeaderMeta.title }}</NTag>
          <NButton secondary type="primary" @click="refreshPage">刷新状态</NButton>
        </template>
      </PageHeader>

      <RouterView />
    </AppShell>
  </AppProvider>
</template>
