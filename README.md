# Zero-Trust AI Sandbox & Activity Monitor

A lightweight, containerized security wrapper designed to run AI coding agents in a restricted environment. It monitors system calls, network activity, and file access in real-time using eBPF technology, ensuring a "Never trust, always verify" runtime environment.

**Demo** - https://ashiqkiron.github.io/zero-trust-ai-sandbox/

### Sandbox Active ![](sandbox_active.png)
### Sandbox Disabled ![](sandbox_disabled.png)
### Export Audit Log ![](export_audit.png)


## Project Overview

As AI agents become more autonomous, the risk of them executing dangerous commands or leaking sensitive data increases. This project provides a forensic-grade sandbox that isolates AI tasks, enforces strict security policies, and maintains a hash-chained audit trail for incident response. It is built to align with NIST SP 800-53 (AC-3, AC-6) compliance standards.

## How It Works

1. **Isolation:** The AI agent runs inside a Docker container with a read-only filesystem and restricted capabilities.
2. **Monitoring:** Falco (an open-source eBPF security tool) watches the kernel for suspicious behavior like privilege escalation or unauthorized network connections.
3. **Policy Enforcement:** A Python-based policy engine checks every action against a YAML configuration. If a violation occurs, the task is auto-killed.
4. **Auditing:** Every event is hashed and chained together in a JSONL log file, creating an immutable forensic trail.

## Architecture

The system follows a microservices-like architecture within a single host:

* **Sandbox Container:** Runs the user's AI code in a stripped-down Python environment.
* **Monitor Container:** Runs Falco with custom rules tailored for AI agent behaviors.
* **CLI Interface:** A Python tool for managing policies, viewing logs, and checking status.
* **Dashboard:** A static GitHub Pages dashboard for visualizing audit trails.

## System Architecture

```mermaid
graph TD
    A[User / AI Agent] --> B(Docker Sandbox)
    B --> C{Policy Engine}
    C -->|Allowed| D[Execute Task]
    C -->|Blocked| E[Auto-Kill & Alert]
    F[Falco eBPF Monitor] -->|Kernel Events| G[Audit Trail Log]
    G --> H[GitHub Pages Dashboard]
```

## Orchestration Flow

1. User submits a task via `cli/main.py` or by dropping a file in `/tmp`.
2. `docker-compose` spins up the sandbox and Falco monitor.
3. The Policy Engine loads the selected YAML profile (Default, Strict, or Permissive).
4. As the agent runs, Falco captures syscalls and the Policy Engine validates file/network access.
5. Results are written to `logs/audit_trail.jsonl` and visualized on the dashboard.

## Purpose of This Project

* **Security:** Prevent AI agents from accidentally deleting files, installing malware, or exfiltrating data.
* **Compliance:** Provide a verifiable trail of exactly what an AI agent did during a session.
* **Education:** Demonstrate how eBPF and Zero-Trust principles can be applied to LLM operations.

## Data Persistence

* **Audit Logs:** Stored locally in `logs/audit_trail.jsonl` using a write-once, append-only format.
* **Hash Chaining:** Each log entry includes a SHA-256 hash of the previous entry, preventing tampering.
* **Dashboard Data:** Currently uses client-side simulation; future versions will fetch from a hosted JSON endpoint.

## Tech Stack

* **Runtime:** Docker & Docker Compose
* **Security:** Falco (OSS eBPF Security)
* **Logic:** Python 3.11 (Policy Engine & CLI)
* **Configuration:** YAML (Policies)
* **Frontend:** HTML/CSS/JS (GitHub Pages)

## Why This Stack?

* **Falco vs. Sysdig:** Falco is purpose-built for cloud-native security and has a massive community rule set.
* **Docker vs. VMs:** Docker offers near-native performance with significantly lower overhead, which is crucial for fast AI coding tasks.
* **Python:** The lingua franca of AI; allows for easy integration with existing agent frameworks like LangChain or AutoGen.
* **GitHub Pages:** Zero-cost hosting for the dashboard without needing a backend server.

## Performance Metrics & Latency

* **Startup Time:** ~5-10 seconds for full orchestration.
* **Monitoring Overhead:** eBPF adds less than 1% CPU overhead compared to traditional ptrace-based monitoring.
* **Policy Check Latency:** <1ms per filesystem or network check.

## Trade-offs

* **Complexity:** Setting up eBPF probes requires specific kernel headers and privileges.
* **False Positives:** Strict policies may block legitimate agent behaviors (e.g., installing a required library).
* **Local-First:** Currently designed for single-host use; not yet distributed across a cluster.

## Limitations

* **Root Access:** Falco requires privileged mode to access kernel events.
* **No GUI Control:** The sandbox is currently managed via CLI; the dashboard is read-only.
* **Network Isolation:** While egress is blocked, advanced DNS tunneling might still be possible without deeper packet inspection.

## Cost Breakdown

* **Infrastructure:** $0 (Runs on local hardware or free-tier VPS).
* **Tools:** $0 (All tools used are Open Source).
* **Hosting:** $0 (GitHub Pages).

## How It Could Be Better

* **Real-time API:** Replace the static dashboard with a WebSocket connection to live-stream logs.
* **Multi-tenant Support:** Allow multiple users to run isolated sandboxes simultaneously.
* **AI-driven Policies:** Use a small LLM to dynamically adjust security policies based on the task's context.

## Next Steps

1. Implement a WebSocket server for live log streaming.
2. Add support for Kubernetes orchestration.
3. Integrate with Slack/Discord for real-time alert notifications.

## Quick Start Guide

### Prerequisites
* Docker & Docker Compose installed.
* Python 3.11+ installed.

### Installation

1. Clone the repository:
```bash
git clone https://github.com/ashiqkiron/zero-trust-ai-sandbox.git
cd zero-trust-ai-sandbox
```

2. Start the sandbox and monitor:
```bash
docker-compose up -d
```

3. View the dashboard:
Enable GitHub Pages in your repo settings or open `docs/index.html` locally.

### Testing the Sandbox

Submit a test task:
```bash
echo "print('Hello Secure World')" > /tmp/new_task.txt
```

Check the logs:
```bash
python cli/main.py logs --type all
```

### Managing Policies

Switch to strict mode:
```bash
SANDBOX_POLICY=strict docker-compose up -d
```
