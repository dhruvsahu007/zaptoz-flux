'use client';

import { ShieldAlert, ShieldCheck, ShieldX } from 'lucide-react';

interface GovernanceAlertsProps {
    violations: any[];
}

const severityConfig: Record<string, { icon: any; color: string; bg: string; border: string }> = {
    CRITICAL: { icon: ShieldX, color: 'text-neon-red', bg: 'bg-neon-red/5', border: 'border-neon-red/30' },
    HIGH: { icon: ShieldAlert, color: 'text-orange-400', bg: 'bg-orange-400/5', border: 'border-orange-400/30' },
    MEDIUM: { icon: ShieldAlert, color: 'text-neon-amber', bg: 'bg-neon-amber/5', border: 'border-neon-amber/30' },
    LOW: { icon: ShieldCheck, color: 'text-neon-green', bg: 'bg-neon-green/5', border: 'border-neon-green/30' },
};

export default function GovernanceAlerts({ violations }: GovernanceAlertsProps) {
    return (
        <div className="glass-card p-5">
            <div className="flex items-center justify-between mb-4">
                <h2 className="text-sm font-semibold text-white uppercase tracking-wider flex items-center gap-2">
                    <ShieldAlert className="w-4 h-4 text-neon-amber" />
                    Governance Alerts
                </h2>
                {violations.length > 0 && (
                    <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-neon-red/20 text-neon-red">
                        {violations.length}
                    </span>
                )}
            </div>

            <div className="space-y-2 max-h-64 overflow-y-auto">
                {violations.length === 0 ? (
                    <div className="flex flex-col items-center justify-center py-8 text-gray-600">
                        <ShieldCheck className="w-8 h-8 mb-2 text-neon-green/40" />
                        <p className="text-sm">No violations detected</p>
                    </div>
                ) : (
                    violations.map((v, i) => {
                        const config = severityConfig[v.severity] || severityConfig.MEDIUM;
                        const Icon = config.icon;

                        return (
                            <div
                                key={i}
                                className={`flex items-start gap-3 p-3 rounded-lg border ${config.bg} ${config.border} animate-slide-up`}
                            >
                                <Icon className={`w-4 h-4 mt-0.5 shrink-0 ${config.color}`} />
                                <div className="flex-1 min-w-0">
                                    <div className="flex items-center gap-2 mb-0.5">
                                        <span className={`text-xs font-semibold ${config.color}`}>{v.policy}</span>
                                        <span className="text-[10px] text-gray-600">{v.severity}</span>
                                    </div>
                                    <p className="text-xs text-gray-400 line-clamp-2">{v.description}</p>
                                    {v.timestamp && (
                                        <span className="text-[10px] text-gray-600 font-mono">
                                            {new Date(v.timestamp).toLocaleTimeString()}
                                        </span>
                                    )}
                                </div>
                            </div>
                        );
                    })
                )}
            </div>
        </div>
    );
}
