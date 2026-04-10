<template>
  <el-card class="signal-list">
    <template #header>
      <div class="card-header">
        <span>信号列表</span>
        <el-tag :type="signals.length ? 'success' : 'info'" size="small">
          {{ signals.length }} 个信号
        </el-tag>
      </div>
    </template>
    <el-table :data="signals" size="small" max-height="300" style="width: 100%">
      <el-table-column prop="timestamp" label="时间" min-width="120">
        <template #default="{ row }">
          {{ formatDate(row.timestamp) }}
        </template>
      </el-table-column>
      <el-table-column prop="signal_type" label="类型" min-width="100">
        <template #default="{ row }">
          <el-tag :type="getSignalTagType(row.signal_type)" size="small">
            {{ formatSignalType(row.signal_type) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="price" label="价格" min-width="100">
        <template #default="{ row }">
          {{ row.price?.toFixed(2) }}
        </template>
      </el-table-column>
      <el-table-column prop="strength" label="强度" min-width="150">
        <template #default="{ row }">
          <el-progress
            :percentage="(row.strength || 0) * 100"
            :stroke-width="6"
            :show-text="false"
          />
        </template>
      </el-table-column>
    </el-table>
    <el-empty v-if="!signals.length" description="暂无信号" :image-size="60" />
  </el-card>
</template>

<script setup lang="ts">
interface Signal {
  timestamp: string
  signal_type: string
  price: number
  strength: number
}

defineProps<{
  signals: Signal[]
}>()

const formatDate = (ts: string) => ts?.split('T')[0] || ''

const formatSignalType = (type: string) => {
  const map: Record<string, string> = {
    BUY_1: '一买', BUY_2: '二买', BUY_3: '三买',
    SELL_1: '一卖', SELL_2: '二卖', SELL_3: '三卖',
  }
  return map[type] || type
}

const getSignalTagType = (type: string) => {
  return type.includes('BUY') ? 'danger' : 'success'
}
</script>

<style scoped>
.signal-list {
  margin-top: 16px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
