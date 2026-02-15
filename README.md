# Dagbani AI – Language Learning System

🌍 **Intelligent language-learning system designed to preserve, teach, and promote the Dagbani language for current and future generations.**

## Overview

Dagbani AI is a community-driven platform that enables:
- **AI Teacher** that speaks and understands Dagbani
- **Quality-controlled learning data** from Dagbani teachers
- **Structured moderation workflow** to ensure data accuracy
- **AI training pipeline** for Speech-to-Text (STT) and Text-to-Speech (TTS) models

## System Architecture

### User Roles

1. **Teachers**
   - Submit Dagbani text and voice recordings
   - Provide pronunciation and grammar notes
   - Teach correct language usage

2. **Moderators**
   - Review and verify teacher submissions
   - Approve or reject data before AI training
   - Ensure quality control

3. **Administrators**
   - Manage users and system settings
   - Monitor AI training cycles
   - View system statistics

### Workflow

1. **Teachers** submit text and audio data
2. **Moderators** review submissions
3. **Approved data** is stored in training dataset
4. **AI models** are retrained periodically
5. **High-quality models** power the learning experience

## Technology Stack

- **Backend**: FastAPI (Python)
- **Database**: SQLAlchemy (SQLite/PostgreSQL)
- **AI/ML**: 
  - PyTorch
  - OpenAI Whisper (Speech-to-Text)
  - Coqui TTS (Text-to-Speech)
- **Authentication**: JWT tokens with role-based access control

## Installation

### Docker (recommended)

- **Prerequisites:** Docker and Docker Compose
- **Run everything (backend + frontend):**
  ```bash
  docker compose up --build
  ```
- **Backend API:** http://localhost:8000  
- **Frontend (Vite):** http://localhost:5173  
- **Docs:** http://localhost:8000/docs  

Data (DB and uploads) is stored in the `dagbani_data` volume. The backend runs a slim image without heavy ML dependencies; for full Whisper/TTS in Docker, switch the Dockerfile to use `requirements.txt` and a larger base image.

### Local development

#### Prerequisites

- Python 3.9+
- pip

#### Setup

1. **Clone the repository**
   ```bash
   cd Dagbanli\(AI\)
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Initialize database**
   ```bash
   # Database tables are created automatically on first run
   ```

6. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

The API will be available at `http://localhost:8000`

- API Documentation: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Authentication (`/api/v1/auth`)
- `POST /register` - Register a new user (teacher)
- `POST /login` - Login and get access token
- `GET /me` - Get current user information

### Submissions (`/api/v1/submissions`)
- `POST /` - Submit new Dagbani text and audio (Teachers)
- `GET /` - Get my submissions
- `GET /{id}` - Get specific submission
- `PUT /{id}` - Update submission (if pending)

### Moderation (`/api/v1/moderation`)
- `GET /pending` - Get pending submissions (Moderators)
- `POST /review` - Review and approve/reject submission
- `GET /history` - Get moderation history
- `GET /submission/{id}` - Get submission for review

### Administration (`/api/v1/admin`)
- `GET /users` - Get all users
- `POST /users` - Create user (Admin)
- `PUT /users/{id}` - Update user
- `GET /stats` - Get system statistics
- `GET /submissions` - Get all submissions

### Training (`/api/v1/training`)
- `GET /data` - Get training data
- `GET /cycles` - Get training cycles
- `POST /process-stt` - Process audio for transcription
- `POST /start-training-cycle` - Start new training cycle

## Project Structure

```
Dagbanli(AI)/
├── app/
│   ├── api/
│   │   ├── v1/
│   │   │   ├── auth.py          # Authentication endpoints
│   │   │   ├── submissions.py   # Teacher submission endpoints
│   │   │   ├── moderation.py    # Moderation endpoints
│   │   │   ├── admin.py         # Admin endpoints
│   │   │   └── training.py      # AI training endpoints
│   │   └── dependencies.py      # Auth dependencies
│   ├── core/
│   │   ├── config.py            # Configuration
│   │   └── security.py          # Security utilities
│   ├── db/
│   │   ├── database.py          # Database setup
│   │   └── models.py            # Database models
│   ├── schemas/
│   │   ├── user.py              # User schemas
│   │   ├── submission.py        # Submission schemas
│   │   └── moderation.py        # Moderation schemas
│   ├── services/
│   │   └── ai_service.py        # AI model services
│   └── main.py                  # FastAPI application
├── uploads/                      # Uploaded files
├── training_data/                # Training datasets
├── requirements.txt
├── .env.example
└── README.md
```

## Database Models

- **User**: Users with roles (teacher, moderator, admin)
- **Submission**: Text and audio submissions from teachers
- **Moderation**: Review records from moderators
- **TrainingData**: Approved data for AI training
- **TrainingCycle**: AI model training cycle tracking

## AI Integration

The system integrates with:
- **Whisper** for speech-to-text transcription
- **Coqui TTS** for text-to-speech generation

Models are loaded on-demand and can be configured via environment variables.

## Development

### Running Tests
```bash
pytest
```

### Code Formatting
```bash
black app/
```

## Future Vision

After the AI reaches high accuracy:
- Mobile learning app launch
- Subscription-based access for parents
- Interactive lessons for children
- Listening, speaking, and repetition exercises
- AI-guided pronunciation feedback

## Contributing

This is a community-driven project. Contributions are welcome!

## License

[Add your license here]

## Support

For questions or support, please [add contact information]

