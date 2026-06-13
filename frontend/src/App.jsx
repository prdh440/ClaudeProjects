import React from 'react';
import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import Search from './pages/Search';
import KEDBPage from './pages/KEDB';
import IncidentsPage from './pages/Incidents';

const navStyle = ({ isActive }) => ({
  color: isActive ? 'var(--accent)' : 'var(--muted)',
  fontWeight: isActive ? 600 : 400,
  fontSize: 14,
  padding: '6px 12px',
  borderRadius: 6,
  background: isActive ? 'rgba(108,99,255,0.1)' : 'transparent',
  textDecoration: 'none',
  transition: 'all 0.15s',
});

export default function App() {
  return (
    <BrowserRouter>
      <header style={{
        position: 'sticky', top: 0, zIndex: 100,
        background: 'rgba(15,17,23,0.85)',
        backdropFilter: 'blur(10px)',
        borderBottom: '1px solid var(--border)',
        padding: '0 24px',
        height: 54,
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
      }}>
        <span style={{ fontWeight: 700, fontSize: 16, letterSpacing: '-0.01em' }}>
          ⚡ KEDB Assistant
        </span>
        <nav style={{ display: 'flex', gap: 4 }}>
          <NavLink to="/" end style={navStyle}>Search</NavLink>
          <NavLink to="/kedb" style={navStyle}>Known Errors</NavLink>
          <NavLink to="/incidents" style={navStyle}>Incidents</NavLink>
        </nav>
      </header>

      <Routes>
        <Route path="/" element={<Search />} />
        <Route path="/kedb" element={<KEDBPage />} />
        <Route path="/incidents" element={<IncidentsPage />} />
      </Routes>
    </BrowserRouter>
  );
}
