# Django REST API (JWT + Custom User) — From Scratch Study Guide

This guide matches your current project style in `trainup_db_apis`.

## 1) Create project folder

```powershell
mkdir trainup_db_apis
cd trainup_db_apis
```

## 2) Create and activate virtual environment (Windows)

```powershell
py -3.13 -m venv venv
& .\venv\Scripts\Activate.ps1
```

If PowerShell blocks scripts:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
& .\venv\Scripts\Activate.ps1
```

## 3) Install packages

```powershell
python -m pip install --upgrade pip
pip install Django djangorestframework djangorestframework-simplejwt django-cors-headers mysqlclient PyMySQL
```

## 4) Start Django project + app

```powershell
django-admin startproject trainup_config .
python manage.py startapp accounts
```

## 5) Configure `trainup_config/settings.py`

### A) `INSTALLED_APPS`
Add:
- `rest_framework`
- `rest_framework_simplejwt`
- `corsheaders`
- `accounts`

### B) Database (MySQL)
Use:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'trainup_db',
        'USER': 'root',
        'PASSWORD': '123456789',
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}
```

### C) DRF auth + custom user

```python
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    )
}

AUTH_USER_MODEL = 'accounts.User'
```

> Important for Django 6 + MySQL: do **not** use `pymysql.install_as_MySQLdb()` if `mysqlclient` is installed.

## 6) Create custom user model

File: `accounts/models.py`

```python
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('COACH', 'Coach'),
        ('TRAINEE', 'Trainee'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='TRAINEE')
    phone = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.role})"
```

## 7) Create serializers

File: `accounts/serializers.py`

```python
from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'role', 'phone')

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'role', 'phone')

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
```

## 8) Create register + login views (JWT)

File: `accounts/views.py`

```python
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .serializers import RegisterSerializer, UserSerializer

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"msg": "Success"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user:
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            })
        return Response({"error": "Invalid Data"}, status=status.HTTP_401_UNAUTHORIZED)
```

## 9) Wire app URLs

File: `accounts/urls.py`

```python
from django.urls import path
from .views import RegisterView, LoginView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
]
```

File: `trainup_config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/accounts/', include('accounts.urls')),
]
```

## 10) Make migrations + migrate

```powershell
python manage.py makemigrations accounts
python manage.py migrate
```

## 11) Create superuser + run server

```powershell
python manage.py createsuperuser
python manage.py runserver
```

Server URL:
- `http://127.0.0.1:8000/`

## 12) Test endpoints (Postman / Thunder Client)

### Register
- `POST http://127.0.0.1:8000/api/accounts/register/`
- Body (JSON):

```json
{
  "username": "ziad",
  "email": "ziad@test.com",
  "password": "Pass@12345",
  "role": "TRAINEE",
  "phone": "01000000000"
}
```

### Login
- `POST http://127.0.0.1:8000/api/accounts/login/`
- Body (JSON):

```json
{
  "username": "ziad",
  "password": "Pass@12345"
}
```

Expected response includes:
- `access`
- `refresh`
- `user`

## 13) Common errors and fixes

1. **`No module named django`**
   - Activate venv first, or run with full interpreter path.

2. **PowerShell path issue** (quoted EXE then arguments)
   - Use call operator:
   ```powershell
   & "G:/.../venv/Scripts/python.exe" manage.py runserver
   ```

3. **`mysqlclient 2.2.1 or newer is required; you have 1.4.6`**
   - Remove `pymysql.install_as_MySQLdb()` from settings.
   - Keep `mysqlclient>=2.2.1` installed.

4. **`Dependency on app with no migrations: accounts`**
   - Run:
   ```powershell
   python manage.py makemigrations accounts
   python manage.py migrate
   ```

## 14) Recreate environment on another machine

```powershell
git clone <your-repo-url>
cd trainup_db_apis
py -3.13 -m venv venv
& .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

---

# النسخة العربية الكاملة (من الصفر)

هذا القسم مطابق للمشروع الحالي ويضيف كل الخطوات المطلوبة لتوليد API كامل لمشروع Train Up.

## 1) تجهيز المشروع من البداية

```powershell
mkdir trainup_db_apis
cd trainup_db_apis
py -3.13 -m venv venv
& .\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install Django djangorestframework djangorestframework-simplejwt django-cors-headers mysqlclient PyMySQL
django-admin startproject trainup_config .
python manage.py startapp accounts
```

## 2) ملف الإعدادات `trainup_config/settings.py`

- احذفي أي أسطر تخص `pymysql.install_as_MySQLdb()`.
- تأكدي من الأقسام التالية:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'accounts',
]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'trainup_db',
        'USER': 'root',
        'PASSWORD': 'your_password',
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    )
}

AUTH_USER_MODEL = 'accounts.User'
```

## 3) موديل المستخدم `accounts/models.py`

```python
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('COACH', 'Coach'),
        ('TRAINEE', 'Trainee'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='TRAINEE')
    phone = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.role})"
```

## 4) إعدادات لوحة التحكم `accounts/admin.py`

```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ['username', 'email', 'role', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        ('Extra Info', {'fields': ('role', 'phone')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Extra Info', {'fields': ('role', 'phone')}),
    )

admin.site.register(User, CustomUserAdmin)
```

## 5) الـ Serializers

ملف `accounts/serializers.py`:

```python
from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'role', 'phone')

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'role', 'phone')

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
```

## 6) الـ Views (Register/Login JWT)

ملف `accounts/views.py`:

```python
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .serializers import RegisterSerializer, UserSerializer

class RegisterView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"msg": "Success"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user:
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            })
        return Response({"error": "Invalid Data"}, status=status.HTTP_401_UNAUTHORIZED)
```

## 7) روابط الـ APIs

ملف `accounts/urls.py`:

```python
from django.urls import path
from .views import RegisterView, LoginView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
]
```

ملف `trainup_config/urls.py`:

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/accounts/', include('accounts.urls')),
]
```

## 8) أوامر التشغيل (بالترتيب)

```powershell
python manage.py makemigrations accounts
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## 9) اختبار APIs

- Register
  - `POST http://127.0.0.1:8000/api/accounts/register/`
- Login
  - `POST http://127.0.0.1:8000/api/accounts/login/`

### مثال Register Body

```json
{
  "username": "ziad",
  "email": "ziad@test.com",
  "password": "Pass@12345",
  "role": "TRAINEE",
  "phone": "01000000000"
}
```

### مثال Login Body

```json
{
  "username": "ziad",
  "password": "Pass@12345"
}
```

## 10) مشاكل شائعة وحلولها

1. `No module named django`
   - فعّلي `venv` أولًا أو شغّلي Python من المسار الكامل للبيئة.

2. خطأ PowerShell مع المسار بين علامات تنصيص
   - استخدمي:
   ```powershell
   & "G:/.../venv/Scripts/python.exe" manage.py runserver
   ```

3. `mysqlclient 2.2.1 or newer is required; you have 1.4.6`
   - احذفي `pymysql.install_as_MySQLdb()` من الإعدادات.

4. `Dependency on app with no migrations: accounts`
   - شغّلي:
   ```powershell
   python manage.py makemigrations accounts
   python manage.py migrate
   ```
