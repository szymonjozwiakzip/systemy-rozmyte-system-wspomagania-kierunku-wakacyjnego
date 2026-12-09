import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { Layout } from './shared/components/Layout'
import RankingPage from './modules/ranking/pages/RankingPage'
import ModelPage from './modules/model/pages/ModelPage'
import NoPage from './shared/utils/NoPage'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Navigate to="/szukaj" replace />} />
          <Route path="/szukaj" element={<RankingPage />} />
          <Route path="/jak-to-dziala" element={<ModelPage />} />
          <Route path="*" element={<NoPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
