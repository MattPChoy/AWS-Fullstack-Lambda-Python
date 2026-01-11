# Architecture Design Document

## Executive Summary

This document describes the architecture of a serverless full-stack web application built on AWS. The system follows a decoupled architecture pattern with a Vue 3 SPA frontend served via CloudFront/S3 and a Python FastAPI backend running on AWS Lambda behind API Gateway.

**Key Characteristics:**
- Fully serverless (zero infrastructure management)
- Infrastructure as Code using AWS CDK
- Auto-scaling and pay-per-use pricing model
- Global content delivery via CloudFront
- Docker-based local development environment

---

## System Architecture

### High-Level Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      Client Browser                          │
└────────────────┬──────────────────┬─────────────────────────┘
                 │                  │
          Static Assets        API Requests
                 │                  │
                 ▼                  ▼
┌──────────────────────┐  ┌──────────────────────┐
│   CloudFront (CDN)   │  │   API Gateway        │
│   + S3 Bucket        │  │   + Lambda           │
│   (Frontend)         │  │   (Backend)          │
└──────────────────────┘  └──────────────────────┘
```

### Component Architecture

#### Frontend Layer
- **Framework**: Vue 3 with TypeScript, PrimeVue UI components
- **Build Tool**: Vite (fast builds, HMR)
- **Hosting**: Amazon S3 bucket (website mode)
- **Distribution**: CloudFront CDN with HTTPS enforcement
- **Routing**: SPA routing with fallback to `index.html`

#### Backend Layer
- **Framework**: FastAPI (Python 3.11)
- **Compute**: AWS Lambda (512 MB, 30s timeout)
- **API Gateway**: REST API with Lambda proxy integration
- **Adapter**: Mangum (ASGI-to-Lambda event bridge)
- **Dependencies**: boto3 (AWS SDK), Pydantic (validation)

#### Infrastructure Layer
- **IaC Tool**: AWS CDK (TypeScript)
- **Deployment**: CloudFormation stacks
- **Configuration**: Environment-based settings

---

## Detailed Component Specifications

### 1. Frontend (SPA)

**Technology Stack:**
```
Vue 3.5.13 + TypeScript 5.7.2
├─ UI Framework: PrimeVue 4.3.0
├─ Router: Vue Router 4.5.0
├─ HTTP Client: Axios 1.7.9
├─ Build: Vite 6.0.5
└─ State: Vue Composition API
```

**Key Features:**
- Reactive UI with Composition API
- Component-based architecture
- Client-side routing
- Environment-based API URL configuration

**Deployment:**
- Build output: `/frontend/dist`
- Target: S3 bucket via CDK `BucketDeployment`
- Cache invalidation: Automatic on deployment

### 2. Backend (REST API)

**Technology Stack:**
```
FastAPI 0.109.0 + Python 3.11
├─ ASGI Server: Uvicorn 0.27.0 (local dev)
├─ Lambda Adapter: Mangum 0.17.0
├─ Validation: Pydantic 2.5.3
├─ AWS SDK: boto3 1.34.34
└─ CORS: Middleware with configurable origins
```

**API Endpoints:**
| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Welcome message |
| GET | `/health` | Health check endpoint |
| GET | `/api/items` | List all items |
| GET | `/api/items/{id}` | Get specific item |
| POST | `/api/items` | Create new item |

**Data Models:**
```python
class Item(BaseModel):
    id: int
    name: str
    description: str
```

**Lambda Handler:**
```python
from mangum import Mangum
handler = Mangum(app)  # Converts ASGI to Lambda events
```

### 3. AWS Infrastructure

#### S3 Bucket Configuration
```typescript
{
  websiteIndexDocument: 'index.html',
  websiteErrorDocument: 'index.html',  // SPA routing
  publicReadAccess: false,
  blockPublicAccess: BLOCK_ALL,
  removalPolicy: DESTROY,
  autoDeleteObjects: true
}
```

#### CloudFront Distribution
```typescript
{
  defaultBehavior: {
    origin: S3Origin,
    viewerProtocolPolicy: REDIRECT_TO_HTTPS
  },
  defaultRootObject: 'index.html',
  errorResponses: [
    { httpStatus: 404, responseHttpStatus: 200, responsePagePath: '/index.html' }
  ]
}
```

#### API Gateway
```typescript
{
  type: LambdaRestApi,
  handler: apiFunction,
  proxy: true,  // All routes to Lambda
  cors: {
    allowOrigins: ['*'],  // TODO: Restrict in production
    allowMethods: ['*'],
    allowHeaders: ['Content-Type', 'Authorization']
  }
}
```

#### Lambda Function
```typescript
{
  runtime: PYTHON_3_11,
  handler: 'main.handler',
  code: fromAsset('../backend'),
  timeout: 30s,
  memorySize: 512MB,
  environment: {
    ENVIRONMENT: 'production'
  }
}
```

---

## Request Flow

### Frontend Asset Request
```
User Browser
  → CloudFront Distribution (HTTPS)
    → S3 Bucket (origin)
      → Returns static file (HTML/JS/CSS)
    → CloudFront caches response
  → Browser renders page
```

### API Request Flow
```
Vue App (Browser)
  → API Gateway (HTTPS)
    → Lambda Function (warm start or cold start)
      → FastAPI Application
        → Business Logic
        → Data Processing
      → Response (JSON)
    → API Gateway
  → Vue App updates UI
```

---

## Deployment Architecture

### Infrastructure as Code (AWS CDK)

**Stack Structure:**
```
AwsFullstackStack
├─ ApiFunction (Lambda)
│  └─ Code from ../backend with pip dependencies
├─ Api (API Gateway)
│  └─ Lambda proxy integration
├─ WebsiteBucket (S3)
│  └─ Website hosting configuration
├─ Distribution (CloudFront)
│  └─ Origin: WebsiteBucket
└─ DeployWebsite (BucketDeployment)
   └─ Source: ../frontend/dist
```

**CDK Commands:**
```bash
cdk synth    # Generate CloudFormation template
cdk diff     # Preview changes
cdk deploy   # Deploy to AWS
cdk destroy  # Remove all resources
```

### Deployment Pipeline

```
1. Build Frontend
   └─ npm run build → /frontend/dist

2. CDK Deploy
   ├─ Synthesize CloudFormation template
   ├─ Bundle Lambda code with dependencies
   ├─ Upload assets to CDK staging bucket
   ├─ Create/update CloudFormation stack
   │  ├─ Create Lambda function
   │  ├─ Create API Gateway
   │  ├─ Create S3 bucket
   │  ├─ Create CloudFront distribution
   │  └─ Deploy frontend to S3
   └─ Invalidate CloudFront cache

3. Output Stack Exports
   ├─ WebsiteURL (CloudFront domain)
   ├─ ApiEndpoint (API Gateway URL)
   └─ BucketName (S3 bucket)
```

---

## Local Development Environment

### Docker Compose Architecture

```yaml
Services:
  frontend:
    image: node:18-alpine
    ports: 5173:5173
    volumes: ./frontend
    command: npm run dev
    environment:
      VITE_API_URL: http://localhost:8000

  backend:
    image: python:3.11-slim
    ports: 8000:8000
    volumes: ./backend
    command: uvicorn main:app --host 0.0.0.0 --reload
    environment:
      ENVIRONMENT: development
      AWS_REGION: ap-southeast-1

networks:
  app-network: bridge
```

**Development Workflow:**
```bash
docker-compose up
# Frontend: http://localhost:5173
# Backend:  http://localhost:8000
# API Docs: http://localhost:8000/docs (FastAPI auto-generated)
```
