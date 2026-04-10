/**
 * 股票数据 API
 */
import request from './request'

export interface Candle {
  timestamp: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}

export interface FetchParams {
  period?: string
  start_date?: string
  end_date?: string
}

// 获取K线数据
export const getCandles = (code: string, params?: FetchParams) => {
  return request.get(`/stocks/${code}/candles`, { params })
}

// 拉取最新数据
export const fetchStock = (code: string, params?: FetchParams) => {
  return request.post(`/stocks/${code}/fetch`, params)
}
