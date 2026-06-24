<script setup lang="ts">
export interface NavItem {
  key: string
  label: string
}

defineProps<{
  items: NavItem[]
  activeKey: string
}>()

const emit = defineEmits<{
  navigate: [key: string]
}>()
</script>

<template>
  <nav class="nav" aria-label="主导航">
    <button
      v-for="item in items"
      :key="item.key"
      class="nav-item nav-button"
      :class="{ active: item.key === activeKey }"
      type="button"
      @click="emit('navigate', item.key)"
    >
      {{ item.label }}
    </button>
  </nav>
</template>

<style scoped>
.nav-button {
  width: 100%;
  text-align: left;
  border: 0;
  background: transparent;
}
</style>
