'use client';

import { AlertOctagon, Loader2, Zap } from 'lucide-react';

interface CrisisButtonProps {
    isSimulating: boolean;
    onClick: () => void;
}

export default function CrisisButton({ isSimulating, onClick }: CrisisButtonProps) {
    return (
        <button
            onClick={onClick}
            disabled={isSimulating}
            className={`
        crisis-button group relative
        w-full py-4 px-6 rounded-xl
        font-semibold text-sm uppercase tracking-wider
        transition-all duration-300 ease-out
        ${isSimulating
                    ? 'bg-neon-red/20 border-2 border-neon-red/50 text-neon-red cursor-wait'
                    : 'bg-gradient-to-r from-red-600/80 to-orange-600/80 border-2 border-red-500/40 text-white hover:from-red-500 hover:to-orange-500 hover:border-red-400/60 hover:shadow-[0_0_30px_rgba(239,68,68,0.3)] active:scale-[0.98]'
                }
      `}
        >
            <div className="relative z-10 flex items-center justify-center gap-3">
                {isSimulating ? (
                    <>
                        <Loader2 className="w-5 h-5 animate-spin" />
                        <span>Crisis Simulation In Progress...</span>
                    </>
                ) : (
                    <>
                        <AlertOctagon className="w-5 h-5 group-hover:animate-pulse" />
                        <span>Simulate Enterprise Crisis</span>
                        <Zap className="w-4 h-4 opacity-60" />
                    </>
                )}
            </div>
        </button>
    );
}
