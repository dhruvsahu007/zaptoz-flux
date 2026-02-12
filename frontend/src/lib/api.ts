const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function simulateCrisis(): Promise<any> {
    const res = await fetch(`${API_BASE}/simulate-crisis`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
    });
    return res.json();
}

export async function runAgents(agentName: string = 'all'): Promise<any> {
    const res = await fetch(`${API_BASE}/agents/run?agent_name=${agentName}`, {
        method: 'POST',
    });
    return res.json();
}

export async function testGovernance(): Promise<any> {
    const res = await fetch(`${API_BASE}/governance/test`);
    return res.json();
}

export async function getAuditLogs(eventType?: string, limit: number = 100): Promise<any> {
    const params = new URLSearchParams({ limit: String(limit) });
    if (eventType) params.append('event_type', eventType);
    const res = await fetch(`${API_BASE}/audit/logs?${params}`);
    return res.json();
}

export async function getHealth(): Promise<any> {
    const res = await fetch(`${API_BASE}/health`);
    return res.json();
}

export function getWsUrl(): string {
    const wsBase = API_BASE.replace('http', 'ws');
    return `${wsBase}/ws`;
}
