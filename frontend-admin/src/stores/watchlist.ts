/**
 * 自选股 Store
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getWatchlist, addToWatchlist, removeFromWatchlist, type WatchlistItem, type AddWatchlistParams } from '@/api/watchlist'

export const useWatchlistStore = defineStore('watchlist', () => {
  const items = ref<WatchlistItem[]>([])
  const loading = ref(false)

  const loadWatchlist = async (sortBy?: string) => {
    loading.value = true
    try {
      const data = await getWatchlist(sortBy)
      const response = data as any
      items.value = response.items || response as unknown as WatchlistItem[]
    } finally {
      loading.value = false
    }
  }

  const addStock = async (params: AddWatchlistParams) => {
    await addToWatchlist(params)
    await loadWatchlist()
  }

  const removeStock = async (code: string) => {
    await removeFromWatchlist(code)
    await loadWatchlist()
  }

  return {
    items,
    loading,
    loadWatchlist,
    addStock,
    removeStock,
  }
})
