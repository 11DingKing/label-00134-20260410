/**
 * 回测 Store
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { runBacktest, getBacktestReport, type BacktestConfig, type BacktestResult } from '@/api/backtest'

export const useBacktestStore = defineStore('backtest', () => {
  const result = ref<BacktestResult | null>(null)
  const loading = ref(false)

  const executeBacktest = async (config: BacktestConfig) => {
    loading.value = true
    try {
      const data = await runBacktest(config)
      result.value = data as unknown as BacktestResult
    } finally {
      loading.value = false
    }
  }

  const loadReport = async (id: string) => {
    loading.value = true
    try {
      const data = await getBacktestReport(id)
      result.value = data as unknown as BacktestResult
    } finally {
      loading.value = false
    }
  }

  const clearResult = () => {
    result.value = null
  }

  return {
    result,
    loading,
    executeBacktest,
    loadReport,
    clearResult,
  }
})
