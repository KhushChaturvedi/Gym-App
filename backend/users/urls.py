from django.urls import path
from .views import signup , login_user , profile , workout_plan,logout_user

urlpatterns = [
    path('signup/', signup),
    path('login/', login_user),
    path('profile/',profile),
    path('workout-plan/',workout_plan),
    path('logout/',logout_user),
]
