import request from '@/utils/request'

export function login(formData) {
  return request.post('/auth/login', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

export function getCurrentUser() {
  return request.get('/auth/me')
}
