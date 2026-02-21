import React from 'react';

/**
 * SkillProposalToast — Slides in when the Agent encounters a gap in its tools
 * and proposes a community skill to install via ClawHub.
 */
function SkillProposalToast({ proposal, onInstall, onDismiss }) {
    if (!proposal || !proposal.skills || proposal.skills.length === 0) {
        return null;
    }

    const skill = proposal.skills[0];

    return (
        <div className="animate-slide-right" style={{
            position: 'fixed',
            bottom: '20px',
            right: '20px',
            width: '360px',
            background: 'linear-gradient(160deg, var(--bg-elevated), var(--bg-surface))',
            border: '1px solid var(--border-accent)',
            borderRadius: 'var(--radius-lg)',
            padding: '20px',
            boxShadow: 'var(--shadow-modal)',
            zIndex: 50,
        }}>

            {/* Header */}
            <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-start',
                marginBottom: '12px',
            }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <div style={{
                        width: '28px', height: '28px',
                        borderRadius: '50%',
                        background: 'linear-gradient(135deg, rgba(255,191,71,0.2), rgba(255,191,71,0.05))',
                        border: '1px solid var(--border-accent)',
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        fontSize: '13px',
                    }}>🔍</div>
                    <div className="heading-display" style={{ fontSize: '1rem' }}>
                        Skill Gap
                    </div>
                </div>
                <button
                    onClick={onDismiss}
                    style={{
                        background: 'none', border: 'none',
                        color: 'var(--text-muted)',
                        cursor: 'pointer',
                        fontSize: '16px',
                        padding: '2px 6px',
                        borderRadius: 'var(--radius-sm)',
                        transition: 'color 0.2s',
                    }}
                    onMouseEnter={e => e.target.style.color = 'var(--text-primary)'}
                    onMouseLeave={e => e.target.style.color = 'var(--text-muted)'}
                >✕</button>
            </div>

            {/* Description */}
            <p style={{
                fontFamily: 'var(--font-body)',
                fontSize: '0.8rem',
                color: 'var(--text-secondary)',
                lineHeight: '1.5',
                marginBottom: '14px',
            }}>
                No tool for <span style={{
                    fontFamily: 'var(--font-code)',
                    color: 'var(--text-accent)',
                    fontSize: '0.75rem',
                }}>"{proposal.intent}"</span>.
                A community skill might help:
            </p>

            {/* Skill Card */}
            <div style={{
                padding: '12px',
                background: 'var(--bg-void)',
                borderRadius: 'var(--radius-md)',
                border: '1px solid var(--border-subtle)',
                borderLeft: '3px solid var(--cyan)',
                marginBottom: '16px',
            }}>
                <div style={{
                    fontFamily: 'var(--font-code)',
                    fontSize: '0.8rem',
                    color: 'var(--cyan)',
                    fontWeight: 500,
                    marginBottom: '2px',
                }}>{skill.name}</div>
                <div style={{
                    fontFamily: 'var(--font-code)',
                    fontSize: '0.6rem',
                    color: 'var(--text-muted)',
                    marginBottom: '4px',
                }}>{skill.id}</div>
                <div style={{
                    fontSize: '0.75rem',
                    color: 'var(--text-secondary)',
                }}>{skill.description}</div>
            </div>

            {/* Actions */}
            <div style={{ display: 'flex', gap: '8px' }}>
                <button
                    onClick={() => onInstall(skill.id)}
                    style={{
                        flex: 1,
                        fontFamily: 'var(--font-code)',
                        fontSize: '0.72rem',
                        padding: '10px 16px',
                        borderRadius: 'var(--radius-md)',
                        border: 'none',
                        color: 'var(--bg-void)',
                        background: 'linear-gradient(135deg, var(--amber), #e8a020)',
                        cursor: 'pointer',
                        fontWeight: 700,
                        letterSpacing: '0.04em',
                        textTransform: 'uppercase',
                        transition: 'box-shadow 0.2s',
                        boxShadow: '0 2px 12px rgba(255, 191, 71, 0.3)',
                    }}
                    onMouseEnter={e => e.target.style.boxShadow = '0 4px 20px rgba(255, 191, 71, 0.45)'}
                    onMouseLeave={e => e.target.style.boxShadow = '0 2px 12px rgba(255, 191, 71, 0.3)'}
                >Install & Resume</button>
                <button
                    onClick={onDismiss}
                    style={{
                        flex: 1,
                        fontFamily: 'var(--font-code)',
                        fontSize: '0.72rem',
                        padding: '10px 16px',
                        borderRadius: 'var(--radius-md)',
                        border: '1px solid var(--border-default)',
                        color: 'var(--text-muted)',
                        background: 'transparent',
                        cursor: 'pointer',
                        letterSpacing: '0.04em',
                        textTransform: 'uppercase',
                        transition: 'all 0.2s',
                    }}
                    onMouseEnter={e => { e.target.style.borderColor = 'var(--text-secondary)'; e.target.style.color = 'var(--text-secondary)'; }}
                    onMouseLeave={e => { e.target.style.borderColor = 'var(--border-default)'; e.target.style.color = 'var(--text-muted)'; }}
                >Dismiss</button>
            </div>
        </div>
    );
}

export default SkillProposalToast;
