from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.views import APIView

# Create your views here.


from .models import Welcome
from django.http import JsonResponse

#广告接口，比较low 使用fbv写的， 后期一般不会这么写
def welcome(request):
    # 1查出order最大的一张图片，返回给前端
    res=Welcome.objects.all().order_by('-order').first()
    img='http://127.0.0.1:8000/media/'+str(res.img)
    return JsonResponse({'code':100,'msg': '成功',"result":img})

######## 轮播图接口#########
###### views.py#########
from rest_framework.viewsets import GenericViewSet
from rest_framework.mixins import ListModelMixin
from rest_framework.response import Response
from .models import Banner, Notice, DoctorInfo
from .serializer import BannerSerializer, NoticeSerializer, DoctorInfoSerializer
class BannerView(GenericViewSet, ListModelMixin):
    queryset = Banner.objects.filter(is_delete=False).order_by('order')[:3]
    serializer_class = BannerSerializer

    def list(self, request, *args, **kwargs):
        res = super().list(request, *args, **kwargs)
        # 获取最后一条通知
        notice = Notice.objects.all().order_by('-create_time').first()
        serializer = NoticeSerializer(instance=notice)

        return Response({'code': 100, 'msg': '成功', 'banner': res.data, 'notice': serializer.data})

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from .serializer import UploadImageSerializer
from django.http import JsonResponse
from .models import UploadImage

class UploadImageView(GenericViewSet, ListModelMixin):
    queryset = UploadImage.objects.all().order_by('-upload_time')[:4]  # 获取最新4张图片
    serializer_class = UploadImageSerializer
    permission_classes = [AllowAny]

@api_view(['POST'])
@permission_classes([AllowAny])
def upload_image(request):
    serializer = UploadImageSerializer(data=request.data)
    if serializer.is_valid():
        uploaded_image = serializer.save()
        # 获取完整图片URL
        image_url = request.build_absolute_uri(uploaded_image.image.url)
        return JsonResponse({
            'code': 100,
            'msg': '上传成功',
            'data': {'image_url': image_url}
        })
    return JsonResponse({'code': 400, 'msg': '上传失败', 'errors': serializer.errors})


class DoctorInfoViewSet(viewsets.ModelViewSet):
    queryset = DoctorInfo.objects.filter(is_delete=False)  # 默认不显示已删除的医生
    serializer_class = DoctorInfoSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]  # 认证用户可写，其他只读

    def perform_destroy(self, instance):
        # 重写删除方法，实现逻辑删除
        instance.is_delete = True
        instance.save()