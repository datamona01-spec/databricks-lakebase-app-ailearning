# Research Learning Assistant

A Databricks App that helps users create learning objectives, discover relevant research papers from OpenAlex, save them into collections, and generate personalized study plans.

## Features

* **Learning Objectives**: Define what you want to learn
* **Paper Discovery**: Search 250M+ research papers via OpenAlex API
* **Collections**: Organize papers by topic or theme
* **Study Plans**: AI-assisted study plan generation (placeholder for Agent Bricks integration)
* **Lakebase Storage**: All data stored in Lakebase Postgres for persistence

## Architecture

```
User Browser → Flask App (app.py)
                  ├─→ OpenAlex API (paper search)
                  ├─→ Lakebase Postgres (data storage)
                  └─→ Agent Bricks (future: AI study plans)
```

## Files

* `app.py` - Flask web application with all routes
* `app.yaml` - Databricks App configuration
* `requirements.txt` - Python dependencies
* `database.py` - SQLAlchemy models for Lakebase
* `openalex_client.py` - OpenAlex API client
* `templates/` - HTML templates (index, objectives, papers, collections, study_plan)
* `setup_secrets.py` - One-time script to store Lakebase URL
* `README.md` - This file

## Setup Instructions

### 1. Create a Lakebase Instance

1. Go to **Lakebase** in your Databricks workspace
2. Create a new Lakebase instance (or reuse an existing one)
3. Create a database and a role with full access:
   ```sql
   CREATE DATABASE learning_assistant;
   CREATE ROLE learning_user WITH LOGIN PASSWORD 'your-password';
   GRANT ALL PRIVILEGES ON DATABASE learning_assistant TO learning_user;
   ```
4. Copy the connection URL:
   ```
   postgresql://learning_user:your-password@instance-xxx.cloud.databricks.com:5432/learning_assistant
   ```

### 2. Store Lakebase URL as Secret

Run the setup script from a Databricks notebook:

```python
%sh python /Workspace/Users/your-email@example.com/databricks-lakebase-app-ailearning/setup_secrets.py
```

Or manually via CLI:

```bash
databricks secrets put-secret database lakebase-url --string-value "$(echo -n 'postgresql://...' | base64)"
```

### 3. Deploy to Databricks Apps

#### Option A: Via Apps UI

1. Go to **Apps** in your workspace
2. Click **Create App**
3. Select **Custom App**
4. Name: `research-learning-assistant`
5. Source path: `/Workspace/Users/your-email@example.com/databricks-lakebase-app-ailearning`
6. Click **Deploy**

#### Option B: Via CLI

```bash
# Create the app
databricks apps create research-learning-assistant

# Start it (if needed)
databricks apps start research-learning-assistant --timeout 20m

# Deploy
databricks apps deploy research-learning-assistant \
  --source-code-path /Workspace/Users/your-email@example.com/databricks-lakebase-app-ailearning
```

### 4. Access the App

Once deployed, get the app URL:

```bash
databricks apps get research-learning-assistant --output JSON
```

Look for the `url` field and open it in your browser.

## Using the App

### 1. Create Learning Objectives

1. Go to **Learning Objectives**
2. Click **+ Create Objective**
3. Enter a title (e.g., "Master Deep Learning Fundamentals")
4. Add description with specific goals
5. Click **Create**

### 2. Search and Save Papers

1. Go to **Papers**
2. Enter a search query (e.g., "transformer neural networks")
3. Click **Search OpenAlex**
4. Browse results and click **Save Paper** on relevant ones
5. Saved papers appear in the "Saved Papers" section below

### 3. Organize into Collections

1. Go to **Collections**
2. Click **+ Create Collection**
3. Name it (e.g., "Transformer Architecture Papers")
4. Add description
5. Go back to **Papers** and add saved papers to your collection

### 4. Generate Study Plans

1. Go to **Study Plans**
2. Select a learning objective
3. Select collections to include (optional)
4. Click **Generate Study Plan**
5. View the AI-generated study plan with paper recommendations

## OpenAlex API

This app uses the [OpenAlex](https://openalex.org) API, which provides free access to 250M+ research papers, authors, institutions, and more.

* **No API key required** (but polite pool recommended)
* **Rate limits**: 100K requests/day for polite pool users
* **Polite pool**: Add your email to `app.yaml` env var `OPENALEX_EMAIL`

### Example API Usage

```python
from openalex_client import OpenAlexClient

client = OpenAlexClient(email='your-email@example.com')

# Search papers
results = client.search_works('machine learning', limit=20)

# Get specific paper
paper = client.get_work('W2741809807')

# Get related papers
related = client.get_related_works('W2741809807', limit=10)
```

## Database Schema

The app creates these tables in Lakebase:

* `learning_objectives` - User learning goals
* `papers` - Saved research papers from OpenAlex
* `collections` - User-created paper collections
* `paper_collection` - Many-to-many relationship
* `study_plans` - Generated study plans

## Future Enhancements

* **Agent Bricks Integration**: Replace placeholder study plan generation with real AI agent
* **Paper Annotations**: Allow users to add notes and highlights
* **Progress Tracking**: Track which papers have been read
* **Collaborative Collections**: Share collections with team members
* **Citation Network Visualization**: Visualize paper citation relationships
* **PDF Integration**: Direct PDF viewing within the app
* **Email Notifications**: Alert users to new papers in their topics

## Troubleshooting

### Database Connection Errors

```
Error retrieving Lakebase URL
```

**Solution**: Make sure you ran `setup_secrets.py` and stored the Lakebase URL.

### OpenAlex API Errors

```
Error searching OpenAlex: 429 Too Many Requests
```

**Solution**: Add your email to the `OPENALEX_EMAIL` env var in `app.yaml` to access the polite pool with higher rate limits.

### App Won't Start

```
App is not in RUNNING state
```

**Solution**: 
1. Check app status: `databricks apps get research-learning-assistant`
2. If STOPPED, start it: `databricks apps start research-learning-assistant --timeout 20m`
3. Then deploy: `databricks apps deploy ...`

## Development

### Local Testing

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set environment variables:
   ```bash
   export LAKEBASE_URL="postgresql://..."
   export OPENALEX_EMAIL="your-email@example.com"
   ```

3. Run the app:
   ```bash
   python app.py
   ```

4. Open http://localhost:8000

### Adding New Features

1. Modify `database.py` to add new models
2. Add routes to `app.py`
3. Create or update templates in `templates/`
4. Test locally, then redeploy:
   ```bash
   databricks apps deploy research-learning-assistant \
     --source-code-path /Workspace/Users/your-email/databricks-lakebase-app-ailearning
   ```

## License

MIT License - feel free to use and modify!

## Credits

* **OpenAlex**: Free, open-source research paper database
* **Databricks Apps**: Serverless app hosting platform
* **Lakebase**: Postgres database for Databricks
* **Flask**: Python web framework