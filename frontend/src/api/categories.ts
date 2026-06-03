import request from './request'

export function listCategories(type?: string, includeInactive = false) {
  return request.get('/v1/categories', { params: { type, include_inactive: includeInactive } })
}

export function createCategory(data: any) {
  return request.post('/v1/categories', data)
}

export function updateCategory(id: number, data: any) {
  return request.put(`/v1/categories/${id}`, data)
}

export function deleteCategory(id: number) {
  return request.delete(`/v1/categories/${id}`)
}
