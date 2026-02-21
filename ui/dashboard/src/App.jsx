import React, { useState, useEffect } from 'react';
import ApprovalModal from './components/ApprovalModal';
import SkillStore from './components/SkillStore';
import SkillProposalToast from './components/SkillProposalToast';

function App() {
  const [state, setState] = useState({
    status: "connecting...",
    current_thought: "Waiting for backend...",
    moltbook_feed: [],
    cpu_ram_usage: { cpu: 0, ram: 0 }
  });

  const [commandText, setCommandText] = useState("");
  const [time, setTime] = useState(new Date());

  // Clock
  useEffect(() => {
    const t = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(t);
  }, []);

  // Poll backend state
  useEffect(() => {
    const fetchState = async () => {
      try {
        const response = await fetch('http://127.0.0.1:8000/state');
        if (response.ok) {
          const data = await response.json();
          setState(data);
        }
      } catch (error) {
        setState(s => ({ ...s, status: "connection lost" }));
      }
    };
    fetchState();
    const interval = setInterval(fetchState, 1000);
    return () => clearInterval(interval);
  }, []);

  const sendAction = async (endpoint, method = 'POST', body = null) => {
    try {
      await fetch(`http://127.0.0.1:8000${endpoint}`, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: body ? JSON.stringify(body) : null
      });
    } catch (error) {
      console.error(`Failed to execute ${endpoint}:`, error);
    }
  };

  const handleInstallSkill = async (skill_name) => {
    try {
      await fetch(`http://127.0.0.1:8000/agent/install_skill`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ skill_name })
      });
    } catch (err) {
      console.error("Install error:", err);
    }
  };

  const handleDismissProposal = () => {
    setState(s => ({ ...s, pending_proposal: null }));
  };

  const handleCommandSubmit = (e) => {
    e.preventDefault();
    if (!commandText.trim()) return;
    sendAction('/command', 'POST', { intent: commandText });
    setCommandText("");
  };

  const statusColor = {
    'listening': 'active',
    'thinking': 'active',
    'auditing': 'active',
    'error': 'error',
    'connection lost': 'offline',
  }[state.status] || 'active';

  const formatTime = (d) => d.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' });

  return (
    <div className="noise-overlay" style={{
      display: 'flex',
      flexDirection: 'column',
      height: '100vh',
      width: '100vw',
      background: 'var(--bg-void)',
      padding: '16px',
      gap: '12px',
      boxSizing: 'border-box',
      overflow: 'hidden',
    }}>

      {/* Approval Modal Overlay */}
      {state.status === "awaiting_approval" && (
        <ApprovalModal
          thought={state.current_thought}
          onApprove={() => sendAction('/agent/approve')}
          onDeny={() => sendAction('/agent/deny')}
        />
      )}

      {/* Skill Proposal Toast */}
      {state.pending_proposal && (
        <SkillProposalToast
          proposal={state.pending_proposal}
          onInstall={handleInstallSkill}
          onDismiss={handleDismissProposal}
        />
      )}

      {/* ═══════════════════════════════════════════
          TOP BAR — Identity + Status + Clock
          ═══════════════════════════════════════════ */}
      <header className="animate-fade-in" style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '12px 20px',
        background: 'linear-gradient(135deg, var(--bg-surface), var(--bg-elevated))',
        borderRadius: 'var(--radius-lg)',
        border: '1px solid var(--border-subtle)',
      }}>
        {/* Left: Brand */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
          <div style={{
            width: '36px', height: '36px',
            borderRadius: '50%',
            background: 'linear-gradient(135deg, var(--amber), #e8a020)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: '16px', fontWeight: 700, color: 'var(--bg-void)',
            fontFamily: 'var(--font-display)',
          }}>P</div>
          <div>
            <div style={{
              fontFamily: 'var(--font-display)',
              fontSize: '1.35rem',
              fontWeight: 300,
              color: 'var(--text-accent)',
              letterSpacing: '0.04em',
              lineHeight: 1,
            }}>PyXA</div>
            <div style={{
              fontFamily: 'var(--font-code)',
              fontSize: '0.65rem',
              color: 'var(--text-muted)',
              letterSpacing: '0.15em',
              textTransform: 'uppercase',
              marginTop: '2px',
            }}>Nerve Center v1.0</div>
          </div>
        </div>

        {/* Center: Status */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span className={`status-dot ${statusColor}`} />
          <span style={{
            fontFamily: 'var(--font-code)',
            fontSize: '0.75rem',
            color: 'var(--text-secondary)',
            textTransform: 'uppercase',
            letterSpacing: '0.1em',
          }}>{state.status}</span>
        </div>

        {/* Right: Controls + Clock */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <button
            onClick={() => sendAction('/agent/start')}
            style={{
              fontFamily: 'var(--font-code)',
              fontSize: '0.7rem',
              padding: '5px 12px',
              borderRadius: 'var(--radius-sm)',
              border: '1px solid var(--emerald)',
              color: 'var(--emerald)',
              background: 'var(--emerald-dim)',
              cursor: 'pointer',
              transition: 'all 0.2s',
              letterSpacing: '0.05em',
            }}
            onMouseEnter={e => e.target.style.background = 'rgba(74, 222, 128, 0.25)'}
            onMouseLeave={e => e.target.style.background = 'var(--emerald-dim)'}
          >START</button>
          <button
            onClick={() => sendAction('/agent/stop')}
            style={{
              fontFamily: 'var(--font-code)',
              fontSize: '0.7rem',
              padding: '5px 12px',
              borderRadius: 'var(--radius-sm)',
              border: '1px solid var(--rose)',
              color: 'var(--rose)',
              background: 'var(--rose-dim)',
              cursor: 'pointer',
              transition: 'all 0.2s',
              letterSpacing: '0.05em',
            }}
            onMouseEnter={e => e.target.style.background = 'rgba(251, 113, 133, 0.25)'}
            onMouseLeave={e => e.target.style.background = 'var(--rose-dim)'}
          >STOP</button>
          <div style={{
            fontFamily: 'var(--font-code)',
            fontSize: '0.8rem',
            color: 'var(--text-muted)',
            marginLeft: '8px',
            minWidth: '68px',
            textAlign: 'right',
          }}>{formatTime(time)}</div>
        </div>
      </header>

      {/* ═══════════════════════════════════════════
          MAIN BODY — Three-Column Layout
          ═══════════════════════════════════════════ */}
      <div style={{
        flex: 1,
        display: 'flex',
        gap: '12px',
        minHeight: 0,
      }}>

        {/* ───── LEFT COLUMN: Metrics + Moltbook ───── */}
        <div className="animate-fade-in delay-1" style={{
          width: '320px',
          flexShrink: 0,
          display: 'flex',
          flexDirection: 'column',
          gap: '12px',
        }}>

          {/* System Metrics Card */}
          <div className="glass-card" style={{ padding: '20px', flexShrink: 0 }}>
            <div className="heading-display" style={{ fontSize: '1.2rem', marginBottom: '18px' }}>
              System Vitals
            </div>

            {/* CPU */}
            <div style={{ marginBottom: '14px' }}>
              <div style={{
                display: 'flex', justifyContent: 'space-between', marginBottom: '6px',
                fontFamily: 'var(--font-code)', fontSize: '0.7rem',
              }}>
                <span style={{ color: 'var(--text-secondary)' }}>CPU</span>
                <span style={{ color: 'var(--emerald)' }}>{state.cpu_ram_usage.cpu}%</span>
              </div>
              <div className="progress-track">
                <div className="progress-fill" style={{
                  width: `${state.cpu_ram_usage.cpu}%`,
                  background: 'linear-gradient(90deg, var(--emerald), #22c55e)',
                }} />
              </div>
            </div>

            {/* RAM */}
            <div style={{ marginBottom: '14px' }}>
              <div style={{
                display: 'flex', justifyContent: 'space-between', marginBottom: '6px',
                fontFamily: 'var(--font-code)', fontSize: '0.7rem',
              }}>
                <span style={{ color: 'var(--text-secondary)' }}>RAM</span>
                <span style={{ color: 'var(--amber)' }}>{state.cpu_ram_usage.ram}%</span>
              </div>
              <div className="progress-track">
                <div className="progress-fill" style={{
                  width: `${state.cpu_ram_usage.ram}%`,
                  background: 'linear-gradient(90deg, var(--amber), #f59e0b)',
                }} />
              </div>
            </div>

            {/* Neural Activity */}
            <div style={{
              display: 'flex', alignItems: 'center', gap: '8px',
              paddingTop: '10px',
              borderTop: '1px solid var(--border-subtle)',
            }}>
              <div className="animate-breathe" style={{
                width: '6px', height: '6px',
                borderRadius: '50%',
                background: 'var(--amber)',
              }} />
              <span style={{
                fontFamily: 'var(--font-code)',
                fontSize: '0.65rem',
                color: 'var(--text-muted)',
                textTransform: 'uppercase',
                letterSpacing: '0.1em',
              }}>Neural Activity: Active</span>
            </div>
          </div>

          {/* Local Moltbook Feed */}
          <div className="glass-card" style={{
            flex: 1,
            display: 'flex',
            flexDirection: 'column',
            padding: '20px',
            minHeight: 0,
          }}>
            <div className="heading-display" style={{
              fontSize: '1.2rem',
              marginBottom: '14px',
              paddingBottom: '12px',
              borderBottom: '1px solid var(--border-subtle)',
            }}>
              Event Chronicle
            </div>
            <div style={{
              flex: 1,
              overflowY: 'auto',
              display: 'flex',
              flexDirection: 'column',
              gap: '6px',
            }}>
              {state.moltbook_feed.map((entry, idx) => (
                <div key={idx} className="hover-lift" style={{
                  padding: '10px 12px',
                  background: 'var(--bg-input)',
                  borderRadius: 'var(--radius-sm)',
                  border: '1px solid var(--border-subtle)',
                  fontFamily: 'var(--font-code)',
                  fontSize: '0.72rem',
                  color: entry.includes('[ERROR]') ? 'var(--rose)' :
                    entry.includes('[ACHIEVEMENT]') ? 'var(--emerald)' :
                      entry.includes('[SCOUT]') ? 'var(--cyan)' :
                        'var(--text-secondary)',
                  lineHeight: '1.5',
                }}>
                  {entry}
                </div>
              ))}
              {state.moltbook_feed.length === 0 && (
                <div style={{
                  padding: '20px',
                  textAlign: 'center',
                  color: 'var(--text-muted)',
                  fontFamily: 'var(--font-display)',
                  fontStyle: 'italic',
                  fontSize: '0.9rem',
                }}>No events recorded yet.</div>
              )}
            </div>
          </div>
        </div>

        {/* ───── CENTER COLUMN: Active Thoughts ───── */}
        <div className="glass-card animate-fade-in delay-2" style={{
          flex: 1,
          display: 'flex',
          flexDirection: 'column',
          minWidth: 0,
          padding: 0,
          overflow: 'hidden',
        }}>
          {/* Header with accent bar */}
          <div className="accent-bar" style={{
            padding: '16px 20px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}>
            <div className="heading-display" style={{ fontSize: '1.2rem' }}>
              Active Cognition
            </div>
            <div style={{
              fontFamily: 'var(--font-code)',
              fontSize: '0.65rem',
              color: 'var(--text-muted)',
              textTransform: 'uppercase',
              letterSpacing: '0.1em',
            }}>
              stream://neural.out
            </div>
          </div>

          {/* Terminal Body */}
          <div style={{
            flex: 1,
            overflowY: 'auto',
            padding: '20px',
            background: 'var(--bg-void)',
            margin: '0 1px',
            fontFamily: 'var(--font-code)',
            fontSize: '0.8rem',
            lineHeight: '1.8',
            color: 'var(--text-secondary)',
            whiteSpace: 'pre-wrap',
            wordBreak: 'break-word',
          }}>
            <span style={{ color: 'var(--text-muted)', userSelect: 'none' }}>{'> '}</span>
            {state.current_thought}
          </div>

          {/* Command Input */}
          <form onSubmit={handleCommandSubmit} style={{
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            padding: '12px 16px',
            borderTop: '1px solid var(--border-subtle)',
            background: 'var(--bg-surface)',
          }}>
            <span style={{
              color: 'var(--text-accent-dim)',
              fontFamily: 'var(--font-code)',
              fontSize: '0.85rem',
              userSelect: 'none',
            }}>❯</span>
            <input
              type="text"
              value={commandText}
              onChange={e => setCommandText(e.target.value)}
              placeholder="speak to the agent..."
              className="cmd-input"
              style={{ flex: 1, border: 'none', background: 'transparent', padding: '6px 0' }}
              autoComplete="off"
              spellCheck="false"
            />
            <button type="submit" style={{
              fontFamily: 'var(--font-code)',
              fontSize: '0.7rem',
              padding: '6px 14px',
              borderRadius: 'var(--radius-sm)',
              border: '1px solid var(--border-default)',
              color: 'var(--text-accent-dim)',
              background: 'transparent',
              cursor: 'pointer',
              transition: 'all 0.2s',
              letterSpacing: '0.05em',
              textTransform: 'uppercase',
            }}
              onMouseEnter={e => { e.target.style.borderColor = 'var(--amber)'; e.target.style.color = 'var(--amber)'; }}
              onMouseLeave={e => { e.target.style.borderColor = 'var(--border-default)'; e.target.style.color = 'var(--text-accent-dim)'; }}
            >
              Execute
            </button>
          </form>
        </div>

        {/* ───── RIGHT COLUMN: Skill Store ───── */}
        <div className="animate-fade-in delay-3" style={{
          width: '280px',
          flexShrink: 0,
        }}>
          <SkillStore state={state} />
        </div>
      </div>
    </div>
  );
}

export default App;
