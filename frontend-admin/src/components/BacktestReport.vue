<template>
  <div class="backtest-report" v-if="normalizedResult">
    <!-- 指标卡片 -->
    <el-row :gutter="16" class="metrics-row">
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-label">总收益率</div>
          <div class="metric-value" :class="normalizedResult.total_return >= 0 ? 'positive' : 'negative'">
            {{ formatPercent(normalizedResult.total_return) }}
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-label">年化收益</div>
          <div class="metric-value" :class="normalizedResult.annual_return >= 0 ? 'positive' : 'negative'">
            {{ formatPercent(normalizedResult.annual_return) }}
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-label">最大回撤</div>
          <div class="metric-value negative">
            {{ formatPercent(normalizedResult.max_drawdown) }}
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-label">夏普比率</div>
          <div class="metric-value">
            {{ formatNumber(normalizedResult.sharpe_ratio) }}
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="metrics-row">
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-label">胜率</div>
          <div class="metric-value">
            {{ formatPercent(normalizedResult.win_rate) }}
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-label">盈亏比</div>
          <div class="metric-value">
            {{ formatNumber(normalizedResult.profit_loss_ratio) }}
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-label">总交易次数</div>
          <div class="metric-value">{{ normalizedResult.total_trades }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-label">最终资金</div>
          <div class="metric-value">
            {{ formatCurrency(normalizedResult.final_capital) }}
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 收益曲线 -->
    <el-card class="chart-card">
      <template #header>收益曲线</template>
      <div ref="chartRef" class="equity-chart"></div>
    </el-card>

    <!-- 交易记录 -->
    <el-card class="trades-card">
      <template #header>
        <div class="card-header">
          <span>交易记录</span>
          <el-tag size="small">
            盈利 {{ normalizedResult.winning_trades }} / 亏损 {{ normalizedResult.losing_trades }}
          </el-tag>
        </div>
      </template>
      <el-table :data="normalizedResult.trades" size="small" style="width: 100%">
        <el-table-column prop="entry_time" label="买入时间" min-width="120">
          <template #default="{ row }">{{ formatDate(row.entry_time) }}</template>
        </el-table-column>
        <el-table-column prop="entry_price" label="买入价" min-width="100">
          <template #default="{ row }">{{ formatPrice(row.entry_price) }}</template>
        </el-table-column>
        <el-table-column prop="entry_signal" label="买入信号" min-width="100">
          <template #default="{ row }">
            <el-tag type="danger" size="small">{{ formatSignal(row.entry_signal) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="exit_time" label="卖出时间" min-width="120">
          <template #default="{ row }">{{ formatDate(row.exit_time) }}</template>
        </el-table-column>
        <el-table-column prop="exit_price" label="卖出价" min-width="100">
          <template #default="{ row }">{{ formatPrice(row.exit_price) }}</template>
        </el-table-column>
        <el-table-column prop="profit" label="盈亏" min-width="100">
          <template #default="{ row }">
            <span :class="(row.profit || 0) >= 0 ? 'positive' : 'negative'">
              {{ formatPrice(row.profit) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="profit_pct" label="收益率" min-width="100">
          <template #default="{ row }">
            <span :class="getProfitPctValue(row.profit_pct) >= 0 ? 'positive' : 'negative'">
              {{ formatProfitPct(row.profit_pct) }}
            </span>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="!normalizedResult.trades?.length" description="暂无交易记录（回测期间未检测到买入信号）" :image-size="80" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'

interface Trade {
  entry_time: string
  entry_price: number
  entry_signal: string
  exit_time?: string
  exit_price?: number
  profit: number
  profit_pct: number | string
}

interface PerformanceData {
  total_return: number
  annual_return: number
  max_drawdown: number
  win_rate: number
  profit_loss_ratio: number
  sharpe_ratio: number
  total_trades: number
  winning_trades: number
  losing_trades: number
}

interface SummaryData {
  final_capital: number
}

interface BacktestResultNested {
  summary?: SummaryData
  performance?: PerformanceData
  trades?: Trade[]
  equity_curve?: { timestamp: string; equity: number }[]
}

interface BacktestResultFlat extends PerformanceData {
  trades: Trade[]
  equity_curve: { timestamp: string; equity: number }[]
  final_capital: number
}

type BacktestResult = BacktestResultNested | BacktestResultFlat

const props = defineProps<{ result: BacktestResult | null }>()

const normalizedResult = computed(() => {
  if (!props.result) return null
  
  const r = props.result as any
  
  if (r.performance) {
    return {
      total_return: r.performance.total_return ?? 0,
      annual_return: r.performance.annual_return ?? 0,
      max_drawdown: r.performance.max_drawdown ?? 0,
      win_rate: r.performance.win_rate ?? 0,
      profit_loss_ratio: r.performance.profit_loss_ratio ?? 0,
      sharpe_ratio: r.performance.sharpe_ratio ?? 0,
      total_trades: r.performance.total_trades ?? 0,
      winning_trades: r.performance.winning_trades ?? 0,
      losing_trades: r.performance.losing_trades ?? 0,
      final_capital: r.summary?.final_capital ?? r.summary?.initial_capital ?? 0,
      trades: r.trades || [],
      equity_curve: r.equity_curve || [],
    }
  }
  
  return {
    total_return: r.total_return ?? 0,
    annual_return: r.annual_return ?? 0,
    max_drawdown: r.max_drawdown ?? 0,
    win_rate: r.win_rate ?? 0,
    profit_loss_ratio: r.profit_loss_ratio ?? 0,
    sharpe_ratio: r.sharpe_ratio ?? 0,
    total_trades: r.total_trades ?? 0,
    winning_trades: r.winning_trades ?? 0,
    losing_trades: r.losing_trades ?? 0,
    final_capital: r.final_capital ?? 0,
    trades: r.trades || [],
    equity_curve: r.equity_curve || [],
  }
})

const chartRef = ref<HTMLElement>()
let chart: echarts.ECharts | null = null

const formatDate = (ts: string) => ts?.split('T')[0] || '-'
const formatSignal = (s: string) => {
  const map: Record<string, string> = {
    BUY_1: '一买', BUY_2: '二买', BUY_3: '三买',
    SELL_1: '一卖', SELL_2: '二卖', SELL_3: '三卖',
  }
  return map[s] || s || '-'
}

const formatPercent = (val: number | undefined) => {
  if (val === undefined || val === null || isNaN(val)) return '0.00%'
  return `${(val * 100).toFixed(2)}%`
}

const formatNumber = (val: number | undefined) => {
  if (val === undefined || val === null || isNaN(val)) return '0.00'
  return val.toFixed(2)
}

const formatCurrency = (val: number | undefined) => {
  if (val === undefined || val === null || isNaN(val)) return '¥0.00'
  return val.toLocaleString('zh-CN', { style: 'currency', currency: 'CNY' })
}

const formatPrice = (val: number | undefined) => {
  if (val === undefined || val === null || isNaN(val)) return '-'
  return val.toFixed(2)
}

const getProfitPctValue = (val: number | string | undefined): number => {
  if (val === undefined || val === null) return 0
  if (typeof val === 'string') {
    const num = parseFloat(val.replace('%', ''))
    return isNaN(num) ? 0 : num / 100
  }
  return isNaN(val) ? 0 : val
}

const formatProfitPct = (val: number | string | undefined) => {
  if (val === undefined || val === null) return '0.00%'
  if (typeof val === 'string') return val
  if (isNaN(val)) return '0.00%'
  return `${(val * 100).toFixed(2)}%`
}

const renderChart = () => {
  if (!chartRef.value || !normalizedResult.value?.equity_curve?.length) return
  
  nextTick(() => {
    if (!chart) chart = echarts.init(chartRef.value!)
    
    const dates = normalizedResult.value!.equity_curve.map((e: { timestamp: string; equity: number }) => e.timestamp?.split('T')[0] || '')
    const values = normalizedResult.value!.equity_curve.map((e: { timestamp: string; equity: number }) => e.equity || 0)
    
    chart.setOption({
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: dates },
      yAxis: { type: 'value', scale: true },
      series: [{
        type: 'line',
        data: values,
        smooth: true,
        areaStyle: { opacity: 0.3 },
        lineStyle: { color: '#1890ff' },
        itemStyle: { color: '#1890ff' },
      }],
      grid: { left: 80, right: 30, top: 30, bottom: 40, containLabel: true },
    })
  })
}

watch(() => normalizedResult.value, renderChart, { deep: true })

onMounted(() => {
  renderChart()
  window.addEventListener('resize', () => chart?.resize())
})

onUnmounted(() => {
  chart?.dispose()
})
</script>

<style scoped>
.metrics-row { margin-bottom: 16px; }
.metric-card { text-align: center; }
.metric-label { font-size: 14px; color: #8c8c8c; margin-bottom: 8px; }
.metric-value { font-size: 24px; font-weight: 600; }
.positive { color: #f5222d; }
.negative { color: #52c41a; }
.chart-card, .trades-card { margin-top: 16px; }
.equity-chart { height: 300px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
</style>
