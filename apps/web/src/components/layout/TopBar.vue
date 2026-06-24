<script setup lang="ts">
defineProps<{
  currentViewLabel: string
}>()
</script>

<template>
  <header class="app-topbar">
    <div>
      <p class="eyebrow">WORKSPACE</p>
      <strong>{{ currentViewLabel }}</strong>
    </div>
    <div class="topbar-status">
      <span class="service-dot"></span>
      <span>DocFlow API /api</span>
    </div>
  </header>
</template>

<style scoped>
.app-topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 18px;
  padding-bottom: 12px;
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
</style>
