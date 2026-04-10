<template>
  <div ref="chartRef" class="kline-chart"></div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import * as echarts from 'echarts'

interface Candle {
  timestamp: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}

interface Fractal {
  index: number
  type: string
  price: number
}

interface Bi {
  start_index: number
  end_index: number
  direction: string
  start_price: number
  end_price: number
}

interface Zhongshu {
  start_index: number
  end_index: number
  high: number
  low: number
}

interface Signal {
  index: number
  signal_type: string
  price: number
  strength?: number
}

interface MACDData {
  dif: number[]
  dea: number[]
  macd: number[]
}

const props = defineProps<{
  candles: Candle[]
  fractals?: Fractal[]
  bis?: Bi[]
  zhongshus?: Zhongshu[]
  signals?: Signal[]
  showMACD?: boolean
}>()

// 计算 MACD 指标
const calculateMACD = (closes: number[], fast = 12, slow = 26, signal = 9): MACDData => {
  const emaFast: number[] = []
  const emaSlow: number[] = []
  const dif: number[] = []
  const dea: number[] = []
  const macd: number[] = []

  const calcEMA = (data: number[], period: number): number[] => {
    const result: number[] = []
    const multiplier = 2 / (period + 1)

    for (let i = 0; i < data.length; i++) {
      if (i === 0) {
        result.push(data[0])
      } else {
        result.push((data[i] - result[i - 1]) * multiplier + result[i - 1])
      }
    }
    return result
  }

  const emaFastArr = calcEMA(closes, fast)
  const emaSlowArr = calcEMA(closes, slow)

  for (let i = 0; i < closes.length; i++) {
    const difValue = emaFastArr[i] - emaSlowArr[i]
    dif.push(difValue)
  }

  const deaArr = calcEMA(dif, signal)

  for (let i = 0; i < closes.length; i++) {
    dea.push(deaArr[i])
    macd.push((dif[i] - deaArr[i]) * 2)
  }

  return { dif, dea, macd }
}

// 计算 MACD 数据
const macdData = computed(() => {
  if (!props.candles.length) return { dif: [], dea: [], macd: [] }
  const closes = props.candles.map(c => c.close)
  return calculateMACD(closes)
})

const chartRef = ref<HTMLElement>()
let chart: echarts.ECharts | null = null

const initChart = () => {
  if (!chartRef.value) return
  chart = echarts.init(chartRef.value)
  updateChart()
}

const updateChart = () => {
  if (!chart || !props.candles.length) return

  const showMACD = props.showMACD !== false
  const dates = props.candles.map(c => c.timestamp.split('T')[0])
  const ohlc = props.candles.map(c => [c.open, c.close, c.low, c.high])
  const volumes = props.candles.map(c => c.volume)

  // 笔的线段数据
  const biLines: any[] = []
  if (props.bis) {
    props.bis.forEach(bi => {
      biLines.push({
        type: 'line',
        coordinateSystem: 'cartesian2d',
        xAxisIndex: 0,
        yAxisIndex: 0,
        data: [
          [bi.start_index, bi.start_price],
          [bi.end_index, bi.end_price],
        ],
        lineStyle: {
          color: bi.direction === 'UP' ? '#f5222d' : '#52c41a',
          width: 2,
        },
        z: 10,
      })
    })
  }

  // 中枢矩形标记区域
  const zhongshuMarkAreas: any[] = []
  if (props.zhongshus) {
    props.zhongshus.forEach(zs => {
      zhongshuMarkAreas.push([
        {
          xAxis: zs.start_index,
          yAxis: zs.high,
          itemStyle: {
            color: 'rgba(250, 173, 20, 0.15)',
            borderColor: '#faad14',
            borderWidth: 1,
          },
        },
        {
          xAxis: zs.end_index,
          yAxis: zs.low,
        },
      ])
    })
  }

  // 买卖点标记 - 增强显示
  const signalMarkers: any[] = []
  if (props.signals) {
    props.signals.forEach(sig => {
      const isBuy = sig.signal_type.includes('BUY')
      const signalLevel = sig.signal_type.replace('BUY_', '').replace('SELL_', '')
      
      // 根据信号类型设置不同的颜色和大小
      let color = isBuy ? '#f5222d' : '#52c41a'
      let size = 18
      if (signalLevel === '1') {
        size = 24  // 第一类买卖点最大
        color = isBuy ? '#ff4d4f' : '#389e0d'
      } else if (signalLevel === '2') {
        size = 20
        color = isBuy ? '#ff7875' : '#52c41a'
      } else {
        size = 16
        color = isBuy ? '#ffa39e' : '#95de64'
      }

      signalMarkers.push({
        coord: [sig.index, sig.price],
        value: sig.signal_type.replace('_', ''),
        symbol: isBuy ? 'triangle' : 'pin',
        symbolSize: size,
        symbolRotate: isBuy ? 0 : 180,
        itemStyle: {
          color: color,
          shadowBlur: 5,
          shadowColor: color,
        },
        label: {
          show: true,
          position: isBuy ? 'bottom' : 'top',
          formatter: sig.signal_type.replace('BUY_', 'B').replace('SELL_', 'S'),
          fontSize: 10,
          fontWeight: 'bold',
          color: color,
        },
      })
    })
  }

  // 分型标记
  const fractalMarkers: any[] = []
  if (props.fractals) {
    props.fractals.forEach(f => {
      const isTop = f.type === 'TOP'
      fractalMarkers.push({
        coord: [f.index, f.price],
        symbol: isTop ? 'arrow' : 'arrow',
        symbolSize: 8,
        symbolRotate: isTop ? 180 : 0,
        itemStyle: {
          color: isTop ? '#722ed1' : '#13c2c2',
        },
      })
    })
  }

  // 根据是否显示 MACD 调整布局
  const gridConfig = showMACD ? [
    { left: 80, right: 60, top: 50, height: '40%' },
    { left: 80, right: 60, top: '55%', height: '15%' },
    { left: 80, right: 60, top: '75%', height: '15%' },
  ] : [
    { left: 80, right: 60, top: 50, height: '55%' },
    { left: 80, right: 60, top: '72%', height: '18%' },
  ]

  const xAxisConfig: any[] = showMACD ? [
    { type: 'category', data: dates, gridIndex: 0, axisLine: { lineStyle: { color: '#8c8c8c' } }, axisLabel: { show: false } },
    { type: 'category', data: dates, gridIndex: 1, axisLine: { lineStyle: { color: '#8c8c8c' } }, axisLabel: { show: false } },
    { type: 'category', data: dates, gridIndex: 2, axisLine: { lineStyle: { color: '#8c8c8c' } } },
  ] : [
    { type: 'category', data: dates, gridIndex: 0, axisLine: { lineStyle: { color: '#8c8c8c' } } },
    { type: 'category', data: dates, gridIndex: 1, axisLine: { lineStyle: { color: '#8c8c8c' } } },
  ]

  const yAxisConfig: any[] = showMACD ? [
    {
      type: 'value', gridIndex: 0, scale: true,
      splitLine: { lineStyle: { color: '#f0f0f0' } },
      axisLabel: { formatter: (v: number) => v.toFixed(2) },
      min: (value: { min: number }) => (value.min * 0.98).toFixed(2),
      max: (value: { max: number }) => (value.max * 1.02).toFixed(2),
    },
    { type: 'value', gridIndex: 1, scale: true, splitLine: { lineStyle: { color: '#f0f0f0' } } },
    { type: 'value', gridIndex: 2, scale: true, splitLine: { lineStyle: { color: '#f0f0f0' } } },
  ] : [
    {
      type: 'value', gridIndex: 0, scale: true,
      splitLine: { lineStyle: { color: '#f0f0f0' } },
      axisLabel: { formatter: (v: number) => v.toFixed(2) },
      min: (value: { min: number }) => (value.min * 0.98).toFixed(2),
      max: (value: { max: number }) => (value.max * 1.02).toFixed(2),
    },
    { type: 'value', gridIndex: 1, scale: true, splitLine: { lineStyle: { color: '#f0f0f0' } } },
  ]

  const dataZoomXAxisIndex = showMACD ? [0, 1, 2] : [0, 1]

  // 基础系列
  const series: any[] = [
    {
      name: 'K线',
      type: 'candlestick',
      data: ohlc,
      xAxisIndex: 0,
      yAxisIndex: 0,
      itemStyle: {
        color: '#f5222d',
        color0: '#52c41a',
        borderColor: '#f5222d',
        borderColor0: '#52c41a',
      },
      markPoint: signalMarkers.length ? {
        data: signalMarkers,
        animation: false,
      } : undefined,
      markArea: zhongshuMarkAreas.length ? {
        silent: true,
        data: zhongshuMarkAreas,
      } : undefined,
    },
    {
      name: '成交量',
      type: 'bar',
      data: volumes,
      xAxisIndex: 1,
      yAxisIndex: 1,
      itemStyle: {
        color: (params: any) => {
          const idx = params.dataIndex
          return props.candles[idx].close >= props.candles[idx].open ? '#f5222d' : '#52c41a'
        },
      },
    },
  ]

  // 添加笔
  biLines.forEach((line, i) => {
    series.push({
      name: `笔${i}`,
      type: 'line',
      data: line.data,
      xAxisIndex: 0,
      yAxisIndex: 0,
      lineStyle: line.lineStyle,
      symbol: 'circle',
      symbolSize: 4,
      showSymbol: false,
      z: 10,
    })
  })

  // 添加 MACD 系列
  if (showMACD) {
    const { dif, dea, macd } = macdData.value

    series.push(
      {
        name: 'DIF',
        type: 'line',
        data: dif,
        xAxisIndex: 2,
        yAxisIndex: 2,
        lineStyle: { color: '#2196F3', width: 1 },
        symbol: 'none',
      },
      {
        name: 'DEA',
        type: 'line',
        data: dea,
        xAxisIndex: 2,
        yAxisIndex: 2,
        lineStyle: { color: '#FF9800', width: 1 },
        symbol: 'none',
      },
      {
        name: 'MACD',
        type: 'bar',
        data: macd.map((v, i) => ({
          value: v,
          itemStyle: { color: v >= 0 ? '#f5222d' : '#52c41a' },
        })),
        xAxisIndex: 2,
        yAxisIndex: 2,
      }
    )
  }

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' },
      formatter: (params: any) => {
        if (!Array.isArray(params) || params.length === 0) return ''
        
        const date = params[0].axisValue
        let html = `<div style="font-weight:bold;margin-bottom:8px">${date}</div>`
        
        params.forEach((item: any) => {
          if (item.seriesName === 'K线' && Array.isArray(item.data)) {
            const [open, close, low, high] = item.data
            html += `<div>开: ${open?.toFixed(2)} 高: ${high?.toFixed(2)}</div>`
            html += `<div>低: ${low?.toFixed(2)} 收: ${close?.toFixed(2)}</div>`
          } else if (item.seriesName === '成交量') {
            html += `<div>成交量: ${(item.data / 10000).toFixed(0)}万</div>`
          } else if (['DIF', 'DEA', 'MACD'].includes(item.seriesName)) {
            const value = typeof item.data === 'object' ? item.data.value : item.data
            html += `<div>${item.seriesName}: ${value?.toFixed(4)}</div>`
          }
        })
        
        return html
      },
    },
    legend: {
      data: showMACD ? ['K线', '成交量', 'DIF', 'DEA', 'MACD'] : ['K线', '成交量'],
      top: 10,
      textStyle: { fontSize: 12 },
    },
    grid: gridConfig,
    xAxis: xAxisConfig,
    yAxis: yAxisConfig,
    dataZoom: [
      { type: 'inside', xAxisIndex: dataZoomXAxisIndex, start: 70, end: 100 },
      { type: 'slider', xAxisIndex: dataZoomXAxisIndex, start: 70, end: 100, top: '93%' },
    ],
    series,
  }

  chart.setOption(option, true)
}

const handleResize = () => {
  chart?.resize()
}

watch(() => props.candles, updateChart, { deep: true })
watch(() => props.bis, updateChart, { deep: true })
watch(() => props.zhongshus, updateChart, { deep: true })
watch(() => props.signals, updateChart, { deep: true })

onMounted(() => {
  initChart()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chart?.dispose()
})
</script>

<style scoped>
.kline-chart {
  width: 100%;
  height: 600px;
  min-height: 500px;
}
</style>
