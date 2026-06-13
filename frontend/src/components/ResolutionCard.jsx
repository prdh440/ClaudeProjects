import React from 'react';

const confidenceColor = (c) => {
  if (c >= 0.75) return 'badge-green';
  if (c >= 0.45) return 'badge-yellow';
  return 'badge-red';
};

const sourceLabel = { kedb: 'KEDB', incident: 'Past Incident', none: 'General' };

export default function ResolutionCard({ result }) {
  if (!result) return null;
  const { resolution, confidence, primary_source, workaround, permanent_fix, matched_items, disclaimer } = result;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
      {/* Resolution */}
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12 }}>
          <span style={{ fontSize: 18 }}>🔧</span>
          <h2 style={{ fontSize: 17, fontWeight: 600 }}>Resolution</h2>
          <span className={`badge ${confidenceColor(confidence)}`}>
            {Math.round(confidence * 100)}% confidence
          </span>
          {primary_source && (
            <span className="badge badge-blue">{sourceLabel[primary_source] || primary_source}</span>
          )}
        </div>
        <p style={{ whiteSpace: 'pre-wrap', lineHeight: 1.7 }}>{resolution}</p>
      </div>

      {/* Workaround + Permanent Fix */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        {workaround && (
          <div className="card">
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
              <span>⚡</span>
              <h3 style={{ fontSize: 15, fontWeight: 600 }}>Immediate Workaround</h3>
            </div>
            <p style={{ whiteSpace: 'pre-wrap', color: '#d1d5db', lineHeight: 1.65 }}>{workaround}</p>
          </div>
        )}
        {permanent_fix && (
          <div className="card">
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
              <span>✅</span>
              <h3 style={{ fontSize: 15, fontWeight: 600 }}>Permanent Fix</h3>
            </div>
            <p style={{ whiteSpace: 'pre-wrap', color: '#d1d5db', lineHeight: 1.65 }}>{permanent_fix}</p>
          </div>
        )}
      </div>

      {/* Matched sources */}
      {matched_items?.length > 0 && (
        <div className="card">
          <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 10, color: 'var(--muted)' }}>
            MATCHED SOURCES ({matched_items.length})
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {matched_items.map((item, i) => (
              <div key={i} style={{
                display: 'flex', alignItems: 'center', gap: 10,
                padding: '8px 12px', background: 'var(--bg)',
                borderRadius: 6, border: '1px solid var(--border)'
              }}>
                <span className={`badge ${item.type === 'kedb' ? 'badge-blue' : 'badge-yellow'}`}>
                  {item.type === 'kedb' ? 'KEDB' : 'INC'}
                </span>
                <span style={{ flex: 1, fontSize: 14 }}>{item.title}</span>
                <span style={{ fontSize: 12, color: 'var(--muted)' }}>
                  {item.error_code || item.incident_id}
                </span>
                <span style={{ fontSize: 12, color: 'var(--muted)' }}>
                  score: {item.fuzzy_score.toFixed(0)}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Disclaimer */}
      <p style={{ fontSize: 12, color: 'var(--muted)', fontStyle: 'italic' }}>
        ⚠ {disclaimer}
      </p>
    </div>
  );
}
