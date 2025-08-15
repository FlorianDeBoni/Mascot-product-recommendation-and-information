"""
URL configuration for backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.middleware.csrf import get_token
from shared.openai_utils import load_structures, load_prompt

def set_csrf(request):
    """
    Set the CSRF token in the response headers.
    """
    response = JsonResponse({"csrfToken": get_token(request)})
    response["X-CSRFToken"] = get_token(request)
    return response

def fetch_structures(request):
    try:
        data = request.GET
        tool = data.get("tool")
        sub_tool = data.get("sub_tool")
        structures = load_structures()
        res = structures[tool][sub_tool]
        return JsonResponse({"structure":res}, status=200)
    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)

def fetch_prompt(request):
    try:
        data = request.GET
        dir = data.get("dir")
        name = data.get("prompt_name")
        answer_request_prompt = load_prompt(dir, name)
        return JsonResponse({"prompt": answer_request_prompt}, status=200)
    except Exception as e:
        print("Error:",e)
        return JsonResponse({}, status=500)

urlpatterns = [
    path('csrf', set_csrf),
    path('fetch_structures', fetch_structures),
    path('fetch_prompt', fetch_prompt),
    path('admin/', admin.site.urls),
    path('information/', include('information.urls')),
    path('recommendation/', include('recommendation.urls')),
]
