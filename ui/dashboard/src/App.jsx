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
        console.error("Failed to fetch state:", error);
        setState(s => ({ ...s, status: "connection lost" }));
      }
    };

    // Initial fetch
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
    // Optimistically clear it locally
    setState(s => ({ ...s, pending_proposal: null }));
  };

  const handleCommandSubmit = (e) => {
    e.preventDefault();
    if (!commandText.trim()) return;
    sendAction('/command', 'POST', { intent: commandText });
    setCommandText("");
  };

  return (
    <div className="flex h-screen w-screen bg-slate-950 text-slate-200 font-mono p-4 gap-4 box-border relative">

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

      {/* Left Column: System & Local Moltbook */}
      <div className="flex flex-col w-1/3 gap-4">

        {/* System Metrics */}
        <div className="flex-none border-2 border-slate-700 bg-slate-900 p-4 relative">

          {/* Controls overlay */}
          <div className="absolute top-4 right-4 flex gap-2">
            <button
              onClick={() => sendAction('/agent/start')}
              className="px-2 py-1 text-xs border border-emerald-500 text-emerald-500 hover:bg-emerald-950 transition-colors"
              title="Start/Resume Agent">
              START
            </button>
            <button
              onClick={() => sendAction('/agent/stop')}
              className="px-2 py-1 text-xs border border-rose-500 text-rose-500 hover:bg-rose-950 transition-colors"
              title="Stop/Pause Agent">
              STOP
            </button>
          </div>

          <h2 className="text-xl font-bold border-b-2 border-slate-700 pb-2 mb-4 text-emerald-400">
            [ SYSTEM METRICS ]
          </h2>
          <div className="space-y-4">
            <div>
              <div className="flex justify-between mb-1 text-sm">
                <span>CPU Usage</span>
                <span className="text-emerald-400">{state.cpu_ram_usage.cpu}%</span>
              </div>
              <div className="w-full bg-slate-800 h-2 border border-slate-700">
                <div className="bg-emerald-400 h-full transition-all duration-1000" style={{ width: `${state.cpu_ram_usage.cpu}%` }}></div>
              </div>
            </div>
            <div>
              <div className="flex justify-between mb-1 text-sm">
                <span>RAM Usage</span>
                <span className="text-amber-400">{state.cpu_ram_usage.ram}%</span>
              </div>
              <div className="w-full bg-slate-800 h-2 border border-slate-700">
                <div className="bg-amber-400 h-full transition-all duration-1000" style={{ width: `${state.cpu_ram_usage.ram}%` }}></div>
              </div>
            </div>
            <div className="pt-2 text-xs text-slate-500 uppercase">
              STATUS: {state.status}
            </div>
          </div>
        </div>

        {/* Local Moltbook Feed */}
        <div className="flex-1 flex flex-col border-2 border-slate-700 bg-slate-900 p-4 min-h-0">
          <h2 className="text-xl font-bold border-b-2 border-slate-700 pb-2 mb-4 text-blue-400">
            [ LOCAL MOLTBOOK ]
          </h2>
          <div className="flex-1 overflow-y-auto text-sm space-y-2 pr-2">
            {state.moltbook_feed.map((entry, idx) => (
              <div key={idx} className="p-2 border border-slate-700 bg-slate-800">
                <span className="text-blue-300">{entry}</span>
              </div>
            ))}
            {state.moltbook_feed.length === 0 && (
              <div className="p-2 text-slate-500 italic">No entries yet.</div>
            )}
          </div>
        </div>
      </div>

      {/* Middle Column: ClawHub Skill Store */}
      <div className="flex flex-col w-1/4 min-w-[250px] gap-4">
        <SkillStore state={state} />
      </div>

      {/* Right Column: Active Thoughts */}
      <div className="flex-1 flex flex-col border-2 border-slate-700 bg-slate-900 p-4 min-w-0 pb-0">
        <h2 className="text-xl font-bold border-b-2 border-slate-700 pb-2 text-purple-400">
          [ ACTIVE THOUGHTS ]
        </h2>

        {/* Terminal Area */}
        <div className="flex-1 overflow-y-auto bg-slate-950 border-x border-slate-700 p-4 mt-4 mb-0 text-sm font-mono whitespace-pre-wrap text-slate-300">
          {state.current_thought}
        </div>

        {/* Command Input Area */}
        <form onSubmit={handleCommandSubmit} className="flex-none p-4 bg-slate-950 border-x border-b border-slate-700 flex gap-2 mb-4">
          <span className="text-purple-400 self-center">{`>`}</span>
          <input
            type="text"
            value={commandText}
            onChange={e => setCommandText(e.target.value)}
            placeholder="Enter command intent..."
            className="flex-1 bg-transparent border-none outline-none text-slate-200 placeholder-slate-600 font-mono"
            autoComplete="off"
            spellCheck="false"
          />
          <button type="submit" className="text-slate-500 hover:text-purple-400 transition-colors uppercase text-sm font-bold">
            [EXECUTE]
          </button>
        </form>
      </div>

    </div >
  );
}

export default App;
