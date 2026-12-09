import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { Layout } from './shared/components/Layout'
import RankingPage from './modules/ranking/pages/RankingPage'
import NoPage from './shared/utils/NoPage'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Navigate to="/ranking" replace />} />
          <Route path="/ranking" element={<RankingPage />} />
          <Route path="*" element={<NoPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
