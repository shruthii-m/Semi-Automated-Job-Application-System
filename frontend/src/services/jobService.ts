import api from './api'

export interface Job {
  id: number
  external_job_id: string
  platform: string
  company_name: string
  job_title: string
  job_url: string
  location?: string
  remote_type?: string
  salary_min?: number
  salary_max?: number
  job_description: string
  experience_level?: string
  application_method?: string
  posted_date?: string
}

export interface JobMatch {
  id: number
  job_id: number
  match_score: number
  skill_match_score?: number
  experience_match_score?: number
  location_match_score?: number
  salary_match_score?: number
  title_match_score?: number
  matching_skills: string[]
  missing_skills: string[]
  match_reason: string
  status: string
  job: Job
}

export const getMatchedJobs = async (params: {
  user_id?: number
  min_score?: number
  status?: string
  platform?: string
  limit?: number
  offset?: number
}): Promise<JobMatch[]> => {
  const response = await api.get('/jobs/matched', { params })
  return response.data
}

export const getJobDetails = async (jobId: number): Promise<Job> => {
  const response = await api.get(`/jobs/${jobId}`)
  return response.data
}

export const approveJob = async (jobId: number, userId: number = 1): Promise<void> => {
  await api.post(`/jobs/${jobId}/approve`, null, { params: { user_id: userId } })
}

export const rejectJob = async (jobId: number, userId: number = 1): Promise<void> => {
  await api.post(`/jobs/${jobId}/reject`, null, { params: { user_id: userId } })
}

export const applyToJob = async (jobId: number, userId: number = 1): Promise<void> => {
  await api.post(`/jobs/${jobId}/apply`, null, { params: { user_id: userId } })
}
