from django.db import models
from django.core.files.base import ContentFile
import datetime
import random
import requests
import os
import uuid  # <--- 刚才报错就是因为缺了这一行
from urllib.parse import urlparse

# --- 定义统一的销售平台选项 ---
PLATFORM_CHOICES = [
    ('一期', '一期'),
    ('三期', '三期'),
    ('四期', '四期'),
]

# --- 1. 产品信息表 ---
class Product(models.Model):
    # 登记编号 (唯一键, 自动生成)
    registration_code = models.UUIDField("登记编号", default=uuid.uuid4, editable=False, unique=True)

    # --- 必填项 (Excel里必须填) ---
    platform = models.CharField("销售平台", max_length=50, choices=PLATFORM_CHOICES, default='一期')
    
    CATEGORY_CHOICES = [
        ('商城热卖', '商城热卖'),
        ('福利兑换', '福利兑换'),
        ('直播福袋', '直播福袋'),
        ('其他', '其他'),
    ]
    category = models.CharField("商品分类", max_length=50, choices=CATEGORY_CHOICES, default='商城热卖')

    name = models.CharField("产品名称", max_length=100)
    
    # 你要求必填
    product_id = models.CharField("产品ID", max_length=50, help_text="必填，允许重复")
    product_code = models.CharField("产品编码", max_length=50, help_text="必填")

    # --- 可选项 (Excel里可以留空) ---
    # 修复报错的关键：加上 null=True
    image_url = models.URLField("或输入图片URL", blank=True, null=True, help_text="可选")
    image = models.ImageField("产品图片", upload_to='products/', blank=True, null=True)

    spec = models.CharField("销售规格", max_length=100, blank=True, default='')
    
    # 价格如果没填，允许为空 (null=True)
    price = models.DecimalField("销售价格", max_digits=10, decimal_places=2, null=True, blank=True)
    
    factory_code = models.CharField("厂家编码", max_length=50, blank=True, default='')
    
    sale_time = models.DateField("初次销售时间", null=True, blank=True)

    ANCHOR_CHOICES = [
        ('二娃', '二娃'),
        ('大宝', '大宝'),
        ('小倪', '小倪'),
        ('晨晨', '晨晨'),
        ('王要', '王要'),
        ('兑换', '兑换'),
        ('其他', '其他'),
    ]
    anchor = models.CharField("销售主播", max_length=50, choices=ANCHOR_CHOICES, default='二娃', blank=True)
    
    after_sales_standard = models.TextField("售后标准", blank=True, default='')
    
    return_contact = models.CharField("退货联系人", max_length=100, null=True,blank=True, default='')
    return_phone = models.CharField("退货电话", max_length=100,null=True, blank=True, default='')
    return_address = models.TextField("退货地址", blank=True, null=True,default='')

    def __str__(self):
        return f"{self.name} - {self.spec}"

    def save(self, *args, **kwargs):
        # 自动下载图片逻辑
        if not self.image and self.image_url:
            try:
                response = requests.get(self.image_url, stream=True)
                if response.status_code == 200:
                    file_name = os.path.basename(urlparse(self.image_url).path)
                    if not file_name:
                        # 如果没有ID，用随机数防止文件名冲突
                        file_name = f"download_{uuid.uuid4().hex[:8]}.jpg"
                    self.image.save(file_name, ContentFile(response.content), save=False)
            except Exception as e:
                print(f"图片下载失败: {e}")
        
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "产品信息"
        verbose_name_plural = "1. 产品库管理"


# --- 2. 门店信息表 ---
class Store(models.Model):
    store_code = models.CharField("门店编码", max_length=50, unique=True, help_text="唯一编码，不可重复")
    name = models.CharField("门店名称", max_length=100)
    platform = models.CharField("所属销售平台", max_length=50, choices=PLATFORM_CHOICES, default='一期')
    branch = models.CharField("所属分公司", max_length=100)
    director = models.CharField("所属招商总监", max_length=50)
    manager_id = models.CharField("店长ID", max_length=50)
    manager_name = models.CharField("店长姓名", max_length=50)
    # 新增「店长电话」字段
    manager_phone = models.CharField("店长电话", max_length=20, blank=True, null=True, help_text="可选，填写店长联系电话")
    pickup_address = models.TextField("门店提货地址")

    def __str__(self):
        return f"[{self.store_code}] {self.name}"

    class Meta:
        verbose_name = "门店信息"
        verbose_name_plural = "2. 门店库管理"


# --- 3. 售后登记表 ---
class ReturnOrder(models.Model):
    order_no = models.CharField("线下售后单号", max_length=50, unique=True, editable=False)
    create_time = models.DateTimeField("提交退货时间", auto_now_add=True)

    # 1. 退货商品和门店 (配置 autocomplete_fields 后会自动变成搜索框)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, verbose_name="退货商品 (必选)")
    store = models.ForeignKey(Store, on_delete=models.PROTECT, verbose_name="退货门店 (必选)")
    
    return_spec = models.CharField("退货规格", max_length=100, help_text="实际退回来的规格")
    return_qty = models.IntegerField("退货数量", default=1)
    refund_amount = models.DecimalField("退款金额", max_digits=10, decimal_places=2)

    # --- 新增：退款方式 ---
    REFUND_TYPE_CHOICES = [
        ('退货退款', '退货退款'),
        ('仅退款', '仅退款'),
    ]
    refund_type = models.CharField("退款方式", max_length=20, choices=REFUND_TYPE_CHOICES, default='退货退款')

    # --- 修改：退货原因 (5个选项) ---
    REASON_CHOICES = [
        ('顾客不喜欢要求退货', '顾客不喜欢要求退货'),
        ('店长要求退货', '店长要求退货'),
        ('商品质量问题', '商品质量问题'),
        ('厂家发错货', '厂家发错货'),
        ('店长要求换货', '店长要求换货'),
        ('商品收到货破损', '商品收到货破损'),
    ]
    reason = models.CharField("退货原因", max_length=50, choices=REASON_CHOICES, default='顾客不喜欢要求退货')

    # --- 新增：仅退款原因 (3个选项) ---
    REFUND_ONLY_CHOICES = [
        ('厂家漏发少发或者未发货', '厂家漏发少发或者未发货'),
        ('店长要求仅退款', '店长要求仅退款'),
        ('货品价值过低不适合做退货处理', '货品价值过低不适合做退货处理'),
    ]
    refund_only_reason = models.CharField("仅退款原因", max_length=50, choices=REFUND_ONLY_CHOICES, blank=True, null=True, help_text="选择'仅退款'时必填")

    # --- 隐形组 (仅退款时隐藏) ---
    tracking_no = models.CharField("退货物流单号", max_length=100, blank=True, null=True)
    shipping_fee = models.DecimalField("退货运费", max_digits=6, decimal_places=2, default=0)
    
    # 截图部分 (增加URL支持)
    screenshot = models.ImageField("退货截图", upload_to='returns/', blank=True, null=True)
    screenshot_url = models.URLField("或输入截图URL", blank=True, help_text="支持粘贴")

    description = models.TextField("退货情况说明", blank=True)
    
    # 备注
    remark = models.TextField("备注", blank=True)

    def save(self, *args, **kwargs):
        if not self.order_no:
            now_str = datetime.datetime.now().strftime("%Y%m%d%H%M")
            random_str = str(random.randint(1000, 9999))
            self.order_no = f"RET{now_str}{random_str}"
        
        # 自动下载截图
        if not self.screenshot and self.screenshot_url:
            try:
                response = requests.get(self.screenshot_url, stream=True)
                if response.status_code == 200:
                    file_name = f"return_screen_{uuid.uuid4().hex[:8]}.jpg"
                    self.screenshot.save(file_name, ContentFile(response.content), save=False)
            except Exception as e:
                print(f"截图下载失败: {e}")

        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "售后登记"
        verbose_name_plural = "3. 售后登记表"
        ordering = ['-create_time']