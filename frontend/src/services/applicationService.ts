import api from './api'

export interface Application {
  id: number
  job_id: number
  company_name: string
  job_title: string
  application_method: string
  application_status: string
  applied_at: string
  notes?: string
}

export interface ApplicationStats {
  total_applications: number
  applications_by_status: Record<string, number>
  applications_by_platform: Record<string, number>
  recent_applications_count: number
}

export const getApplications = async (params: {
  user_id?: number
  status?: string
  limit?: number
  offset?: number
}): Promise<Application[]> => {
  const response = await api.get('/applications/', { params })
  return response.data
}

export const getApplicationStats = async (userId: number = 1): Promise<ApplicationStats> => {
  const response = await api.get('/applications/stats', { params: { user_id: userId } })
  return response.data
}
