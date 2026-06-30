from django.contrib.auth.models import User
from django.db import models

class Question(models.Model):
    text = models.TextField()
    category = models.CharField(max_length=100)

    def __str__(self):
        return self.text


class Interview(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Interview - {self.user.username}"


class Answer(models.Model):
    interview = models.ForeignKey(Interview, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    response = models.TextField()
    score = models.FloatField()

    def __str__(self):
        return f"{self.question.text[:30]}"




    


class InterviewRecording(models.Model):
    interview = models.ForeignKey(Interview, on_delete=models.CASCADE, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    video = models.FileField(upload_to='videos/')
    created_at = models.DateTimeField(auto_now_add=True)