# Enterprise Brain — AI Control Tower

A demo-ready enterprise intelligence simulation that ingests synthetic retail, finance, and CRM events, runs specialized AI agents via AWS Bedrock, enforces governance policies, and streams real-time decisions to a dark-themed dashboard.

![Architecture](https://img.shields.io/badge/Architecture-FastAPI%20%2B%20Next.js-blue)
![AI](https://img.shields.io/badge/AI-AWS%20Bedrock-orange)
![Status](https://img.shields.io/badge/Status-MVP-green)

## Architecture

```
┌─────────────────────────────────────────────────┐
│                  Next.js 14 Frontend             │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌───────┐ ┌──────┐ │
│  │Events│ │Agents│ │Gauges│ │Revenue│ │Govern│ │
│  └──┬───┘ └──┬───┘ └──┬───┘ └──┬────┘ └──┬───┘ │
│     └────────┴────────┴────────┴──────────┘     │
│                 WebSocket + REST                 │
└──────────────────────┬──────────────────────────┘
                       │
┌──────────────────────┴──────────────────────────┐
│                  FastAPI Backend                  │
│                                                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐   │
│  │Simulators│  │  Agents   │  │  Orchestrator│   │
│  │Inventory │→ │Inventory  │→ │    Crisis     │   │
│  │Finance   │  │Fraud      │  │   Pipeline    │   │
│  │CRM       │  │Finance    │  └──────┬───────┘   │
│  └──────────┘  │Compliance │         │            │
│                └──────────┘         │            │
│  ┌──────────┐  ┌──────────┐  ┌─────┴────────┐   │
│  │Knowledge │  │Governance│  │Executive     │   │
│  │  Graph   │  │  Engine  │  │Summary (AI)  │   │
│  └──────────┘  └──────────┘  └──────────────┘   │
│                                                   │
│  ┌───────────────── AWS Layer ─────────────────┐ │
│  │ Bedrock (Claude) │ S3 Mock │ DynamoDB Mock  │ │
│  │ CloudWatch Mock  │ IAM Simulator            │ │
│  └─────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- AWS account with Bedrock access (optional — works with mock mode)

### 1. Clone & Configure

```bash
cd aws-antigravity
cp .env.example .env
# Edit .env with your AWS credentials (optional)
```

### 2. Start Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Backend runs at `http://localhost:8000`

### 3. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:3000`

### 4. Use It

1. Open `http://localhost:3000/dashboard`
2. Watch live events stream in
3. Click **"Simulate Enterprise Crisis"**
4. Watch agents run sequentially
5. View risk scores, revenue impact, and executive summary

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/simulate-crisis` | POST | Run full crisis simulation |
| `/agents/run` | POST | Run individual or all agents |
| `/governance/test` | GET | Test governance policies |
| `/governance/evaluate` | POST | Evaluate IAM policy |
| `/audit/logs` | GET | Query audit trail |
| `/knowledge-graph` | GET | View entity graph |
| `/health` | GET | System health check |
| `/ws` | WebSocket | Live event stream |

## Project Structure

```
aws-antigravity/
├── backend/
│   ├── main.py                    # FastAPI entry point
│   ├── config.py                  # Environment config
│   ├── agents/                    # AI agents
│   │   ├── base.py                # Base agent class
│   │   ├── inventory_agent.py
│   │   ├── fraud_agent.py
│   │   ├── finance_agent.py
│   │   └── compliance_agent.py
│   ├── orchestrator/
│   │   └── pipeline.py            # Crisis simulation pipeline
│   ├── simulators/
│   │   ├── inventory.py
│   │   ├── finance.py
│   │   └── crm.py
│   ├── governance/
│   │   ├── policy_engine.py       # PII, financial leak, role-based
│   │   └── iam_simulator.py       # IAM policy evaluation
│   ├── audit/
│   │   ├── store.py               # DynamoDB-backed audit trail
│   │   └── routes.py
│   ├── knowledge_graph/
│   │   └── graph.py               # In-memory entity graph
│   ├── aws_integration/
│   │   ├── bedrock_client.py      # Bedrock with mock fallback
│   │   ├── s3_mock.py
│   │   ├── dynamo_mock.py
│   │   └── cloudwatch_mock.py
│   └── websocket_manager/
│       └── manager.py
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx
│   │   │   ├── globals.css
│   │   │   └── dashboard/page.tsx
│   │   ├── components/
│   │   │   ├── Header.tsx
│   │   │   ├── EventFeed.tsx
│   │   │   ├── AgentTimeline.tsx
│   │   │   ├── RiskGauges.tsx
│   │   │   ├── RevenueImpact.tsx
│   │   │   ├── GovernanceAlerts.tsx
│   │   │   ├── ExecutiveSummary.tsx
│   │   │   └── CrisisButton.tsx
│   │   ├── hooks/useWebSocket.ts
│   │   └── lib/api.ts
│   ├── package.json
│   └── tailwind.config.js
├── .env.example
└── README.md
```

## Key Features

- **4 AI Agents**: Inventory, Fraud, Finance Impact, Compliance — each calls Bedrock for reasoning
- **Crisis Orchestration**: Sequential pipeline with cross-agent context passing
- **Governance Engine**: PII detection, financial data leak prevention, role-based access control
- **Knowledge Graph**: Auto-links entities (Customer, Product, Store, Transaction, RiskEvent)
- **Real-time Streaming**: WebSocket broadcasts every event and agent decision
- **Executive Summary**: AI-generated crisis brief with root cause, impact, and recommendations
- **Dark Dashboard**: Enterprise war-room aesthetic with neon accents and animated gauges

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `AWS_REGION` | `us-east-1` | AWS region |
| `AWS_ACCESS_KEY_ID` | — | AWS access key |
| `AWS_SECRET_ACCESS_KEY` | — | AWS secret key |
| `BEDROCK_MODEL_ID` | `anthropic.claude-3-sonnet-20240229-v1:0` | Bedrock model |
| `BEDROCK_ENABLED` | `true` | Set `false` for mock-only mode |
| `CORS_ORIGINS` | `http://localhost:3000` | Allowed CORS origins |
