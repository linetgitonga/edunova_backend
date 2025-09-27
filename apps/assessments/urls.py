from django.urls import path
from .views import QuizzesView, StartQuizView, AnswerView, ResultsView

urlpatterns = [
    path('quizzes/', QuizzesView.as_view(), name='quizzes'),
    path('quizzes/<int:quiz_id>/start/', StartQuizView.as_view(), name='start_quiz'),
    path('attempts/<int:attempt_id>/answer/', AnswerView.as_view(), name='answer'),
    path('attempts/<int:attempt_id>/results/', ResultsView.as_view(), name='results'),
]