<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="16" class="stat-row">
      <el-col :xs="12" :sm="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%)">
            <el-icon :size="28" color="#1890ff"><Star /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ watchlistCount }}</div>
            <div class="stat-label">自选股数量</div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #fff1f0 0%, #ffccc7 100%)">
            <el-icon :size="28" color="#f5222d"><TrendCharts /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ buySignalCount }}</div>
            <div class="stat-label">买入信号</div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #f6ffed 0%, #d9f7be 100%)">
            <el-icon :size="28" color="#52c41a"><Sell /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ sellSignalCount }}</div>
            <div class="stat-label">卖出信号</div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #fff7e6 0%, #ffe7ba 100%)">
            <el-icon :size="28" color="#faad14"><Timer /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value date-value">{{ todayDate }}</div>
            <div class="stat-label">当前日期</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 快捷操作 + 系统信息（同一行） -->
    <el-row :gutter="16" class="middle-row">
      <el-col :xs="24" :lg="12">
        <el-card class="quick-card">
          <template #header>
            <span class="section-title">快捷操作</span>
          </template>
          <div class="quick-actions">
            <div class="action-item" @click="$router.push('/analysis')">
              <div class="action-icon" style="background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%)">
                <el-icon :size="28" color="#fff"><DataAnalysis /></el-icon>
              </div>
              <span class="action-label">股票分析</span>
            </div>
            <div class="action-item" @click="$router.push('/watchlist')">
              <div class="action-icon" style="background: linear-gradient(135deg, #52c41a 0%, #389e0d 100%)">
                <el-icon :size="28" color="#fff"><Star /></el-icon>
              </div>
              <span class="action-label">自选管理</span>
            </div>
            <div class="action-item" @click="$router.push('/backtest')">
              <div class="action-icon" style="background: linear-gradient(135deg, #faad14 0%, #d48806 100%)">
                <el-icon :size="28" color="#fff"><Timer /></el-icon>
              </div>
              <span class="action-label">策略回测</span>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :lg="12">
        <el-card class="info-card">
          <template #header>
            <span class="section-title">系统信息</span>
          </template>
          <el-descriptions :column="2" size="default" border>
            <el-descriptions-item label="系统版本">
              <el-tag type="success" size="small">v1.0.0</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="分析引擎">缠论核心引擎</el-descriptions-item>
            <el-descriptions-item label="支持周期" :span="2">
              <el-space wrap>
                <el-tag size="small">日线</el-tag>
                <el-tag size="small">周线</el-tag>
                <el-tag size="small">30分钟</el-tag>
                <el-tag size="small">60分钟</el-tag>
              </el-space>
            </el-descriptions-item>
            <el-descriptions-item label="信号类型" :span="2">
              <el-space wrap>
                <el-tag type="danger" size="small">一买</el-tag>
                <el-tag type="danger" size="small">二买</el-tag>
                <el-tag type="danger" size="small">三买</el-tag>
                <el-tag type="success" size="small">一卖</el-tag>
                <el-tag type="success" size="small">二卖</el-tag>
                <el-tag type="success" size="small">三卖</el-tag>
              </el-space>
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>

    <!-- 自选股概览（充满剩余空间） -->
    <el-card class="overview-card">
      <template #header>
        <div class="card-header">
          <span class="section-title">自选股概览</span>
          <el-button type="primary" link @click="$router.push('/watchlist')">
            查看全部 <el-icon><ArrowRight /></el-icon>
          </el-button>
        </div>
      </template>
      <el-table :data="topWatchlist" size="default" v-loading="loading" stripe style="width: 100%" height="100%">
        <el-table-column prop="stock_code" label="代码" min-width="100" />
        <el-table-column prop="stock_name" label="名称" min-width="120" />
        <el-table-column prop="latest_signal" label="最新信号" min-width="100">
          <template #default="{ row }">
            <el-tag
              v-if="row.latest_signal"
              :type="row.latest_signal.includes('BUY') ? 'danger' : 'success'"
              size="default"
            >
              {{ formatSignal(row.latest_signal) }}
            </el-tag>
            <span v-else style="color: #bfbfbf">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="signal_strength" label="信号强度" min-width="150">
          <template #default="{ row }">
            <el-progress
              v-if="row.signal_strength"
              :percentage="(row.signal_strength || 0) * 100"
              :stroke-width="8"
              :show-text="false"
            />
            <span v-else style="color: #bfbfbf">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="added_at" label="添加时间" min-width="120">
          <template #default="{ row }">
            {{ row.added_at?.split('T')[0] || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              link
              @click="$router.push({ path: '/analysis', query: { code: row.stock_code } })"
            >
              分析
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="!loading && !topWatchlist.length" description="暂无自选股" :image-size="80" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useWatchlistStore } from '@/stores'

const watchlistStore = useWatchlistStore()

const loading = computed(() => watchlistStore.loading)
const topWatchlist = computed(() => watchlistStore.items)
const watchlistCount = computed(() => watchlistStore.items.length)

const buySignalCount = computed(() =>
  watchlistStore.items.filter(i => i.latest_signal?.includes('BUY')).length
)
const sellSignalCount = computed(() =>
  watchlistStore.items.filter(i => i.latest_signal?.includes('SELL')).length
)

const todayDate = new Date().toLocaleDateString('zh-CN')

const formatSignal = (s: string) => {
  const map: Record<string, string> = {
    BUY_1: '一买', BUY_2: '二买', BUY_3: '三买',
    SELL_1: '一卖', SELL_2: '二卖', SELL_3: '三卖',
  }
  return map[s] || s
}

onMounted(() => {
  watchlistStore.loadWatchlist()
})
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
  min-height: calc(100vh - 120px);
}

.stat-row {
  margin-bottom: 0;
  flex-shrink: 0;
}

.stat-card {
  transition: transform 0.2s, box-shadow 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.stat-card :deep(.el-card__body) {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-content {
  flex: 1;
  min-width: 0;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #262626;
  line-height: 1.2;
}

.stat-value.date-value {
  font-size: 18px;
}

.stat-label {
  font-size: 14px;
  color: #8c8c8c;
  margin-top: 4px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #262626;
}

.middle-row {
  flex-shrink: 0;
}

.middle-row .el-col {
  display: flex;
}

.quick-card, .info-card {
  background: #fff;
  flex: 1;
  display: flex;
  flex-direction: column;
}

.quick-card :deep(.el-card__body),
.info-card :deep(.el-card__body) {
  flex: 1;
  display: flex;
  align-items: center;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.quick-actions {
  display: flex;
  gap: 24px;
  justify-content: center;
  width: 100%;
  padding: 8px 0;
}

.action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 12px 24px;
  border-radius: 12px;
  transition: background 0.2s, transform 0.2s;
}

.action-item:hover {
  background: #f5f5f5;
  transform: translateY(-2px);
}

.action-icon {
  width: 52px;
  height: 52px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.action-label {
  font-size: 14px;
  font-weight: 500;
  color: #262626;
}

.info-card :deep(.el-card__body) {
  justify-content: center;
}

.info-card :deep(.el-descriptions) {
  width: 100%;
}

.info-card :deep(.el-descriptions__label) {
  font-weight: 500;
}

.overview-card {
  background: #fff;
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.overview-card :deep(.el-card__body) {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  padding: 16px;
}

.overview-card :deep(.el-table) {
  flex: 1;
  border-radius: 8px;
}

@media (max-width: 1200px) {
  .middle-row .el-col {
    margin-bottom: 16px;
  }
}

@media (max-width: 768px) {
  .stat-card :deep(.el-card__body) {
    padding: 16px;
  }
  
  .stat-icon {
    width: 48px;
    height: 48px;
  }
  
  .stat-value {
    font-size: 22px;
  }
  
  .quick-actions {
    flex-wrap: wrap;
    gap: 12px;
  }
  
  .action-item {
    padding: 10px 16px;
  }
  
  .action-icon {
    width: 44px;
    height: 44px;
    border-radius: 10px;
  }
}
</style>
