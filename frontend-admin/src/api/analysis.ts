/**
 * 缠论分析 API
 */
import request from './request'

export interface AnalysisResult {
  stock_code: string
  period: string
  fractals: any[]
  bis: any[]
  duans: any[]
  zhongshus: any[]
  signals: any[]
  updated_at: string
}

export interface Signal {
  stock_code: string
  signal_type: string
  timestamp: string
  price: number
  level: string
  strength: number
}

// 获取分析结果
export const getAnalysis = (code: string, period?: string) => {
  return request.get(`/analysis/${code}`, { params: { period } })
}

// 执行分析
export const runAnalysis = (code: string, period?: string) => {
  return request.post(`/analysis/${code}/run`, null, { params: { period } })
}

// 获取完整分析结果（含笔、中枢等）
export const getFullAnalysis = (code: string, period?: string) => {
  return request.get(`/analysis/${code}/full`, { params: { period } })
}

// 获取信号列表
export const getSignals = (code: string, period?: string) => {
  return request.get(`/analysis/${code}/signals`, { params: { period } })
}
