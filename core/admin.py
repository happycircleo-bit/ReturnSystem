from django.contrib import admin
from django.forms import Textarea 
# --- 关键修复：必须显式导入 django.db.models，不然第24行找不到 models.TextField ---
from django.db import models  
from import_export.admin import ImportExportModelAdmin
from import_export.formats import base_formats 
from .resources import ProductResource, StoreResource, ReturnOrderResource
from .models import Product, Store, ReturnOrder

# --- 1. 产品后台 ---
@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin):
    resource_class = ProductResource
    
    list_display = ('name', 'category', 'spec', 'price', 'product_code', 'platform', 'anchor')
    list_filter = ('platform', 'category', 'anchor', 'sale_time')
    search_fields = ('name', 'product_id', 'product_code')

    class Media:
        js = ('js/admin_paste.js',)
        css = {
            'all': ('css/admin_style.css',)
        }

    def get_export_formats(self):
        return [base_formats.XLSX]


# --- 2. 门店后台 ---
@admin.register(Store)
class StoreAdmin(ImportExportModelAdmin):
    resource_class = StoreResource

    list_display = ('name','store_code', 'manager_name','manager_id','manager_phone','pickup_address' , 'platform')
    list_filter = ('branch', 'platform')
    search_fields = ('store_code', 'name', 'manager_phone','manager_name')
     # --- 新增：让门店表也加载去下划线的样式 ---
    class Media:
        css = {
            'all': ('css/admin_style.css',)
        }

    def get_export_formats(self):
        return [base_formats.XLSX]


# --- 3. 售后后台 ---
@admin.register(ReturnOrder)
class ReturnOrderAdmin(ImportExportModelAdmin):
    resource_class = ReturnOrderResource
    
    # 启用搜索框自动补全
    autocomplete_fields = ['product', 'store']

    list_display = ('order_no', 'create_time', 'store', 'product', 'refund_type', 'refund_amount')
    list_filter = ('create_time', 'refund_type')
    search_fields = ('order_no', 'tracking_no', 'store__name', 'product__name')
    readonly_fields = ('order_no', 'create_time')

    # 控制备注框的大小 (这里用到了 models.TextField，所以顶部必须导入 models)
    formfield_overrides = {
        models.TextField: {'widget': Textarea(attrs={'rows': 2, 'cols': 40})},
    }

    class Media:
        js = ('js/admin_return.js',)
        css = {
            'all': ('css/admin_style.css',)
        }
    
    def get_export_formats(self):
        return [base_formats.XLSX]