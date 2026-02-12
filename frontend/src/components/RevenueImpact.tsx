'use client';

import { TrendingDown, DollarSign, AlertTriangle, Users, Package } from 'lucide-react';

interface RevenueImpactProps {
    projectedLoss: any | null;
}

function LossBar({ label, value, maxValue, color, icon: Icon }: {
    label: string; value: number; maxValue: number; color: string; icon: any;
}) {
    const pct = maxValue > 0 ? Math.min((value / maxValue) * 100, 100) : 0;

    return (
        <div className="space-y-2">
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                    <Icon className="w-3.5 h-3.5" style={{ color }} />
                    <span className="text-xs text-gray-400">{label}</span>
                </div>
                <span className="text-xs font-bold font-mono" style={{ color }}>
                    ${value >= 1000000 ? `${(value / 1000000).toFixed(2)}M` : `${(value / 1000).toFixed(0)}K`}
                </span>
            </div>
            <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
                <div
                    className="h-full rounded-full transition-all duration-1000 ease-out"
                    style={{
                        width: `${pct}%`,
                        background: `linear-gradient(90deg, ${color}80, ${color})`,
                        boxShadow: `0 0 8px ${color}40`,
                    }}
                />
            </div>
        </div>
    );
}

export default function RevenueImpact({ projectedLoss }: RevenueImpactProps) {
    if (!projectedLoss) {
        return (
            <div className="glass-card p-5">
                <h2 className="text-sm font-semibold text-white uppercase tracking-wider flex items-center gap-2 mb-4">
                    <TrendingDown className="w-4 h-4 text-neon-red" />
                    Projected Revenue Impact
                </h2>
                <div className="flex items-center justify-center h-40 text-gray-600 text-sm">
                    Run a crisis simulation to see projections
                </div>
            </div>
        );
    }

    const total = projectedLoss.total_usd || 0;
    const confidence = projectedLoss.confidence || 0;

    return (
        <div className="glass-card p-5">
            <h2 className="text-sm font-semibold text-white uppercase tracking-wider flex items-center gap-2 mb-4">
                <TrendingDown className="w-4 h-4 text-neon-red" />
                Projected Revenue Impact
            </h2>

            {/* Total loss */}
            <div className="text-center mb-5 p-4 rounded-lg bg-neon-red/5 border border-neon-red/20">
                <p className="text-xs text-gray-500 mb-1">TOTAL PROJECTED LOSS</p>
                <p className="text-3xl font-bold text-neon-red font-mono">
                    ${total >= 1000000 ? `${(total / 1000000).toFixed(2)}M` : `${(total / 1000).toFixed(0)}K`}
                </p>
                <p className="text-xs text-gray-500 mt-1">
                    Confidence: <span className="text-neon-cyan font-mono">{(confidence * 100).toFixed(0)}%</span>
                </p>
            </div>

            {/* Breakdown */}
            <div className="space-y-4">
                <LossBar
                    label="Inventory Disruption"
                    value={projectedLoss.inventory_disruption_usd || 0}
                    maxValue={total}
                    color="#3b82f6"
                    icon={Package}
                />
                <LossBar
                    label="Fraud Exposure"
                    value={projectedLoss.fraud_exposure_usd || 0}
                    maxValue={total}
                    color="#a855f7"
                    icon={AlertTriangle}
                />
                <LossBar
                    label="Revenue Impact"
                    value={projectedLoss.revenue_impact_usd || 0}
                    maxValue={total}
                    color="#f59e0b"
                    icon={DollarSign}
                />
                <LossBar
                    label="Customer Churn"
                    value={projectedLoss.customer_churn_cost_usd || 0}
                    maxValue={total}
                    color="#ef4444"
                    icon={Users}
                />
            </div>
        </div>
    );
}
