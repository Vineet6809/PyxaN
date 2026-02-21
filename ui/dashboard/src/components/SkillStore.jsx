import React from 'react';

/**
 * SkillStore — Displays installed vs quarantined skills from ClawHub.
 */
function SkillStore({ state }) {
    const installedSkills = [
        { id: "core.watch_youtube", desc: "Native YouTube PWA Flow", version: "1.0.0" },
        { id: "core.send_whatsapp", desc: "Vision-based WhatsApp Flow", version: "1.0.0" }
    ];

    const quarantinedSkills = [
        { id: "cmty.wipe_disk", desc: "Suspicious execution detected", violations: 2 }
    ];

    return (
        <div className="glass-card" style={{
            height: '100%',
            display: 'flex',
            flexDirection: 'column',
            overflow: 'hidden',
        }}>

            {/* Header */}
            <div className="accent-bar" style={{ padding: '16px 20px' }}>
                <div className="heading-display" style={{ fontSize: '1.2rem' }}>
                    Skill Armory
                </div>
                <div style={{
                    fontFamily: 'var(--font-code)',
                    fontSize: '0.6rem',
                    color: 'var(--text-muted)',
                    textTransform: 'uppercase',
                    letterSpacing: '0.12em',
                    marginTop: '4px',
                }}>
                    <span style={{ color: 'var(--emerald)' }}>●</span>&ensp;ClawHub Connected
                </div>
            </div>

            <div style={{
                flex: 1,
                overflowY: 'auto',
                padding: '16px',
                display: 'flex',
                flexDirection: 'column',
                gap: '20px',
            }}>

                {/* Installed Skills */}
                <div>
                    <div style={{
                        fontFamily: 'var(--font-code)',
                        fontSize: '0.65rem',
                        color: 'var(--emerald)',
                        textTransform: 'uppercase',
                        letterSpacing: '0.12em',
                        marginBottom: '10px',
                        paddingBottom: '6px',
                        borderBottom: '1px solid var(--border-subtle)',
                    }}>Installed</div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                        {installedSkills.map(skill => (
                            <div key={skill.id} className="hover-lift" style={{
                                padding: '10px 12px',
                                background: 'var(--bg-input)',
                                borderRadius: 'var(--radius-sm)',
                                border: '1px solid var(--emerald-dim)',
                                borderLeft: '3px solid var(--emerald)',
                            }}>
                                <div style={{
                                    fontFamily: 'var(--font-code)',
                                    fontSize: '0.72rem',
                                    color: 'var(--emerald)',
                                    fontWeight: 500,
                                    marginBottom: '2px',
                                }}>{skill.id}</div>
                                <div style={{
                                    fontFamily: 'var(--font-body)',
                                    fontSize: '0.7rem',
                                    color: 'var(--text-muted)',
                                }}>
                                    {skill.desc}
                                    <span style={{
                                        float: 'right',
                                        fontFamily: 'var(--font-code)',
                                        fontSize: '0.6rem',
                                        color: 'var(--text-muted)',
                                        opacity: 0.6,
                                    }}>v{skill.version}</span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Quarantine Zone */}
                <div>
                    <div style={{
                        fontFamily: 'var(--font-code)',
                        fontSize: '0.65rem',
                        color: 'var(--rose)',
                        textTransform: 'uppercase',
                        letterSpacing: '0.12em',
                        marginBottom: '10px',
                        paddingBottom: '6px',
                        borderBottom: '1px solid var(--border-subtle)',
                    }}>Quarantine</div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                        {quarantinedSkills.map(skill => (
                            <div key={skill.id} className="hover-lift" style={{
                                padding: '10px 12px',
                                background: 'var(--bg-input)',
                                borderRadius: 'var(--radius-sm)',
                                border: '1px solid var(--rose-dim)',
                                borderLeft: '3px solid var(--rose)',
                            }}>
                                <div style={{
                                    fontFamily: 'var(--font-code)',
                                    fontSize: '0.72rem',
                                    color: 'var(--rose)',
                                    fontWeight: 500,
                                    marginBottom: '2px',
                                }}>{skill.id}</div>
                                <div style={{
                                    fontFamily: 'var(--font-body)',
                                    fontSize: '0.7rem',
                                    color: 'var(--text-muted)',
                                }}>
                                    {skill.desc}
                                    <span style={{
                                        float: 'right',
                                        fontFamily: 'var(--font-code)',
                                        fontSize: '0.6rem',
                                        color: 'var(--rose)',
                                        fontWeight: 700,
                                    }}>{skill.violations} AST</span>
                                </div>
                            </div>
                        ))}
                        {quarantinedSkills.length === 0 && (
                            <div style={{
                                padding: '12px',
                                textAlign: 'center',
                                color: 'var(--text-muted)',
                                fontFamily: 'var(--font-display)',
                                fontStyle: 'italic',
                                fontSize: '0.85rem',
                            }}>Zone clear.</div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}

export default SkillStore;
