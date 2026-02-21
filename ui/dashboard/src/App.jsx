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
    <div className="app-shell noise-overlay">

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

      {/* ═══════════════ TOP BAR ═══════════════ */}
      <header className="topbar animate-fade-in">
        {/* Left: Brand */}
        <div className="topbar-brand">
          <div className="brand-logo">P</div>
          <div>
            <div className="brand-name">PyXA</div>
            <div className="brand-sub">Nerve Center v1.0</div>
          </div>
        </div>

        {/* Center: Status */}
        <div className="topbar-status">
          <span className={`status-dot ${statusColor}`} />
          <span className="status-label">{state.status}</span>
        </div>

        {/* Right: Controls + Clock */}
        <div className="topbar-controls">
          <button onClick={() => sendAction('/agent/start')} className="btn btn-start">START</button>
          <button onClick={() => sendAction('/agent/stop')} className="btn btn-stop">STOP</button>
          <div className="topbar-clock">{formatTime(time)}</div>
        </div>
      </header>

      {/* ═══════════════ MAIN BODY ═══════════════ */}
      <div className="main-grid">

        {/* ───── LEFT: Metrics + Moltbook ───── */}
        <div className="col-left animate-fade-in delay-1">

          {/* System Metrics Card */}
          <div className="glass-card card-metrics">
            <div className="heading-display card-title">System Vitals</div>

            {/* CPU */}
            <div className="metric-row">
              <div className="metric-header">
                <span className="metric-label">CPU</span>
                <span className="metric-value" style={{ color: 'var(--emerald)' }}>{state.cpu_ram_usage.cpu}%</span>
              </div>
              <div className="progress-track">
                <div className="progress-fill" style={{
                  width: `${state.cpu_ram_usage.cpu}%`,
                  background: 'linear-gradient(90deg, var(--emerald), #22c55e)',
                }} />
              </div>
            </div>

            {/* RAM */}
            <div className="metric-row">
              <div className="metric-header">
                <span className="metric-label">RAM</span>
                <span className="metric-value" style={{ color: 'var(--amber)' }}>{state.cpu_ram_usage.ram}%</span>
              </div>
              <div className="progress-track">
                <div className="progress-fill" style={{
                  width: `${state.cpu_ram_usage.ram}%`,
                  background: 'linear-gradient(90deg, var(--amber), #f59e0b)',
                }} />
              </div>
            </div>

            {/* Neural Activity */}
            <div className="neural-activity">
              <div className="animate-breathe neural-dot" />
              <span className="neural-label">Neural Activity: Active</span>
            </div>
          </div>

          {/* Event Chronicle */}
          <div className="glass-card card-chronicle">
            <div className="heading-display card-title chronicle-title">Event Chronicle</div>
            <div className="chronicle-feed">
              {state.moltbook_feed.map((entry, idx) => (
                <div key={idx} className="hover-lift chronicle-entry" style={{
                  color: entry.includes('[ERROR]') ? 'var(--rose)' :
                    entry.includes('[ACHIEVEMENT]') ? 'var(--emerald)' :
                      entry.includes('[SCOUT]') ? 'var(--cyan)' :
                        'var(--text-secondary)',
                }}>
                  {entry}
                </div>
              ))}
              {state.moltbook_feed.length === 0 && (
                <div className="chronicle-empty">No events recorded yet.</div>
              )}
            </div>
          </div>
        </div>

        {/* ───── CENTER: Active Thoughts ───── */}
        <div className="glass-card col-center animate-fade-in delay-2">
          {/* Header */}
          <div className="cognition-header accent-bar">
            <div className="heading-display card-title">Active Cognition</div>
            <div className="cognition-stream">stream://neural.out</div>
          </div>

          {/* Terminal Body */}
          <div className="cognition-body">
            <span className="cognition-prompt">{'> '}</span>
            {state.current_thought}
          </div>

          {/* Command Input */}
          <form onSubmit={handleCommandSubmit} className="cognition-input">
            <span className="input-chevron">❯</span>
            <input
              type="text"
              value={commandText}
              onChange={e => setCommandText(e.target.value)}
              placeholder="speak to the agent..."
              className="cmd-input cmd-field"
              autoComplete="off"
              spellCheck="false"
            />
            <button type="submit" className="btn btn-execute">Execute</button>
          </form>
        </div>

        {/* ───── RIGHT: Skill Store ───── */}
        <div className="col-right animate-fade-in delay-3">
          <SkillStore state={state} />
        </div>
      </div>
    </div>
  );
}

export default App;
