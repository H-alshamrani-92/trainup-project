# Deploy Train Up Backend to Render — Complete Guide

This guide covers deploying your Django REST API (`trainup_db_apis`) to **Render** with a MySQL database.

---

## Prerequisites

1. **GitHub account** - Render deploys from GitHub repos.
2. **Render account** - Free tier available at [render.com](https://render.com).
3. **MySQL database** - Render's MySQL or external provider (e.g., PlanetScale).
4. **Project ready** - All files committed and pushed to GitHub.

---

## Step 1: Prepare Local Project for Deployment

### 1.1) Ensure all required files exist

Check your project root has:

- ✅ `Procfile` (tells Render how to run your app)
- ✅ `runtime.txt` (specifies Python version)
- ✅ `requirements.txt` (with gunicorn, whitenoise, etc.)
- ✅ `build.sh` (build script for Render)
- ✅ `.gitignore` (exclude venv, __pycache__, etc.)
- ✅ `trainup_config/settings_production.py` (production settings)

All files are included in this project.

### 1.2) Update settings.py to use environment variables

Edit `trainup_config/settings.py` and at the **bottom**, add:

```python
# Load environment variables if available
import os
if os.environ.get('RENDER'):
    from .settings_production import *
```

This makes Django use production settings when deployed to Render.

### 1.3) Ensure manage.py points to correct settings in production

Your `manage.py` should have:

```python
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'trainup_config.settings')
```

This is fine—Render will override via environment variable.

### 1.4) Run local tests

```powershell
python manage.py check
python manage.py runserver
```

**Test one API endpoint locally:**

```bash
POST http://127.0.0.1:8000/api/accounts/register/
```

With body:

```json
{
  "username": "testuser",
  "email": "test@test.com",
  "password": "Pass@12345",
  "role": "TRAINEE",
  "phone": "01000000000"
}
```

Expected: `201 Created` response.

---

## Step 2: Push Project to GitHub

### 2.1) Initialize git (if not already done)

```powershell
cd g:\Work\FutureTech\Training Up\Backend\Django\trainup_db_apis
git init
git add .
git commit -m "Initial commit: Train Up API ready for deployment"
```

### 2.2) Create GitHub repo

1. Go to [github.com](https://github.com) → **New Repository**
2. Name: `trainup-db-apis`
3. Description: `Train Up Django REST API with JWT`
4. Make it **Public** (Render free tier works with public repos)
5. Click **Create Repository**

### 2.3) Push to GitHub

```powershell
git remote add origin https://github.com/YOUR_USERNAME/trainup-db-apis.git
git branch -M main
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

---

## Step 3: Set Up MySQL Database (Render or External)

**Option A: Use Render MySQL (Recommended for simplicity)**

1. Go to [render.com](https://render.com) Dashboard
2. Click **New** → **MySQL**
3. Fill in:
   - **Name:** `trainup-db`
   - **Database:** `trainup_db`
   - **Username:** `root`
   - **Password:** (generate strong one) — save it!
   - **Region:** (closest to you)
4. Click **Create Database**
5. **Save connection details** (host, port, username, password)

**Option B: Use PlanetScale (Free MySQL)**

1. Go to [planetscale.com](https://planetscale.com) → Sign up
2. Create new database: `trainup-db`
3. Go to **Connections** → copy connection string
4. Extract: `host`, `user`, `password`, `database`

---

## Step 4: Create Web Service on Render

### 4.1) Link GitHub to Render

1. Go to [render.com](https://render.com) Dashboard
2. Click **New** → **Web Service**
3. Click **Connect Repository**
4. Select `trainup-db-apis` repo
5. Click **Connect**

### 4.2) Configure Web Service

Fill in the form:

| Field | Value |
|-------|-------|
| **Name** | `trainup-api` |
| **Environment** | `Python 3` |
| **Region** | (your closest) |
| **Branch** | `main` |
| **Build Command** | `bash build.sh` |
| **Start Command** | `gunicorn trainup_config.wsgi:application` |
| **Plan** | Free |

### 4.3) Add Environment Variables

Click **Advanced** → **Add Environment Variable** and add:

| Key | Value |
|-----|-------|
| `DJANGO_SETTINGS_MODULE` | `trainup_config.settings` |
| `SECRET_KEY` | (generate at [djecrety.ir](https://djecrety.ir)) |
| `DEBUG` | `False` |
| `RENDER` | `True` |
| `ALLOWED_HOSTS` | `yourapp.onrender.com,*.onrender.com` |
| `DB_ENGINE` | `django.db.backends.mysql` |
| `DB_NAME` | `trainup_db` |
| `DB_USER` | `root` |
| `DB_PASSWORD` | (your MySQL password) |
| `DB_HOST` | (your MySQL host from Step 3) |
| `DB_PORT` | `3306` |
| `CORS_ALLOWED_ORIGINS` | `https://yourapp.onrender.com,http://localhost:3000` |

### 4.4) Deploy

Click **Create Web Service** → Watch logs as Render builds & deploys.

Deployment takes 2–5 minutes. Once done, you'll see:

```
✓ Deployed at: https://trainup-api.onrender.com
```

---

## Step 5: Initialize Database

### 5.1) Verify build succeeded

Go to your app URL: `https://trainup-api.onrender.com/`

Expected: `404` (or Django error page) = app is running.

### 5.2) Run migrations (if not auto-run)

Click **Shell** in Render dashboard:

```bash
python manage.py migrate
python manage.py createsuperuser
```

Or access shell via SSH from Render dashboard.

---

## Step 6: Test Deployed APIs

### 6.1) Register endpoint

**POST** `https://trainup-api.onrender.com/api/accounts/register/`

Body:

```json
{
  "username": "ziad",
  "email": "ziad@test.com",
  "password": "Pass@12345",
  "role": "TRAINEE",
  "phone": "01000000000"
}
```

Expected response:

```json
{
  "msg": "Success"
}
```

Status: `201 Created`

### 6.2) Login endpoint

**POST** `https://trainup-api.onrender.com/api/accounts/login/`

Body:

```json
{
  "username": "ziad",
  "password": "Pass@12345"
}
```

Expected response:

```json
{
  "user": {
    "id": 1,
    "username": "ziad",
    "email": "ziad@test.com",
    "role": "TRAINEE",
    "phone": "01000000000"
  },
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

Status: `200 OK`

---

## Step 7: Troubleshoot Common Errors

### Error: `ModuleNotFoundError: No module named 'django'`

**Fix:** Check `requirements.txt` has all packages. Trigger rebuild:

```bash
git commit --allow-empty -m "Rebuild"
git push
```

### Error: `django.core.exceptions.ImproperlyConfigured`

**Fix:** Ensure all environment variables are set in Render dashboard.

### Error: `Could not connect to database`

**Fix:**
1. Verify `DB_HOST`, `DB_USER`, `DB_PASSWORD` are correct.
2. Check MySQL service is running on Render.
3. Whitelist Render IPs in MySQL firewall (if using external DB).

### Error: `Static files not found (CSS, JS 404s)`

**Fix:** Already handled by `whitenoise` middleware. Ensure `STATIC_ROOT` is set.

### Error: `CSRF token missing`

**Fix:** Add to `settings_production.py`:

```python
CSRF_TRUSTED_ORIGINS = ['https://yourapp.onrender.com']
```

---

## Step 8: Access Admin Panel

1. Go to `https://trainup-api.onrender.com/admin/`
2. Login with superuser (created in Step 5.2)
3. View/manage users, roles, and data

---

## Step 9: Set Up GitHub Automatic Deployment

Every time you push to `main`, Render auto-deploys.

To deploy new changes:

```powershell
git add .
git commit -m "Update API endpoints"
git push origin main
```

Render will automatically rebuild and redeploy.

---

## Useful Render Commands (via Shell)

```bash
# View logs
tail -f /var/log/your_app.log

# Check Django health
python manage.py check

# Run management commands
python manage.py createsuperuser
python manage.py migrate --fake-initial

# Collect static files
python manage.py collectstatic --noinput
```

---

## Final Checklist

- [ ] GitHub repo created and code pushed
- [ ] MySQL database created (Render or PlanetScale)
- [ ] Web Service created on Render
- [ ] All environment variables set
- [ ] Build succeeded (check logs)
- [ ] Database migrations ran
- [ ] Register endpoint returns `201 Created`
- [ ] Login endpoint returns `access` + `refresh` tokens
- [ ] Admin panel accessible at `/admin/`

---

## Production URLs

Once deployed, your API is live at:

| Endpoint | URL |
|----------|-----|
| **Register** | `https://trainup-api.onrender.com/api/accounts/register/` |
| **Login** | `https://trainup-api.onrender.com/api/accounts/login/` |
| **Admin** | `https://trainup-api.onrender.com/admin/` |

Replace `trainup-api` with your actual Render service name.

---

## API Test (cURL)

Register:

```bash
curl -X POST https://trainup-api.onrender.com/api/accounts/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"ziad","email":"ziad@test.com","password":"Pass@12345","role":"TRAINEE","phone":"01000000000"}'
```

Login:

```bash
curl -X POST https://trainup-api.onrender.com/api/accounts/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"ziad","password":"Pass@12345"}'
```

---

## Support

- **Render Docs:** https://render.com/docs
- **Django Docs:** https://docs.djangoproject.com
- **DRF Docs:** https://www.django-rest-framework.org/
- **Troubleshooting:** Check Render **Logs** tab for error details

Good luck! 🚀
