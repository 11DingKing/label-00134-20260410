/**
 * 缠论分析 Store
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getAnalysis, runAnalysis, getSignals, getFullAnalysis, type AnalysisResult, type Signal } from '@/api/analysis'

export const useAnalysisStore = defineStore('analysis', () => {
  const result = ref<AnalysisResult | null>(null)
  const fullResult = ref<AnalysisResult | null>(null)
  const signals = ref<Signal[]>([])
  const loading = ref(false)
  
  // 保存当前分析的股票和周期（避免切换 tab 后丢失）
  const currentCode = ref('')
  const currentPeriod = ref('daily')

  const loadAnalysis = async (code: string, period?: string) => {
    loading.value = true
    try {
      const data = await getAnalysis(code, period)
      result.value = data as unknown as AnalysisResult
    } finally {
      loading.value = false
    }
  }

  const executeAnalysis = async (code: string, period?: string) => {
    loading.value = true
    try {
      const data = await runAnalysis(code, period)
      result.value = data as unknown as AnalysisResult
    } finally {
      loading.value = false
    }
  }

  const loadFullAnalysis = async (code: string, period?: string) => {
    loading.value = true
    try {
      const data = await getFullAnalysis(code, period)
      fullResult.value = data as unknown as AnalysisResult
      return data
    } finally {
      loading.value = false
    }
  }

  const loadSignals = async (code: string, period?: string) => {
    const data = await getSignals(code, period) as { signals?: Signal[] } | Signal[]
    if (Array.isArray(data)) {
      signals.value = data
    } else if (data && 'signals' in data) {
      signals.value = data.signals || []
    } else {
      signals.value = []
    }
  }

  const clearData = () => {
    result.value = null
    fullResult.value = null
    signals.value = []
    currentCode.value = ''
    currentPeriod.value = 'daily'
  }

  const setCurrentStock = (code: string, period: string) => {
    currentCode.value = code
    currentPeriod.value = period
  }

  return {
    result,
    fullResult,
    signals,
    loading,
    currentCode,
    currentPeriod,
    loadAnalysis,
    executeAnalysis,
    loadFullAnalysis,
    loadSignals,
    clearData,
    setCurrentStock,
  }
})
