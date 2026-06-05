from rest_framework import serializers
from .models import Banner, Notice, UploadImage, DoctorInfo


class BannerSerializer(serializers.ModelSerializer):
    class Meta:
        model=Banner
        fields='__all__'
class NoticeSerializer(serializers.ModelSerializer):
    class Meta:
        model=Notice
        fields='__all__'


class UploadImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = UploadImage
        fields = ['id', 'image', 'image_url', 'upload_time', 'file_name']
        read_only_fields = ['id', 'upload_time', 'image_url']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and hasattr(obj.image, 'url') and request:
            return request.build_absolute_uri(obj.image.url)
        return None

    def create(self, validated_data):
        validated_data['file_name'] = validated_data['image'].name
        return super().create(validated_data)


from rest_framework import serializers
from .models import DoctorInfo


class DoctorInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = DoctorInfo
        fields = '__all__'  # 包含所有字段
        # 或者可以明确指定字段：
        # fields = ['id', 'image', 'title', 'content', 'create_time', 'is_delete']
        read_only_fields = ['create_time']  # 创建时间自动设置，不可修改

    # 如果需要自定义图片字段的处理，可以添加如下方法
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        # 如果需要返回完整的图片URL，可以在这里处理
        if instance.image:
            representation['image'] = instance.image.url
        return representation