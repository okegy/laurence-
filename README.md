# OmniFair AI

An explainable AI system that fairly assigns delivery routes and pay by balancing real-time difficulty with historical workload, just like a thoughtful human dispatcher.

## Core Principle
**Efficiency without fairness is not intelligence.**

OmniFair AI optimizes fairness first, efficiency second—while remaining transparent, testable, and deployable.

## 🏗️ Architecture

### Backend (FastAPI + PostgreSQL + Redis)
- **Core System**: FastAPI with PostgreSQL for data persistence
- **Caching**: Redis for real-time data and session management
- **Background Jobs**: Celery for async processing
- **ML Pipeline**: XGBoost + SHAP for effort prediction and explainability
- **Authentication**: JWT + RBAC

### Frontend (Next.js + TypeScript)
- **Framework**: Next.js with TypeScript
- **Styling**: TailwindCSS + ShadCN UI
- **State**: Zustand for state management
- **Maps**: Mapbox for routing and visualization
- **Charts**: Recharts for explainability dashboards

### External APIs
- **Traffic**: HERE Maps / Mapbox Traffic API
- **Weather**: OpenWeather API

## 🚀 Key Features

1. **Fairness-Aware Route Assignment**
   - Calculates objective delivery difficulty
   - Tracks historical workload per driver
   - Assigns routes using fairness optimization

2. **Transparent Pay Calculation**
   - Fair pay with difficulty compensation
   - Human-readable explanations for every decision
   - Audit logs for bias and compliance

3. **ML-Enhanced Decision Making**
   - Predicts delivery effort deviations
   - Learns from historical data
   - Provides SHAP-based explanations
   - Never acts as a black box

4. **Production-Grade Features**
   - Real-time updates
   - Comprehensive logging
   - Docker deployment
   - Database migrations
   - API documentation

## 🛠️ Tech Stack

### Backend
- **FastAPI** (Python 3.11) - High-performance API framework
- **PostgreSQL** - Primary database
- **Redis** - Caching and async tasks
- **Celery** - Background job processing
- **SQLAlchemy + Alembic** - ORM and migrations
- **XGBoost + SHAP** - ML and explainability
- **JWT + RBAC** - Authentication and authorization

### Frontend
- **Next.js** (TypeScript) - React framework
- **TailwindCSS + ShadCN UI** - Styling and components
- **Zustand** - State management
- **Mapbox GL JS** - Maps and routing
- **Recharts** - Data visualization

### Infrastructure
- **Docker + Docker Compose** - Containerization
- **HERE Maps API** - Traffic data
- **OpenWeather API** - Weather data

## 📦 Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.11+
- Node.js 18+
- API Keys (optional for demo):
  - HERE Maps API key
  - OpenWeather API key
  - Mapbox token

### 1. Clone and Setup Environment

```bash
git clone <repository>
cd omnifair-ai

# Copy environment template
cp .env.example .env

# Edit .env with your API keys (optional for demo)
```

### 2. Start with Docker Compose

```bash
# Start all services
docker-compose up -d

# Check logs
docker-compose logs -f
```

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### 4. Demo Credentials

```
Admin: admin@omnifair.ai / admin123
Dispatcher: dispatcher@omnifair.ai / dispatch123
Driver: driver@omnifair.ai / driver123
```

## 🔧 Development Setup

### Backend Development

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start PostgreSQL and Redis (via Docker)
docker-compose up -d postgres redis

# Run migrations
alembic upgrade head

# Seed database
python -c "from app.db.init_db import init_db; init_db()"

# Start development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Start Celery worker (separate terminal)
celery -A app.celery_app worker --loglevel=info
```

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## 🧠 Core Algorithms

### 1. Difficulty Scoring Engine
Calculates objective delivery difficulty using weighted factors:
- Package weight and distance
- Traffic and weather conditions
- Priority level and special requirements
- Maps to difficulty levels: L1 (Easy) → L4 (Extreme)

### 2. Fairness Memory Engine
Tracks historical workload per driver:
- Average difficulty over 7 days
- Extreme route count
- Fatigue score and fairness adjustments
- Ensures no driver exceeds fairness thresholds

### 3. Dispatch Optimization
Multi-objective optimization balancing:
- **Efficiency**: Distance and proximity
- **Fairness**: Workload distribution
- **Constraints**: Driver availability, vehicle compatibility

### 4. Pay Calculation
```
final_pay = base_pay + difficulty_bonus + weather_bonus + traffic_bonus + fairness_compensation
```

### 5. ML Enhancement Layer
- **XGBoost Regressor** for effort prediction
- **SHAP Values** for explainable AI
- **Feature Engineering** from historical data
- **Model Versioning** and retraining

## 📊 API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `GET /api/v1/auth/me` - Current user info

### Deliveries
- `POST /api/v1/deliveries` - Create delivery
- `GET /api/v1/deliveries` - List deliveries
- `POST /api/v1/deliveries/{id}/assign` - Assign delivery
- `GET /api/v1/deliveries/{id}/explanation` - Get assignment explanation

### Drivers
- `GET /api/v1/drivers` - List drivers
- `GET /api/v1/drivers/{id}/fairness-metrics` - Get fairness metrics
- `POST /api/v1/drivers/{id}/location` - Update location

### Routes
- `POST /api/v1/routes/optimize` - Optimize routes
- `GET /api/v1/routes/{id}/explanation` - Get route explanation

### Analytics
- `GET /api/v1/analytics/dashboard` - Dashboard metrics
- `GET /api/v1/analytics/fairness-report` - Fairness analysis
- `GET /api/v1/analytics/audit-trail` - Audit logs

## 🔍 Explainability Features

Every decision includes:
- **Human-readable explanation** of assignment reasoning
- **Fairness score** and confidence metrics
- **SHAP values** showing ML feature importance
- **Alternative options** considered
- **Audit trail** for compliance and bias detection

## 🏃‍♂️ Production Deployment

### Environment Variables
```bash
# Database
DATABASE_URL=postgresql://user:pass@host:5432/omnifair
REDIS_URL=redis://host:6379

# Security
JWT_SECRET_KEY=your-super-secret-key

# External APIs
HERE_API_KEY=your-here-api-key
OPENWEATHER_API_KEY=your-openweather-key
MAPBOX_TOKEN=your-mapbox-token
```

### Docker Production Build
```bash
# Build and deploy
docker-compose -f docker-compose.prod.yml up -d

# Scale services
docker-compose -f docker-compose.prod.yml up -d --scale celery=3
```

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test

# Integration tests
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

## 📈 Monitoring and Observability

- **Health Checks**: `/health` endpoint
- **Metrics**: Prometheus-compatible metrics
- **Logging**: Structured JSON logging
- **Audit Trail**: Complete decision logging
- **Bias Detection**: Automated fairness monitoring

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Check the [API Documentation](http://localhost:8000/docs)
- Review the audit logs for decision explanations
- Contact the development team

---

**Built with fairness, transparency, and explainability at its core.**