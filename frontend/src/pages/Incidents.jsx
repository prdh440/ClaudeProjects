import React, { useEffect, useState } from 'react';
import { listIncidents, deleteIncident } from '../api/client';

export default function IncidentsPage() {
  const [incidents, setIncidents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [expanded, setExpanded] = useState(null);

  const load = async () => {
    setLoading(true);
    try {
      const res = await listIncidents();
      setIncidents(res.data);
    } catch (_) {}
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  const handleDelete = async (id) => {
    if (!confirm('Delete this incident?')) return;
    await deleteIncident(id);
    setIncidents((prev) => prev.filter((i) => i.id !== id));
  };

  const formatMins = (m) => {
    if (!m) return '—';
    if (m < 60) return `${m}m`;
    return `${Math.floor(m / 60)}h ${m % 60}m`;
  };

  if (loading) return <div style={{ padding: 40, textAlign: 'center' }}><span className="spinner" /></div>;

  return (
    <div style={{ maxWidth: 860, margin: '0 auto', padding: '32px 20px' }}>
      <div style={{ marginBottom: 24 }}>
        <h1 style={{ fontSize: 24, fontWeight: 700 }}>Incident History</h1>
        <p style={{ color: 'var(--muted)', marginTop: 4 }}>{incidents.length} past incidents</p>
      </div>

      {incidents.length === 0 ? (
        <div className="card" style={{ textAlign: 'center', padding: 48 }}>
          <p style={{ color: 'var(--muted)' }}>No incidents yet. Use "Load Sample Data" on the Search page.</p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          {incidents.map((inc) => (
            <div key={inc.id} className="card" style={{ padding: '14px 18px' }}>
              <div
                style={{ display: 'flex', alignItems: 'center', gap: 10, cursor: 'pointer' }}
                onClick={() => setExpanded(expanded === inc.id ? null : inc.id)}
              >
                <span style={{ fontFamily: 'monospace', fontSize: 12, color: 'var(--muted)', minWidth: 110 }}>
                  {inc.incident_id}
                </span>
                <span style={{ flex: 1, fontWeight: 500 }}>{inc.title}</span>
                <span style={{ fontSize: 12, color: 'var(--muted)' }}>{inc.category}</span>
                {inc.resolution_time_mins && (
                  <span className="badge badge-green">{formatMins(inc.resolution_time_mins)}</span>
                )}
                <span style={{ color: 'var(--muted)', fontSize: 18 }}>
                  {expanded === inc.id ? '▾' : '▸'}
                </span>
              </div>

              {expanded === inc.id && (
                <div style={{ marginTop: 16, borderTop: '1px solid var(--border)', paddingTop: 16, display: 'flex', flexDirection: 'column', gap: 12 }}>
                  {[
                    ['Description', inc.description],
                    ['Symptoms', inc.symptoms],
                    ['Root Cause', inc.root_cause],
                    ['Resolution', inc.resolution],
                  ].map(([label, text]) => (
                    <div key={label}>
                      <p style={{ fontSize: 12, fontWeight: 600, color: 'var(--muted)', textTransform: 'uppercase', marginBottom: 4 }}>{label}</p>
                      <p style={{ whiteSpace: 'pre-wrap', lineHeight: 1.65, fontSize: 14 }}>{text}</p>
                    </div>
                  ))}
                  {inc.resolved_by && (
                    <p style={{ fontSize: 13, color: 'var(--muted)' }}>Resolved by: {inc.resolved_by}</p>
                  )}
                  <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                    <button
                      onClick={() => handleDelete(inc.id)}
                      style={{ background: 'rgba(239,68,68,0.1)', color: 'var(--red)', padding: '6px 14px', borderRadius: 6, fontSize: 13, border: '1px solid rgba(239,68,68,0.2)' }}
                    >
                      Delete
                    </button>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
