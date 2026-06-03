import request from './request'

export function getSummary(year: number, month?: number) {
  return request.get('/v1/reports/summary', { params: { year, month } })
}

export function getCategoryBreakdown(type: string, year: number, month?: number) {
  return request.get('/v1/reports/category-breakdown', { params: { type, year, month } })
}

export function getTrend(year: number, month?: number, granularity = 'daily') {
  return request.get('/v1/reports/trend', { params: { year, month, granularity } })
}

export function getBudgetComparison(year: number, month: number) {
  return request.get('/v1/reports/budget-comparison', { params: { year, month } })
}

export function getMemberBreakdown(year: number, month: number, type = 'expense') {
  return request.get('/v1/reports/member-breakdown', { params: { year, month, type } })
}
