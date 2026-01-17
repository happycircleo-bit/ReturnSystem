from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from import_export.formats import base_formats # <--- 引入格式控制
from .resources import ProductResource, StoreResource
from .models import Product, Store, ReturnOrder

# --- 1. 产品后台 ---
@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin):
    resource_class = ProductResource
    
    list_display = ('name', 'category', 'spec', 'price', 'product_code', 'platform', 'anchor')
    list_filter = ('platform', 'category', 'anchor', 'sale_time')
    search_fields = ('name', 'product_id', 'product_code')

    # 加载JS
    class Media:
        js = ('js/admin_paste.js',)
        # 这是新增的 CSS (去下划线的)
        css = {
            'all': ('css/admin_style.css',)
        }

    # --- 关键修改：只允许导出 XLSX，这样下拉框就默认选中它了 ---
    def get_export_formats(self):
        return [base_formats.XLSX]


# --- 2. 门店后台 ---
@admin.register(Store)
class StoreAdmin(ImportExportModelAdmin):
    resource_class = StoreResource

    list_display = ('store_code', 'name', 'manager_name', 'branch', 'platform')
    list_filter = ('branch', 'platform')
    search_fields = ('store_code', 'name', 'manager_name')

    # --- 关键修改：门店也只允许 XLSX ---
    def get_export_formats(self):
        return [base_formats.XLSX]


# --- 3. 售后后台 ---
@admin.register(ReturnOrder)
class ReturnOrderAdmin(admin.ModelAdmin):
    list_display = ('order_no', 'create_time', 'store', 'product', 'return_qty', 'refund_amount')
    list_filter = ('create_time', 'store__branch')
    search_fields = ('order_no', 'tracking_no', 'store__name', 'product__name')
    readonly_fields = ('order_no', 'create_time')