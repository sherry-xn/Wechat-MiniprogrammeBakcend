
from django.contrib import admin
from django.urls import path
from django.urls import path
from rest_framework.routers import SimpleRouter

from .models import DoctorInfo
from .views import BannerView, UploadImageView, DoctorInfoViewSet

router = SimpleRouter()
router.register('banner', BannerView, 'banner')
router.register('face-images', UploadImageView, 'face-images')  # 添加此行
router.register(r'doctors', DoctorInfoViewSet, 'doctor')

from .views import welcome, upload_image
urlpatterns = [
    # http://127.0.0.1:8000/smart/welcome/-->>就能获得图片数据
    path('welcome/', welcome),
    path('upload/image/', upload_image, name='upload_image'),  # 添加此行
]
urlpatterns += router.urls

