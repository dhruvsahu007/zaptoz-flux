import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
    title: 'Enterprise Brain — AI Control Tower',
    description: 'Unified enterprise intelligence system with AI-powered agent orchestration, governance enforcement, and real-time decision streaming.',
};

export default function RootLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <html lang="en" className="dark">
            <body className="antialiased">{children}</body>
        </html>
    );
}
