<script setup lang="ts">
import {
  NConfigProvider,
  NDialogProvider,
  NMessageProvider,
  NNotificationProvider,
  dateZhCN,
  zhCN,
  type GlobalThemeOverrides,
} from 'naive-ui'

const themeOverrides: GlobalThemeOverrides = {
  common: {
    primaryColor: '#18a058',
    primaryColorHover: '#36ad6a',
    primaryColorPressed: '#0c7a43',
    infoColor: '#2080f0',
    successColor: '#18a058',
    warningColor: '#f59e0b',
    errorColor: '#d03050',
    borderRadius: '8px',
    fontFamily:
      '"Segoe UI", "Microsoft YaHei", "PingFang SC", "Hiragino Sans GB", sans-serif',
    fontFamilyMono: 'ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace',
  },
  Card: {
    borderRadius: '16px',
    color: '#ffffff',
    borderColor: '#e5e7eb',
  },
  Layout: {
    color: '#f5f7fa',
    siderColor: '#f5f7fa',
    headerColor: '#ffffff',
  },
  Button: {
    borderRadiusMedium: '8px',
    borderRadiusLarge: '8px',
  },
  Tag: {
    borderRadius: '6px',
  },
}
</script>

<template>
  <NConfigProvider :theme-overrides="themeOverrides" :locale="zhCN" :date-locale="dateZhCN">
    <NMessageProvider>
      <NDialogProvider>
        <NNotificationProvider>
          <slot />
        </NNotificationProvider>
      </NDialogProvider>
    </NMessageProvider>
  </NConfigProvider>
</template>
