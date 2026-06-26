<script setup lang="ts">
import { computed } from 'vue'
import { NButton } from 'naive-ui'
import { RouterLink, useRoute } from 'vue-router'

import { routes } from '../../router'

const route = useRoute()

const emit = defineEmits<{
  upload: []
}>()

const navItems = routes.map((entry) => ({
  name: String(entry.name),
  path: entry.path,
  label: String(entry.meta?.label ?? entry.name),
}))

const currentViewLabel = computed(() => String(route.meta.label ?? '工作台'))
</script>

<template>
  <header class="app-topbar">
    <div class="topbar-inner">
      <RouterLink class="brand" to="/" aria-label="DocFlow AI 首页">
        <span class="brand-mark">DF</span>
        <span>
          <strong>DocFlow AI</strong>
          <small>文档知识库工作台 · 顶部导航</small>
        </span>
      </RouterLink>

      <nav class="topbar-nav" aria-label="主导航">
        <RouterLink
          v-for="item in navItems"
          :key="item.name"
          class="nav-item"
          :to="item.path"
        >
          <span class="nav-dot"></span>
          {{ item.label }}
        </RouterLink>
      </nav>

      <div class="topbar-meta">
        <span class="topbar-status">默认知识库：kb_default_001</span>
        <span class="current-view">
          <span class="service-dot"></span>
          {{ currentViewLabel }}
        </span>
        <NButton type="primary" @click="emit('upload')">上传 DOCX</NButton>
      </div>
    </div>
  </header>
</template>

<style scoped>
.app-topbar {
  position: sticky;
  top: 0;
  z-index: 50;
  width: 100%;
  background: rgba(255, 255, 255, 0.92);
  border-bottom: 1px solid var(--line);
  backdrop-filter: blur(14px);
}

.topbar-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  max-width: var(--max);
  width: 100%;
  min-height: 66px;
  padding: 0 24px;
  margin: 0 auto;
}

.topbar-nav {
  display: flex;
  flex: 1 1 auto;
  justify-content: center;
  gap: 4px;
  min-width: 0;
}

.nav-item {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 9px 14px;
  color: #4e5969;
  border-radius: 8px;
  white-space: nowrap;
  text-decoration: none;
  transition: background 150ms ease, color 150ms ease;
}

.nav-item:hover {
  color: var(--text);
  background: #f7f9fc;
}

.nav-dot {
  width: 6px;
  height: 6px;
  background: #c9cdd4;
  border-radius: 50%;
}

.nav-item.router-link-active {
  color: var(--brand);
  font-weight: 650;
  background: var(--green-soft);
}

.nav-item.router-link-active .nav-dot {
  background: var(--brand);
}

.topbar-meta {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 10px;
  min-width: 230px;
}

.topbar-status,
.current-view {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  padding: 7px 11px;
  color: var(--muted);
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 999px;
  font-size: 12px;
}

@media (max-width: 1120px) {
  .topbar-inner {
    min-height: 72px;
    flex-wrap: wrap;
    padding: 12px 20px;
  }

  .topbar-nav {
    order: 3;
    width: 100%;
    justify-content: flex-start;
    overflow-x: auto;
    padding-bottom: 4px;
  }

  .topbar-meta {
    margin-left: auto;
  }
}

@media (max-width: 680px) {
  .topbar-inner,
  .topbar-meta {
    align-items: flex-start;
    flex-direction: column;
  }

  .brand {
    min-width: 0;
  }

  .topbar-meta {
    width: 100%;
    margin-left: 0;
  }

  .topbar-status {
    display: none;
  }
}
</style>
