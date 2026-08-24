# ✅ Checklist قبل الرفع

## الملفات المطلوبة
- [x] `Procfile`
- [x] `runtime.txt`
- [x] `render.yaml`
- [x] `.env.production`
- [x] `.gitignore`
- [x] `requirements.txt`
- [x] `auto_setup.py`
- [x] `test_deployment.py`

## الحسابات
- [ ] حساب GitHub
- [ ] حساب Render

## خطوات الرفع

### 1. GitHub
- [ ] إنشاء Repository
- [ ] رفع جميع الملفات

### 2. Render
- [ ] إنشاء Web Service
- [ ] ربط Repository
- [ ] انتظار البناء

### 3. Database
- [ ] إنشاء PostgreSQL
- [ ] نسخ DATABASE_URL
- [ ] إضافته في Environment

### 4. Environment Variables
- [ ] DATABASE_URL
- [ ] BASE_URL
- [ ] CORS_ORIGINS

### 5. إعداد قاعدة البيانات
- [ ] فتح Render Shell
- [ ] تشغيل: `python auto_setup.py`

### 6. الاختبار
- [ ] Health Check
- [ ] API Docs
- [ ] Login

## بيانات الدخول
```
Email: admin@b2b-pipeline.com
Password: Admin@123!
```