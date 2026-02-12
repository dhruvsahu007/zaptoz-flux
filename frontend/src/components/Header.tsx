'use client';

import { Activity, Shield, Zap, Wifi, WifiOff } from 'lucide-react';

interface HeaderProps {
    isConnected: boolean;
    isSimulating: boolean;
}

export default function Header({ isConnected, isSimulating }: HeaderProps) {
    return (
        <header className="sticky top-0 z-50 border-b border-surface-border bg-surface-dark/80 backdrop-blur-xl">
            <div className="max-w-[1920px] mx-auto px-6 py-3 flex items-center justify-between">
                {/* Logo & Title */}
                <div className="flex items-center gap-3">
                    <div className="relative">
                        <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-neon-blue to-neon-purple flex items-center justify-center">
                            <Zap className="w-5 h-5 text-white" />
                        </div>
                        {isSimulating && (
                            <span className="absolute -top-1 -right-1 w-3 h-3 bg-neon-red rounded-full status-pulse" />
                        )}
                    </div>
                    <div>
                        <h1 className="text-lg font-bold text-white tracking-tight">
                            Enterprise Brain
                        </h1>
                        <p className="text-xs text-gray-500 font-mono">AI CONTROL TOWER v1.0</p>
                        <p className="text-[10px] text-gray-600/60 font-light tracking-widest uppercase mt-0.5">
                            Event-Driven Autonomous Orchestration Layer
                        </p>
                    </div>
                </div>

                {/* Status indicators */}
                <div className="flex items-center gap-4">
                    {isSimulating && (
                        <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-neon-red/10 border border-neon-red/30">
                            <Activity className="w-3.5 h-3.5 text-neon-red status-pulse" />
                            <span className="text-xs font-medium text-neon-red">CRISIS ACTIVE</span>
                        </div>
                    )}

                    <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-surface-elevated border border-surface-border">
                        <Shield className="w-3.5 h-3.5 text-neon-green" />
                        <span className="text-xs font-medium text-gray-400">Governance Active</span>
                    </div>

                    <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full border ${isConnected
                        ? 'bg-neon-green/10 border-neon-green/30'
                        : 'bg-neon-red/10 border-neon-red/30'
                        }`}>
                        {isConnected ? (
                            <Wifi className="w-3.5 h-3.5 text-neon-green" />
                        ) : (
                            <WifiOff className="w-3.5 h-3.5 text-neon-red" />
                        )}
                        <span className={`text-xs font-medium ${isConnected ? 'text-neon-green' : 'text-neon-red'}`}>
                            {isConnected ? 'LIVE' : 'DISCONNECTED'}
                        </span>
                    </div>
                </div>
            </div>
        </header>
    );
}
