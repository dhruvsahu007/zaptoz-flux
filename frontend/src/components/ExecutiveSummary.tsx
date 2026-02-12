'use client';

import { FileText, Target, DollarSign, Shield, Lightbulb, Gauge, Timer, Info } from 'lucide-react';

interface ExecutiveSummaryProps {
    summary: any | null;
    agentResults?: any[];
    totalLatencyMs?: number;
}

export default function ExecutiveSummary({ summary, agentResults = [], totalLatencyMs }: ExecutiveSummaryProps) {
    if (!summary) {
        return null;
    }

    const confidence = summary.confidence_score || 0;
    const confidencePct = (confidence * 100).toFixed(0);

    // Compute weighted average confidence from agent results
    const agentConfidences = agentResults
        .map(r => r?.confidence_score)
        .filter((c): c is number => typeof c === 'number' && c > 0);
    const avgAgentConfidence = agentConfidences.length > 0
        ? agentConfidences.reduce((a: number, b: number) => a + b, 0) / agentConfidences.length
        : null;
    const decisionConfidencePct = avgAgentConfidence !== null
        ? (avgAgentConfidence * 100).toFixed(0)
        : null;

    // Compute total latency from agent results if not provided
    const computedLatency = totalLatencyMs ?? agentResults.reduce((sum: number, r: any) => {
        return sum + (r?.decision_latency_ms || r?.processing_time_ms || 0);
    }, 0);

    return (
        <div className="glass-card p-6 border-neon-cyan/20 shadow-neon animate-fade-in">
            <div className="flex items-center justify-between mb-5">
                <h2 className="text-sm font-semibold text-white uppercase tracking-wider flex items-center gap-2">
                    <FileText className="w-4 h-4 text-neon-cyan" />
                    Executive Summary
                </h2>
                <div className="flex items-center gap-5">
                    {/* Decision Confidence — metric emphasis */}
                    {decisionConfidencePct !== null && (
                        <div
                            className="metric-tooltip flex items-center gap-1.5"
                            data-tooltip="Derived from aggregated agent confidence and runtime metrics"
                        >
                            <Gauge className="w-3.5 h-3.5 text-neon-green" />
                            <span className="text-xs text-gray-400">Decision Confidence:</span>
                            <span className="text-sm metric-mono text-neon-green font-semibold">
                                {decisionConfidencePct}%
                            </span>
                        </div>
                    )}
                    {/* Total Latency — metric emphasis */}
                    {computedLatency > 0 && (
                        <div
                            className="metric-tooltip flex items-center gap-1.5"
                            data-tooltip="Derived from aggregated agent confidence and runtime metrics"
                        >
                            <Timer className="w-3.5 h-3.5 text-gray-500" />
                            <span className="text-xs text-gray-400">Orchestration Latency:</span>
                            <span className="text-sm metric-mono text-gray-300 font-semibold">
                                {computedLatency.toLocaleString()}ms
                            </span>
                        </div>
                    )}
                    <div className="flex items-center gap-1.5">
                        <Info className="w-3 h-3 text-neon-cyan/50" />
                        <span className="text-xs text-gray-500">Summary Confidence:</span>
                        <span className="text-sm metric-mono text-neon-cyan font-semibold">
                            {confidencePct}%
                        </span>
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* Root Cause */}
                <div className="p-4 rounded-lg bg-blue-500/5 border border-blue-500/20">
                    <div className="flex items-center gap-2 mb-2">
                        <Target className="w-4 h-4 text-blue-400" />
                        <span className="text-xs font-semibold text-blue-400 uppercase">Root Cause</span>
                    </div>
                    <p className="text-sm text-gray-300 leading-relaxed">{summary.root_cause}</p>
                </div>

                {/* Financial Impact */}
                <div className="p-4 rounded-lg bg-amber-500/5 border border-amber-500/20">
                    <div className="flex items-center gap-2 mb-2">
                        <DollarSign className="w-4 h-4 text-amber-400" />
                        <span className="text-xs font-semibold text-amber-400 uppercase">Financial Impact</span>
                    </div>
                    <p className="text-sm text-gray-300 leading-relaxed">{summary.financial_impact}</p>
                </div>

                {/* Compliance Risk */}
                <div className="p-4 rounded-lg bg-red-500/5 border border-red-500/20">
                    <div className="flex items-center gap-2 mb-2">
                        <Shield className="w-4 h-4 text-red-400" />
                        <span className="text-xs font-semibold text-red-400 uppercase">Compliance Risk</span>
                    </div>
                    <p className="text-sm text-gray-300 leading-relaxed">{summary.compliance_risk}</p>
                </div>

                {/* Recommended Action */}
                <div className="p-4 rounded-lg bg-green-500/5 border border-green-500/20">
                    <div className="flex items-center gap-2 mb-2">
                        <Lightbulb className="w-4 h-4 text-green-400" />
                        <span className="text-xs font-semibold text-green-400 uppercase">Recommended Action</span>
                    </div>
                    <p className="text-sm text-gray-300 leading-relaxed">{summary.recommended_action}</p>
                </div>
            </div>
        </div>
    );
}
