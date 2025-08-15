from django.urls import path
from .views import extractIDS, identifyRecommendation, checkIDFormat, getProductFromID, getHistory, answer_question, answer_recommendation_request, add_to_sheet, generic_answer_misuse, answer_web, answer_web_generic


urlpatterns = [
    path("extractID", extractIDS),
    path("identifyRecommendation", identifyRecommendation),
    path("checkFormat", checkIDFormat),
    path("getProduct", getProductFromID),
    path("getHistory", getHistory),
    path("generateAnswer", answer_question),
    path("recommendation", answer_recommendation_request),
    path("sheet", add_to_sheet),
    path("genericAnswerMisuse", generic_answer_misuse),
    path("answerWeb", answer_web),
    path("answerWebGeneric", answer_web_generic),
]
