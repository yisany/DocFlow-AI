<script setup lang="ts">
import SideNav, { type NavItem } from './SideNav.vue'
import TopBar from './TopBar.vue'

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
  <div class="shell">
    <aside class="sidebar">
      <a class="brand" href="#" aria-label="DocFlow AI 首页" @click.prevent="emit('navigate', 'overview')">
        <span class="brand-mark">D</span>
        <span>DocFlow AI</span>
      </a>

      <SideNav :items="navItems" :active-key="activeView" @navigate="emit('navigate', $event)" />

      <div class="sidebar-foot">
        <span class="service-dot"></span>
        Unified Workspace
      </div>
    </aside>

    <main class="workspace">
      <TopBar :current-view-label="currentViewLabel" />
      <slot />
      <footer class="workspace-foot">
        <span>API · Worker · Local Storage</span>
        <span>v0.3 知识库问答闭环</span>
      </footer>
    </main>
  </div>
</template>
