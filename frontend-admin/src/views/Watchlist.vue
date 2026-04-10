<template>
  <div class="watchlist-page">
    <!-- 操作栏 -->
    <el-card class="action-card">
      <el-form :inline="true">
        <el-form-item label="添加自选">
          <el-input
            v-model="newCode"
            placeholder="股票代码"
            style="width: 120px"
            clearable
          />
        </el-form-item>
        <el-form-item>
          <el-input
            v-model="newName"
            placeholder="股票名称(可选)"
            style="width: 120px"
            clearable
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleAdd" :loading="adding">
            <el-icon><Plus /></el-icon>
            添加
          </el-button>
        </el-form-item>
        <el-form-item label="排序">
          <el-select v-model="sortBy" style="width: 140px" @change="loadData">
            <el-option label="添加时间" value="added_at" />
            <el-option label="信号强度" value="signal_strength" />
            <el-option label="股票代码" value="stock_code" />
          </el-select>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 自选股列表 -->
    <el-card class="list-card">
      <template #header>
        <div class="card-header">
          <span>自选股列表</span>
          <el-tag type="info" size="small">{{ items.length }} 只</el-tag>
        </div>
      </template>
      <WatchlistTable
        :items="items"
        :loading="loading"
        @analyze="handleAnalyze"
        @remove="handleRemove"
      />
      <el-empty v-if="!loading && !items.length" description="暂无自选股" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import WatchlistTable from '@/components/WatchlistTable.vue'
import { useWatchlistStore } from '@/stores'

const router = useRouter()
const watchlistStore = useWatchlistStore()

const newCode = ref('')
const newName = ref('')
const sortBy = ref('added_at')
const adding = ref(false)

const items = computed(() => watchlistStore.items)
const loading = computed(() => watchlistStore.loading)

const loadData = async () => {
  await watchlistStore.loadWatchlist(sortBy.value)
}

const handleAdd = async () => {
  if (!newCode.value) {
    ElMessage.warning('请输入股票代码')
    return
  }
  adding.value = true
  try {
    await watchlistStore.addStock({
      stock_code: newCode.value,
      stock_name: newName.value || undefined,
    })
    ElMessage.success('添加成功')
    newCode.value = ''
    newName.value = ''
  } catch (e) {
    // 错误已在拦截器处理
  } finally {
    adding.value = false
  }
}

const handleRemove = async (code: string) => {
  try {
    await watchlistStore.removeStock(code)
    ElMessage.success('删除成功')
  } catch (e) {
    // 错误已在拦截器处理
  }
}

const handleAnalyze = (code: string) => {
  router.push({ path: '/analysis', query: { code } })
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.watchlist-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
  min-height: calc(100vh - 120px);
}
.action-card {
  background: #fff;
  flex-shrink: 0;
}
.list-card {
  background: #fff;
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
}
.list-card :deep(.el-card__body) {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  padding: 0;
}
.list-card :deep(.el-table) {
  flex: 1;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
