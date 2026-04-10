/**
 * 自选股 API
 */
import request from './request'

export interface WatchlistItem {
  id: number
  stock_code: string
  stock_name: string
  latest_signal?: string
  signal_strength?: number
  added_at: string
}

export interface AddWatchlistParams {
  stock_code: string
  stock_name?: string
}

// 获取自选股列表
export const getWatchlist = (sort_by?: string) => {
  return request.get('/watchlist', { params: { sort_by } })
}

// 添加自选股
export const addToWatchlist = (params: AddWatchlistParams) => {
  return request.post('/watchlist', params)
}

// 删除自选股
export const removeFromWatchlist = (code: string) => {
  return request.delete(`/watchlist/${code}`)
}
