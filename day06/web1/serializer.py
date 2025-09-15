from rest_framework import serializers
from .models import Administrator,Order, Customer,Level,PricePolicy,TransactionRecord
from django.contrib.auth.hashers import make_password

class ADMINSerializer(serializers.ModelSerializer):
    class Meta:
        model = Administrator
        fields = ['id', 'username', 'mobile', 'password', 'create_time', 'active']
        extra_kwargs = {
            'password': {'write_only': True},
            'create_time': {'read_only': True},
            'active': {'read_only': True},
        }

    def create(self, validated_data):
        validated_data["password"] = make_password(validated_data["password"])
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if "password" in validated_data:
            validated_data["password"] = make_password(validated_data["password"])
        return super().update(instance,validated_data)
class OrderSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.username', read_only=True)
    status_text = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Order
        # 嵌套显示客户名称和订单状态中文


        fields = [
            'id', 'oid', 'url', 'count', 'old_count',
             'real_price', 'customer', 'customer_name',
            'status', 'status_text', 'memo', 'create_time', 'active'
        ]
        extra_kwargs = {
            'oid': {'read_only': True},  # 订单号自动生成
            'policy': {'read_only': True},  # 折扣后价格由业务逻辑计算
            'real_price': {'read_only': True},  # 原价由价格策略匹配
            'status': {'read_only': True},  # 状态通过专门接口更新
            'create_time': {'read_only': True},
            'active': {'read_only': True},
        }



class CusSerializer(serializers.ModelSerializer):
    # 嵌套显示级别名称（不嵌套仅返回 level_id）
    level_title = serializers.CharField(source='level.title', read_only=True)
    # 嵌套显示创建人（管理员）名称
    creator_name = serializers.CharField(source='creator.username', read_only=True)
    class Meta:
        model = Customer
        fields = [
            'id', 'username', 'mobile', 'password', 'balance',
            'level', 'level_title', 'creator', 'creator_name',
            'create_time', 'active'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
            'balance': {'read_only': True},  # 余额不允许手动修改，通过业务逻辑更新
            'creator': {'read_only': True},  # 创建人由登录管理员自动填充
            'create_time': {'read_only': True},
            'active': {'read_only': True},
        }

    # 密码加密
    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        # 从上下文获取登录的管理员，作为创建人
        validated_data['creator'] = self.context['request'].user
        print("______________________________________")
        print("context:"+self.context)
        return super().create(validated_data)

class PricePolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = PricePolicy
        fields = ['id', 'count', 'price', 'active']
        extra_kwargs = {
            'active': {'read_only': True},
        }

    # 验证价格：不能为负数
    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("价格不能为负数")
        return value
class LevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Level
        fields = ["id","title","percent","active"]
        extra_kwargs = {
            'active': {'read_only': True},
        }
        def validate_percent(self,value):
            if (1<= value <= 99):
                return value
            raise serializers.ValidationError("Percent must be between 1 and 99")

        def validate(self, attrs):
            print(attrs)


class TransactionRecordSerializer(serializers.ModelSerializer):
    # 嵌套显示客户名称、管理员名称、交易类型中文
    customer_name = serializers.CharField(source='customer.username', read_only=True)
    creator_name = serializers.CharField(source='creator.username', read_only=True, allow_null=True)
    charge_type_text = serializers.CharField(source='get_charge_type_display', read_only=True)

    class Meta:
        model = TransactionRecord
        fields = [
            'id', 'customer', 'customer_name', 'creator', 'creator_name',
            'charge_type', 'charge_type_text', 'amount', 'order_oid',
            'memo', 'create_time', 'active'
        ]
        extra_kwargs = {
            'active': {'read_only': True},
            'creator': {'read_only': True},  # 由登录管理员自动填充
            'create_time': {'read_only': True},
        }