<template>
  <div class="stock-analysis">
    <!-- 搜索栏 -->
    <el-card class="search-card">
      <el-form :inline="true" @submit.prevent="handleAnalyze">
        <el-form-item label="股票代码">
          <el-input
            v-model="stockCode"
            placeholder="如: 000001"
            style="width: 150px"
            clearable
          />
        </el-form-item>
        <el-form-item label="周期">
          <el-select v-model="period" style="width: 120px">
            <el-option label="日线" value="daily" />
            <el-option label="周线" value="weekly" />
            <el-option label="30分钟" value="30min" />
            <el-option label="60分钟" value="60min" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleAnalyze">
            <el-icon><Search /></el-icon>
            分析
          </el-button>
          <el-button @click="handleRefresh" :loading="refreshing">
            <el-icon><Refresh /></el-icon>
            刷新数据
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- K线图表 -->
    <el-card class="chart-card" v-loading="loading">
      <template #header>
        <div class="card-header">
          <span>{{ chartTitle }}</span>
          <span v-if="analysisResult" class="update-time">
            更新时间: {{ formatDate(analysisResult.updated_at) }}
          </span>
        </div>
      </template>
      <KLineChart
        v-if="candles.length"
        :candles="candles"
        :bis="bisWithIndex"
        :zhongshus="zhongshusWithIndex"
        :signals="signalMarkers"
        :showMACD="true"
      />
      <el-empty v-else description="暂无数据" />
    </el-card>

    <!-- 信号列表 -->
    <SignalList :signals="signals" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import KLineChart from '@/components/KLineChart.vue'
import SignalList from '@/components/SignalList.vue'
import { useStockStore, useAnalysisStore } from '@/stores'

const route = useRoute()
const stockStore = useStockStore()
const analysisStore = useAnalysisStore()

const stockCode = ref('')
const period = ref('daily')
const loading = ref(false)
const refreshing = ref(false)

const candles = computed(() => stockStore.candles)
const analysisResult = computed(() => analysisStore.fullResult)
const signals = computed(() => analysisStore.signals)

// 使用 store 中的状态（切换 tab 后不丢失）
const currentStockCode = computed(() => analysisStore.currentCode)
const currentPeriod = computed(() => analysisStore.currentPeriod)

const chartTitle = computed(() => {
  if (currentStockCode.value && currentPeriod.value) {
    const periodMap: Record<string, string> = {
      daily: '日线', weekly: '周线', '30min': '30分钟', '60min': '60分钟',
    }
    return `${currentStockCode.value} - ${periodMap[currentPeriod.value] || currentPeriod.value}`
  }
  return '请输入股票代码进行分析'
})

// 将时间戳转换为 K 线索引
const findCandleIndex = (timestamp: string): number => {
  if (!candles.value.length || !timestamp) return -1
  const dateStr = timestamp.split('T')[0]
  const idx = candles.value.findIndex(c => c.timestamp.startsWith(dateStr))
  return idx >= 0 ? idx : -1
}

// 转换笔数据（后端返回时间戳，前端需要索引）
const bisWithIndex = computed(() => {
  if (!analysisResult.value?.bis || !candles.value.length) return []
  const result: any[] = []
  for (const b of analysisResult.value.bis as any[]) {
    const startIdx = findCandleIndex(b.start_time)
    const endIdx = findCandleIndex(b.end_time)
    if (startIdx >= 0 && endIdx >= 0) {
      result.push({
        start_index: startIdx,
        end_index: endIdx,
        direction: b.direction?.toUpperCase() || 'UP',
        start_price: b.start_price,
        end_price: b.end_price,
      })
    }
  }
  return result
})

// 转换中枢数据
const zhongshusWithIndex = computed(() => {
  if (!analysisResult.value?.zhongshus || !candles.value.length) return []
  const result: any[] = []
  for (const z of analysisResult.value.zhongshus as any[]) {
    const startIdx = findCandleIndex(z.start_time)
    const endIdx = findCandleIndex(z.end_time)
    if (startIdx >= 0 && endIdx >= 0) {
      result.push({
        start_index: startIdx,
        end_index: endIdx,
        high: z.high,
        low: z.low,
      })
    }
  }
  return result
})

const signalMarkers = computed(() => {
  if (!signals.value || !candles.value.length) return []
  const result: any[] = []
  for (const s of signals.value) {
    const idx = findCandleIndex(s.timestamp)
    if (idx >= 0) {
      result.push({ 
        index: idx, 
        signal_type: s.signal_type, 
        price: s.price,
        strength: s.strength,
      })
    }
  }
  return result
})

const formatDate = (ts: string) => ts?.replace('T', ' ').slice(0, 19) || ''

const handleAnalyze = async () => {
  if (!stockCode.value) {
    ElMessage.warning('请输入股票代码')
    return
  }
  
  // 保存当前分析状态到 store
  analysisStore.setCurrentStock(stockCode.value, period.value)
  loading.value = true
  
  try {
    // 1. 加载K线数据
    await stockStore.loadCandles(stockCode.value, { period: period.value })
    
    // 2. 执行缠论分析
    await analysisStore.executeAnalysis(stockCode.value, period.value)
    
    // 3. 获取完整分析结果（包含笔、中枢等）
    await analysisStore.loadFullAnalysis(stockCode.value, period.value)
    
    // 4. 获取信号列表
    await analysisStore.loadSignals(stockCode.value, period.value)
    
    ElMessage.success('分析完成')
  } catch (e: any) {
    console.error('分析失败:', e)
  } finally {
    loading.value = false
  }
}

const handleRefresh = async () => {
  if (!stockCode.value) {
    ElMessage.warning('请输入股票代码')
    return
  }
  
  analysisStore.setCurrentStock(stockCode.value, period.value)
  refreshing.value = true
  
  try {
    await stockStore.refreshData(stockCode.value, { period: period.value })
    await analysisStore.executeAnalysis(stockCode.value, period.value)
    await analysisStore.loadFullAnalysis(stockCode.value, period.value)
    await analysisStore.loadSignals(stockCode.value, period.value)
    ElMessage.success('数据已刷新')
  } catch (e: any) {
    console.error('刷新失败:', e)
  } finally {
    refreshing.value = false
  }
}

onMounted(() => {
  // 恢复之前的分析状态
  if (analysisStore.currentCode) {
    stockCode.value = analysisStore.currentCode
    period.value = analysisStore.currentPeriod
  }
  
  // 从路由参数加载
  const code = route.query.code as string
  if (code) {
    stockCode.value = code
    handleAnalyze()
  }
})

watch(() => route.query.code, (newCode) => {
  if (newCode && typeof newCode === 'string' && newCode !== stockCode.value) {
    stockCode.value = newCode
    handleAnalyze()
  }
})
</script>

<style scoped>
.stock-analysis {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.search-card {
  background: #fff;
}
.chart-card {
  background: #fff;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.update-time {
  font-size: 12px;
  color: #8c8c8c;
}
</style>
