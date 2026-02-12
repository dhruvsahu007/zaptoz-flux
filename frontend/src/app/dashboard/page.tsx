'use client';

import { useState, useEffect, useCallback } from 'react';
import Header from '@/components/Header';
import EventFeed from '@/components/EventFeed';
import AgentTimeline from '@/components/AgentTimeline';
import RiskGauges from '@/components/RiskGauges';
import RevenueImpact from '@/components/RevenueImpact';
import GovernanceAlerts from '@/components/GovernanceAlerts';
import ExecutiveSummary from '@/components/ExecutiveSummary';
import CrisisButton from '@/components/CrisisButton';
import { useWebSocket } from '@/hooks/useWebSocket';
import { simulateCrisis } from '@/lib/api';

interface GovernanceLiveEvent {
    event: string;
    agent?: string;
    detail?: string;
    timestamp: string;
}

interface CrossDomainCorrelation {
    detected: boolean;
    domains: string[];
    impact_chain: string[];
}

export default function DashboardPage() {
    const { isConnected, messages, lastMessage } = useWebSocket();

    const [isSimulating, setIsSimulating] = useState(false);
    const [liveEvents, setLiveEvents] = useState<any[]>([]);
    const [agentResults, setAgentResults] = useState<any[]>([]);
    const [activeAgent, setActiveAgent] = useState<string | null>(null);
    const [projectedLoss, setProjectedLoss] = useState<any | null>(null);
    const [governanceViolations, setGovernanceViolations] = useState<any[]>([]);
    const [executiveSummary, setExecutiveSummary] = useState<any | null>(null);
    const [crossDomainCorrelation, setCrossDomainCorrelation] = useState<CrossDomainCorrelation | null>(null);
    const [governanceLiveEvents, setGovernanceLiveEvents] = useState<GovernanceLiveEvent[]>([]);
    const [totalLatencyMs, setTotalLatencyMs] = useState<number>(0);
    const [crisisJustEnded, setCrisisJustEnded] = useState(false);

    // Track crisis atmosphere exit
    useEffect(() => {
        if (!isSimulating && agentResults.length > 0 && executiveSummary) {
            setCrisisJustEnded(true);
            const timer = setTimeout(() => setCrisisJustEnded(false), 1200);
            return () => clearTimeout(timer);
        }
    }, [isSimulating, agentResults.length, executiveSummary]);

    // Process WebSocket messages
    useEffect(() => {
        if (!lastMessage) return;

        switch (lastMessage.type) {
            case 'LIVE_EVENT':
                if (lastMessage.event) {
                    setLiveEvents((prev) => [...prev.slice(-100), lastMessage.event]);
                }
                break;

            case 'EVENTS_GENERATED':
                if (lastMessage.events) {
                    if (Array.isArray(lastMessage.events)) {
                        setLiveEvents((prev) => [...prev, ...lastMessage.events]);
                    }
                }
                break;

            case 'AGENT_STARTED':
                setActiveAgent(lastMessage.agent);
                break;

            case 'AGENT_COMPLETED':
                setActiveAgent(null);
                if (lastMessage.result) {
                    setAgentResults((prev) => {
                        const exists = prev.find(r => r.agent_name === lastMessage.result.agent_name);
                        if (exists) {
                            return prev.map(r => r.agent_name === lastMessage.result.agent_name ? lastMessage.result : r);
                        }
                        return [...prev, lastMessage.result];
                    });
                    // Log enhanced metadata
                    console.log('[Agent Metadata]', {
                        agent: lastMessage.result.agent_name,
                        confidence: lastMessage.result.confidence_score,
                        latency: lastMessage.result.decision_latency_ms,
                        data_sources: lastMessage.result.data_sources,
                        reasoning_trace: lastMessage.result.reasoning_trace,
                    });
                }
                if (lastMessage.violations?.length > 0) {
                    setGovernanceViolations((prev) => [...prev, ...lastMessage.violations]);
                }
                break;

            case 'GOVERNANCE_EVENT':
                setGovernanceLiveEvents((prev) => [...prev.slice(-10), {
                    event: lastMessage.event,
                    agent: lastMessage.agent,
                    detail: lastMessage.detail,
                    timestamp: lastMessage.timestamp,
                }]);
                console.log('[Governance Live]', lastMessage.event, lastMessage.agent, lastMessage.detail);
                break;

            case 'CROSS_DOMAIN_CORRELATION':
                if (lastMessage.correlation) {
                    setCrossDomainCorrelation(lastMessage.correlation);
                    console.log('[Cross-Domain Correlation]', lastMessage.correlation);
                }
                break;

            case 'SIMULATION_COMPLETE':
                setIsSimulating(false);
                setActiveAgent(null);
                if (lastMessage.result) {
                    const r = lastMessage.result;
                    if (r.projected_loss) setProjectedLoss(r.projected_loss);
                    if (r.executive_summary) setExecutiveSummary(r.executive_summary);
                    if (r.cross_domain_correlation) {
                        setCrossDomainCorrelation(r.cross_domain_correlation);
                        console.log('[Cross-Domain Correlation]', r.cross_domain_correlation);
                    }
                    if (r.governance?.violations) {
                        setGovernanceViolations((prev) => [
                            ...prev,
                            ...r.governance.violations.filter(
                                (v: any) => !prev.some(p => p.timestamp === v.timestamp)
                            ),
                        ]);
                    }
                    if (r.governance?.summary) {
                        console.log('[Governance Summary]', r.governance.summary);
                    }
                    if (r.aggregated_metrics) {
                        setTotalLatencyMs(r.aggregated_metrics.total_agent_latency_ms || 0);
                        console.log('[Aggregated Metrics]', {
                            avg_confidence: r.aggregated_metrics.average_confidence,
                            total_latency: r.aggregated_metrics.total_agent_latency_ms,
                        });
                    }
                }
                break;
        }
    }, [lastMessage]);

    const handleCrisis = useCallback(async () => {
        setIsSimulating(true);
        setAgentResults([]);
        setActiveAgent(null);
        setProjectedLoss(null);
        setGovernanceViolations([]);
        setExecutiveSummary(null);
        setCrossDomainCorrelation(null);
        setGovernanceLiveEvents([]);
        setTotalLatencyMs(0);

        try {
            const result = await simulateCrisis();
            // WebSocket will handle streaming updates, but also process the REST response
            if (result.agent_results) {
                setAgentResults(result.agent_results);
            }
            if (result.projected_loss) {
                setProjectedLoss(result.projected_loss);
            }
            if (result.executive_summary) {
                setExecutiveSummary(result.executive_summary);
            }
            if (result.governance?.violations) {
                setGovernanceViolations(result.governance.violations);
            }
            if (result.cross_domain_correlation) {
                setCrossDomainCorrelation(result.cross_domain_correlation);
            }
            if (result.aggregated_metrics) {
                setTotalLatencyMs(result.aggregated_metrics.total_agent_latency_ms || 0);
            }
            if (result.events) {
                const allEvents = [
                    ...(result.events.inventory || []),
                    ...(result.events.finance || []),
                    ...(result.events.crm || []),
                ];
                setLiveEvents((prev) => [...prev, ...allEvents]);
            }
        } catch (err) {
            console.error('Crisis simulation failed:', err);
        } finally {
            setIsSimulating(false);
            setActiveAgent(null);
        }
    }, []);

    return (
        <div className={`min-h-screen flex flex-col ${isSimulating ? 'simulation-active crisis-atmosphere' : ''} ${crisisJustEnded ? 'crisis-atmosphere-exit' : ''}`}>
            <Header isConnected={isConnected} isSimulating={isSimulating} />

            <main className="flex-1 max-w-[1920px] mx-auto w-full px-4 py-5 relative z-10">
                {/* Crisis Button */}
                <div className="mb-5">
                    <CrisisButton isSimulating={isSimulating} onClick={handleCrisis} />
                </div>

                {/* Main Grid */}
                <div className="grid grid-cols-12 gap-4">
                    {/* Left Column: Event Feed */}
                    <div className="col-span-12 lg:col-span-3 h-[600px]">
                        <EventFeed events={liveEvents} />
                    </div>

                    {/* Center Column: Agent Timeline */}
                    <div className="col-span-12 lg:col-span-5 space-y-4">
                        <div className="h-[600px]">
                            <AgentTimeline
                                agentResults={agentResults}
                                activeAgent={activeAgent}
                                isSimulating={isSimulating}
                                crossDomainCorrelation={crossDomainCorrelation}
                                governanceLiveEvents={governanceLiveEvents}
                            />
                        </div>
                    </div>

                    {/* Right Column: Risk Gauges + Revenue + Governance */}
                    <div className="col-span-12 lg:col-span-4 space-y-4">
                        <RiskGauges agentResults={agentResults} />
                        <RevenueImpact projectedLoss={projectedLoss} />
                        <GovernanceAlerts violations={governanceViolations} />
                    </div>
                </div>

                {/* Executive Summary (full width below) */}
                {executiveSummary && (
                    <div className="mt-5">
                        <ExecutiveSummary
                            summary={executiveSummary}
                            agentResults={agentResults}
                            totalLatencyMs={totalLatencyMs}
                        />
                    </div>
                )}

                {/* Footer Stats */}
                <div className="mt-5 flex items-center justify-center gap-6 text-xs text-gray-600 font-mono">
                    <span>Events: {liveEvents.length}</span>
                    <span>•</span>
                    <span>Agents: {agentResults.length}/4</span>
                    <span>•</span>
                    <span>Violations: {governanceViolations.length}</span>
                    <span>•</span>
                    <span>WS: {isConnected ? 'Connected' : 'Disconnected'}</span>
                </div>
            </main>
        </div>
    );
}
