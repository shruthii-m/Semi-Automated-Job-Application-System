import { useState } from 'react'
import {
  Container,
  Typography,
  Box,
  Paper,
  TextField,
  Button,
  Grid,
  Chip,
} from '@mui/material'

export default function Profile() {
  const [editing, setEditing] = useState(false)

  return (
    <Container maxWidth="md">
      <Typography variant="h4" gutterBottom>
        Profile Settings
      </Typography>

      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom>
          Personal Information
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="Full Name"
              defaultValue="Shruthi"
              disabled={!editing}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="Email"
              defaultValue="user@example.com"
              disabled={!editing}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="Phone"
              defaultValue="+1234567890"
              disabled={!editing}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="Location"
              defaultValue="Seattle, WA"
              disabled={!editing}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="LinkedIn URL"
              disabled={!editing}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="GitHub URL"
              disabled={!editing}
            />
          </Grid>
        </Grid>
      </Paper>

      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom>
          Job Preferences
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Preferred Job Titles"
              defaultValue="Backend Engineer, Software Engineer, Backend Developer"
              disabled={!editing}
              helperText="Comma-separated"
            />
          </Grid>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Preferred Locations"
              defaultValue="Seattle, Remote"
              disabled={!editing}
              helperText="Comma-separated"
            />
          </Grid>
          <Grid item xs={12} sm={4}>
            <TextField
              fullWidth
              label="Remote Preference"
              defaultValue="Hybrid"
              disabled={!editing}
            />
          </Grid>
          <Grid item xs={12} sm={4}>
            <TextField
              fullWidth
              label="Min Salary"
              defaultValue="150000"
              disabled={!editing}
            />
          </Grid>
          <Grid item xs={12} sm={4}>
            <TextField
              fullWidth
              label="Max Salary"
              defaultValue="200000"
              disabled={!editing}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="Start Date"
              defaultValue="June 2026"
              disabled={!editing}
            />
          </Grid>
        </Grid>
      </Paper>

      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom>
          Skills
        </Typography>
        <Typography variant="body2" color="text.secondary" gutterBottom>
          Upload your resume to automatically extract skills
        </Typography>
        <Box sx={{ mb: 2 }}>
          <Button variant="outlined" component="label">
            Upload Resume
            <input type="file" hidden accept=".pdf" />
          </Button>
        </Box>
        <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
          {['Python', 'Java', 'Spring Boot', 'PostgreSQL', 'Redis', 'Kafka', 'Docker', 'AWS', 'Microservices'].map((skill) => (
            <Chip key={skill} label={skill} />
          ))}
        </Box>
      </Paper>

      <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end' }}>
        {editing ? (
          <>
            <Button onClick={() => setEditing(false)}>Cancel</Button>
            <Button variant="contained" onClick={() => setEditing(false)}>
              Save Changes
            </Button>
          </>
        ) : (
          <Button variant="contained" onClick={() => setEditing(true)}>
            Edit Profile
          </Button>
        )}
      </Box>
    </Container>
  )
}
