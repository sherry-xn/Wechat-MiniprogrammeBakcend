from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    扩展Django默认用户模型
    继承字段：username, password, email, first_name, last_name, is_active等
    """
    groups = None
    user_permissions = None
    # 基础信息扩展
    GENDER_CHOICES = (
        ('M', '男'),
        ('F', '女'),
        ('O', '其他'),
    )

    mobile = models.CharField(
        max_length=20,
        unique=True,
        blank=True,
        null=True,
        verbose_name="手机号"
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        verbose_name="头像"
    )
    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        blank=True,
        verbose_name="性别"
    )
    birth_date = models.DateField(
        blank=True,
        null=True,
        verbose_name="出生日期"
    )


    # 时间戳
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="创建时间"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="更新时间"
    )
    wechat_openid = models.CharField(
        max_length=128,
        blank=True,
        null=True,
        verbose_name="微信OpenID"
    )

    class Meta:
        verbose_name = "用户"
        verbose_name_plural = verbose_name
        ordering = ['-date_joined']
        indexes = [
            models.Index(fields=['username']),
            models.Index(fields=['email']),
            models.Index(fields=['mobile']),
        ]

    def __str__(self):
        return f"{self.username}({self.get_full_name()})"


#积分模块
class UserPointsAccount(models.Model):
    """ 用户积分账户（与User 1对1关系） """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='points_account'
    )
    balance = models.PositiveIntegerField(default=0, verbose_name="当前余额")
    total_earned = models.PositiveIntegerField(default=0, verbose_name="累计获得")
    total_used = models.PositiveIntegerField(default=0, verbose_name="累计消耗")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = '积分账户'


class PointsTransaction(models.Model):
    """ 积分流水记录（与User 1对多关系） """
    TRANSACTION_TYPES = (
        ('SIGN_IN', '签到奖励'),
        ('EXCHANGE', '商品兑换'),
        ('ADMIN', '管理员调整'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='points_transactions')
    amount = models.IntegerField(verbose_name="变动值")
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    remaining_balance = models.IntegerField(verbose_name="变动后余额",blank=True)
    description = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = '积分流水'







#商品模块
class Product(models.Model):
    PRODUCT_TYPES = (
        ('virtual', '虚拟商品'),
        ('physical', '实物商品'),
    )

    name = models.CharField(max_length=100, verbose_name="商品名称")
    description = models.TextField(blank=True, verbose_name="商品描述")
    price = models.PositiveIntegerField(verbose_name="所需积分")
    stock = models.PositiveIntegerField(default=0, verbose_name="库存数量")
    product_type = models.CharField(max_length=20, choices=PRODUCT_TYPES, verbose_name="商品类型",default='virtual')
    is_active = models.BooleanField(default=True, verbose_name="是否上架")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = '商品仓库'







#商品兑换模块
class ProductExchange(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='product_exchanges')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    exchange_time = models.DateTimeField(auto_now_add=True, verbose_name="兑换时间")
    status = models.CharField(max_length=20, default='pending', choices=(
        ('pending', '待处理'),
        ('completed', '已完成'),
        ('canceled', '已取消'),
    ), verbose_name="状态")
    required_points = models.IntegerField(verbose_name="所需积分",default=0)

    class Meta:
        ordering = ['-exchange_time']
        verbose_name_plural = '商品兑换'

    def __str__(self):
        return f"{self.user.username} 兑换 {self.product.name}"
