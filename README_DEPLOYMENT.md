# 🚀 دليل النشر على Render

## المتطلبات
- ✅ حساب GitHub
- ✅ حساب Render (مجاني)

## الخطوات

### 1. رفع المشروع على GitHub
1. اذهب إلى github.com
2. أنشئ Repository جديد باسم `b2b-pipeline`
3. اضغط 'uploading an existing file'
4. اسحب مجلد المشروع كاملاً
5. اضغط 'Commit changes'

### 2. النشر على Render
1. اذهب إلى https://render.com
2. اضغط 'Sign up with GitHub'
3. اضغط 'New +' ← 'Web Service'
4. اختر `b2b-pipeline`
5. اضغط 'Create Web Service'
6. انتظر 5-10 دقائق

### 3. إضافة Database
1. اضغط 'New +' ← 'PostgreSQL'
2. اختر 'Free' plan
3. اسم: `b2b-pipeline-db`
4. انسخ `DATABASE_URL`

### 4. ربط Database
1. Web Service ← 'Environment'
2. أضف `DATABASE_URL`
3. أضف `BASE_URL`
4. اضغط 'Save Changes'

### 5. إعداد قاعدة البيانات
1. Web Service ← 'Shell'
2. شغّل: `python auto_setup.py`

### 6. اختبار التطبيق
- Health: `https://your-app.onrender.com/health`
- Docs: `https://your-app.onrender.com/docs`
- Login: POST `/api/v1/auth/login`

## بيانات الدخول
```
Email: admin@b2b-pipeline.com
Password: Admin@123!
```

## الحدود المجانية
- ✅ 750 ساعة/شهر
- ✅ PostgreSQL: 256 MB
- ✅ 100 GB bandwidth

## حل Cold Start
استخدم UptimeRobot لإرسال ping كل 5 دقائق