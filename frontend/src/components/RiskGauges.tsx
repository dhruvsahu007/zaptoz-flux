'use client';

import { useMemo, useRef, useEffect, useState } from 'react';

interface RiskGaugesProps {
    agentResults: any[];
}

function GaugeCircle({ value, previousValue, label, color, size = 110 }: {
    value: number; previousValue?: number; label: string; color: string; size?: number;
}) {
    const radius = (size - 12) / 2;
    const circumference = 2 * Math.PI * radius;
    const normalizedValue = Math.min(Math.max(value, 0), 10);
    const offset = circumference - (normalizedValue / 10) * circumference;
    const center = size / 2;

    const getColor = (v: number) => {
        if (v >= 8) return '#ef4444';
        if (v >= 6) return '#f59e0b';
        if (v >= 4) return '#06b6d4';
        return '#22c55e';
    };

    const displayColor = color || getColor(normalizedValue);
    const isCritical = normalizedValue >= 8;

    // Delta calculation
    const delta = previousValue !== undefined ? normalizedValue - previousValue : null;
    const showDelta = delta !== null && Math.abs(delta) > 0.1;

    return (
        <div className="flex flex-col items-center gap-2">
            <div className={`relative ${isCritical ? 'risk-gauge-critical' : ''}`} style={{ width: size, height: size }}>
                <svg width={size} height={size} className="transform -rotate-90">
                    {/* Background circle */}
                    <circle
                        cx={center}
                        cy={center}
                        r={radius}
                        fill="none"
                        stroke="#1e293b"
                        strokeWidth="6"
                    />
                    {/* Value circle */}
                    <circle
                        cx={center}
                        cy={center}
                        r={radius}
                        fill="none"
                        stroke={displayColor}
                        strokeWidth="6"
                        strokeLinecap="round"
                        strokeDasharray={circumference}
                        strokeDashoffset={offset}
                        className="risk-gauge-circle"
                        style={{
                            filter: `drop-shadow(0 0 6px ${displayColor}60)`,
                        }}
                    />
                </svg>
                {/* Center value */}
                <div className="absolute inset-0 flex flex-col items-center justify-center">
                    <span
                        className="text-2xl font-bold metric-mono"
                        style={{ color: displayColor }}
                    >
                        {normalizedValue.toFixed(1)}
                    </span>
                    <span className="text-[10px] text-gray-500 metric-mono">/10</span>
                    {/* Delta indicator */}
                    {showDelta && (
                        <span className={`text-[9px] metric-mono mt-0.5 ${delta! > 0 ? 'risk-delta-up' : 'risk-delta-down'}`}>
                            {delta! > 0 ? '↑' : '↓'} {delta! > 0 ? '+' : ''}{delta!.toFixed(1)}
                        </span>
                    )}
                </div>
            </div>
            <span className="text-xs text-gray-400 text-center font-medium">{label}</span>
        </div>
    );
}

export default function RiskGauges({ agentResults }: RiskGaugesProps) {
    const [prevScores, setPrevScores] = useState<Record<string, number>>({});

    const scores = useMemo(() => {
        const defaults: Record<string, number> = {
            InventoryAgent: 0,
            FraudAgent: 0,
            FinanceImpactAgent: 0,
            ComplianceAgent: 0,
        };
        agentResults.forEach(r => {
            if (r.agent_name in defaults) {
                defaults[r.agent_name] = r.risk_score;
            }
        });
        return defaults;
    }, [agentResults]);

    const avgRisk = useMemo(() => {
        if (agentResults.length === 0) return 0;
        return agentResults.reduce((s, r) => s + r.risk_score, 0) / agentResults.length;
    }, [agentResults]);

    const prevAvgRef = useRef(0);

    // Track previous values for delta
    useEffect(() => {
        if (agentResults.length > 0) {
            const timer = setTimeout(() => {
                const newPrev: Record<string, number> = {};
                agentResults.forEach(r => {
                    newPrev[r.agent_name] = r.risk_score;
                });
                prevAvgRef.current = avgRisk;
                setPrevScores(newPrev);
            }, 2000);
            return () => clearTimeout(timer);
        }
    }, [agentResults, avgRisk]);

    return (
        <div className="glass-card p-5">
            <h2 className="text-sm font-semibold text-white uppercase tracking-wider mb-5">
                Risk Assessment
            </h2>

            <div className="flex items-center justify-center mb-6">
                <GaugeCircle
                    value={avgRisk}
                    previousValue={prevAvgRef.current || undefined}
                    label="Overall Risk"
                    color=""
                    size={130}
                />
            </div>

            <div className="grid grid-cols-2 gap-4">
                <GaugeCircle value={scores.InventoryAgent} previousValue={prevScores.InventoryAgent} label="Supply Chain" color="#3b82f6" size={90} />
                <GaugeCircle value={scores.FraudAgent} previousValue={prevScores.FraudAgent} label="Fraud" color="#a855f7" size={90} />
                <GaugeCircle value={scores.FinanceImpactAgent} previousValue={prevScores.FinanceImpactAgent} label="Financial" color="#f59e0b" size={90} />
                <GaugeCircle value={scores.ComplianceAgent} previousValue={prevScores.ComplianceAgent} label="Compliance" color="#22c55e" size={90} />
            </div>
        </div>
    );
}
