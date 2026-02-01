import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import AdminLogin from './pages/AdminLogin';
import AdminDashboard from './pages/AdminDashboard';
import VoterRegister from './pages/VoterRegister';
import VoterLogin from './pages/VoterLogin';
import FaceVerify from './pages/FaceVerify';
import VotingScreen from './pages/VotingScreen';
import VoteConfirmation from './pages/VoteConfirmation';
import PublicTransparency from './pages/PublicTransparency';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Navigate to="/public" replace />} />
          <Route path="public" element={<PublicTransparency />} />
          <Route path="admin/login" element={<AdminLogin />} />
          <Route path="admin" element={<AdminDashboard />} />
          <Route path="voter/register" element={<VoterRegister />} />
          <Route path="voter/login" element={<VoterLogin />} />
          <Route path="voter/verify-face" element={<FaceVerify />} />
          <Route path="voter/vote" element={<VotingScreen />} />
          <Route path="voter/confirm" element={<VoteConfirmation />} />
          <Route path="*" element={<Navigate to="/public" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
