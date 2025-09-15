import random
import uuid
from decimal import Decimal

from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView, RetrieveAPIView,CreateAPIView,DestroyAPIView,UpdateAPIView
from rest_framework.viewsets import GenericViewSet, ModelViewSet
from rest_framework.decorators import action
from ..serializer import OrderSerializer, ADMINSerializer, CusSerializer, LevelSerializer, TransactionRecordSerializer, \
    PricePolicySerializer
from ..models import *
from rest_framework.filters import BaseFilterBackend
from rest_framework.response import  Response
from ..permissions import MyPermission

class MyFilterBackend(BaseFilterBackend):
    def filter_queryset(self, request, queryset, view):
        status = request.query_params.get("status")
        if status:
            queryset = queryset.filter(status__contains=status)
            return queryset
        return queryset
class OrderViewSet(ListAPIView,
                   RetrieveAPIView,
                   CreateAPIView,
                   DestroyAPIView,
                   UpdateAPIView,
                    GenericViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    ## 此处是重写筛选函数实现的
    filter_backends = [MyFilterBackend,]

    ## 创建订单接口
    def create(self, request, *args, **kwargs):
        customer_id = request.data.get("customer")
        url = request.data.get("url")
        count = request.data.get("count")
        old_count = request.data.get("old_count")

        if not all([url,count,customer_id]):
            return Response({"error":"客户id，视频地址和数量是必填项。"})
        try:
            if int(count) < 0:
                raise ValueError
        except ValueError:
            return Response({"error":"播放量必须为正整数！"},status=status.HTTP_400_BAD_REQUEST)


        with transaction.atomic():
            customer = Customer.objects.get(pk=customer_id)
            policy = PricePolicy.objects.order_by("count").filter(count__lte=count).first()
            if not policy:
                return Response(
                    {"error": "无匹配的价格策略"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            price = policy.price
            # print(price)
            oid = f"ORD{uuid.uuid4().hex[:10].upper()}"
            memo = f"新添加{count}播放量！！"

            # 校验余额
            if customer.balance < price:
                return Response({"error":f"账户余额不足，请先充值！当前余额为{customer.balance},需:{price}"},
                                status=status.HTTP_400_BAD_REQUEST)

            order = Order.objects.create(
                oid=oid,
                url=url,
                count=count,
                price=price,
                real_price=price,
                customer=customer,
                status=1  # 1=待执行
            )
            # 扣款并提交交易记录
            customer.balance -= price
            customer.save(update_fields=["balance"])
            TransactionRecord.objects.create(
                customer=customer,
                amount=-price,
                order_oid = oid,
                charge_type = 3,
                memo=f"创建订单{oid}，扣款{price}元",
                creator = Administrator.objects.filter(pk=1).first(),

            )
            return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    # 更新订单状态接口（如待执行→执行中→已完成/失败）
    @action(detail=True, methods=["POST"])
    def update_states(self, request, pk=None):
        order = self.get_object()
        states_new = request.data.get("states")
        memo = request.data.get("memo",'')
        # 校验状态合法性
        valid_status = [1,2,3,4]
        if not states_new or int(states_new) not in valid_status:
            return Response({"error":f"无效的状态码，可选状态码{valid_status}"},status=status.HTTP_400_BAD_REQUEST)

        # 校验状态流转合理性
        invalid_trans = {3:[1,2],4:[1,2]}
        if states_new in invalid_trans.get(order.status,[]):
            return  Response( {"error": f"状态{order.get_status_display()}不能流转到{dict(Order.status_choices)}"},
                status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            # 更新订单状态
            order.status = states_new
            if memo:
                order.memo = memo if not order.memo else f"{order.memo};{memo}"

            order.save(update_fields=["status","memo"])

            # 若状态为失败，退还余额
            if states_new == 4 :
                customer = order.customer
                customer.balance += order.price
                customer.save(update_fields=["balance"])

                TransactionRecord.objects.create(
                    customer=customer,
                    amount=order.price,
                    creator=Administrator.objects.filter(pk=1).first(),
                    order_oid=order.oid,
                    memo = f"订单{order.oid}执行失败，退还{order.price}元",
                    charge_type = 5
                )
                # order.memo += ";已退款"
                # order.save(update_fields=["memo"])

        return Response(OrderSerializer(order).data)






class CustomerViewSet(ListAPIView,
                   RetrieveAPIView,
                   CreateAPIView,
                   DestroyAPIView,
                   UpdateAPIView,
                    GenericViewSet):
    queryset = Customer.objects.all()
    serializer_class = CusSerializer
    # permission_classes = [MyPermission, ]
    @action(detail=True, methods=['POST'])
    def recharge(self, request, pk=None):
        customer = self.get_object()
        amount = request.data.get('amount')
        if not amount or float(amount) <= 0:
            return Response({'error': 'Amount must be greater than zero'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            amount = Decimal(amount)
        except (ValueError, TypeError):
            return Response({'error': '无效的金额格式'}, status=status.HTTP_400_BAD_REQUEST)
        # 在登录后可以通过jwt_token获取登录后的用户再查询，这里先写死，查询id为1的管理员
        ad_id = 1
        ad = Administrator.objects.filter(pk=ad_id).first()
        print(ad)


        # try:
        #     test_admin = Administrator.objects.first()  # 取第一个管理员
        #     # 如果没有管理员，自动创建一个测试用管理员
        #     if not test_admin:
        #         test_admin = Administrator.objects.create(
        #             username="test_admin",
        #             password="test123",  # 实际项目中会加密，测试简化
        #             mobile="13800138000"
        #         )
        # except Exception as e:
        #     return Response({'error': f'创建测试管理员失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        with transaction.atomic():
            customer.balance += amount
            customer.save(update_fields=['balance'])

            #创建交易记录
            TransactionRecord.objects.create(
                customer=customer,
                amount=amount,
                charge_type=1,
                creator=ad,
                memo=f"管理员{request.user.username}充值{amount}元",
                order_oid=random.randint(1, 99),
            )
            return Response({"message": f"充值成功，当前余额：{customer.balance}"})


import django_filters

class AdminFilter(django_filters.FilterSet):
    username = django_filters.CharFilter()
    mobile = django_filters.CharFilter(lookup_expr='icontains')
    class Meta:
        model = Administrator
        fields = ["username","mobile"]


class AdminViewSet(ModelViewSet):
    ## 此处使用的是django_filter实现筛选的
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend]
    queryset = Administrator.objects.all()
    serializer_class = ADMINSerializer
    filterset_class = AdminFilter

    @action(detail=True, methods=['post'])
    def soft_delete(self, request, pk=None):
        rows_updated = Administrator.objects.filter(id=pk, active=1).update(active=0)
        if not rows_updated:
            raise ValidationError("该用户已删除！")
        return Response(status=status.HTTP_204_NO_CONTENT,data={"code":204,"massage":"删除成功"})

    @action(detail=True, methods=['post'])
    def restore_admin(self, request, pk=None):
        ad = Administrator.objects.all().filter(id=pk).first().active
        if ad == 1:
            raise "该用户已存在！"
        Administrator.objects.all().filter(id=pk).update(active=1)
        return Response(status=status.HTTP_204_NO_CONTENT,data={"code":204,"massage":"恢复成功"})


class LevelViewSet(ListAPIView,
                   RetrieveAPIView,
                   CreateAPIView,
                   DestroyAPIView,
                   UpdateAPIView,
                    GenericViewSet):
    queryset = Level.objects.all()
    serializer_class = LevelSerializer
    ordering_fields = ['percent', 'title']
    search_fields = ['title']


class TransactionRecordViewSet(viewsets.ReadOnlyModelViewSet):
    # 仅提供查询接口（交易记录不允许修改/删除）
    queryset = TransactionRecord.objects.all()
    serializer_class = TransactionRecordSerializer
    # filterset_class = TransactionRecordFilter
    ordering_fields = ['create_time', 'amount']
    search_fields = ['order_oid', 'memo']


class PricePolicyViewSet(viewsets.ModelViewSet):

    queryset = PricePolicy.objects.all()
    serializer_class = PricePolicySerializer