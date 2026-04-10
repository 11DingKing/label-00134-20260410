/**
 * 股票数据 Store
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getCandles, fetchStock, type Candle, type FetchParams } from '@/api/stock'

export const useStockStore = defineStore('stock', () => {
  const candles = ref<Candle[]>([])
  const loading = ref(false)
  const currentCode = ref('')
  const currentPeriod = ref('daily')

  const loadCandles = async (code: string, params?: FetchParams) => {
    loading.value = true
    try {
      const response = await getCandles(code, params)
      candles.value = (response as any).candles || response as unknown as Candle[]
      currentCode.value = code
      if (params?.period) currentPeriod.value = params.period
    } finally {
      loading.value = false
    }
  }

  const refreshData = async (code: string, params?: FetchParams) => {
    loading.value = true
    try {
      await fetchStock(code, params)
      await loadCandles(code, params)
    } finally {
      loading.value = false
    }
  }

  return {
    candles,
    loading,
    currentCode,
    currentPeriod,
    loadCandles,
    refreshData,
  }
})
