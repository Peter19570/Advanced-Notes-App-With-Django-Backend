from celery import shared_task
from .models import User
import time


@shared_task
def send_email(user_id):
    user = User.objects.get(id=user_id)
    print(f"Welcome {user.username}...")
    print(f"You have successfully signed up to Advanced Notes App!")
