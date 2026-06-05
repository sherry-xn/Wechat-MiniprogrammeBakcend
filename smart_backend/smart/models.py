from django.db import models

### 开启APP广告页模型###
class Welcome(models.Model):
    #upload_to 图片上传后，放到media文件夹下的welcome文件夹下
    #必须安装pillow  pip3 install pillow
    img=models.ImageField(upload_to="welcome",default='/welcome/welcome.jpg')
    order=models.IntegerField()
    #这个字段以后不用传，会自动把上传图片的时间储存到数据库
    created_time=models.DateTimeField(auto_now_add=True)
    is_delete=models.BooleanField(default=False)

    class Meta:
        #在admin中，表名是中文的
        verbose_name_plural = '加载页'


####### models.py--创建表：Banner，Notice#####
# 轮播图表
class Banner(models.Model):
    img = models.ImageField(upload_to='banner', default='banner1.png', verbose_name='图片')
    order = models.IntegerField(verbose_name='顺序')
    create_time = models.DateTimeField(auto_now=True, verbose_name='创建时间')
    is_delete = models.BooleanField(default=False, verbose_name='是否删除')

    class Meta:
        verbose_name_plural = '轮播图'

    def __str__(self):
        return str(self.img)


# 通知表
class Notice(models.Model):
    title = models.CharField(max_length=64, verbose_name='公告标题')
    content = models.TextField(verbose_name='公告内容')
    igm = models.ImageField(upload_to='notice', default='notice.png', verbose_name='公告图片')
    create_time = models.DateTimeField(auto_now=True, verbose_name='创建时间')

    class Meta:
        verbose_name_plural = '公告表'

    def __str__(self):
        return self.title


# 图片上传模型
class UploadImage(models.Model):
    image = models.ImageField(upload_to='uploads/%Y/%m/%d/', verbose_name='上传图片')
    upload_time = models.DateTimeField(auto_now_add=True, verbose_name='上传时间')
    file_name = models.CharField(max_length=255, blank=True, null=True, verbose_name='文件原名')

    class Meta:
        verbose_name_plural = '上传图片管理'

    def __str__(self):
        return self.file_name or str(self.image)

class DoctorInfo(models.Model):
    image = models.ImageField(upload_to='DoctorInfo',verbose_name='医生相片')
    title = models.CharField(max_length=64, verbose_name='医生名称')
    content = models.TextField(verbose_name='医生简介')
    create_time = models.DateTimeField(auto_now=True, verbose_name='创建时间')
    is_delete = models.BooleanField(default=False, verbose_name='是否删除')

    class Meta:
        verbose_name_plural='医生信息管理'

    def __str__(self):
        return self.title or str(self.image)