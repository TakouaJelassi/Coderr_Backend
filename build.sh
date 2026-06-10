#!/bin/sh
set -e

python -m pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate

python manage.py shell <<EOF
import os
from django.contrib.auth import get_user_model

User = get_user_model()
username = os.environ.get('DJANGO_SUPERUSER_USERNAME', 'admin')
email = os.environ.get('DJANGO_SUPERUSER_EMAIL', 'admin@example.com')
password = os.environ.get('DJANGO_SUPERUSER_PASSWORD', 'adminpassword')

if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username=username, email=email, password=password)
    print("Superuser created")
else:
    print("Superuser already exists")

if not User.objects.filter(username="andrey").exists():
    user = User.objects.create_user(username="andrey", password="asdasd")
    user.profile.type = "customer"
    user.profile.save()
    print("Guest 'andrey' created")
if not User.objects.filter(username="kevin").exists():
    user = User.objects.create_user(username="kevin", password="asdasd24")
    user.profile.type = "business"
    user.profile.save()
    print("Guest 'kevin' created")
EOF
