<script setup lang="ts">
import { RouterLink } from 'vue-router'

import { routes } from '../../router'

const navItems = routes
  .filter((entry) => entry.meta?.hideInTopNav !== true)
  .map((entry) => ({
    name: String(entry.name),
    path: entry.path,
    label: String(entry.meta?.label ?? entry.name),
  }))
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

}

@media (max-width: 680px) {
  .topbar-inner {
    align-items: flex-start;
    flex-direction: column;
  }

  .brand {
    min-width: 0;
  }

}
</style>
