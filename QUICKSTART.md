# Quick Start Guide

## First Time Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment**
   ```bash
   cp .env.example .env
   # Edit .env if needed (defaults work for development)
   ```

3. **Initialize database and create admin user**
   ```bash
   python scripts/init_db.py
   ```
   
   This creates:
   - Database tables
   - Default admin user:
     - Username: `admin`
     - Password: `admin123`
     - ⚠️ **Change this password immediately!**

4. **Start the server**
   ```bash
   python run.py
   ```
   
   Or:
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Access the API**
   - API: http://localhost:8000
   - Interactive Docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## Testing the API

### 1. Register a Teacher
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "teacher@example.com",
    "username": "teacher1",
    "password": "password123",
    "full_name": "Test Teacher",
    "role": "teacher"
  }'
```

### 2. Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "teacher1",
    "password": "password123"
  }'
```

Save the `access_token` from the response.

### 3. Submit Data (as Teacher)
```bash
curl -X POST "http://localhost:8000/api/v1/submissions/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "dagbani_text=Yɛlimaŋli" \
  -F "english_translation=Hello" \
  -F "pronunciation_notes=Pronounced as yeh-lee-mang-lee"
```

### 4. Review Submission (as Moderator/Admin)
```bash
# First, login as admin
# Then get pending submissions
curl -X GET "http://localhost:8000/api/v1/moderation/pending" \
  -H "Authorization: Bearer ADMIN_TOKEN"

# Approve a submission
curl -X POST "http://localhost:8000/api/v1/moderation/review" \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "submission_id": 1,
    "status": "approved",
    "review_notes": "Looks good!"
  }'
```

## Using the Interactive API Docs

The easiest way to test the API is using the Swagger UI:

1. Go to http://localhost:8000/docs
2. Click "Authorize" button
3. Enter: `Bearer YOUR_ACCESS_TOKEN`
4. Test endpoints directly from the browser

## Next Steps

1. **Create users**: Use admin account to create moderators
2. **Submit data**: Teachers submit Dagbani text and audio
3. **Moderate**: Moderators review and approve submissions
4. **Train AI**: Admins trigger training cycles with approved data
5. **Process audio**: Use STT endpoint to transcribe audio files

## Troubleshooting

### Database errors
- Make sure SQLite file permissions are correct
- Delete `dagbani_ai.db` to reset database

### Import errors
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt` again

### Port already in use
- Change `PORT` in `.env` file
- Or use: `uvicorn app.main:app --port 8001`


