import json
import uuid
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate

from .models import UserProfile, AuthToken


# ======================================================
# HELPER: GET USER FROM TOKEN
# ======================================================
def get_user_from_token(request):
    token = request.headers.get("Authorization")

    # If no token sent
    if not token:
        return None

    try:
        auth_token = AuthToken.objects.get(token=token)
        return auth_token.user
    except AuthToken.DoesNotExist:
        return None


# ======================================================
# SIGNUP
# ======================================================
@csrf_exempt
def signup(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST method allowed"})

    data = json.loads(request.body)

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return JsonResponse({"error": "Username and password required"})

    if User.objects.filter(username=username).exists():
        return JsonResponse({"error": "Username already exists"})

    User.objects.create_user(username=username, password=password)

    return JsonResponse({"message": "Signup successful"})


# ======================================================
# LOGIN (TOKEN BASED)
# ======================================================
@csrf_exempt
def login_user(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST method allowed"})

    data = json.loads(request.body)

    username = data.get("username")
    password = data.get("password")

    user = authenticate(username=username, password=password)

    if user is None:
        return JsonResponse({"error": "Invalid credentials"})

    # Create token if not exists
    token, created = AuthToken.objects.get_or_create(
        user=user,
        defaults={"token": str(uuid.uuid4())}
    )

    return JsonResponse({
        "message": "Login successful",
        "token": token.token
    })


# ======================================================
# PROFILE (TOKEN BASED)
# ======================================================
@csrf_exempt
def profile(request):
    user = get_user_from_token(request)

    if not user:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    user_profile, _ = UserProfile.objects.get_or_create(user=user)

    if request.method == "GET":
        return JsonResponse({
            "height_cm": user_profile.height_cm,
            "weight_kg": user_profile.weight_kg,
            "goal": user_profile.goal
        })

    if request.method == "POST":
        data = json.loads(request.body)

        user_profile.height_cm = data.get("height_cm", user_profile.height_cm)
        user_profile.weight_kg = data.get("weight_kg", user_profile.weight_kg)
        user_profile.goal = data.get("goal", user_profile.goal)

        user_profile.save()

        return JsonResponse({"message": "Profile updated successfully"})

    return JsonResponse({"error": "Only GET and POST allowed"})


# ======================================================
# WORKOUT LOGIC
# ======================================================
def generate_workout_plan(goal):

    if goal == "bulk":
        return [
            {"day": "push", "name": "Bench Press", "sets": 4, "reps": 8, "muscle": "Chest"},
            {"day": "push", "name": "Incline Dumbbell Press", "sets": 3, "reps": 10, "muscle": "Upper Chest"},
            {"day": "push", "name": "Overhead Press", "sets": 4, "reps": 8, "muscle": "Shoulders"},
            {"day": "push", "name": "Tricep Pushdowns", "sets": 3, "reps": 12, "muscle": "Triceps"},

            {"day": "pull", "name": "Lat Pulldown", "sets": 4, "reps": 10, "muscle": "Back"},
            {"day": "pull", "name": "Barbell Row", "sets": 4, "reps": 8, "muscle": "Mid Back"},
            {"day": "pull", "name": "Bicep Curls", "sets": 3, "reps": 12, "muscle": "Biceps"},

            {"day": "legs", "name": "Barbell Squats", "sets": 4, "reps": 8, "muscle": "Legs"},
            {"day": "legs", "name": "Romanian Deadlift", "sets": 3, "reps": 10, "muscle": "Hamstrings"},
            {"day": "legs", "name": "Plank", "sets": 3, "reps": "45 sec", "muscle": "Core"},

            {"day": "chest_back", "name": "Pull Ups", "sets": 4, "reps": "Max", "muscle": "Back"},
            {"day": "chest_back", "name": "Cable Fly", "sets": 3, "reps": 12, "muscle": "Chest"},

            {"day": "shoulder_arms", "name": "Lateral Raises", "sets": 4, "reps": 12, "muscle": "Delts"},
            {"day": "shoulder_arms", "name": "Skull Crushers", "sets": 3, "reps": 10, "muscle": "Triceps"}
        ]

    if goal == "cut":
        return [
            {"day": "push", "name": "Push Ups", "sets": 4, "reps": 15, "muscle": "Chest"},
            {"day": "pull", "name": "Pull Ups", "sets": 4, "reps": "Max", "muscle": "Back"},
            {"day": "legs", "name": "Bodyweight Squats", "sets": 4, "reps": 20, "muscle": "Legs"},
            {"day": "shoulder_arms", "name": "Front Raises", "sets": 3, "reps": 15, "muscle": "Shoulders"}
        ]

    if goal == "maintain":
        return [
            {"day": "push", "name": "Dumbbell Press", "sets": 3, "reps": 10, "muscle": "Chest"},
            {"day": "pull", "name": "Seated Row", "sets": 3, "reps": 10, "muscle": "Back"},
            {"day": "legs", "name": "Leg Press", "sets": 3, "reps": 12, "muscle": "Legs"}
        ]

    if goal == "strength":
        return [
            {"day": "push", "name": "Bench Press", "sets": 5, "reps": 5, "muscle": "Chest"},
            {"day": "pull", "name": "Deadlift", "sets": 5, "reps": 5, "muscle": "Back"},
            {"day": "legs", "name": "Back Squat", "sets": 5, "reps": 5, "muscle": "Legs"}
        ]

    return []


# ======================================================
# WORKOUT PLAN API (TOKEN BASED)
# ======================================================
@csrf_exempt
def workout_plan(request):
    user = get_user_from_token(request)

    if not user:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    user_profile, _ = UserProfile.objects.get_or_create(user=user)

    workout = generate_workout_plan(user_profile.goal)

    return JsonResponse({
        "workout_plan": workout
    })


# ======================================================
# LOGOUT
# ======================================================
@csrf_exempt
def logout_user(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"})

    token = request.headers.get("Authorization")

    if token:
        AuthToken.objects.filter(token=token).delete()

    return JsonResponse({"message": "Logout successful"})
