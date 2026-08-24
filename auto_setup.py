#!/usr/bin/env python3
"""إعداد تلقائي لقاعدة البيانات عند أول تشغيل"""

import os
import sys

def setup_database():
    """إعداد قاعدة البيانات"""
    print("=" * 70)
    print("🔧 إعداد قاعدة البيانات")
    print("=" * 70)
    
    try:
        from app.database.base import Base
        from app.database.session import engine, SessionLocal
        from app.models import *
        
        print("📦 إنشاء الجداول...")
        Base.metadata.create_all(bind=engine)
        print("✅ تم إنشاء الجداول")
        
        from app.models.user import User
        db = SessionLocal()
        
        try:
            user_count = db.query(User).count()
            
            if user_count == 0:
                print()
                print("🌱 قاعدة البيانات فارغة، جاري إضافة البيانات...")
                from scripts.seed import main as seed_main
                seed_main()
                print("✅ تم إضافة البيانات")
            else:
                print(f"✅ قاعدة البيانات تحتوي على {user_count} مستخدم")
        finally:
            db.close()
        
        print()
        print("=" * 70)
        print("✅ اكتمل الإعداد!")
        print("=" * 70)
        
    except Exception as e:
        print(f"❌ خطأ: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    setup_database()