<script setup lang="ts">
import TopBar from './TopBar.vue'
</script>

<template>
  <div class="shell">
    <TopBar />
    <main class="workspace">
      <slot />
      <footer class="workspace-foot">
        <span>Prototype v0.3.1 · Naive UI · 顶部导航 · 紧凑问答区</span>
      </footer>
    </main>
  </div>
</template>
