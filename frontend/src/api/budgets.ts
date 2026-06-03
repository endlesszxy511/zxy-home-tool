import request from './request'

export function listBudgets(year: number, month: number) {
  return request.get('/v1/budgets', { params: { year, month } })
}

export function createBudget(data: any) {
  return request.post('/v1/budgets', data)
}

export function updateBudget(id: number, data: any) {
  return request.put(`/v1/budgets/${id}`, data)
}

export function deleteBudget(id: number) {
  return request.delete(`/v1/budgets/${id}`)
}

export function batchSetBudgets(data: any) {
  return request.post('/v1/budgets/batch', data)
}
