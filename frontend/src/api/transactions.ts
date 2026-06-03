import request from './request'

export function listTransactions(params: any) {
  return request.get('/v1/transactions', { params })
}

export function createTransaction(data: any) {
  return request.post('/v1/transactions', data)
}

export function updateTransaction(id: number, data: any) {
  return request.put(`/v1/transactions/${id}`, data)
}

export function deleteTransaction(id: number) {
  return request.delete(`/v1/transactions/${id}`)
}

export function exportTransactions(params: any) {
  return request.get('/v1/transactions/export', { params, responseType: 'blob' })
}
