<script setup lang="ts">
import { computed } from 'vue'
import { NMenu, type MenuOption } from 'naive-ui'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import { routes } from '../../router'

const route = useRoute()
const router = useRouter()

const menuOptions: MenuOption[] = routes.flatMap((entry) => {
  if (!entry.name || !entry.meta?.label || entry.meta.hideInTopNav === true) {
    return []
  }
  return [{ key: String(entry.name), label: String(entry.meta.label) }]
})

const activeMenuKey = computed(() => (typeof route.name === 'string' ? route.name : null))

function navigate(key: string | number) {
  void router.push({ name: String(key) })
}
</script>

<template>
  <header class="app-topbar">
    <div class="topbar-inner">
      <RouterLink class="brand" to="/" aria-label="DocFlow AI 首页">
        <span class="brand-mark">DF</span>
        <span>
          <strong>DocFlow AI</strong>
          <small>文档知识库工作台</small>
        </span>
      </RouterLink>

      <nav class="topbar-nav" aria-label="主导航">
        <NMenu
          mode="horizontal"
          responsive
          :value="activeMenuKey"
          :options="menuOptions"
          @update:value="navigate"
        />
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
  min-width: 0;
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
