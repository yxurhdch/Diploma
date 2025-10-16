from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APITestCase
from rest_framework import status


User = get_user_model()


class ImportYAMLViewTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(username='admin', password='p', email='a@a.a')
        self.client.force_authenticate(self.admin)

    def test_import_requires_file(self):
        url = reverse('import-yaml')
        r = self.client.post(url)
        self.assertEqual(r.status_code, 400)

    def test_import_with_file(self):
        url = reverse('import-yaml')
        content = b"shops: []\nproducts: []\n"
        upload = SimpleUploadedFile('data.yaml', content, content_type='application/x-yaml')
        r = self.client.post(url, {'file': upload})
        self.assertIn(r.status_code, (status.HTTP_201_CREATED, status.HTTP_200_OK))
from django.test import TestCase

# Create your tests here.
