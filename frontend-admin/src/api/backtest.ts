/**
 * 回测 API
 */
import request from './request'

export interface BacktestConfig {
  stock_code: string
  period: string
  start_date: string
  end_date: string
  initial_capital?: number
  position_size?: number
  commission_rate?: number
}

export interface Trade {
  entry_time: string
  entry_price: number
  entry_signal: string
  exit_time?: string
  exit_price?: number
  exit_signal?: string
  shares: number
  profit: number
  profit_pct: number
  is_closed: boolean
}

export interface BacktestResult {
  id: string
  config: BacktestConfig
  trades: Trade[]
  equity_curve: { timestamp: string; equity: number }[]
  final_capital: number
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

// 执行回测
export const runBacktest = (config: BacktestConfig) => {
  return request.post('/backtest/run', config)
}

// 获取回测报告
export const getBacktestReport = (id: string) => {
  return request.get(`/backtest/${id}/report`)
}
