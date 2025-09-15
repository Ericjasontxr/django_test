from django.db import models

class ActiveBaseModel(models.Model):
    active = models.SmallIntegerField(verbose_name="状态", default=1, choices=((1,"激活"),(0,"删除")))
    class Meta:
        abstract = True # 将不会创建这张表，只是作为一个基类


# Create your models here.
class Administrator(ActiveBaseModel):
    username = models.CharField(max_length=32,  verbose_name="用户名", db_index=True)
    password = models.CharField(max_length=64,  verbose_name="密码")
    mobile = models.CharField(max_length=11, verbose_name= "手机号" , db_index=True)
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    # active = models.SmallIntegerField(verbose_name="状态", default=1, choices=((1,"激活"),(0,"删除")))
    '''可以通过  data = Administrator.objects.all()
                for i in data:
                    i.active # 0/1
                    i.get_active_dispaly() # 激活/删除'''

    # 1 激活
    # 0 删除
    # class Meta:
    #     table_name = "administrator"


class Level(ActiveBaseModel):
    '''级别表'''
    title = models.CharField(verbose_name="级别", max_length=32)
    percent = models.IntegerField(verbose_name="折扣")

class Customer(ActiveBaseModel):
    '''客户表'''
    username = models.CharField(max_length=32,  verbose_name="用户名", db_index=True)
    password = models.CharField(max_length=64,  verbose_name="密码")
    mobile = models.CharField(max_length=11, verbose_name= "手机号" , db_index=True)

    balance = models.DecimalField(verbose_name="账户余额", max_digits=10, decimal_places=2, default=0)
    level = models.ForeignKey(verbose_name="级别",to="Level",on_delete=models.CASCADE)
    creator = models.ForeignKey(verbose_name="创建人", to="Administrator", on_delete=models.CASCADE)
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    # level_choices = (
    #     (1,"vip"),
    #     (2,"vvip"),
    #     (3,"svip")
    # )
    #
    # level = models.SmallIntegerField(verbose_name="级别",choices=level_choices)
    # class Meta:
    #     table_name = "customer"

class PricePolicy(ActiveBaseModel):
    '''价格策略 （原价，后续可以根据级别不同做不同折扣）
    1 1000 8
    2 2000 12
    '''
    count = models.IntegerField(verbose_name="数量")
    price = models.DecimalField(verbose_name="价格",default=0,max_digits=10,decimal_places=2)


class Order(ActiveBaseModel):
    status_choices = (
        (1,"待执行"),
        (2,"正在执行"),
        (3,"已完成"),
        (4,"失败")
    )
    status = models.CharField(verbose_name="订单状态", choices=status_choices, default=1, max_length=32)
    oid = models.CharField(verbose_name="订单号", max_length=32,unique=True)
    url = models.CharField(verbose_name="视频地址",db_index=True,max_length=256)
    count = models.IntegerField(verbose_name="数量")
    old_count = models.CharField(verbose_name="原播放量",max_length=32,default='0')

    price = models.DecimalField(verbose_name="价格",max_digits=10,decimal_places=2,default=0)
    real_price = models.DecimalField(verbose_name="原价",max_digits=10,decimal_places=2,default=0)
    customer = models.ForeignKey(verbose_name="客户",to="Customer",on_delete=models.CASCADE)
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    memo = models.TextField(verbose_name="备注",null=True,blank=True)

class TransactionRecord(ActiveBaseModel):
    '''交易记录'''
    charge_type_mapping = {
        1:"success",
        2:"danger",
        3:"default",
        4:"info",
        5:"primary",
    }
    charge_type_choices = (
        (1,"充值"),
        (2,"扣款"),
        (3,"创建订单"),
        (4,"删除订单"),
        (5,"撤单"),
    )
    charge_type = models.SmallIntegerField(verbose_name="类型", choices=charge_type_choices)
    customer = models.ForeignKey(verbose_name="客户",to="Customer",on_delete=models.CASCADE)
    amount = models.DecimalField(verbose_name="金额",max_digits=10,decimal_places=2,default=0)
    creator = models.ForeignKey(verbose_name="管理员", to="Administrator", on_delete=models.CASCADE, null=True, blank=True)
    order_oid = models.CharField(verbose_name="订单号", max_length=32,null=True,blank=True,db_index=True)
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="交易时间")
    memo = models.TextField(verbose_name="备注", null=True, blank=True)