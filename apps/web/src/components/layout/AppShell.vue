<script setup lang="ts">
import TopBar from './TopBar.vue'
</script>

<template>
  <div class="shell">
    <TopBar />
    <main class="workspace">
      <slot />
      <footer class="workspace-foot">
        <span>Prototype v0.3.1</span>
      </footer>
    </main>
  </div>
</template>
