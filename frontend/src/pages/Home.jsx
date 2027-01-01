import Alert from '@mui/material/Alert'
import Chip from '@mui/material/Chip'
import CircularProgress from '@mui/material/CircularProgress'
import Container from '@mui/material/Container'
import Stack from '@mui/material/Stack'
import Typography from '@mui/material/Typography'
import { useQuery } from '@tanstack/react-query'

import { getHealth } from '../api/client'
import { biasColors } from '../theme/theme'

function ApiStatus() {
  const { data, isLoading, isError } = useQuery({ queryKey: ['health'], queryFn: getHealth })

  if (isLoading) return <CircularProgress size={24} />
  if (isError) return <Alert severity="error">Backend not reachable. Is FastAPI running on port 8000?</Alert>
  return <Alert severity="success">Connected to {data.service} ({data.environment})</Alert>
}

export default function Home() {
  return (
    <Container maxWidth="md" sx={{ py: 8 }}>
      <Stack spacing={3}>
        <Typography variant="h3" component="h1">
          See the whole story.
        </Typography>
        <Typography variant="h6" color="text.secondary" sx={{ fontWeight: 400 }}>
          NewsLens gathers news from 100+ outlets, summarizes it with AI, and shows how
          outlets across the political spectrum cover the same event.
        </Typography>
        <Stack direction="row" spacing={1} useFlexGap sx={{ flexWrap: 'wrap' }}>
          {Object.entries(biasColors).map(([lean, color]) => (
            <Chip key={lean} label={lean} sx={{ bgcolor: color, color: '#fff', textTransform: 'capitalize' }} />
          ))}
        </Stack>
        <ApiStatus />
      </Stack>
    </Container>
  )
}
