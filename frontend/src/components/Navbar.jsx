import AppBar from '@mui/material/AppBar'
import Box from '@mui/material/Box'
import Button from '@mui/material/Button'
import Toolbar from '@mui/material/Toolbar'
import Typography from '@mui/material/Typography'
import { Link as RouterLink } from 'react-router-dom'

export default function Navbar() {
  return (
    <AppBar position="sticky" color="inherit" elevation={0} sx={{ borderBottom: '1px solid #e2e8f0' }}>
      <Toolbar sx={{ gap: 2 }}>
        <Typography
          component={RouterLink}
          to="/"
          variant="h6"
          sx={{ fontWeight: 800, color: 'inherit', textDecoration: 'none' }}
        >
          News<Box component="span" sx={{ color: 'secondary.main' }}>Lens</Box>
        </Typography>
        <Box sx={{ flexGrow: 1 }} />
        <Button variant="contained" disableElevation disabled>
          Sign in
        </Button>
      </Toolbar>
    </AppBar>
  )
}
