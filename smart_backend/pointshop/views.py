from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.decorators import action
from django.db import transaction
from django.utils import timezone
from .models import User, UserPointsAccount, PointsTransaction, Product, ProductExchange
from .serializer import (
    UserSerializer,
    UserPointsAccountSerializer,
    PointsTransactionSerializer,
    ProductSerializer,
    ProductExchangeSerializer
)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]  # 只有管理员可以管理用户

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        """获取当前用户信息"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)


class UserPointsAccountViewSet(viewsets.ModelViewSet):
    queryset = UserPointsAccount.objects.all()
    serializer_class = UserPointsAccountSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """普通用户只能查看自己的积分账户"""
        if self.request.user.is_staff:
            return super().get_queryset()
        return self.queryset.filter(user=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def adjust(self, request, pk=None):
        """管理员调整积分"""
        account = self.get_object()
        amount = request.data.get('amount', 0)
        description = request.data.get('description', '管理员调整')

        if not amount:
            return Response({'error': 'amount is required'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            account.balance += int(amount)
            if int(amount) > 0:
                account.total_earned += int(amount)
            else:
                account.total_used += abs(int(amount))
            account.save()

            PointsTransaction.objects.create(
                user=account.user,
                amount=int(amount),
                transaction_type='ADMIN',
                remaining_balance=account.balance,
                description=description
            )

        return Response({'balance': account.balance})


class PointsTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PointsTransaction.objects.all()
    serializer_class = PointsTransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """普通用户只能查看自己的积分记录"""
        if self.request.user.is_staff:
            return super().get_queryset()
        return self.queryset.filter(user=self.request.user)

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def sign_in(self, request):
        """每日签到"""
        user = request.user
        today = timezone.now().date()

        if PointsTransaction.objects.filter(
                user=user,
                transaction_type='SIGN_IN',
                created_at__date=today
        ).exists():
            return Response({'error': '今天已经签到过了'}, status=status.HTTP_400_BAD_REQUEST)

        points_to_add = 10  # 可配置的签到积分
        with transaction.atomic():
            account = user.points_account
            account.balance += points_to_add
            account.total_earned += points_to_add
            account.save()

            PointsTransaction.objects.create(
                user=user,
                amount=points_to_add,
                transaction_type='SIGN_IN',
                remaining_balance=account.balance,
                description='每日签到奖励'
            )

        return Response({
            'success': True,
            'message': f'签到成功，获得{points_to_add}积分',
            'new_balance': account.balance
        })


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer

    def get_permissions(self):
        """只有管理员可以创建/修改/删除商品"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return []

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def exchange(self, request, pk=None):
        """兑换商品"""
        product = self.get_object()
        user = request.user

        if product.stock <= 0:
            return Response({'error': '该商品已售罄'}, status=status.HTTP_400_BAD_REQUEST)

        account = user.points_account
        if account.balance < product.price:
            return Response({'error': '您的积分不足'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            # 扣除积分
            account.balance -= product.price
            account.total_used += product.price
            account.save()

            # 记录积分变动
            PointsTransaction.objects.create(
                user=user,
                amount=-product.price,
                transaction_type='EXCHANGE',
                remaining_balance=account.balance,
                description=f'兑换商品: {product.name}'
            )

            # 减少库存
            product.stock -= 1
            product.save()

            # 创建兑换记录
            exchange = ProductExchange.objects.create(
                user=user,
                product=product,
                status='pending',
                required_points=product.price
            )

        serializer = ProductExchangeSerializer(exchange)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
