import React from 'react';

/**
 * ApprovalModal — shown when the agent requires Human-in-the-Loop approval.
 * Displays the pending action and provides Approve / Deny buttons.
 */
function ApprovalModal({ thought, onApprove, onDeny }) {
    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-70">
            <div className="border-2 border-amber-500 bg-slate-900 p-6 max-w-lg w-full mx-4 shadow-lg shadow-amber-500/20">

                {/* Header */}
                <div className="flex items-center gap-2 border-b-2 border-slate-700 pb-3 mb-4">
                    <span className="text-amber-400 text-2xl">⚠</span>
                    <h2 className="text-xl font-bold text-amber-400 font-mono">
                        [ APPROVAL REQUIRED ]
                    </h2>
                </div>

                {/* Action Description */}
                <div className="bg-slate-950 border border-slate-700 p-4 mb-6 font-mono text-sm text-slate-300 whitespace-pre-wrap">
                    {thought || "The agent wants to perform a high-risk action."}
                </div>

                {/* Buttons */}
                <div className="flex gap-4 justify-end">
                    <button
                        onClick={onDeny}
                        className="px-4 py-2 border-2 border-rose-500 text-rose-500 font-mono font-bold text-sm hover:bg-rose-950 transition-colors uppercase"
                    >
                        [ DENY ]
                    </button>
                    <button
                        onClick={onApprove}
                        className="px-4 py-2 border-2 border-emerald-500 text-emerald-500 font-mono font-bold text-sm hover:bg-emerald-950 transition-colors uppercase"
                    >
                        [ APPROVE ]
                    </button>
                </div>
            </div>
        </div>
    );
}

export default ApprovalModal;
