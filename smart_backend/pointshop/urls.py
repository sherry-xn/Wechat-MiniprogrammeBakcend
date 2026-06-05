from django.urls import path
from django.contrib import admin
from rest_framework.routers import SimpleRouter

from django.urls import path, include

from .models import ProductExchange
from .views import UserViewSet,UserPointsAccountViewSet,PointsTransactionViewSet,ProductViewSet

router = SimpleRouter()
router.register(r'users', UserViewSet, basename='user')
router.register("pointaccount", UserPointsAccountViewSet, basename='pointaccount')
router.register("transaction", PointsTransactionViewSet, basename='transaction')
router.register('product', ProductViewSet, basename='product')
router.register('productExchange', ProductExchange, basename='productExchange')


urlpatterns = [
    path('pointshop', UserViewSet),
]

urlpatterns += router.urls