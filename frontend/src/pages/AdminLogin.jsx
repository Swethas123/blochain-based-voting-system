import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { adminApi } from '../api/client';
import './Auth.css';

export default function AdminLogin() {
  const navigate = useNavigate();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res = await adminApi.login(username, password);
      localStorage.setItem('adminToken', res.access_token);
      localStorage.removeItem('voterToken');
      navigate('/admin');
    } catch (err) {
      setError(err.detail || err.message || 'Login failed');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page">
      <h1>Admin Login</h1>
      <p className="auth-desc">Secure admin access for election management.</p>
      <form onSubmit={handleSubmit} className="auth-form">
        <label htmlFor="admin-username">Username</label>
        <input
          id="admin-username"
          type="text"
          autoComplete="username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          required
          disabled={loading}
        />
        <label htmlFor="admin-password">Password</label>
        <input
          id="admin-password"
          type="password"
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          disabled={loading}
        />
        {error && <p className="auth-error" role="alert">{error}</p>}
        <button type="submit" disabled={loading} className="btn btn-primary">
          {loading ? 'Signing in...' : 'Sign in'}
        </button>
      </form>
      <p className="auth-hint">Default: admin / admin123 (change in production)</p>
    </div>
  );
}
