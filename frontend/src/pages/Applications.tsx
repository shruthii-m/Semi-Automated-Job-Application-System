import { useEffect, useState } from 'react'
import {
  Container,
  Typography,
  Box,
  CircularProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material'
import { getApplications } from '../services/applicationService'
import type { Application } from '../services/applicationService'

export default function Applications() {
  const [applications, setApplications] = useState<Application[]>([])
  const [loading, setLoading] = useState(true)
  const [statusFilter, setStatusFilter] = useState('')

  useEffect(() => {
    loadApplications()
  }, [statusFilter])

  const loadApplications = async () => {
    setLoading(true)
    try {
      const data = await getApplications({
        status: statusFilter || undefined,
        limit: 100,
      })
      setApplications(data)
    } catch (error) {
      console.error('Error loading applications:', error)
    } finally {
      setLoading(false)
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'offer':
        return 'success'
      case 'interviewing':
        return 'info'
      case 'rejected':
        return 'error'
      case 'under_review':
        return 'warning'
      default:
        return 'default'
    }
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    })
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
        My Applications
      </Typography>

      <Box sx={{ mb: 3 }}>
        <FormControl sx={{ minWidth: 200 }}>
          <InputLabel>Status</InputLabel>
          <Select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            label="Status"
          >
            <MenuItem value="">All</MenuItem>
            <MenuItem value="submitted">Submitted</MenuItem>
            <MenuItem value="under_review">Under Review</MenuItem>
            <MenuItem value="interviewing">Interviewing</MenuItem>
            <MenuItem value="rejected">Rejected</MenuItem>
            <MenuItem value="offer">Offer</MenuItem>
          </Select>
        </FormControl>
      </Box>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Company</TableCell>
              <TableCell>Job Title</TableCell>
              <TableCell>Method</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Applied Date</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {applications.map((application) => (
              <TableRow key={application.id}>
                <TableCell>{application.company_name}</TableCell>
                <TableCell>{application.job_title}</TableCell>
                <TableCell>
                  <Chip
                    label={application.application_method}
                    size="small"
                    variant="outlined"
                  />
                </TableCell>
                <TableCell>
                  <Chip
                    label={application.application_status}
                    size="small"
                    color={getStatusColor(application.application_status)}
                  />
                </TableCell>
                <TableCell>{formatDate(application.applied_at)}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      {applications.length === 0 && (
        <Box textAlign="center" py={5}>
          <Typography variant="h6" color="text.secondary">
            No applications yet
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Start by reviewing jobs in the Review Queue
          </Typography>
        </Box>
      )}
    </Container>
  )
}
