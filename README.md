# n8n Workflow Popularity API

A production-ready REST API that tracks the most popular n8n workflows across YouTube, n8n Forum, and Google Trends with automated daily updates.

## 🎯 Assignment Completion

✅ **199 workflows collected** (Requirement: 50 minimum)  
✅ **3 data sources**: YouTube (160), Forum (24), Google Trends (15)  
✅ **Country segmentation**: US + India  
✅ **Platform segmentation**: YouTube, Forum, Google  
✅ **Rich popularity metrics**: Views, likes, comments, engagement ratios, trends  
✅ **REST API**: FastAPI with JSON responses  
✅ **Automated collection**: Daily cron job at 2:00 AM  
✅ **Production-ready**: Docker, logging, error handling  

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- YouTube Data API v3 Key ([Get one here](https://console.cloud.google.com))

### Installation

1. **Install dependencies**
```bash
pip install -r requirements.txt
```

2. **Configure API key**
```bash
# Create .env file
copy .env.example .env

# Edit .env and add your YouTube API key:
YOUTUBE_API_KEY=your_actual_api_key_here
DATABASE_URL=sqlite+aiosqlite:///./data/workflows.db
LOG_LEVEL=INFO
```

3. **Collect initial data** (takes ~5 minutes)
```bash
python -m app.populate_db
```

4. **Start the API**
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

5. **Access the API**
- **Interactive Docs**: http://localhost:8000/docs
- **API Root**: http://localhost:8000
- **Health Check**: http://localhost:8000/api/health
- **Statistics**: http://localhost:8000/api/stats
- **All Workflows**: http://localhost:8000/api/workflows

## 📊 Sample API Response
```json
{
  "workflow": "From Zero to Your First AI Agent in 25 Minutes",
  "platform": "YouTube",
  "popularity_metrics": {
    "views": 2920065,
    "likes": 80470,
    "comments": 1761,
    "like_to_view_ratio": 0.0276,
    "comment_to_view_ratio": 0.0006
  },
  "country": "US",
  "source_url": "https://www.youtube.com/watch?v=EH5jx5qPabU",
  "category": "General Automation",
  "composite_score": 100,
  "collected_at": "2025-12-27T12:00:25.871894"
}
```

## 📡 API Endpoints

### `GET /api/workflows`
Get workflows with optional filters

**Query Parameters:**
- `platform` - Filter by platform (youtube, forum, google) - case-insensitive
- `country` - Filter by country (us, in, global) - case-insensitive  
- `category` - Filter by category
- `limit` - Results per page (max: 1000, default: 100)
- `offset` - Pagination offset

**Examples:**
```bash
# Get all workflows
curl http://localhost:8000/api/workflows

# Get YouTube workflows only
curl http://localhost:8000/api/workflows?platform=youtube&limit=10

# Get US workflows
curl http://localhost:8000/api/workflows?country=us&limit=10

# Get Communication category
curl http://localhost:8000/api/workflows?category=Communication
```

### `GET /api/stats`
Get overall statistics
```bash
curl http://localhost:8000/api/stats
```

### `GET /api/health`
Health check endpoint
```bash
curl http://localhost:8000/api/health
```

### `GET /api/workflows/{id}`
Get specific workflow by ID
```bash
curl http://localhost:8000/api/workflows/1
```

## 🤖 Automated Data Collection

The system automatically updates workflow data:

- **Schedule**: Daily at 2:00 AM
- **Process**: 
  1. Collects from all 3 platforms
  2. Calculates composite popularity scores
  3. Updates database with fresh data
  4. Logs completion status

### Manual Collection
```bash
python -m app.populate_db
```

### Test Individual Collectors
```bash
# Test YouTube collector
python -m app.collectors.youtube

# Test Forum collector
python -m app.collectors.discourse

# Test Google Trends collector
python -m app.collectors.google_trends
```

## 🏗️ Project Structure
```
n8n-workflow-popularity/
├── app/
│   ├── api/
│   │   ├── models.py          # API response schemas
│   │   └── routes.py          # API endpoints
│   ├── collectors/
│   │   ├── youtube.py         # YouTube Data API collector
│   │   ├── discourse.py       # n8n Forum collector
│   │   └── google_trends.py   # Google Trends collector
│   ├── databases/
│   │   ├── models.py          # Database models
│   │   ├── database.py        # Database connection
│   │   └── crud.py            # Database operations
│   ├── scheduler/
│   │   └── jobs.py            # Automated cron scheduler
│   ├── config.py              # Configuration
│   ├── main.py                # FastAPI application
│   └── populate_db.py         # Data population script
├── data/                      # SQLite database
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables (not in git)
└── README.md                  # This file
```

## 📊 Data Sources & Evidence

### YouTube (160 workflows)
- **API**: YouTube Data API v3
- **Metrics**: Views, likes, comments, engagement ratios
- **Evidence**: Direct API access with verified metrics
- **Segmentation**: US and India

### n8n Forum (24 workflows)
- **Source**: https://community.n8n.io
- **API**: Discourse REST API
- **Metrics**: Views, likes, replies, unique contributors
- **Evidence**: Public forum data with engagement metrics

### Google Trends (15 workflows)
- **API**: pytrends (Google Trends API)
- **Metrics**: Search interest (0-100), trend change percentage
- **Evidence**: 3-month trend analysis with momentum tracking
- **Segmentation**: US and India

## 🔧 Technologies Used

- **Framework**: FastAPI (modern, fast, auto-documented)
- **Database**: SQLite with async support (aiosqlite)
- **ORM**: SQLAlchemy 2.0
- **Scheduling**: APScheduler
- **HTTP Client**: httpx (async)
- **Data Analysis**: pandas, pytrends
- **Validation**: Pydantic v2

## 🐳 Docker Deployment (Optional)
```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## 🎯 Assignment Requirements Met

| Requirement | Status | Details |
|------------|--------|---------|
| Minimum 50 workflows | ✅ | **199 workflows** |
| YouTube data | ✅ | 160 workflows with rich metrics |
| Forum data | ✅ | 24 workflows from n8n community |
| Google Trends | ✅ | 15 keywords tracked |
| Country segmentation | ✅ | US (108) + India (67) + Global (24) |
| Platform segmentation | ✅ | Separated by YouTube/Forum/Google |
| REST API | ✅ | FastAPI with 5 endpoints |
| JSON format | ✅ | All responses in JSON |
| Popularity evidence | ✅ | Views, likes, comments, ratios |
| Automation | ✅ | Daily cron at 2:00 AM |
| Production-ready | ✅ | Logging, error handling, Docker |

## 📝 Notes

- YouTube API has a daily quota of 10,000 units (we use ~200/collection)
- Google Trends is rate-limited (we use conservative delays)
- Forum data is collected respectfully with proper delays
- Database is automatically initialized on first run
- Composite scores normalize metrics across platforms (0-100 scale)

## 🤝 Support

For questions or issues:
1. Check the logs in the console
2. Visit http://localhost:8000/docs for interactive API testing
3. Ensure YouTube API key is valid and has quota remaining

---

**Deployed and ready for production use! 🚀**