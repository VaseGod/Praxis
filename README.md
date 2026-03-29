# Praxis Agentic Fleet and Physical Automation

Praxis is a stateful, autonomous, zero-shot system designed for distributed agentic execution and specialized physical automation.

## Project Structure
- **`/gateway`**: Open Agent Gateway deployment configs (Docker Compose, Daytona) and load balancers.
- **`/mcp_server`**: A Python `FastMCP` implementation with tools for SQL memory querying, GitHub actions, and secure script execution.
- **`/memory`**: SQLite FTS5 database schemas and integration tools for standardizing episodic and procedural memory contexts (`agentskills.io`).
- **`/automation`**: PyTorch neural representations featuring a `LeWorldModel` with Joint-Embedding Predictive Architecture (JEPA), custom `jepa_loss` with Signal Regularization (SIGReg), and sim-to-real procedural data generation pipelines via MolmoSpaces.
- **`/security`**: Highly-compressed, isolated network sniffing agents guaranteed to never pass proprietary network data over cloud APIs.

## Getting Started

1. **Deploy the Gateway**
   ```bash
   cd gateway
   docker-compose up -d
   ```
2. **Start the MCP Server**
   ```bash
   python mcp_server/server.py
   ```
3. **Initialize the Local Security Agent**
   ```bash
   sudo ./security/deploy_security_agent.sh
   ```

*Note: Models and procedural datasets should be downloaded to the corresponding directories before execution. See internal documentation for weights links.*
