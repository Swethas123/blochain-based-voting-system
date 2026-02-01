import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { voterApi } from '../api/client';
import './Auth.css';

export default function VoterLogin() {
  const navigate = useNavigate();
  const [govId, setGovId] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res = await voterApi.login(govId, password);
      localStorage.setItem('voterToken', res.access_token);
      localStorage.removeItem('adminToken');
      navigate('/voter/verify-face');
    } catch (err) {
      setError(err.detail || err.message || 'Login failed');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page">
      <h1>Voter Login</h1>
      <p className="auth-desc">Login with your Government ID and password. You will verify your face next.</p>
      <form onSubmit={handleSubmit} className="auth-form">
        <label htmlFor="voter-govid">Government ID (Aadhaar-like)</label>
        <input
          id="voter-govid"
          type="text"
          autoComplete="username"
          value={govId}
          onChange={(e) => setGovId(e.target.value)}
          required
          disabled={loading}
          placeholder="e.g. 123456789012"
          aria-describedby="voter-govid-desc"
        />
        <span id="voter-govid-desc" className="visually-hidden">Not connected to real Aadhaar API. Demo only.</span>
        <label htmlFor="voter-password">Password</label>
        <input
          id="voter-password"
          type="password"
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          disabled={loading}
        />
        {error && <p className="auth-error" role="alert">{error}</p>}
        <button type="submit" disabled={loading} className="btn btn-primary">
          {loading ? 'Signing in…' : 'Sign in'}
        </button>
      </form>
      <p><Link to="/voter/register">Register as voter</Link></p>
    </div>
  );
}
