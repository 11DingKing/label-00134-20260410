<template>
  <div class="backtest-page">
    <!-- 配置表单 -->
    <el-card class="config-card">
      <template #header>回测配置</template>
      <el-form :model="config" label-width="100px" :inline="false">
        <el-row :gutter="24">
          <el-col :span="8">
            <el-form-item label="股票代码" required>
              <el-input v-model="config.stock_code" placeholder="如: 000001" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="周期">
              <el-select v-model="config.period" style="width: 100%">
                <el-option label="日线" value="daily" />
                <el-option label="周线" value="weekly" />
                <el-option label="30分钟" value="30min" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="初始资金">
              <el-input-number
                v-model="config.initial_capital"
                :min="10000"
                :step="10000"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="24">
          <el-col :span="8">
            <el-form-item label="开始日期" required>
              <el-date-picker
                v-model="config.start_date"
                type="date"
                placeholder="选择日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="结束日期" required>
              <el-date-picker
                v-model="config.end_date"
                type="date"
                placeholder="选择日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="仓位比例">
              <el-slider v-model="positionPct" :min="10" :max="100" :step="10" show-input />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleRun">
            <el-icon><VideoPlay /></el-icon>
            开始回测
          </el-button>
          <el-button @click="handleClear">
            <el-icon><Delete /></el-icon>
            清除结果
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 回测结果 -->
    <BacktestReport v-if="result" :result="result" />
    <el-empty v-else-if="!loading" description="配置参数后点击开始回测" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import BacktestReport from '@/components/BacktestReport.vue'
import { useBacktestStore } from '@/stores'

const backtestStore = useBacktestStore()

const config = ref({
  stock_code: '',
  period: 'daily',
  start_date: '',
  end_date: '',
  initial_capital: 100000,
})

const positionPct = ref(100)

const loading = computed(() => backtestStore.loading)
const result = computed(() => backtestStore.result)

const handleRun = async () => {
  if (!config.value.stock_code) {
    ElMessage.warning('请输入股票代码')
    return
  }
  if (!config.value.start_date || !config.value.end_date) {
    ElMessage.warning('请选择回测时间范围')
    return
  }

  try {
    await backtestStore.executeBacktest({
      ...config.value,
      position_size: positionPct.value / 100,
    })
    ElMessage.success('回测完成')
  } catch (e) {
    // 错误已在拦截器处理
  }
}

const handleClear = () => {
  backtestStore.clearResult()
}
</script>

<style scoped>
.backtest-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.config-card {
  background: #fff;
}
</style>
