import { useEffect, useState } from 'react'
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  CircularProgress,
} from '@mui/material'
import { getApplicationStats } from '../services/applicationService'
import type { ApplicationStats } from '../services/applicationService'

export default function Dashboard() {
  const [stats, setStats] = useState<ApplicationStats | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadStats()
  }, [])

  const loadStats = async () => {
    try {
      const data = await getApplicationStats()
      setStats(data)
    } catch (error) {
      console.error('Error loading stats:', error)
    } finally {
      setLoading(false)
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
        Dashboard
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={12} sm={6} md={3}>
          <Paper sx={{ p: 3, textAlign: 'center' }}>
            <Typography variant="h3" color="primary">
              {stats?.total_applications || 0}
            </Typography>
            <Typography variant="body1" color="text.secondary">
              Total Applications
            </Typography>
          </Paper>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Paper sx={{ p: 3, textAlign: 'center' }}>
            <Typography variant="h3" color="success.main">
              {stats?.recent_applications_count || 0}
            </Typography>
            <Typography variant="body1" color="text.secondary">
              This Week
            </Typography>
          </Paper>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Paper sx={{ p: 3, textAlign: 'center' }}>
            <Typography variant="h3" color="info.main">
              {stats?.applications_by_status?.interviewing || 0}
            </Typography>
            <Typography variant="body1" color="text.secondary">
              Interviewing
            </Typography>
          </Paper>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Paper sx={{ p: 3, textAlign: 'center' }}>
            <Typography variant="h3" color="success.main">
              {stats?.applications_by_status?.offer || 0}
            </Typography>
            <Typography variant="body1" color="text.secondary">
              Offers
            </Typography>
          </Paper>
        </Grid>

        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Applications by Status
            </Typography>
            {stats?.applications_by_status && Object.entries(stats.applications_by_status).map(([status, count]) => (
              <Box key={status} sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                <Typography variant="body2">{status}</Typography>
                <Typography variant="body2" fontWeight="bold">{count}</Typography>
              </Box>
            ))}
          </Paper>
        </Grid>

        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Applications by Platform
            </Typography>
            {stats?.applications_by_platform && Object.entries(stats.applications_by_platform).map(([platform, count]) => (
              <Box key={platform} sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                <Typography variant="body2">{platform}</Typography>
                <Typography variant="body2" fontWeight="bold">{count}</Typography>
              </Box>
            ))}
          </Paper>
        </Grid>
      </Grid>
    </Container>
  )
}
