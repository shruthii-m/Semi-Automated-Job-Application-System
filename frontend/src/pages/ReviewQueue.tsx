import { useEffect, useState } from 'react'
import {
  Container,
  Typography,
  Box,
  CircularProgress,
  Grid,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Slider,
} from '@mui/material'
import { getMatchedJobs, approveJob, rejectJob } from '../services/jobService'
import type { JobMatch } from '../services/jobService'
import JobCard from '../components/JobCard'

export default function ReviewQueue() {
  const [jobs, setJobs] = useState<JobMatch[]>([])
  const [loading, setLoading] = useState(true)
  const [minScore, setMinScore] = useState(60)
  const [statusFilter, setStatusFilter] = useState('pending')
  const [platformFilter, setPlatformFilter] = useState('')

  useEffect(() => {
    loadJobs()
  }, [minScore, statusFilter, platformFilter])

  const loadJobs = async () => {
    setLoading(true)
    try {
      const data = await getMatchedJobs({
        min_score: minScore,
        status: statusFilter || undefined,
        platform: platformFilter || undefined,
        limit: 50,
      })
      setJobs(data)
    } catch (error) {
      console.error('Error loading jobs:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleApprove = async (jobId: number) => {
    try {
      await approveJob(jobId)
      setJobs(jobs.map(job =>
        job.job_id === jobId ? { ...job, status: 'approved' } : job
      ))
    } catch (error) {
      console.error('Error approving job:', error)
    }
  }

  const handleReject = async (jobId: number) => {
    try {
      await rejectJob(jobId)
      setJobs(jobs.filter(job => job.job_id !== jobId))
    } catch (error) {
      console.error('Error rejecting job:', error)
    }
  }

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    )
  }

  return (
    <Container maxWidth="lg">
      <Typography variant="h4" gutterBottom>
        Review Queue
      </Typography>

      <Box sx={{ mb: 3, display: 'flex', gap: 2, flexWrap: 'wrap' }}>
        <FormControl sx={{ minWidth: 200 }}>
          <InputLabel>Status</InputLabel>
          <Select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            label="Status"
          >
            <MenuItem value="">All</MenuItem>
            <MenuItem value="pending">Pending</MenuItem>
            <MenuItem value="reviewed">Reviewed</MenuItem>
            <MenuItem value="approved">Approved</MenuItem>
          </Select>
        </FormControl>

        <FormControl sx={{ minWidth: 200 }}>
          <InputLabel>Platform</InputLabel>
          <Select
            value={platformFilter}
            onChange={(e) => setPlatformFilter(e.target.value)}
            label="Platform"
          >
            <MenuItem value="">All</MenuItem>
            <MenuItem value="linkedin">LinkedIn</MenuItem>
            <MenuItem value="indeed">Indeed</MenuItem>
            <MenuItem value="greenhouse">Greenhouse</MenuItem>
            <MenuItem value="lever">Lever</MenuItem>
          </Select>
        </FormControl>

        <Box sx={{ minWidth: 200 }}>
          <Typography gutterBottom>
            Min Match Score: {minScore}
          </Typography>
          <Slider
            value={minScore}
            onChange={(_, value) => setMinScore(value as number)}
            min={0}
            max={100}
            valueLabelDisplay="auto"
          />
        </Box>
      </Box>

      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        Found {jobs.length} matching jobs
      </Typography>

      <Grid container spacing={3}>
        {jobs.map((jobMatch) => (
          <Grid item xs={12} key={jobMatch.id}>
            <JobCard
              jobMatch={jobMatch}
              onApprove={() => handleApprove(jobMatch.job_id)}
              onReject={() => handleReject(jobMatch.job_id)}
            />
          </Grid>
        ))}
      </Grid>

      {jobs.length === 0 && (
        <Box textAlign="center" py={5}>
          <Typography variant="h6" color="text.secondary">
            No jobs found matching your criteria
          </Typography>
        </Box>
      )}
    </Container>
  )
}
