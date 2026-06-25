from drf_spectacular.utils import extend_schema
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView


class RootAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        auth=[],
        responses={
            200: {
                "type": "object",
                "properties": {
                    "message": {"type": "string"},
                    "status": {"type": "string"},
                    "docs": {"type": "string"},
                },
            }
        },
    )
    def get(self, request):
        return Response(
            {
                "message": "Rivyou Product Search API is running",
                "status": "healthy",
                "docs": "/api/docs/",
            }
        )
