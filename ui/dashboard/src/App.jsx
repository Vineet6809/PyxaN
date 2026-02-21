import React, { useState, useEffect } from 'react';

function App() {
  const [cpu, setCpu] = useState(12);
  const [ram, setRam] = useState(4.2);

  // Mock metrics update
  useEffect(() => {
    const interval = setInterval(() => {
      setCpu(Math.floor(Math.random() * 20) + 10);
      setRam(+(Math.random() * 1.5 + 4.0).toFixed(1));
    }, 2000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex h-screen w-screen bg-slate-950 text-slate-200 font-mono p-4 gap-4 box-border">

      {/* Left Column: System & Local Moltbook */}
      <div className="flex flex-col w-1/3 gap-4">

        {/* System Metrics */}
        <div className="flex-none border-2 border-slate-700 bg-slate-900 p-4">
          <h2 className="text-xl font-bold border-b-2 border-slate-700 pb-2 mb-4 text-emerald-400">
            [ SYSTEM METRICS ]
          </h2>
          <div className="space-y-4">
            <div>
              <div className="flex justify-between mb-1">
                <span>CPU Usage</span>
                <span className="text-emerald-400">{cpu}%</span>
              </div>
              <div className="w-full bg-slate-800 h-2 border border-slate-700">
                <div className="bg-emerald-400 h-full" style={{ width: `${cpu}%` }}></div>
              </div>
            </div>
            <div>
              <div className="flex justify-between mb-1">
                <span>RAM Usage</span>
                <span className="text-amber-400">{ram} GB</span>
              </div>
              <div className="w-full bg-slate-800 h-2 border border-slate-700">
                <div className="bg-amber-400 h-full" style={{ width: `${(ram / 16) * 100}%` }}></div>
              </div>
            </div>
            <div className="pt-2 text-xs text-slate-500">
              STATUS: ONLINE | CORE: IDLE
            </div>
          </div>
        </div>

        {/* Local Moltbook Feed */}
        <div className="flex-1 flex flex-col border-2 border-slate-700 bg-slate-900 p-4 min-h-0">
          <h2 className="text-xl font-bold border-b-2 border-slate-700 pb-2 mb-4 text-blue-400">
            [ LOCAL MOLTBOOK ]
          </h2>
          <div className="flex-1 overflow-y-auto text-sm space-y-2 pr-2">
            <div className="p-2 border border-slate-700 bg-slate-800">
              <span className="text-slate-400">[12:00:00]</span>
              <span className="text-blue-300 ml-2">System Instantiated.</span>
            </div>
            <div className="p-2 border border-slate-700 bg-slate-800">
              <span className="text-slate-400">[12:00:05]</span>
              <span className="text-emerald-300 ml-2">ACHIEVEMENT: Phase 3 Initialized</span>
            </div>
            <div className="p-2 border border-slate-700 bg-slate-800">
              <span className="text-slate-400">[12:00:10]</span>
              <span className="text-amber-300 ml-2">Warning: Zero-glassmorphism protocol enforced.</span>
            </div>
          </div>
        </div>
      </div>

      {/* Right Column: Active Thoughts */}
      <div className="flex-1 flex flex-col border-2 border-slate-700 bg-slate-900 p-4 min-w-0">
        <h2 className="text-xl font-bold border-b-2 border-slate-700 pb-2 mb-4 text-purple-400">
          [ ACTIVE THOUGHTS ]
        </h2>
        <div className="flex-1 overflow-y-auto bg-slate-950 border border-slate-700 p-4 text-sm font-mono whitespace-pre-wrap text-slate-300">
          {`> Initializing cognitive subroutines...
> Loading context from zero-copy memory buffers...
> Analyzing system environment...
  - OS: Windows
  - Theme: Utilitarian Classic
  - Transparency: Disabled (Strict mode active)
> Waiting for next sensory input...
_
`}
        </div>
      </div>

    </div>
  );
}

export default App;
