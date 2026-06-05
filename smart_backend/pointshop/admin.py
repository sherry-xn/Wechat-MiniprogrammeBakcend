from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django import forms
from .models import User, UserPointsAccount, PointsTransaction,Product

# Register your models here.
admin.site.register(User)

from django.contrib import admin
from .models import UserPointsAccount, PointsTransaction
from .services import PointsService


@admin.register(UserPointsAccount)
class CustomUserPointsAdmin(admin.ModelAdmin):
    list_display = ['user', 'balance', 'total_earned']


class PointsTransactionForm(forms.ModelForm):
    class Meta:
        model = PointsTransaction
        fields = ['user', 'amount', 'transaction_type', 'description']

    remaining_balance = forms.IntegerField(
        label='变动后余额',
        required=False,
        widget=forms.TextInput(attrs={'readonly': 'readonly'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['remaining_balance'].initial = self.instance.remaining_balance


@admin.register(PointsTransaction)
class PointsTransactionAdmin(admin.ModelAdmin):
    form = PointsTransactionForm
    list_display = ('user', 'amount', 'transaction_type', 'created_at')
    list_filter = ('transaction_type',)
    search_fields = ('user__username',)

    def save_model(self, request, obj, form, change):
        # 计算变动后余额
        account = UserPointsAccount.objects.get(user=obj.user)
        account.balance += obj.amount
        account.save()

        obj.remaining_balance = account.balance
        super().save_model(request, obj, form, change)

from .models import Product, ProductExchange

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'stock', 'product_type', 'is_active')
    list_filter = ('product_type', 'is_active')
    search_fields = ('name',)


@admin.register(ProductExchange)
class ProductExchangeAdmin(admin.ModelAdmin):
    list_display = ('user', 'product','required_points','exchange_time', 'status')
    list_filter = ('status', 'product')
    search_fields = ('user__username', 'product__name')
    exclude = ['required_points']

    def save_model(self, request, obj, form, change):
        obj.required_points = obj.product.price
        # 计算变动后余额
        account = UserPointsAccount.objects.get(user=obj.user)
        account.balance -= obj.required_points
        account.save()

        obj.remaining_balance = account.balance
        super().save_model(request, obj, form, change)


