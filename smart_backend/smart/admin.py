from django.contrib import admin

# Register your models here.
from .models import Welcome, Banner, Notice, UploadImage, DoctorInfo  # 添加UploadImage导入
admin.site.register(Welcome)
admin.site.register(Banner)
admin.site.register(Notice)
admin.site.register(UploadImage)  # 注册图片上传模型
admin.site.register(DoctorInfo)