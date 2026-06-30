from django.db import migrations


def seed_questions(apps, schema_editor):
    Question = apps.get_model('core', 'Question')
    questions = [
        ("What is Python?", "Technical"),
        ("Explain OOP concepts", "Technical"),
        ("What is DBMS?", "Technical"),
        ("Tell me about yourself", "General"),
    ]
    for text, category in questions:
        Question.objects.get_or_create(text=text, defaults={"category": category})


def remove_questions(apps, schema_editor):
    Question = apps.get_model('core', 'Question')
    Question.objects.filter(text__in=[
        "What is Python?",
        "Explain OOP concepts",
        "What is DBMS?",
        "Tell me about yourself",
    ]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_interviewrecording_interview'),
    ]

    operations = [
        migrations.RunPython(seed_questions, remove_questions),
    ]
