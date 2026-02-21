import React from 'react';

/**
 * ApprovalModal — shown when the agent requires Human-in-the-Loop approval.
 */
function ApprovalModal({ thought, onApprove, onDeny }) {
    return (
        <div style={{
            position: 'fixed', inset: 0, zIndex: 50,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            background: 'rgba(12, 10, 9, 0.85)',
            backdropFilter: 'blur(8px)',
        }}>
            <div className="animate-fade-in" style={{
                maxWidth: '480px',
                width: '90%',
                background: 'linear-gradient(160deg, var(--bg-elevated), var(--bg-surface))',
                border: '1px solid var(--border-accent)',
                borderRadius: 'var(--radius-xl)',
                padding: '28px',
                boxShadow: 'var(--shadow-modal)',
            }}>

                {/* Header */}
                <div style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '12px',
                    marginBottom: '20px',
                    paddingBottom: '16px',
                    borderBottom: '1px solid var(--border-subtle)',
                }}>
                    <div style={{
                        width: '40px', height: '40px',
                        borderRadius: '50%',
                        background: 'linear-gradient(135deg, rgba(255,191,71,0.2), rgba(255,191,71,0.05))',
                        border: '1px solid var(--border-accent)',
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        fontSize: '18px',
                    }}>⚡</div>
                    <div>
                        <div className="heading-display" style={{ fontSize: '1.3rem' }}>
                            Approval Required
                        </div>
                        <div style={{
                            fontFamily: 'var(--font-code)',
                            fontSize: '0.65rem',
                            color: 'var(--text-muted)',
                            textTransform: 'uppercase',
                            letterSpacing: '0.1em',
                            marginTop: '2px',
                        }}>Human-in-the-loop gate triggered</div>
                    </div>
                </div>

                {/* Action Description */}
                <div style={{
                    padding: '16px',
                    background: 'var(--bg-void)',
                    borderRadius: 'var(--radius-md)',
                    border: '1px solid var(--border-subtle)',
                    marginBottom: '24px',
                    fontFamily: 'var(--font-code)',
                    fontSize: '0.8rem',
                    lineHeight: '1.7',
                    color: 'var(--text-secondary)',
                    whiteSpace: 'pre-wrap',
                }}>
                    {thought || "The agent wants to perform a high-risk action."}
                </div>

                {/* Buttons */}
                <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
                    <button
                        onClick={onDeny}
                        style={{
                            fontFamily: 'var(--font-code)',
                            fontSize: '0.75rem',
                            padding: '10px 24px',
                            borderRadius: 'var(--radius-md)',
                            border: '1px solid var(--rose)',
                            color: 'var(--rose)',
                            background: 'var(--rose-dim)',
                            cursor: 'pointer',
                            transition: 'all 0.2s',
                            fontWeight: 500,
                            letterSpacing: '0.05em',
                            textTransform: 'uppercase',
                        }}
                        onMouseEnter={e => e.target.style.background = 'rgba(251, 113, 133, 0.25)'}
                        onMouseLeave={e => e.target.style.background = 'var(--rose-dim)'}
                    >Deny</button>
                    <button
                        onClick={onApprove}
                        style={{
                            fontFamily: 'var(--font-code)',
                            fontSize: '0.75rem',
                            padding: '10px 24px',
                            borderRadius: 'var(--radius-md)',
                            border: 'none',
                            color: 'var(--bg-void)',
                            background: 'linear-gradient(135deg, var(--amber), #e8a020)',
                            cursor: 'pointer',
                            transition: 'all 0.2s',
                            fontWeight: 700,
                            letterSpacing: '0.05em',
                            textTransform: 'uppercase',
                            boxShadow: '0 2px 12px rgba(255, 191, 71, 0.3)',
                        }}
                        onMouseEnter={e => e.target.style.boxShadow = '0 4px 20px rgba(255, 191, 71, 0.45)'}
                        onMouseLeave={e => e.target.style.boxShadow = '0 2px 12px rgba(255, 191, 71, 0.3)'}
                    >Approve</button>
                </div>
            </div>
        </div>
    );
}

export default ApprovalModal;
