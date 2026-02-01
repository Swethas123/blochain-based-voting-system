import { Outlet, Link, useLocation } from 'react-router-dom';
import './Layout.css';

export default function Layout() {
  const loc = useLocation();
  const isAdmin = loc.pathname.startsWith('/admin');
  const isVoter = loc.pathname.startsWith('/voter');
  const isPublic = loc.pathname.startsWith('/public') || loc.pathname === '/';

  return (
    <div className="layout">
      <header className="header" role="banner">
        <Link to="/public" className="logo">Blockchain Voting</Link>
        <nav className="nav" aria-label="Main navigation">
          <Link to="/public" className={isPublic ? 'active' : ''}>Transparency</Link>
          <Link to="/admin/login" className={isAdmin ? 'active' : ''}>Admin</Link>
          <Link to="/voter/login" className={isVoter ? 'active' : ''}>Voter</Link>
        </nav>
      </header>
      <main className="main" id="main-content">
        <Outlet />
      </main>
      <footer className="footer">
        <p>Secure voting with hash-chained blockchain. MVP — not connected to real Aadhaar or biometric APIs.</p>
      </footer>
    </div>
  );
}
