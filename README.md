# Referral Platform

A comprehensive job referral platform built with FastAPI backend and React frontend, featuring secure authentication, profile management, and referral posting capabilities.

## 🚀 Features

### MVP (Must-Have) Features
- ✅ **Secure Login/Signup** - JWT-based authentication with password hashing
- ✅ **Profile Creation** - Personal info, education, and employment history
- ✅ **Job Referral Posting** - Create, update, and manage job referrals
- ✅ **Dashboard** - Overview of profile details and posted referrals
- ✅ **Responsive UI** - Modern design with TailwindCSS

### Optional (Good-to-Have) Features
- ✅ **Search/Filter Referrals** - Search by keywords and filter by status
- ✅ **Referral Status Tracking** - Open, pending, and closed status management
- ✅ **Public Referral Feed** - Browse all referrals from the community
- ✅ **Role-based Authentication** - Secure user management
- ✅ **Docker Support** - Easy deployment with Docker Compose

## 🛠 Tech Stack

### Backend
- **FastAPI** - Modern, fast web framework for building APIs
- **Redis** - In-memory data store for user data and entities
- **Python-JOSE** - JWT token handling
- **Passlib** - Password hashing with bcrypt
- **Pydantic** - Data validation and serialization

### Frontend
- **React 18** - Modern React with hooks
- **React Router** - Client-side routing
- **TailwindCSS** - Utility-first CSS framework
- **Axios** - HTTP client for API calls

### Infrastructure
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration

## 📋 API Endpoints

### Authentication
- `POST /auth/signup` - Create new user account
- `POST /auth/login` - User login

### Profile Management
- `POST /profile` - Create/Update user profile
- `GET /profile` - Get user profile
- `PUT /profile` - Update user profile

### Referral Management
- `POST /referral` - Create new referral
- `GET /referral` - List user's referrals
- `PUT /referral/{id}` - Update referral
- `DELETE /referral/{id}` - Delete referral
- `GET /referral/public` - Get public referral feed
- `GET /referral/search?q={query}` - Search referrals

### Dashboard
- `GET /dashboard` - Get dashboard data (profile + referrals)

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Redis server
- Docker (optional)

### Option 1: Docker Compose (Recommended)

1. **Clone and setup**
   ```bash
   git clone <repository-url>
   cd referral-platform
   ```

2. **Start services**
   ```bash
   docker-compose up --build
   ```

3. **Seed demo user**
   ```bash
   docker-compose exec backend python seed_demo.py
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Option 2: Manual Setup

1. **Backend Setup**
   ```bash
   # Install dependencies
   pip install -r requirements.txt
   
   # Start Redis server
   redis-server
   
   # Start FastAPI server
   uvicorn main:app --reload
   ```

2. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm start
   ```

3. **Seed demo user**
   ```bash
   python seed_demo.py
   ```

## 🔐 Demo Account

For evaluation purposes, use the following demo account:

- **Email:** `hire-me@anshumat.org`
- **Password:** `HireMe@2025!`

This account comes pre-loaded with:
- Complete profile information
- Sample education and employment history
- 3 example referrals with different statuses

## 📱 Usage Guide

### For Job Seekers
1. **Sign up** for a new account or use the demo account
2. **Complete your profile** with personal info, education, and work experience
3. **Browse the public feed** to discover job opportunities
4. **Search and filter** referrals by keywords or status
5. **Contact referrers** for more information

### For Referrers
1. **Create referrals** for job openings at your company
2. **Manage your referrals** - update status, edit details, or close positions
3. **Track your referrals** through the dashboard
4. **Share opportunities** with the community

## 🏗 Architecture

### Backend Architecture
```
FastAPI Application
├── Authentication (JWT)
├── User Management
├── Profile Management
├── Referral Management
└── Redis Data Layer
```

### Frontend Architecture
```
React Application
├── Authentication Context
├── Protected Routes
├── Dashboard Components
├── Profile Management
├── Referral Management
└── Public Feed
```

### Data Flow
1. User authentication via JWT tokens
2. Profile data stored in Redis with user email as key
3. Referrals linked to users with status tracking
4. Public feed aggregates all referrals for community viewing

## 🔒 Security Features

- **JWT Authentication** - Secure token-based authentication
- **Password Hashing** - bcrypt for secure password storage
- **CORS Protection** - Configured for frontend domains
- **Input Validation** - Pydantic models for data validation
- **Authorization** - User-specific data access controls

## 🧪 Testing

### API Testing
Use the interactive API documentation at `http://localhost:8000/docs` or test with curl:

```bash
# Login
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "hire-me@anshumat.org", "password": "HireMe@2025!"}'

# Get referrals
curl -X GET "http://localhost:8000/referral/public" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 📊 Database Schema

### Redis Data Structure
```
user:{email} -> User data (JSON)
profile:{email} -> Profile data (JSON)
referral:{id} -> Referral data (JSON)
user_referrals:{email} -> List of referral IDs (JSON)
```

## 🚀 Deployment

### Production Considerations
1. **Environment Variables**
   - Set strong `SECRET_KEY`
   - Configure production `REDIS_URL`
   - Set up proper CORS origins

2. **Security**
   - Use HTTPS in production
   - Implement rate limiting
   - Add input sanitization
   - Set up monitoring

3. **Scaling**
   - Use Redis Cluster for high availability
   - Implement database connection pooling
   - Add caching layers

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support or questions:
- Check the API documentation at `/docs`
- Review the demo account for examples
- Contact the development team

---

**Built with ❤️ for the developer community**
