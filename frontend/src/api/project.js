import request from '@/utils/request'

export function getProjects(params) {
  return request.get('/projects/', { params })
}

export function getProject(id) {
  return request.get(`/projects/${id}`)
}

export function createProject(data) {
  return request.post('/projects/', data)
}

export function updateProject(id, data) {
  return request.put(`/projects/${id}`, data)
}

export function deleteProject(id) {
  return request.delete(`/projects/${id}`)
}

export function getModules(projectId) {
  return request.get(`/projects/${projectId}/modules/`)
}

export function createModule(projectId, data) {
  return request.post(`/projects/${projectId}/modules/`, data)
}

export function getModule(id) {
  return request.get(`/projects/modules/${id}`)
}

export function updateModule(id, data) {
  return request.put(`/projects/modules/${id}`, data)
}

export function deleteModule(id) {
  return request.delete(`/projects/modules/${id}`)
}
