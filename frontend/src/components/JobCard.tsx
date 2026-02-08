import {
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  Button,
  LinearProgress,
} from '@mui/material'
import LocationOnIcon from '@mui/icons-material/LocationOn'
import WorkIcon from '@mui/icons-material/Work'
import AttachMoneyIcon from '@mui/icons-material/AttachMoney'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import CancelIcon from '@mui/icons-material/Cancel'
import type { JobMatch } from '../services/jobService'

interface JobCardProps {
  jobMatch: JobMatch
  onApprove: () => void
  onReject: () => void
}

export default function JobCard({ jobMatch, onApprove, onReject }: JobCardProps) {
  const { job, match_score, matching_skills, missing_skills, match_reason } = jobMatch

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'success'
    if (score >= 60) return 'warning'
    return 'error'
  }

  const formatSalary = (min?: number, max?: number) => {
    if (!min && !max) return 'Not specified'
    if (min && max) return `$${(min / 1000).toFixed(0)}K - $${(max / 1000).toFixed(0)}K`
    if (min) return `$${(min / 1000).toFixed(0)}K+`
    return `Up to $${(max! / 1000).toFixed(0)}K`
  }

  return (
    <Card>
      <CardContent>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
          <Box sx={{ flex: 1 }}>
            <Typography variant="h6" gutterBottom>
              {job.job_title}
            </Typography>
            <Typography variant="subtitle1" color="text.secondary">
              {job.company_name}
            </Typography>
          </Box>

          <Box sx={{ textAlign: 'right' }}>
            <Chip
              label={`${match_score.toFixed(0)}% Match`}
              color={getScoreColor(match_score)}
              sx={{ mb: 1 }}
            />
            <Box>
              <Chip
                label={job.platform}
                size="small"
                variant="outlined"
              />
            </Box>
          </Box>
        </Box>

        <Box sx={{ display: 'flex', gap: 2, mb: 2, flexWrap: 'wrap' }}>
          {job.location && (
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
              <LocationOnIcon fontSize="small" color="action" />
              <Typography variant="body2" color="text.secondary">
                {job.location}
              </Typography>
            </Box>
          )}

          {job.remote_type && (
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
              <WorkIcon fontSize="small" color="action" />
              <Typography variant="body2" color="text.secondary">
                {job.remote_type}
              </Typography>
            </Box>
          )}

          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
            <AttachMoneyIcon fontSize="small" color="action" />
            <Typography variant="body2" color="text.secondary">
              {formatSalary(job.salary_min, job.salary_max)}
            </Typography>
          </Box>
        </Box>

        <Box sx={{ mb: 2 }}>
          <Typography variant="subtitle2" gutterBottom>
            Match Analysis
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ whiteSpace: 'pre-line' }}>
            {match_reason}
          </Typography>
        </Box>

        {matching_skills.length > 0 && (
          <Box sx={{ mb: 2 }}>
            <Typography variant="subtitle2" gutterBottom>
              Matching Skills ({matching_skills.length})
            </Typography>
            <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
              {matching_skills.slice(0, 8).map((skill) => (
                <Chip key={skill} label={skill} size="small" color="success" variant="outlined" />
              ))}
              {matching_skills.length > 8 && (
                <Chip label={`+${matching_skills.length - 8} more`} size="small" variant="outlined" />
              )}
            </Box>
          </Box>
        )}

        {missing_skills.length > 0 && (
          <Box sx={{ mb: 2 }}>
            <Typography variant="subtitle2" gutterBottom>
              Missing Skills ({missing_skills.length})
            </Typography>
            <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
              {missing_skills.slice(0, 5).map((skill) => (
                <Chip key={skill} label={skill} size="small" color="error" variant="outlined" />
              ))}
            </Box>
          </Box>
        )}

        <Box sx={{ display: 'flex', gap: 2, justifyContent: 'space-between', alignItems: 'center' }}>
          <Button
            variant="outlined"
            color="error"
            startIcon={<CancelIcon />}
            onClick={onReject}
          >
            Reject
          </Button>

          <Box sx={{ display: 'flex', gap: 2 }}>
            <Button
              variant="text"
              href={job.job_url}
              target="_blank"
              rel="noopener noreferrer"
            >
              View Job
            </Button>
            <Button
              variant="contained"
              color="success"
              startIcon={<CheckCircleIcon />}
              onClick={onApprove}
            >
              Approve
            </Button>
          </Box>
        </Box>
      </CardContent>
    </Card>
  )
}
