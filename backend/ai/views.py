from rest_framework import status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .services import plan_trip


class PlanView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ai"

    def post(self, request):
        query = str(request.data.get("query", "")).strip()
        if not 3 <= len(query) <= 300:
            return Response({"query": ["Describe your trip in a few words (3 to 300 characters)."]}, status=status.HTTP_400_BAD_REQUEST)
        return Response(plan_trip(query, request))

