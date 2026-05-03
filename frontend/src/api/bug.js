import request from '@/utils/request'

export function getBugs(params) {
  return request.get('/bugs/', { params })
}

export function getBug(id) {
  return request.get(`/bugs/${id}`)
}

export function createBug(data) {
  return request.post('/bugs/', data)
}

export function updateBug(id, data) {
  return request.put(`/bugs/${id}`, data)
}

export function copyBug(id) {
  return request.post(`/bugs/${id}/copy`)
}

export function assignBug(id, assignedTo) {
  return request.post(`/bugs/${id}/assign`, null, {
    params: { assigned_to: assignedTo }
  })
}

export function fixBug(id) {
  return request.post(`/bugs/${id}/fix`)
}

export function closeBug(id) {
  return request.post(`/bugs/${id}/close`)
}

export function reopenBug(id) {
  return request.post(`/bugs/${id}/reopen`)
}

export function getBugComments(id) {
  return request.get(`/bugs/${id}/comments/`)
}

export function addBugComment(id, data) {
  return request.post(`/bugs/${id}/comments/`, data)
}

export function getStatsByStatus(params) {
  return request.get('/bugs/stats/status', { params })
}

export function getStatsBySeverity(params) {
  return request.get('/bugs/stats/severity', { params })
}

export function getStatsByAssignee(params) {
  return request.get('/bugs/stats/assignee', { params })
}

export function getStatsByModule(params) {
  return request.get('/bugs/stats/module', { params })
}

export function getStatsByCreator(params) {
  return request.get('/bugs/stats/creator', { params })
}

export function getAllStats(params) {
  return request.get('/bugs/stats/all', { params })
}
