import React from 'react';

/**
 * SkillProposalToast — Slides in when the Agent encounters a gap in its tools
 * and proposes a community skill to install via ClawHub.
 */
function SkillProposalToast({ proposal, onInstall, onDismiss }) {
    if (!proposal || !proposal.skills || proposal.skills.length === 0) {
        return null;
    }

    const skill = proposal.skills[0]; // Propose the top match

    return (
        <div className="fixed bottom-4 right-4 w-96 bg-slate-900 border-2 border-amber-500 shadow-lg shadow-amber-900/20 p-4 z-50 animate-slide-up">
            <div className="flex justify-between items-start mb-2">
                <h3 className="text-amber-500 font-bold font-mono">
                    [ ⚠️ SKILL GAP DETECTED ]
                </h3>
                <button
                    onClick={onDismiss}
                    className="text-slate-500 hover:text-white"
                >
                    ✕
                </button>
            </div>

            <p className="text-sm text-slate-300 mb-4">
                I don't have a tool to handle <span className="text-amber-300 font-mono">"{proposal.intent}"</span>.
                I found a community skill that might help:
            </p>

            <div className="bg-slate-950 border border-slate-700 p-3 mb-4">
                <div className="font-bold text-blue-400">{skill.name}</div>
                <div className="text-xs text-slate-500 font-mono mb-1">{skill.id}</div>
                <div className="text-sm text-slate-400">{skill.description}</div>
            </div>

            <div className="flex gap-2">
                <button
                    onClick={() => onInstall(skill.id)}
                    className="flex-1 bg-amber-600 hover:bg-amber-500 text-white font-bold py-2 px-4 transition-colors text-sm uppercase"
                >
                    Install & Resume
                </button>
                <button
                    onClick={onDismiss}
                    className="flex-1 bg-slate-800 hover:bg-slate-700 text-slate-300 font-bold py-2 px-4 transition-colors text-sm uppercase"
                >
                    Cancel Process
                </button>
            </div>
        </div>
    );
}

export default SkillProposalToast;
