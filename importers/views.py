from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import YAMLImportService


class ImportYAMLView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        if 'file' not in request.FILES:
            return Response({"detail": "file is required"}, status=400)
        file_obj = request.FILES['file']
        result = YAMLImportService.import_stream(file_obj)
        return Response({"detail": "import completed", **result}, status=status.HTTP_201_CREATED)

# Create your views here.
