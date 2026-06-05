from sqlite3 import DatabaseError
from venv import logger

from django.db import transaction

from . import models
from .models import UserPointsAccount, PointsTransaction,ProductExchange


class PointsService:
    @classmethod
    @transaction.atomic
    def change_points(cls, user, amount, trans_type, desc=''):
        """原子性的积分变更操作（已根据图片代码优化）"""
        try:
            # 1. 获取并锁定账户（添加超时防止死锁）
            account = UserPointsAccount.objects.select_for_update(
                nowait=True  # 立即失败而非等待锁
            ).get(user=user)

            # 2. 检查积分是否足够(减少时)
            if amount < 0 and account.balance < abs(amount):
                raise ValueError("积分不足")

            # 3. 更新账户（使用F表达式保证原子性）
            UserPointsAccount.objects.filter(pk=account.pk).update(
                balance=models.F('balance') + amount,
                total_earned=models.Case(
                    models.When(amount__gt=0, then=models.F('total_earned') + amount),
                    default=models.F('total_earned')
                ),
                total_used=models.Case(
                    models.When(amount__lt=0, then=models.F('total_used') + abs(amount)),
                    default=models.F('total_used')
                )
            )

            # 4. 记录流水（使用refresh_from_db获取最新值）
            account.refresh_from_db()
            PointsTransaction.objects.create(
                user=user,
                amount=amount,
                transaction_type=trans_type,
                remaining_balance=account.balance,
                description=desc
            )
            return True

        except DatabaseError as e:
            logger.error(f"积分变更失败: {str(e)}")
            return False