from django.urls import path
from . import views

urlpatterns = [

    # ---------- AUTH ----------
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # ---------- HOME ----------
    path('', views.home, name='home'),

    # ---------- INTERVIEW ----------
    path('start-interview/', views.start_interview, name='start_interview'),
    path('get-questions/', views.get_questions, name='get_questions'),

    # ---------- SAVE DATA ----------
    path('save-answer/', views.save_answer, name='save_answer'),
    path('save-video/', views.save_video, name='save_video'),

    # ---------- FORM SUBMIT ----------
    path('submit/', views.submit_answers, name='submit_answers'),

    # ---------- AI ANALYSIS RESULT ----------
    path('result/<int:interview_id>/', views.interview_result, name='interview_result'),

    # ---------- DASHBOARD ----------
    path('dashboard/', views.dashboard, name='dashboard'),
]