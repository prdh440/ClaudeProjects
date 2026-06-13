import React, { useState } from 'react';
import { search, seedData } from '../api/client';
import ResolutionCard from '../components/ResolutionCard';

export default function Search() {
  const [query, setQuery] = useState('');
  const [apiKey, setApiKey] = useState(() => localStorage.getItem('kedb_api_key') || '');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [seeding, setSeeding] = useState(false);
  const [seedMsg, setSeedMsg] = useState('');

  const handleApiKey = (v) => {
    setApiKey(v);
    localStorage.setItem('kedb_api_key', v);
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setError('');
    setResult(null);
    try {
      const res = await search(query, apiKey || undefined);
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Search failed');
    } finally {
      setLoading(false);
    }
  };

  const handleSeed = async () => {
    setSeeding(true);
    setSeedMsg('');
    try {
      const res = await seedData();
      const d = res.data;
      setSeedMsg(`Seeded — KEDB: ${d.kedb?.imported ?? 0} added, ${d.kedb?.skipped ?? 0} skipped | Incidents: ${d.incidents?.imported ?? 0} added, ${d.incidents?.skipped ?? 0} skipped`);
    } catch (err) {
      setSeedMsg('Seed failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setSeeding(false);
    }
  };

  const examples = [
    'application crashes with OutOfMemoryError',
    'SSL certificate expired causing connection failures',
    'database connection pool exhausted',
    'Kubernetes pod stuck in CrashLoopBackOff',
    'disk full on production server',
  ];

  return (
    <div style={{ maxWidth: 820, margin: '0 auto', padding: '32px 20px' }}>
      <div style={{ marginBottom: 32 }}>
        <h1 style={{ fontSize: 28, fontWeight: 700, marginBottom: 6 }}>
          🔍 KEDB Assistant
        </h1>
        <p style={{ color: 'var(--muted)' }}>
          Describe any problem — get resolution steps from the Known Error Database and incident history.
        </p>
      </div>

      {/* API Key */}
      <div style={{ marginBottom: 20 }}>
        <label style={{ display: 'block', marginBottom: 6, fontSize: 13, color: 'var(--muted)' }}>
          Anthropic API Key (optional — enables AI-enhanced resolution)
        </label>
        <input
          type="password"
          placeholder="sk-ant-..."
          value={apiKey}
          onChange={(e) => handleApiKey(e.target.value)}
          style={{ maxWidth: 400 }}
        />
      </div>

      {/* Search form */}
      <form onSubmit={handleSearch} style={{ marginBottom: 20 }}>
        <textarea
          rows={4}
          placeholder="Describe the problem in detail — e.g. 'Application keeps throwing OutOfMemoryError under load, GC pauses are increasing, heap usage at 95%'"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          style={{ marginBottom: 12 }}
        />
        <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
          <button
            type="submit"
            disabled={loading || !query.trim()}
            style={{
              background: loading ? 'var(--border)' : 'var(--accent)',
              color: '#fff',
              padding: '10px 24px',
              borderRadius: 8,
              fontWeight: 600,
              fontSize: 15,
            }}
          >
            {loading ? <><span className="spinner" style={{ marginRight: 8 }} />Searching...</> : 'Search'}
          </button>
          <button
            type="button"
            onClick={handleSeed}
            disabled={seeding}
            style={{
              background: 'transparent',
              border: '1px solid var(--border)',
              color: 'var(--muted)',
              padding: '10px 18px',
              borderRadius: 8,
              fontSize: 14,
            }}
          >
            {seeding ? 'Seeding...' : '📥 Load Sample Data'}
          </button>
        </div>
      </form>

      {seedMsg && (
        <p style={{ fontSize: 13, color: 'var(--green)', marginBottom: 16 }}>{seedMsg}</p>
      )}

      {/* Quick examples */}
      {!result && !loading && (
        <div style={{ marginBottom: 28 }}>
          <p style={{ fontSize: 13, color: 'var(--muted)', marginBottom: 10 }}>Try an example:</p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {examples.map((ex) => (
              <button
                key={ex}
                onClick={() => setQuery(ex)}
                style={{
                  background: 'var(--surface)',
                  border: '1px solid var(--border)',
                  color: 'var(--text)',
                  padding: '6px 14px',
                  borderRadius: 20,
                  fontSize: 13,
                }}
              >
                {ex}
              </button>
            ))}
          </div>
        </div>
      )}

      {error && (
        <div style={{ color: 'var(--red)', marginBottom: 20, padding: '12px 16px', background: 'rgba(239,68,68,0.08)', borderRadius: 8, border: '1px solid rgba(239,68,68,0.2)' }}>
          {error}
        </div>
      )}

      {result && <ResolutionCard result={result} />}
    </div>
  );
}
