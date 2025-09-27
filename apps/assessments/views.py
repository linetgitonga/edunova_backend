from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import Quiz, Question, QuizAttempt
from .serializers import QuizSerializer, QuizAttemptSerializer, AnswerSerializer, ResultsSerializer
from django.utils import timezone
from datetime import timedelta
from rest_framework.pagination import PageNumberPagination

class QuizzesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        competency_id = request.query_params.get('competency_id')
        difficulty = request.query_params.get('difficulty')
        adaptive = request.query_params.get('adaptive')
        quizzes = Quiz.objects.all()
        if competency_id:
            quizzes = quizzes.filter(competency_id=competency_id)
        if difficulty:
            quizzes = quizzes.filter(difficulty_level=difficulty)
        if adaptive is not None:
            quizzes = quizzes.filter(is_adaptive=bool(adaptive))
        paginator = PageNumberPagination()
        result_page = paginator.paginate_queryset(quizzes, request)
        serializer = QuizSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)

class StartQuizView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, quiz_id):
        try:
            quiz = Quiz.objects.get(id=quiz_id)
        except Quiz.DoesNotExist:
            return Response({'error': 'Quiz not found'}, status=status.HTTP_404_NOT_FOUND)
        attempt = QuizAttempt.objects.create(user=request.user, quiz=quiz)
        # Get first question
        question = quiz.questions.first()  # Assume questions exist
        attempt_data = {
            'attempt_id': attempt.id,
            'quiz': {'id': quiz.id, 'title': quiz.title},
            'started_at': attempt.started_at,
            'expires_at': attempt.started_at + timedelta(minutes=30),  # Stub
            'current_question': QuestionSerializer(question).data if question else None
        }
        return Response(attempt_data)

class AnswerView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, attempt_id):
        serializer = AnswerSerializer(data=request.data)
        if serializer.is_valid():
            try:
                attempt = QuizAttempt.objects.get(id=attempt_id, user=request.user)
            except QuizAttempt.DoesNotExist:
                return Response({'error': 'Attempt not found'}, status=status.HTTP_404_NOT_FOUND)
            question = Question.objects.get(id=serializer.data['question_id'])
            is_correct = serializer.data['selected_option'] == question.correct_answer
            # Save response
            attempt.responses.append({
                'question_id': question.id,
                'selected': serializer.data['selected_option'],
                'is_correct': is_correct
            })
            attempt.save()
            # Next question stub
            next_question = attempt.quiz.questions.filter(id__gt=question.id).first()
            data = {
                'is_correct': is_correct,
                'explanation': 'Explanation stub' if is_correct else 'Wrong stub',
                'next_question': QuestionSerializer(next_question).data if next_question else None
            }
            if not next_question:
                attempt.completed_at = timezone.now()
                attempt.score = sum(1 for r in attempt.responses if r['is_correct'])
                attempt.save()
            return Response(data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ResultsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, attempt_id):
        try:
            attempt = QuizAttempt.objects.get(id=attempt_id, user=request.user)
        except QuizAttempt.DoesNotExist:
            return Response({'error': 'Attempt not found'}, status=status.HTTP_404_NOT_FOUND)
        if not attempt.completed_at:
            return Response({'error': 'Attempt not completed'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = ResultsSerializer(attempt)
        data = serializer.data
        data['percentage'] = (data['score'] / data['max_score']) * 100 if data['max_score'] else 0
        data['duration_minutes'] = (attempt.completed_at - attempt.started_at).total_seconds() / 60
        data['recommendations'] = []  # Stub AI recommendations
        return Response(data)