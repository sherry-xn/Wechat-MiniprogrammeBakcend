from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework.validators import UniqueValidator
from django.contrib.auth.password_validation import validate_password

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """用户详情序列化器"""

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name',
                  'last_name', 'is_active', 'date_joined']
        read_only_fields = ['id', 'is_active', 'date_joined']


class UserRegisterSerializer(serializers.ModelSerializer):
    """用户注册序列化器"""
    email = serializers.EmailField(
        required=True,
        validators=[UniqueValidator(queryset=User.objects.all())]
    )
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password2 = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = ['username', 'password', 'password2', 'email', 'first_name', 'last_name']
        extra_kwargs = {
            'first_name': {'required': False},
            'last_name': {'required': False}
        }

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "两次密码不一致"})
        return attrs

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )

        # 可选字段处理
        if 'first_name' in validated_data:
            user.first_name = validated_data['first_name']
        if 'last_name' in validated_data:
            user.last_name = validated_data['last_name']

        user.save()
        return user


class ChangePasswordSerializer(serializers.Serializer):
    """修改密码序列化器"""
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(
        required=True,
        validators=[validate_password]
    )


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    """用户资料更新序列化器"""

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']


from rest_framework import serializers
from .models import UserPointsAccount, PointsTransaction


class UserPointsAccountSerializer(serializers.ModelSerializer):
    """用户积分账户序列化器"""
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = UserPointsAccount
        fields = ['id', 'username', 'balance', 'total_earned', 'total_used', 'updated_at']
        read_only_fields = ['id', 'total_earned', 'total_used', 'updated_at']


class PointsTransactionSerializer(serializers.ModelSerializer):
    """积分流水记录序列化器"""
    transaction_type_display = serializers.CharField(
        source='get_transaction_type_display',
        read_only=True
    )

    class Meta:
        model = PointsTransaction
        fields = ['id', 'amount', 'transaction_type', 'transaction_type_display',
                  'remaining_balance', 'description', 'created_at']
        read_only_fields = fields  # 所有字段只读


from rest_framework import serializers
from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    """商品基础序列化器"""
    category_display = serializers.CharField(
        source='get_category_display',
        read_only=True,
        help_text="商品类型显示值"
    )

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'description', 'category', 'category_display',
            'points_cost', 'stock', 'image', 'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
        extra_kwargs = {
            'image': {'required': False}  # 图片非必填
        }


class ProductCreateSerializer(serializers.ModelSerializer):
    """商品创建序列化器（带图片处理）"""

    class Meta:
        model = Product
        fields = [
            'name', 'description', 'category',
            'points_cost', 'stock', 'image', 'is_active'
        ]


class ProductListSerializer(serializers.ModelSerializer):
    """商品列表序列化器（精简字段）"""
    category_display = serializers.CharField(
        source='get_category_display',
        read_only=True
    )

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'category_display',
            'points_cost', 'image', 'is_active'
        ]


from rest_framework import serializers
from .models import Product, ProductExchange


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'


class ProductExchangeSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    user_name = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = ProductExchange
        fields = '__all__'