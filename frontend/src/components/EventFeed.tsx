'use client';

import { Package, DollarSign, Users, AlertTriangle } from 'lucide-react';

interface EventFeedProps {
    events: any[];
}

const eventIcons: Record<string, any> = {
    INVENTORY: Package,
    FINANCE: DollarSign,
    CRM: Users,
};

const severityColors: Record<string, string> = {
    CRITICAL: 'text-neon-red border-neon-red/30 bg-neon-red/5',
    HIGH: 'text-orange-400 border-orange-400/30 bg-orange-400/5',
    MEDIUM: 'text-neon-amber border-neon-amber/30 bg-neon-amber/5',
    LOW: 'text-neon-green border-neon-green/30 bg-neon-green/5',
};

export default function EventFeed({ events }: EventFeedProps) {
    const displayEvents = events.slice(-30).reverse();

    return (
        <div className="glass-card p-5 h-full flex flex-col">
            <div className="flex items-center justify-between mb-4">
                <h2 className="text-sm font-semibold text-white uppercase tracking-wider flex items-center gap-2">
                    <div className="w-2 h-2 rounded-full bg-neon-blue status-pulse" />
                    Live Event Feed
                </h2>
                <span className="text-xs font-mono text-gray-500">{events.length} events</span>
            </div>

            <div className="flex-1 overflow-y-auto space-y-2 pr-1">
                {displayEvents.length === 0 ? (
                    <div className="flex items-center justify-center h-32 text-gray-600 text-sm">
                        Waiting for events...
                    </div>
                ) : (
                    displayEvents.map((event, i) => {
                        const Icon = eventIcons[event.event_type] || AlertTriangle;
                        const severity = event.severity || 'LOW';
                        const colorClass = severityColors[severity] || severityColors.LOW;

                        return (
                            <div
                                key={event.event_id || i}
                                className={`event-item flex items-start gap-3 p-3 rounded-lg border ${colorClass} transition-all`}
                            >
                                <Icon className="w-4 h-4 mt-0.5 shrink-0" />
                                <div className="flex-1 min-w-0">
                                    <div className="flex items-center gap-2 mb-1">
                                        <span className="text-xs font-semibold">{event.event_type}</span>
                                        <span className={`text-[10px] px-1.5 py-0.5 rounded font-mono ${severity === 'CRITICAL' ? 'bg-neon-red/20 text-neon-red' :
                                                severity === 'HIGH' ? 'bg-orange-400/20 text-orange-400' :
                                                    'bg-gray-700 text-gray-400'
                                            }`}>
                                            {severity}
                                        </span>
                                    </div>
                                    <p className="text-xs text-gray-400 truncate">
                                        {event.event_type === 'INVENTORY' && event.product
                                            ? `${event.product.name} @ ${event.store?.name || 'N/A'} — Stock: ${event.data?.stock_level}`
                                            : event.event_type === 'FINANCE' && event.account
                                                ? `${event.account.holder} — $${event.data?.amount?.toLocaleString()} (${event.data?.transaction_type})`
                                                : event.event_type === 'CRM' && event.customer
                                                    ? `${event.customer.name} — Sentiment: ${event.data?.sentiment_score}`
                                                    : 'Processing...'}
                                    </p>
                                    <span className="text-[10px] text-gray-600 font-mono">
                                        {event.timestamp ? new Date(event.timestamp).toLocaleTimeString() : ''}
                                    </span>
                                </div>
                            </div>
                        );
                    })
                )}
            </div>
        </div>
    );
}
