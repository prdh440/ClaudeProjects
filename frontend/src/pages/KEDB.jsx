import React, { useEffect, useState } from 'react';
import { listKedb, deleteKedb } from '../api/client';

const severityColor = { Critical: 'badge-red', High: 'badge-yellow', Medium: 'badge-blue', Low: 'badge-green' };

export default function KEDBPage() {
  const [entries, setEntries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [expanded, setExpanded] = useState(null);

  const load = async () => {
    setLoading(true);
    try {
      const res = await listKedb();
      setEntries(res.data);
    } catch (_) {}
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  const handleDelete = async (id) => {
    if (!confirm('Delete this KEDB entry?')) return;
    await deleteKedb(id);
    setEntries((prev) => prev.filter((e) => e.id !== id));
  };

  if (loading) return <div style={{ padding: 40, textAlign: 'center' }}><span className="spinner" /></div>;

  return (
    <div style={{ maxWidth: 860, margin: '0 auto', padding: '32px 20px' }}>
      <div style={{ marginBottom: 24, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div>
          <h1 style={{ fontSize: 24, fontWeight: 700 }}>Known Error Database</h1>
          <p style={{ color: 'var(--muted)', marginTop: 4 }}>{entries.length} entries</p>
        </div>
      </div>

      {entries.length === 0 ? (
        <div className="card" style={{ textAlign: 'center', padding: 48 }}>
          <p style={{ color: 'var(--muted)' }}>No KEDB entries yet. Use "Load Sample Data" on the Search page.</p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          {entries.map((entry) => (
            <div key={entry.id} className="card" style={{ padding: '14px 18px' }}>
              <div
                style={{ display: 'flex', alignItems: 'center', gap: 10, cursor: 'pointer' }}
                onClick={() => setExpanded(expanded === entry.id ? null : entry.id)}
              >
                <span style={{ fontFamily: 'monospace', fontSize: 12, color: 'var(--muted)', minWidth: 90 }}>
                  {entry.error_code}
                </span>
                <span style={{ flex: 1, fontWeight: 500 }}>{entry.title}</span>
                <span className={`badge ${severityColor[entry.severity] || 'badge-blue'}`}>
                  {entry.severity}
                </span>
                <span style={{ fontSize: 12, color: 'var(--muted)' }}>{entry.category}</span>
                <span style={{ color: 'var(--muted)', fontSize: 18 }}>
                  {expanded === entry.id ? '▾' : '▸'}
                </span>
              </div>

              {expanded === entry.id && (
                <div style={{ marginTop: 16, borderTop: '1px solid var(--border)', paddingTop: 16, display: 'flex', flexDirection: 'column', gap: 12 }}>
                  {[
                    ['Symptoms', entry.symptoms],
                    ['Root Cause', entry.root_cause],
                    ['Workaround', entry.workaround],
                    ['Permanent Fix', entry.permanent_fix],
                  ].map(([label, text]) => (
                    <div key={label}>
                      <p style={{ fontSize: 12, fontWeight: 600, color: 'var(--muted)', textTransform: 'uppercase', marginBottom: 4 }}>{label}</p>
                      <p style={{ whiteSpace: 'pre-wrap', lineHeight: 1.65, fontSize: 14 }}>{text}</p>
                    </div>
                  ))}
                  {entry.tags && (
                    <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                      {entry.tags.split(',').map((t) => (
                        <span key={t} className="badge badge-blue" style={{ fontWeight: 400 }}>{t.trim()}</span>
                      ))}
                    </div>
                  )}
                  <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                    <button
                      onClick={() => handleDelete(entry.id)}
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
