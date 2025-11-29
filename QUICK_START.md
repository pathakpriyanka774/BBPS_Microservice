# BBPSmicroService - Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Configure Environment (2 minutes)

```bash
# Copy the environment template
cp .env.example .env
```

Edit `.env` file with your credentials:
```env
DB_HOST=160.187.80.64
DB_PORT=15345
DB_NAME=bbpstest
DB_USERNAME=sa
DB_PASSWORD=YOUR_PASSWORD_HERE

BBPS_BASE_URL=YOUR_BBPS_URL
ACCESS_CODE=YOUR_ACCESS_CODE
INSTITUTE_ID=YOUR_INSTITUTE_ID
CCA_ENCRYPTION_KEY=YOUR_ENCRYPTION_KEY
```

### Step 2: Install Dependencies (1 minute)

```bash
# Activate virtual environment
source bbpsenv/bin/activate  # Windows: bbpsenv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### Step 3: Run the Application (30 seconds)

```bash
# Start the server
uvicorn app.main_new:app --reload --host 0.0.0.0 --port 8000
```

## ✅ Verify It's Working

Open your browser to:
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

Expected response:
```json
{
  "status": "healthy",
  "service": "BBPS Payment Gateway API"
}
```

## 🔐 Using OAuth2 tokens in Swagger UI

- The project now exposes an OAuth2 token endpoint that Swagger UI can invoke to obtain tokens automatically:
  - Token URL: `/api/v1/auth/token` (OAuth2 password grant)
  - Alternatively, a JSON token endpoint is available at: `/api/v1/auth/client-token`
- To obtain a token using Swagger UI:
  1. Open `/docs`.
  2. Click `Authorize` in the top-right.
  3. Under `OAuth2` (password flow), enter: `username` = your `client_id`, `password` = your `client_password`.
  4. Click `Authorize`. Swagger will request a token and set the `Authorization: Bearer <token>` header for subsequent requests.

You can still request tokens manually by posting JSON with `client_id` and `client_password` to `/api/v1/auth/client-token`.

### Getting a token with curl (form-encoded) and calling secure endpoints

```bash
# Get a token using OAuth2 password grant (form-encoded)
curl -X POST "http://localhost:8000/api/v1/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=your_client_id&password=your_client_password"

# Use the returned token (replace <TOKEN>) to call secure endpoints
curl -H "Authorization: Bearer <TOKEN>" http://localhost:8000/api/v1/auth/secure/profile
```

## 📚 Common Tasks

### Upload Billers from Excel

```bash
curl -X POST "http://localhost:8000/api/v1/admin/upload-billers/" \
  -F "file=@/path/to/billers.xlsx"
```

### Get All Billers

```bash
curl http://localhost:8000/api/v1/billers/
```

### Get Billers by Category

```bash
curl "http://localhost:8000/api/v1/billers/by-category/?category=Electricity"
```

### Get All Banks

```bash
curl http://localhost:8000/api/v1/banks/
```

### Get Bank Branches

```bash
curl -X POST "http://localhost:8000/api/v1/banks/branches" \
  -H "Content-Type: application/json" \
  -d '{"bankName": "State Bank of India"}'
```

## 📖 API Endpoints

### Billers
- `GET /api/v1/billers/` - List all billers
- `POST /api/v1/billers/info` - Get biller by ID
- `POST /api/v1/billers/mdm` - Get biller MDM data
- `GET /api/v1/billers/by-category/` - Filter by category
- `GET /api/v1/billers/categories/` - List categories

### Banks
- `GET /api/v1/banks/` - List all banks
- `POST /api/v1/banks/branches` - Get branches by bank
- `GET /api/v1/banks/search/branches` - Search branches

### Admin
- `POST /api/v1/admin/upload-billers/` - Upload biller data
- `GET /api/v1/admin/health` - Health check
- `GET /api/v1/admin/stats` - Database statistics

## 🔧 Troubleshooting

### Can't connect to database?
Check your `.env` file has the correct database credentials.

### Import errors?
Make sure you're in the project root directory and virtual environment is activated.

### Old endpoints not working?
All endpoints now have `/api/v1` prefix. Update your URLs.

## 📁 Project Structure

```
app/
├── main_new.py          ← Use this (new entry point)
├── routers/             ← API endpoints
├── services/            ← Business logic
├── middleware/          ← Request/response handlers
├── core/                ← Configuration
├── models/              ← Database models
└── schemas/             ← Request/response schemas
```

## 💡 Tips

1. **Always use `main_new.py`** - This is the new, organized entry point
2. **Check logs** - Located in `logs/app.log` and `logs/error.log`
3. **API Docs** - Interactive docs at `/docs` (only in dev mode)
4. **Environment** - Never commit `.env` file to git

## 🎯 What Changed?

| Old | New |
|-----|-----|
| `/billers/` | `/api/v1/billers/` |
| `/get-all-banks` | `/api/v1/banks/` |
| `/get-all-branchs` | `/api/v1/banks/branches` |
| `main.py` | `main_new.py` |

## 📞 Need Help?

- Read: `README.md` for detailed docs
- Read: `REORGANIZATION_SUMMARY.md` for what changed
- Check: `logs/error.log` for errors

---

**Ready to go!** 🎉 Your BBPS microservice is now properly organized.
