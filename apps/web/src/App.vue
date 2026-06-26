<script setup lang="ts">
import { computed } from 'vue'
import { RouterView, useRoute } from 'vue-router'

import AppShell from './components/layout/AppShell.vue'
import PageHeader from './components/layout/PageHeader.vue'
import AppProvider from './components/providers/AppProvider.vue'

const route = useRoute()

const pageHeaderMeta = computed(() => ({
  eyebrow: String(route.meta.eyebrow ?? 'DocFlow AI'),
  title: String(route.meta.title ?? '工作台'),
  description: String(route.meta.description ?? '文档知识库工作台'),
}))

function refreshPage() {
  window.location.reload()
}
</script>

<template>
  <AppProvider>
    <AppShell>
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
