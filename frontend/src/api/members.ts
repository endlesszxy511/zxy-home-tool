import request from './request'

export function listMembers(includeInactive = false) {
  return request.get('/v1/members', { params: { include_inactive: includeInactive } })
}

export function getMember(id: number) {
  return request.get(`/v1/members/${id}`)
}

export function createMember(data: any) {
  return request.post('/v1/members', data)
}

export function updateMember(id: number, data: any) {
  return request.put(`/v1/members/${id}`, data)
}

export function deleteMember(id: number) {
  return request.delete(`/v1/members/${id}`)
}
