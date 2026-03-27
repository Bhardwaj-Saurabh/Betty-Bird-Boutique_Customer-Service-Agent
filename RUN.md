# Running Betty's Bird Boutique Agent

## Prerequisites

- Python 3.12+
- uv package manager
- Google Cloud credentials configured
- Cloud SQL MySQL instance running
- Vertex AI Search datastore configured

## Quick Start

### 1. Set Up Environment

```bash
# Clone the repository
git clone https://github.com/Bhardwaj-Saurabh/Betty-Bird-Boutique_Customer-Service-Agent.git
cd Betty-Bird-Boutique_Customer-Service-Agent

# Copy and configure environment variables
cp .env.example .env
# Edit .env with your GCP credentials
```

### 2. Install Dependencies

```bash
uv sync
```

### 3. Start Services

You need **two terminals** to run the agent:

#### Terminal 1: Start MCP Toolbox (Database Tool)

```bash
cd starter

# Windows:
.\toolbox.exe --tools-file tools.yaml --port 3000

# Linux/Mac:
./toolbox --tools-file tools.yaml --port 3000
```

You should see:
```
INFO "Initialized 1 tools: get-product-price"
INFO "Server ready to serve!"
```

#### Terminal 2: Start ADK Web Server

```bash
cd Betty-Bird-Boutique_Customer-Service-Agent

# Using uv:
uv run adk web .

# Or using Python directly:
.venv/Scripts/python -c "import sys; sys.argv=['adk','web','.']; from google.adk.cli import main; main(['web','.'])"
```

You should see:
```
+-----------------------------------------------------------------------------+
| ADK Web Server started                                                      |
|                                                                             |
| For local testing, access at http://127.0.0.1:8000.                         |
+-----------------------------------------------------------------------------+
```

### 4. Access the Agent

1. Open your browser to **http://127.0.0.1:8000**
2. Select **`starter`** from the dropdown menu
3. Start chatting with the agent!

## Test Questions

Try these questions to test all three tools:

| Question | Expected Tool |
|----------|---------------|
| "When are you open on Thursday?" | search_store_documents (Vertex AI Search) |
| "Who is Betty?" | search_store_documents (Vertex AI Search) |
| "What kind of bird did she own?" | search_bird_knowledge (Google Search) |
| "What do cockatiels eat?" | search_bird_knowledge (Google Search) |
| "How much is bird seed?" | get-product-price (MySQL Database) |
| "What's the price of millet?" | get-product-price (MySQL Database) |

## Troubleshooting

### Port Already in Use

If port 8000 or 3000 is already in use:

```bash
# Find the process using the port
netstat -ano | grep :8000

# Kill the process (Windows)
taskkill /PID <process_id> /F
```

### Cannot Connect to Database

1. Check Cloud SQL instance is running
2. Verify your IP is authorized in Cloud SQL > Connections > Networking
3. Confirm credentials in `.env` are correct

### Unicode Encoding Errors (Windows)

The emoji characters have been removed from debug prints. If you still see encoding errors, ensure your terminal supports UTF-8.

### Toolbox Connection Error

If you see "Cannot connect to host localhost:3000":
1. Make sure Terminal 1 is running the toolbox
2. Check the toolbox shows "Server ready to serve!"
3. Restart both services

## Services Summary

| Service | Port | Purpose |
|---------|------|---------|
| MCP Toolbox | 3000 | Database tool (get-product-price) |
| ADK Web Server | 8000 | Agent web interface |

## Stopping Services

Press `Ctrl+C` in each terminal to stop the services.
