"""Local-only DETARA client presentation backend. NOT production security."""
from pathlib import Path
import os
BASE_DIR=Path(__file__).resolve().parent.parent
SECRET_KEY=os.getenv('DJANGO_SECRET_KEY','demo-only-insecure-do-not-deploy-publicly')
DEBUG=os.getenv('DEMO_DEBUG','1')=='1'
ALLOWED_HOSTS=['127.0.0.1','localhost']
INSTALLED_APPS=['django.contrib.contenttypes','django.contrib.staticfiles']
MIDDLEWARE=['demo_api.middleware.DemoCorsMiddleware','django.middleware.common.CommonMiddleware']
ROOT_URLCONF='detara_demo.urls'
TEMPLATES=[]
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':str(BASE_DIR.parent/'database'/'demo.sqlite3')}}
STATIC_URL='static/'
USE_TZ=True
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
