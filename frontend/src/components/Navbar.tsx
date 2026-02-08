import { AppBar, Toolbar, Typography, Button, Box } from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import WorkIcon from '@mui/icons-material/Work'
import DashboardIcon from '@mui/icons-material/Dashboard'
import ListAltIcon from '@mui/icons-material/ListAlt'
import PersonIcon from '@mui/icons-material/Person'

export default function Navbar() {
  return (
    <AppBar position="fixed">
      <Toolbar>
        <WorkIcon sx={{ mr: 2 }} />
        <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
          Job Application Tracker
        </Typography>
        <Box sx={{ display: 'flex', gap: 1 }}>
          <Button
            color="inherit"
            component={RouterLink}
            to="/"
            startIcon={<DashboardIcon />}
          >
            Dashboard
          </Button>
          <Button
            color="inherit"
            component={RouterLink}
            to="/review"
            startIcon={<ListAltIcon />}
          >
            Review Queue
          </Button>
          <Button
            color="inherit"
            component={RouterLink}
            to="/applications"
            startIcon={<ListAltIcon />}
          >
            Applications
          </Button>
          <Button
            color="inherit"
            component={RouterLink}
            to="/profile"
            startIcon={<PersonIcon />}
          >
            Profile
          </Button>
        </Box>
      </Toolbar>
    </AppBar>
  )
}
