from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

from .models import Question, Interview, Answer, InterviewRecording


# ================= REGISTER =================
def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if not username or not password:
            messages.error(request, "All fields are required")
            return redirect('register')

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        User.objects.create_user(username=username, email=email, password=password)

        messages.success(request, "Registration successful! Please login.")
        return redirect('login')

    return render(request, 'core/register.html')


# ================= LOGIN =================
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid credentials")
            return redirect('login')

    return render(request, 'core/login.html')


# ================= LOGOUT =================
def user_logout(request):
    logout(request)
    return redirect('login')


# ================= HOME =================
@login_required
def home(request):
    return render(request, 'core/home.html')


# ================= START INTERVIEW =================
@login_required
def start_interview(request):
    questions = Question.objects.all()[:5]

    if not questions:
        messages.error(request, "No questions available")
        return redirect('home')

    interview = Interview.objects.create(user=request.user)

    # Save interview ID in session
    request.session['interview_id'] = interview.id

    return render(request, 'core/interview.html', {
        'questions': questions,
        'interview_id': interview.id
    })


# ================= GET QUESTIONS =================
@login_required
def get_questions(request):
    questions = list(Question.objects.values('id', 'text'))
    return JsonResponse(questions, safe=False)


# ================= SAVE ANSWER =================
@csrf_exempt
@login_required
def save_answer(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request method"})

    try:
        data = json.loads(request.body)

        question_id = data.get("question_id")
        user_answer = data.get("answer", "")

        interview_id = request.session.get('interview_id')

        if not interview_id:
            return JsonResponse({"error": "Interview session expired"})

        interview = Interview.objects.get(id=interview_id)
        question = Question.objects.get(id=question_id)

        keywords = get_keywords(question.text)
        score = evaluate_answer(user_answer, keywords)

        Answer.objects.create(
            interview=interview,
            question=question,
            response=user_answer,
            score=score
        )

        return JsonResponse({
            "status": "saved",
            "score": score,
            "feedback": generate_feedback(score)
        })

    except Question.DoesNotExist:
        return JsonResponse({"error": "Question not found"})

    except Interview.DoesNotExist:
        return JsonResponse({"error": "Interview not found"})

    except Exception as e:
        return JsonResponse({"error": str(e)})


# ================= SAVE VIDEO =================
@csrf_exempt
@login_required
def save_video(request):
    if request.method != 'POST':
        return JsonResponse({"error": "Invalid request"})

    try:
        video = request.FILES.get('video')
        interview_id = request.session.get('interview_id')

        if not video:
            return JsonResponse({"error": "No video uploaded"})

        if not interview_id:
            return JsonResponse({"error": "Session expired"})

        interview = Interview.objects.get(id=interview_id)

        InterviewRecording.objects.create(
            interview=interview,
            user=request.user,
            video=video
        )

        return JsonResponse({"message": "Video saved successfully"})

    except Exception as e:
        return JsonResponse({"error": str(e)})


# ================= AI ANALYSIS RESULT =================
@login_required
def interview_result(request, interview_id):
    try:
        interview = Interview.objects.get(id=interview_id, user=request.user)
    except Interview.DoesNotExist:
        messages.error(request, "Interview not found")
        return redirect('home')

    answers = Answer.objects.filter(interview=interview).select_related('question')

    results = [
        {
            'question': a.question.text,
            'response': a.response,
            'score': a.score,
            'feedback': generate_feedback(a.score),
        }
        for a in answers
    ]

    total = len(results)
    overall_score = round(sum(r['score'] for r in results) / total, 2) if total else 0
    overall_feedback = generate_feedback(overall_score)

    strengths = [r['question'] for r in results if r['score'] >= 8]
    improvements = [r['question'] for r in results if r['score'] < 5]

    return render(request, 'core/result.html', {
        'interview': interview,
        'results': results,
        'overall_score': overall_score,
        'overall_feedback': overall_feedback,
        'strengths': strengths,
        'improvements': improvements,
    })


# ================= DASHBOARD =================
@login_required
def dashboard(request):
    interviews = Interview.objects.filter(user=request.user).order_by('-date')
    recordings = InterviewRecording.objects.filter(user=request.user)
    answers = Answer.objects.filter(interview__user=request.user).order_by('interview__date')

    labels = [a.question.text[:20] for a in answers]
    scores = [a.score for a in answers]
    feedback_list = [
        f"{a.question.text[:40]} — {generate_feedback(a.score)} ({a.score}/10)"
        for a in answers
    ]

    return render(request, 'core/dashboard.html', {
        'interviews': interviews,
        'recordings': recordings,
        'labels': json.dumps(labels),
        'scores': json.dumps(scores),
        'feedback_list': feedback_list
    })


# ================= SCORING LOGIC =================
def evaluate_answer(user_answer, keywords):
    if not user_answer:
        return 0

    user_words = user_answer.lower().split()
    match_count = sum(1 for word in keywords if word in user_words)

    return round((match_count / len(keywords)) * 10, 2) if keywords else 0


def get_keywords(question_text):
    keywords_map = {
        "What is Python?": ["python", "programming", "language"],
        "Explain OOP concepts": ["class", "object", "inheritance", "polymorphism"],
        "What is DBMS?": ["database", "data", "management"],
        "Tell me about yourself": ["skills", "experience", "background"],
    }

    return keywords_map.get(question_text, [])


def generate_feedback(score):
    if score < 5:
        return "Needs Improvement"
    elif score < 8:
        return "Good"
    else:
        return "Excellent"
    
@login_required
def submit_answers(request):
    if request.method == "POST":

        interview_id = request.session.get('interview_id')

        if not interview_id:
            return redirect('home')

        try:
            interview = Interview.objects.get(id=interview_id)
        except Interview.DoesNotExist:
            messages.error(request, "Interview not found")
            return redirect('home')

        questions = Question.objects.all()[:5]

        for q in questions:
            answer_text = request.POST.get(f"answer_{q.id}", "")

            score = evaluate_answer(answer_text, get_keywords(q.text))

            Answer.objects.create(
                interview=interview,
                question=q,
                response=answer_text,
                score=score
            )

        return redirect('interview_result', interview_id=interview.id)

    # Non-POST requests just go back to the home page
    return redirect('home')