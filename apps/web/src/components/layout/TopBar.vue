<script setup lang="ts">
import SideNav, { type NavItem } from './SideNav.vue'

defineProps<{
  navItems: NavItem[]
  activeView: string
  currentViewLabel: string
}>()

const emit = defineEmits<{
  navigate: [key: string]
}>()
</script>

<template>
  <header class="app-topbar">
    <div class="topbar-primary">
      <a class="brand" href="#" aria-label="DocFlow AI 首页" @click.prevent="emit('navigate', 'overview')">
        <span class="brand-mark">D</span>
        <span>DocFlow AI</span>
      </a>

      <div class="topbar-title">
        <strong>{{ currentViewLabel }}</strong>
      </div>
    </div>

    <div class="topbar-nav">
      <SideNav :items="navItems" :active-key="activeView" orientation="horizontal" @navigate="emit('navigate', $event)" />
    </div>

    <div class="topbar-meta">
      <div class="topbar-status">
        <span class="service-dot"></span>
        <span>DocFlow API /api</span>
      </div>
      <span class="topbar-foot">
        <span class="service-dot"></span>
        Unified Workspace
      </span>
    </div>
  </header>
</template>

<style scoped>
.app-topbar {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 24px;
  padding-bottom: 18px;
  border-bottom: 1px solid var(--line-soft);
}

.topbar-primary,
.topbar-meta {
  display: flex;
  gap: 18px;
  align-items: center;
}

.topbar-primary {
  flex: 0 0 auto;
}

.topbar-title {
  display: grid;
  gap: 2px;
}

.topbar-nav {
  flex: 1 1 auto;
  min-width: 0;
}

.topbar-meta {
  flex: 0 0 auto;
}

.topbar-foot {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  color: var(--ink-muted);
  font-size: 12px;
}

.topbar-status {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  color: var(--ink-muted);
  background: rgba(255, 255, 255, 0.68);
  border: 1px solid var(--line-soft);
  border-radius: 999px;
  font-size: 12px;
}

@media (max-width: 1080px) {
  .app-topbar {
    flex-wrap: wrap;
  }

  .topbar-nav {
    order: 3;
    width: 100%;
  }

  .topbar-meta {
    margin-left: auto;
  }
}

@media (max-width: 760px) {
  .app-topbar,
  .topbar-primary,
  .topbar-meta {
    flex-direction: column;
    align-items: flex-start;
  }

  .topbar-nav,
  .topbar-meta {
    width: 100%;
  }

  .topbar-meta {
    margin-left: 0;
  }
}
</style>
