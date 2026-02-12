'use client';

import { useEffect, useRef, useState, useCallback } from 'react';
import { getWsUrl } from '@/lib/api';

interface WebSocketMessage {
    type: string;
    [key: string]: any;
}

export function useWebSocket() {
    const wsRef = useRef<WebSocket | null>(null);
    const [isConnected, setIsConnected] = useState(false);
    const [messages, setMessages] = useState<WebSocketMessage[]>([]);
    const [lastMessage, setLastMessage] = useState<WebSocketMessage | null>(null);
    const reconnectRef = useRef<NodeJS.Timeout>();
    const reconnectAttempts = useRef(0);

    const connect = useCallback(() => {
        try {
            const ws = new WebSocket(getWsUrl());

            ws.onopen = () => {
                setIsConnected(true);
                reconnectAttempts.current = 0;
            };

            ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data) as WebSocketMessage;
                    setLastMessage(data);
                    setMessages((prev) => [...prev.slice(-200), data]); // Keep last 200
                } catch (err) {
                    console.error('WS parse error:', err);
                }
            };

            ws.onclose = () => {
                setIsConnected(false);
                // Reconnect with exponential backoff
                const delay = Math.min(1000 * Math.pow(2, reconnectAttempts.current), 10000);
                reconnectAttempts.current++;
                reconnectRef.current = setTimeout(connect, delay);
            };

            ws.onerror = (err) => {
                console.error('WS error:', err);
            };

            wsRef.current = ws;
        } catch (err) {
            console.error('WS connect failed:', err);
        }
    }, []);

    useEffect(() => {
        connect();
        return () => {
            if (reconnectRef.current) clearTimeout(reconnectRef.current);
            wsRef.current?.close();
        };
    }, [connect]);

    const sendMessage = useCallback((data: any) => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            wsRef.current.send(JSON.stringify(data));
        }
    }, []);

    const clearMessages = useCallback(() => {
        setMessages([]);
        setLastMessage(null);
    }, []);

    return { isConnected, messages, lastMessage, sendMessage, clearMessages };
}
