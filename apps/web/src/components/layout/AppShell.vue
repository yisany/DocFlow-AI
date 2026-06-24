<script setup lang="ts">
import TopBar from './TopBar.vue'
import type { NavItem } from './SideNav.vue'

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
    <main class="workspace">
      <TopBar
        :nav-items="navItems"
        :active-view="activeView"
        :current-view-label="currentViewLabel"
        @navigate="emit('navigate', $event)"
      />
      <slot />
      <footer class="workspace-foot">
        <span>API · Worker · Local Storage</span>
        <span>v0.3 知识库问答闭环</span>
      </footer>
    </main>
  </div>
</template>
