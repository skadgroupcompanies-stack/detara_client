"""DETARA client presentation backend. NOT production security."""
from pathlib import Path
import os

BASE_DIR=Path(__file__).resolve().parent.parent
DEBUG=os.getenv('DEMO_DEBUG','1')=='1'
SECRET_KEY=os.getenv('DJANGO_SECRET_KEY')
if not SECRET_KEY:
    if not DEBUG:
        raise RuntimeError('DJANGO_SECRET_KEY must be set when DEMO_DEBUG=0')
    SECRET_KEY='demo-only-insecure-do-not-deploy-publicly'
ALLOWED_HOSTS=[host.strip() for host in os.getenv('ALLOWED_HOSTS','127.0.0.1,localhost').split(',') if host.strip()]
INSTALLED_APPS=['django.contrib.contenttypes','django.contrib.staticfiles']
MIDDLEWARE=['demo_api.middleware.DemoCorsMiddleware','django.middleware.common.CommonMiddleware']
ROOT_URLCONF='detara_demo.urls'
TEMPLATES=[]
DATABASE_PATH=Path(os.getenv('DEMO_DB_PATH',str(BASE_DIR.parent/'database'/'demo.sqlite3'))).expanduser()
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':str(DATABASE_PATH)}}
STATIC_URL='static/'
USE_TZ=True
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
