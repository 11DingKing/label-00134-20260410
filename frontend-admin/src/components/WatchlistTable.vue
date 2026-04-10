<template>
  <el-table :data="items" stripe v-loading="loading" style="width: 100%" height="100%">
    <el-table-column prop="stock_code" label="代码" min-width="100" />
    <el-table-column prop="stock_name" label="名称" min-width="120" />
    <el-table-column prop="latest_signal" label="最新信号" min-width="100">
      <template #default="{ row }">
        <el-tag
          v-if="row.latest_signal"
          :type="getSignalTagType(row.latest_signal)"
          size="small"
        >
          {{ formatSignalType(row.latest_signal) }}
        </el-tag>
        <span v-else class="no-signal">-</span>
      </template>
    </el-table-column>
    <el-table-column prop="signal_strength" label="信号强度" min-width="150">
      <template #default="{ row }">
        <el-progress
          v-if="row.signal_strength"
          :percentage="(row.signal_strength || 0) * 100"
          :stroke-width="8"
          :show-text="false"
          :color="getProgressColor(row.signal_strength)"
        />
        <span v-else class="no-signal">-</span>
      </template>
    </el-table-column>
    <el-table-column prop="added_at" label="添加时间" min-width="120">
      <template #default="{ row }">
        {{ formatDate(row.added_at) }}
      </template>
    </el-table-column>
    <el-table-column label="操作" width="150" fixed="right">
      <template #default="{ row }">
        <el-button type="primary" link size="small" @click="$emit('analyze', row.stock_code)">
          分析
        </el-button>
        <el-popconfirm
          title="确定删除该自选股？"
          @confirm="$emit('remove', row.stock_code)"
        >
          <template #reference>
            <el-button type="danger" link size="small">删除</el-button>
          </template>
        </el-popconfirm>
      </template>
    </el-table-column>
  </el-table>
</template>

<script setup lang="ts">
interface WatchlistItem {
  id: number
  stock_code: string
  stock_name: string
  latest_signal?: string
  signal_strength?: number
  added_at: string
}

defineProps<{
  items: WatchlistItem[]
  loading: boolean
}>()

defineEmits<{
  (e: 'analyze', code: string): void
  (e: 'remove', code: string): void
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
  return type?.includes('BUY') ? 'danger' : 'success'
}

const getProgressColor = (strength: number) => {
  if (strength >= 0.7) return '#f5222d'
  if (strength >= 0.4) return '#faad14'
  return '#52c41a'
}
</script>

<style scoped>
.no-signal {
  color: #bfbfbf;
}
</style>
