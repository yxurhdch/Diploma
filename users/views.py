from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.throttling import UserRateThrottle


class ThrottledPingView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [UserRateThrottle]

    def get(self, request):
        return Response({"pong": True})


class ForceErrorView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        raise RuntimeError("Intentional error for Sentry/Rollbar demo")

# Create your views here.
