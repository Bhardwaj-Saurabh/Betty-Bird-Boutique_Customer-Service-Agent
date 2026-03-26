# Betty Bird Boutique Customer Service Agent - Setup Guide

This guide will help you set up the project environment and configure all necessary credentials.

## Prerequisites

- Python 3.8 or higher
- A Google Cloud Platform account
- Access to create Cloud SQL instances and service accounts
- Git (for cloning the repository)

---

## Step 1: Clone the Repository

```bash
git clone <repository-url>
cd Betty-Bird-Boutique_Customer-Service-Agent
```

---

## Step 2: Set Up Python Virtual Environment

### Windows:
```bash
python -m venv .venv
.venv\Scripts\activate
```

### macOS/Linux:
```bash
python -m venv .venv
source .venv/bin/activate
```

---

## Step 3: Install Dependencies

```bash
pip install -r starter/requirements.txt
pip install python-dotenv mysql-connector-python google-cloud-storage
```

---

## Step 4: Configure Environment Variables

1. **Copy the example environment file:**
   ```bash
   cp .env.example .env
   ```

2. **Edit the `.env` file** and fill in your actual values. See the detailed instructions below.

---

## Step 5: Set Up Google Cloud Platform

### 5.1 Create a GCP Project

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project or select an existing one
3. Note your **Project ID** (you'll need this for `.env`)

### 5.2 Enable Required APIs

Enable these APIs in your project:
- Vertex AI API
- Cloud SQL Admin API
- Discovery Engine API
- Cloud Storage API

```bash
gcloud services enable \
  aiplatform.googleapis.com \
  sqladmin.googleapis.com \
  discoveryengine.googleapis.com \
  storage.googleapis.com
```

### 5.3 Create a Service Account

1. Go to **IAM & Admin** → **Service Accounts**
2. Click **Create Service Account**
3. Name: `betty-bird-agent`
4. Grant these roles:
   - **Vertex AI User**
   - **Cloud SQL Client**
   - **Storage Object Admin**
   - **Discovery Engine Admin**
5. Create a **JSON key** and download it
6. Save it as `service-account-key.json` in your project root

⚠️ **IMPORTANT:** Add `service-account-key.json` to `.gitignore`!

### 5.4 Create Cloud SQL for MySQL Instance

1. Go to **SQL** in the GCP Console
2. Click **Create Instance** → **MySQL**
3. Configure:
   - **Instance ID**: `betty-bird-db-instance`
   - **Password**: Choose a strong password
   - **Region**: `us-central1` (or your preferred region)
   - **Database version**: MySQL 8.0
4. Under **Connections**:
   - Enable **Public IP**
   - Add your IP to **Authorized Networks** (or use `0.0.0.0/0` for testing only)
5. Click **Create**
6. Note the **Public IP address** (you'll need this for `.env`)

### 5.5 Create a Database

The database will be created automatically when you run the test script, or you can create it manually:

```bash
mysql -h YOUR_CLOUD_SQL_IP -u root -p
# Then in MySQL:
CREATE DATABASE `betty-bird-db`;
exit;
```

### 5.6 Set Up Vertex AI Search

1. Go to **Vertex AI Search & Conversation**
2. Click **Create App**
3. Choose **Search** as the app type
4. Configure your data source
5. Note the **Engine ID** (found in the URL or app details)

---

## Step 6: Configure Your `.env` File

Open `.env` and update these values:

```env
# Example filled-in values:
PROJECT_ID=my-project-12345
LOCATION=us-central1
MYSQL_HOST=34.123.45.67
MYSQL_USER=root
MYSQL_PASSWORD=your-secure-password
MYSQL_DATABASE=betty-bird-db
DATASTORE_ENGINE_ID=my-search-app_1234567890
```

See `.env.example` for detailed comments on each variable.

---

## Step 7: Verify Your Setup

Run the credential verification script:

```bash
python test_credentials.py
```

You should see all `[OK]` status messages. If there are any errors, review the output and fix the indicated issues.

---

## Step 8: Load Sample Data (Optional)

If you have SQL files with sample data:

```bash
# For deposit accounts
mysql -h YOUR_CLOUD_SQL_IP -u root -p betty-bird-db < deposit/deposit.sql

# For loan accounts
mysql -h YOUR_CLOUD_SQL_IP -u root -p betty-bird-db < loan/loan.sql
```

---

## Step 9: Run the Application

Start the agent development server:

```bash
adk web --a2a
```

Then open your browser to:
- **Local**: http://localhost:8000
- **Agent selection**: Use the dropdown to select which agent to interact with

---

## Troubleshooting

### "ModuleNotFoundError" errors
Make sure your virtual environment is activated and all packages are installed:
```bash
pip install -r starter/requirements.txt
```

### MySQL connection fails
- Verify your Cloud SQL instance is running
- Check that your IP is in the authorized networks
- Confirm the public IP address is correct in `.env`
- Test connection: `mysql -h YOUR_IP -u root -p`

### Google Cloud authentication fails
- Verify the service account key file exists
- Check that the service account has the required roles
- Ensure `GOOGLE_APPLICATION_CREDENTIALS` points to the correct file

### "Database does not exist" error
Run:
```bash
python -c "from dotenv import load_dotenv; load_dotenv(); import mysql.connector, os; conn = mysql.connector.connect(host=os.getenv('MYSQL_HOST'), user=os.getenv('MYSQL_USER'), password=os.getenv('MYSQL_PASSWORD')); conn.cursor().execute('CREATE DATABASE IF NOT EXISTS \`betty-bird-db\`'); print('Database created!')"
```

---

## Security Best Practices

1. **Never commit `.env` or `service-account-key.json` to version control**
2. Use strong passwords for MySQL
3. Restrict Cloud SQL authorized networks to specific IPs (not `0.0.0.0/0`)
4. Rotate service account keys periodically
5. Use least-privilege IAM roles
6. Enable Cloud SQL SSL connections in production

---

## Next Steps

Once your environment is set up:

1. Review the [CLAUDE.md](CLAUDE.md) file for project instructions
2. Build the three main agents:
   - Deposit Account Agent
   - Loan Account Agent
   - Manager Agent
3. Test the multi-agent system
4. Run the evaluation scenarios

---

## Additional Resources

- [Google Cloud SQL Documentation](https://cloud.google.com/sql/docs)
- [Vertex AI Documentation](https://cloud.google.com/vertex-ai/docs)
- [Google ADK Documentation](https://cloud.google.com/products/agent-developer-kit)
- [Python dotenv Documentation](https://pypi.org/project/python-dotenv/)

---

## Support

If you encounter issues:
1. Run `python test_credentials.py` to diagnose the problem
2. Check the troubleshooting section above
3. Review error messages carefully
4. Consult the official GCP documentation

---

**Happy Building! 🚀**
