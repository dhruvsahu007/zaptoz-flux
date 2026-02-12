'use client';

import { useState, useEffect, useRef } from 'react';
import { Bot, CheckCircle, Loader2, Clock, AlertTriangle, ChevronDown, ChevronRight, Database, Shield, Gauge, Lock } from 'lucide-react';

interface AgentResult {
    agent_name: string;
    domain: string;
    risk_score: number;
    explanation: string;
    recommended_action: string;
    processing_time_ms: number;
    data_sources?: string[];
    confidence_score?: number;
    decision_latency_ms?: number;
    reasoning_trace?: {
        trigger_event_ids?: string[];
        entities_referenced?: string[];
        governance_checks?: string[];
    };
    _governance_redacted?: boolean;
}

interface CrossDomainCorrelation {
    detected: boolean;
    domains: string[];
    impact_chain: string[];
}

interface GovernanceLiveEvent {
    event: string;
    agent?: string;
    detail?: string;
    timestamp: string;
}

interface AgentTimelineProps {
    agentResults: AgentResult[];
    activeAgent: string | null;
    isSimulating: boolean;
    crossDomainCorrelation?: CrossDomainCorrelation | null;
    governanceLiveEvents?: GovernanceLiveEvent[];
}

const agentColors: Record<string, { bg: string; border: string; text: string; glow: string }> = {
    InventoryAgent: { bg: 'bg-blue-500/10', border: 'border-blue-500/30', text: 'text-blue-400', glow: 'shadow-blue-500/20' },
    FraudAgent: { bg: 'bg-purple-500/10', border: 'border-purple-500/30', text: 'text-purple-400', glow: 'shadow-purple-500/20' },
    FinanceImpactAgent: { bg: 'bg-amber-500/10', border: 'border-amber-500/30', text: 'text-amber-400', glow: 'shadow-amber-500/20' },
    ComplianceAgent: { bg: 'bg-green-500/10', border: 'border-green-500/30', text: 'text-green-400', glow: 'shadow-green-500/20' },
};

const agentOrder = ['InventoryAgent', 'FraudAgent', 'FinanceImpactAgent', 'ComplianceAgent'];

const domainIcons: Record<string, string> = {
    inventory: '📦',
    finance: '💰',
    crm: '😊',
};

const domainColorMap: Record<string, string> = {
    inventory: 'text-blue-400 bg-blue-500/15 border-blue-500/25',
    finance: 'text-amber-400 bg-amber-500/15 border-amber-500/25',
    crm: 'text-purple-400 bg-purple-500/15 border-purple-500/25',
};

/* Split text into 3 roughly equal chunks for streaming effect */
function splitIntoChunks(text: string, n = 3): string[] {
    if (!text) return [''];
    const words = text.split(' ');
    const chunkSize = Math.ceil(words.length / n);
    const chunks: string[] = [];
    for (let i = 0; i < n; i++) {
        chunks.push(words.slice(i * chunkSize, (i + 1) * chunkSize).join(' '));
    }
    return chunks.filter(c => c.length > 0);
}

/* Streaming text component — reveals in 3 chunks */
function StreamingText({ text, className }: { text: string; className?: string }) {
    const chunks = splitIntoChunks(text, 3);
    return (
        <span className={className}>
            {chunks.map((chunk, i) => (
                <span key={i} className={`text-stream-chunk text-stream-chunk-${i + 1}`}>
                    {chunk}{i < chunks.length - 1 ? ' ' : ''}
                </span>
            ))}
        </span>
    );
}

/* Governance redaction visual */
function RedactedValue({ agentName }: { agentName: string }) {
    const [phase, setPhase] = useState<'raw' | 'blurring' | 'masked'>('raw');

    useEffect(() => {
        const t1 = setTimeout(() => setPhase('blurring'), 400);
        const t2 = setTimeout(() => setPhase('masked'), 800);
        return () => { clearTimeout(t1); clearTimeout(t2); };
    }, []);

    return (
        <div className="mt-1.5 flex items-center gap-2 text-[10px]">
            {phase === 'raw' && (
                <span className="font-mono text-neon-red/70 tracking-wide">
                    4111-3498-XXXX-2234
                </span>
            )}
            {phase === 'blurring' && (
                <span className="font-mono text-neon-red/70 tracking-wide redaction-blur">
                    4111-3498-XXXX-2234
                </span>
            )}
            {phase === 'masked' && (
                <div className="flex items-center gap-1.5 redaction-badge" style={{ opacity: 1 }}>
                    <Lock className="w-3 h-3 text-neon-amber" />
                    <span className="text-neon-amber font-medium">Masked by Policy</span>
                    <span className="text-gray-600 ml-1">Governance Enforcement Applied</span>
                </div>
            )}
        </div>
    );
}

export default function AgentTimeline({
    agentResults,
    activeAgent,
    isSimulating,
    crossDomainCorrelation,
    governanceLiveEvents = [],
}: AgentTimelineProps) {
    const completedAgents = new Set(agentResults.map(r => r.agent_name));
    const [expandedAgents, setExpandedAgents] = useState<Set<string>>(new Set());

    const toggleExpanded = (name: string) => {
        setExpandedAgents(prev => {
            const next = new Set(prev);
            if (next.has(name)) {
                next.delete(name);
            } else {
                next.add(name);
            }
            return next;
        });
    };

    // Determine agent state
    const getAgentState = (name: string): 'IDLE' | 'REASONING' | 'DECIDING' | 'COMPLETED' => {
        if (completedAgents.has(name)) return 'COMPLETED';
        if (activeAgent === name) return 'REASONING';
        // Check if the previous agent just completed (deciding phase)
        const idx = agentOrder.indexOf(name);
        if (idx > 0 && activeAgent === agentOrder[idx] && completedAgents.has(agentOrder[idx - 1])) {
            return 'DECIDING';
        }
        return 'IDLE';
    };

    // State pill config
    const statePillConfig: Record<string, { bg: string; text: string; dotClass: string; label: string }> = {
        IDLE: { bg: 'bg-gray-700/50', text: 'text-gray-500', dotClass: '', label: 'IDLE' },
        REASONING: { bg: 'bg-amber-500/15', text: 'text-amber-400', dotClass: 'state-dot-reasoning', label: 'REASONING' },
        DECIDING: { bg: 'bg-green-500/15', text: 'text-green-400', dotClass: 'state-dot-deciding', label: 'DECIDING' },
        COMPLETED: { bg: 'bg-green-500/15', text: 'text-green-400', dotClass: '', label: 'COMPLETED' },
    };

    const activeGovernanceEvents = governanceLiveEvents.slice(-5);

    return (
        <div className="glass-card p-5 h-full flex flex-col overflow-y-auto">
            <h2 className="text-sm font-semibold text-white uppercase tracking-wider flex items-center gap-2 mb-4">
                <Bot className="w-4 h-4 text-neon-purple" />
                Agent Pipeline
            </h2>

            {/* Cross-Domain Correlation Banner with Causal Chain */}
            {crossDomainCorrelation?.detected && (
                <div className="mb-4 p-3 rounded-lg border border-neon-cyan/30 bg-neon-cyan/5 animate-fade-in">
                    <div className="flex items-center gap-2 mb-2">
                        <div className="w-2 h-2 rounded-full bg-neon-cyan animate-pulse" />
                        <span className="text-xs font-bold text-neon-cyan uppercase tracking-wider">
                            Cross-Domain Correlation Detected
                        </span>
                    </div>
                    {/* Causal Chain Bar */}
                    <div className="flex items-center gap-0 mt-2">
                        {crossDomainCorrelation.impact_chain.map((step, i) => {
                            const domain = crossDomainCorrelation.domains[i] || '';
                            const icon = domainIcons[domain] || '⚡';
                            return (
                                <div key={i} className="flex items-center">
                                    <div className={`flex items-center gap-1.5 text-[11px] px-2.5 py-1 rounded border ${domainColorMap[domain] || 'text-gray-400 bg-gray-500/10 border-gray-500/20'}`}>
                                        <span>{icon}</span>
                                        <span>{step}</span>
                                    </div>
                                    {i < crossDomainCorrelation.impact_chain.length - 1 && (
                                        <div className="w-8 mx-0.5">
                                            <div className="causal-chain-line" />
                                        </div>
                                    )}
                                </div>
                            );
                        })}
                    </div>
                </div>
            )}

            {/* Governance Live Indicators */}
            {activeGovernanceEvents.length > 0 && (
                <div className="mb-3 space-y-1">
                    {activeGovernanceEvents.map((ge, i) => (
                        <div key={i} className={`flex items-center gap-2 px-2 py-1 rounded text-[10px] font-mono animate-fade-in ${ge.event === 'policy_evaluation_started'
                            ? 'bg-neon-cyan/5 text-neon-cyan/80'
                            : ge.event === 'pii_masked'
                                ? 'bg-amber-500/10 text-amber-400'
                                : ge.event === 'role_access_blocked'
                                    ? 'bg-neon-red/10 text-neon-red'
                                    : 'bg-gray-500/5 text-gray-500'
                            }`}>
                            {ge.event === 'policy_evaluation_started' && (
                                <Loader2 className="w-3 h-3 animate-spin" />
                            )}
                            {ge.event === 'pii_masked' && (
                                <Shield className="w-3 h-3" />
                            )}
                            {ge.event === 'role_access_blocked' && (
                                <AlertTriangle className="w-3 h-3" />
                            )}
                            <span>
                                {ge.event === 'policy_evaluation_started' && `Evaluating ${ge.agent || 'agent'}...`}
                                {ge.event === 'pii_masked' && `1 Sensitive Field Masked`}
                                {ge.event === 'role_access_blocked' && `Access Blocked: ${ge.detail || 'Role violation'}`}
                            </span>
                        </div>
                    ))}
                </div>
            )}

            <div className="flex-1 space-y-3">
                {agentOrder.map((name, idx) => {
                    const result = agentResults.find(r => r.agent_name === name);
                    const state = getAgentState(name);
                    const isActive = state === 'REASONING' || state === 'DECIDING';
                    const isCompleted = state === 'COMPLETED';
                    const colors = agentColors[name] || agentColors.InventoryAgent;
                    const isExpanded = expandedAgents.has(name);
                    const pill = statePillConfig[state];
                    const isRedacted = result?._governance_redacted;

                    return (
                        <div
                            key={name}
                            className={`relative rounded-lg border p-4 transition-all duration-300 ${state === 'REASONING'
                                ? `${colors.bg} ${colors.border} agent-card-reasoning`
                                : isCompleted
                                    ? `${colors.bg} ${colors.border}`
                                    : isActive
                                        ? `${colors.bg} ${colors.border} shadow-lg`
                                        : 'bg-surface-elevated/30 border-surface-border opacity-50'
                                }`}
                        >
                            {/* Connector line */}
                            {idx < agentOrder.length - 1 && (
                                <div className={`absolute left-7 -bottom-3 w-0.5 h-3 ${isCompleted ? 'bg-neon-cyan/40' : 'bg-gray-700'}`} />
                            )}

                            <div className="flex items-start gap-3">
                                {/* Status icon */}
                                <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${isActive ? `${colors.bg} ${colors.border} border` :
                                    isCompleted ? 'bg-neon-green/10 border border-neon-green/30' :
                                        'bg-gray-800 border border-gray-700'
                                    }`}>
                                    {state === 'REASONING' ? (
                                        <Loader2 className={`w-4 h-4 ${colors.text} animate-spin`} />
                                    ) : isCompleted ? (
                                        <CheckCircle className="w-4 h-4 text-neon-green" />
                                    ) : state === 'DECIDING' ? (
                                        <Loader2 className={`w-4 h-4 text-green-400 animate-spin`} />
                                    ) : (
                                        <Clock className="w-4 h-4 text-gray-600" />
                                    )}
                                </div>

                                <div className="flex-1 min-w-0">
                                    <div className="flex items-center justify-between">
                                        <div className="flex items-center gap-2">
                                            <span className={`text-sm font-semibold ${isActive || isCompleted ? colors.text : 'text-gray-600'}`}>
                                                {name.replace('Agent', ' Agent')}
                                            </span>
                                            {/* State Pill */}
                                            <span className={`inline-flex items-center gap-1 text-[9px] font-mono px-1.5 py-0.5 rounded-full ${pill.bg} ${pill.text} ${state === 'REASONING' ? 'state-pill-reasoning' : ''}`}>
                                                {(state === 'REASONING' || state === 'DECIDING') && (
                                                    <span className={`w-1.5 h-1.5 rounded-full ${state === 'REASONING' ? 'bg-amber-400' : 'bg-green-400'} ${pill.dotClass}`} />
                                                )}
                                                {state === 'COMPLETED' && (
                                                    <span className="w-1.5 h-1.5 rounded-full bg-green-400" />
                                                )}
                                                {state}
                                            </span>
                                        </div>
                                        {/* Confidence + Latency + Risk Score */}
                                        {result && (
                                            <div className="flex items-center gap-2">
                                                {typeof result.confidence_score === 'number' && (
                                                    <span className="text-[10px] metric-mono text-gray-500" title="Confidence">
                                                        <Gauge className="w-3 h-3 inline mr-0.5 opacity-60" />
                                                        {result.confidence_score.toFixed(2)}
                                                    </span>
                                                )}
                                                <span className="text-[10px] metric-mono text-gray-500" title="Decision Latency">
                                                    {result.decision_latency_ms ?? result.processing_time_ms}ms
                                                </span>
                                                <span className={`text-xs font-bold metric-mono px-2 py-0.5 rounded-full ${result.risk_score >= 8 ? 'bg-neon-red/20 text-neon-red' :
                                                    result.risk_score >= 6 ? 'bg-neon-amber/20 text-neon-amber' :
                                                        'bg-neon-green/20 text-neon-green'
                                                    }`}>
                                                    {result.risk_score.toFixed(1)}
                                                </span>
                                            </div>
                                        )}
                                    </div>

                                    {state === 'REASONING' && (
                                        <p className="text-xs text-gray-400 mt-1">Analyzing event context...</p>
                                    )}

                                    {result && (
                                        <div className="mt-2 space-y-2">
                                            {/* Streaming text for explanation */}
                                            <p className="text-xs text-gray-400">
                                                <StreamingText text={result.explanation} />
                                            </p>
                                            <div className="flex items-center gap-1.5">
                                                <AlertTriangle className="w-3 h-3 text-neon-amber shrink-0" />
                                                <p className="text-xs text-neon-amber/80 line-clamp-1">{result.recommended_action}</p>
                                            </div>

                                            {/* Governance Redaction Visual (for redacted agents) */}
                                            {isRedacted && <RedactedValue agentName={name} />}

                                            {/* Data Sources */}
                                            {result.data_sources && result.data_sources.length > 0 && (
                                                <div className="mt-1.5">
                                                    <span className="text-[9px] text-gray-600 uppercase tracking-wider font-semibold">Data Sources</span>
                                                    <div className="flex flex-wrap gap-1 mt-1">
                                                        {result.data_sources.map((src, si) => (
                                                            <span key={si} className="inline-flex items-center gap-1 text-[10px] px-1.5 py-0.5 rounded bg-surface-elevated/60 border border-surface-border text-gray-500 font-mono">
                                                                <Database className="w-2.5 h-2.5 opacity-50" />
                                                                {src}
                                                            </span>
                                                        ))}
                                                    </div>
                                                </div>
                                            )}

                                            {/* Explainability Toggle */}
                                            {result.reasoning_trace && (
                                                <button
                                                    onClick={() => toggleExpanded(name)}
                                                    className="flex items-center gap-1 text-[10px] text-gray-500 hover:text-gray-300 transition-colors duration-200 mt-1"
                                                >
                                                    {isExpanded ? <ChevronDown className="w-3 h-3" /> : <ChevronRight className="w-3 h-3" />}
                                                    Why this decision was made
                                                </button>
                                            )}

                                            {/* Explainability Panel */}
                                            {isExpanded && result.reasoning_trace && (
                                                <div className="mt-2 p-2.5 rounded bg-black/20 border border-surface-border space-y-2 animate-slide-up">
                                                    {result.reasoning_trace.trigger_event_ids && result.reasoning_trace.trigger_event_ids.length > 0 && (
                                                        <div>
                                                            <span className="text-[9px] text-gray-600 uppercase tracking-wider font-semibold block mb-1">Trigger Events</span>
                                                            <div className="flex flex-wrap gap-1">
                                                                {result.reasoning_trace.trigger_event_ids.slice(0, 5).map((id, i) => (
                                                                    <span key={i} className="text-[9px] px-1.5 py-0.5 rounded bg-blue-500/10 border border-blue-500/20 text-blue-400 font-mono">
                                                                        {id.length > 16 ? `${id.slice(0, 16)}…` : id}
                                                                    </span>
                                                                ))}
                                                            </div>
                                                        </div>
                                                    )}
                                                    {result.reasoning_trace.entities_referenced && result.reasoning_trace.entities_referenced.length > 0 && (
                                                        <div>
                                                            <span className="text-[9px] text-gray-600 uppercase tracking-wider font-semibold block mb-1">Entities Referenced</span>
                                                            <div className="flex flex-wrap gap-1">
                                                                {result.reasoning_trace.entities_referenced.map((ent, i) => (
                                                                    <span key={i} className="text-[9px] px-1.5 py-0.5 rounded bg-purple-500/10 border border-purple-500/20 text-purple-400 font-mono">
                                                                        {ent}
                                                                    </span>
                                                                ))}
                                                            </div>
                                                        </div>
                                                    )}
                                                    {result.reasoning_trace.governance_checks && result.reasoning_trace.governance_checks.length > 0 && (
                                                        <div>
                                                            <span className="text-[9px] text-gray-600 uppercase tracking-wider font-semibold block mb-1">Governance Checks</span>
                                                            <div className="flex flex-wrap gap-1">
                                                                {result.reasoning_trace.governance_checks.map((gc, i) => (
                                                                    <span key={i} className="text-[9px] px-1.5 py-0.5 rounded bg-green-500/10 border border-green-500/20 text-green-400 font-mono">
                                                                        {gc}
                                                                    </span>
                                                                ))}
                                                            </div>
                                                        </div>
                                                    )}
                                                </div>
                                            )}
                                        </div>
                                    )}
                                </div>
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
