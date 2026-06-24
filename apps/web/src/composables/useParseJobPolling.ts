import { onBeforeUnmount, ref } from 'vue'

import type { ParseJob } from '../api/types'

const TERMINAL_STATUSES = new Set(['parsed', 'failed'])

export function useParseJobPolling(
  fetchJob: (jobId: string) => Promise<ParseJob>,
  onUpdate: (job: ParseJob) => void | Promise<void>,
  onError?: (error: unknown) => void,
) {
  const isPolling = ref(false)
  let timer: number | undefined
  let activeJobId: string | undefined
  let attempts = 0

  async function tick() {
    if (activeJobId === undefined) {
      return
    }
    attempts += 1
    try {
      const job = await fetchJob(activeJobId)
      await onUpdate(job)
      // 到达终态或超过轮询上限都立即停表，避免后台任务异常时无限请求。
      if (TERMINAL_STATUSES.has(job.status) || attempts >= 120) {
        stopPolling()
        return
      }
    } catch (error) {
      stopPolling()
      onError?.(error)
      return
    }
    timer = window.setTimeout(tick, 2000)
  }

  function startPolling(jobId: string) {
    stopPolling()
    activeJobId = jobId
    attempts = 0
    isPolling.value = true
    timer = window.setTimeout(tick, 1000)
  }

  function stopPolling() {
    if (timer !== undefined) {
      window.clearTimeout(timer)
    }
    timer = undefined
    activeJobId = undefined
    attempts = 0
    isPolling.value = false
  }

  // 组件销毁时统一清理定时器，避免离开页面后继续更新已卸载状态。
  onBeforeUnmount(stopPolling)

  return { isPolling, startPolling, stopPolling }
}
