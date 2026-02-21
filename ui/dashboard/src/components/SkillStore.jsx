import React from 'react';

/**
 * SkillStore — Displays installed vs quarantined skills from ClawHub.
 */
function SkillStore({ state }) {
    // We mock the installed/quarantined lists here, but in a real app
    // these would be fetched from the backend (e.g. GET /skills).
    const installedSkills = [
        { id: "core.watch_youtube", desc: "Native YouTube PWA Flow", version: "1.0.0" },
        { id: "core.send_whatsapp", desc: "Vision-based WhatsApp Flow", version: "1.0.0" }
    ];

    const quarantinedSkills = [
        { id: "cmty.wipe_disk", desc: "Suspicious execution detected", violations: 2 }
    ];

    return (
        <div className="flex flex-col h-full bg-slate-950 border border-slate-700">

            {/* Header */}
            <div className="flex-none border-b-2 border-slate-700 p-4">
                <h2 className="text-xl font-bold text-blue-400 font-mono">
                    [ CLAWHUB SKILL STORE ]
                </h2>
                <div className="text-xs text-slate-500 mt-1">
                    REMOTE REPOSITORY: CONNECTED
                </div>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-6">

                {/* Installed Skills */}
                <div>
                    <h3 className="text-emerald-500 font-bold mb-3 font-mono border-b border-slate-800 pb-1">
                        &gt; INSTALLED_SKILLS
                    </h3>
                    <div className="grid grid-cols-1 gap-3">
                        {installedSkills.map(skill => (
                            <div key={skill.id} className="flex justify-between items-center p-3 bg-slate-900 border border-emerald-900/50">
                                <div>
                                    <div className="text-emerald-400 font-bold text-sm">{skill.id}</div>
                                    <div className="text-slate-400 text-xs">{skill.desc}</div>
                                </div>
                                <div className="text-slate-600 text-xs text-right">
                                    v{skill.version}<br />
                                    <span className="text-emerald-500/50">ACTIVE</span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Quarantine Zone */}
                <div>
                    <h3 className="text-rose-500 font-bold mb-3 font-mono border-b border-slate-800 pb-1">
                        &gt; QUARANTINE_ZONE
                    </h3>
                    <div className="grid grid-cols-1 gap-3">
                        {quarantinedSkills.map(skill => (
                            <div key={skill.id} className="flex justify-between items-center p-3 bg-slate-900 border border-rose-900/30">
                                <div>
                                    <div className="text-rose-400 font-bold text-sm">{skill.id}</div>
                                    <div className="text-slate-400 text-xs">{skill.desc}</div>
                                </div>
                                <div className="text-rose-500 text-xs text-right font-bold">
                                    {skill.violations} VIOLATIONS<br />
                                    <span className="text-rose-600/70">BLOCKED</span>
                                </div>
                            </div>
                        ))}
                        {quarantinedSkills.length === 0 && (
                            <div className="text-slate-500 text-xs italic">Quarantine empty.</div>
                        )}
                    </div>
                </div>

            </div>
        </div>
    );
}

export default SkillStore;
