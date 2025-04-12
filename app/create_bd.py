import os
import sys
import django

# Добавляем корневую директорию проекта в PYTHONPATH
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

# Настройка Django перед импортом моделей
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hackaton.settings")
django.setup()

# Теперь можно безопасно импортировать модели
from app.models import User, Task, Comment, get_comments
from datetime import datetime

def add_all():
    user = User()
    user.save(using="test")
    task1 = Task(name="Task1", description = "Lorem ipsum dolor sit amet, consectetur adipiscing elit", deadline = datetime.now(), assignee=user)
    task1.save(using="test")
    task2 = Task(name="Task2", description = "sed do eiusmod tempor incididunt ut", deadline = datetime.now(), assignee=user)
    task2.save(using="test")
    task3 = Task(name="Task3", description = "labore et dolore magna aliqua", deadline = datetime.now(), assignee=user)
    task3.save(using="test")
    comm1 = Comment(text = "bla", author = user, task = task1)
    comm1.save(using="test")
    comm2 = Comment(text = "lala", author = user, task = task1)
    comm2.save(using="test")
    comm3 = Comment(text = "hahaha", author = user, task = task3)
    comm3.save(using="test")
    comm4 = Comment(text = "gg", author = user, task = task2)
    comm4.save(using="test")
def main():
    task1 = Task.objects.using("test").get(id = 1)
    s= get_comments(task1)
    for el in s:
        print(el)
if __name__ == "__main__":
    main()