import { createTheme } from '@mui/material/styles'

// Colors for the political-lean label shown on every article card.
export const biasColors = {
  left: '#2563eb',
  'center-left': '#60a5fa',
  center: '#8b5cf6',
  'center-right': '#f87171',
  right: '#dc2626',
}

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: { main: '#0f172a' },
    secondary: { main: '#8b5cf6' },
    background: { default: '#f8fafc', paper: '#ffffff' },
  },
  shape: { borderRadius: 12 },
  typography: {
    fontFamily: '"Inter", "Segoe UI", Roboto, system-ui, sans-serif',
    h1: { fontWeight: 800 },
    h2: { fontWeight: 800 },
    h3: { fontWeight: 700 },
    button: { textTransform: 'none', fontWeight: 600 },
  },
  components: {
    MuiCard: {
      defaultProps: { elevation: 0 },
      styleOverrides: { root: { border: '1px solid #e2e8f0' } },
    },
  },
})

export default theme
