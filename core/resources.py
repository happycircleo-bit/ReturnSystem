from import_export import resources, fields
from .models import Product, ReturnOrder, Store
import uuid 

# --- 1. 产品导入/导出配置 ---
class ProductResource(resources.ModelResource):
    registration_code = fields.Field(attribute='registration_code', column_name='登记编号')
    product_id = fields.Field(attribute='product_id', column_name='产品ID')
    category = fields.Field(attribute='category', column_name='商品分类')
    name = fields.Field(attribute='name', column_name='产品名称')
    spec = fields.Field(attribute='spec', column_name='销售规格')
    price = fields.Field(attribute='price', column_name='销售价格')
    platform = fields.Field(attribute='platform', column_name='销售平台')
    image_url = fields.Field(attribute='image_url', column_name='图片网络地址') 
    product_code = fields.Field(attribute='product_code', column_name='产品编码')
    factory_code = fields.Field(attribute='factory_code', column_name='厂家编码')
    sale_time = fields.Field(attribute='sale_time', column_name='初次销售时间')
    anchor = fields.Field(attribute='anchor', column_name='销售主播')
    after_sales_standard = fields.Field(attribute='after_sales_standard', column_name='售后标准')
    return_contact = fields.Field(attribute='return_contact', column_name='退货联系人')
    return_phone = fields.Field(attribute='return_phone', column_name='退货电话')
    return_address = fields.Field(attribute='return_address', column_name='退货地址')

    class Meta:
        model = Product
        # 以登记编号为唯一标识
        import_id_fields = ('registration_code',) 
        exclude = ('image', 'id') 
        export_order = (
            'registration_code', 
            'product_id', 
            'category',
            'name', 
            'spec', 
            'price', 
            'platform', 
            'image_url',
            'product_code', 
            'factory_code', 
            'sale_time', 
            'anchor',
            'after_sales_standard', 
            'return_contact', 
            'return_phone', 
            'return_address'
        )

    # --- 核心修复：这里必须用中文表头名 ---
    def before_import_row(self, row, **kwargs):
        # 1. 先尝试获取中文表头 '登记编号'
        # 2. 如果 Excel 里这一格是空的 (None) 或者只有空格
        val = row.get('登记编号')
        
        if val is None or str(val).strip() == '':
            # 3. 强行填入一个 UUID
            row['登记编号'] = str(uuid.uuid4())


# --- 2. 门店配置 (保持不变) ---
class StoreResource(resources.ModelResource):
    store_code = fields.Field(attribute='store_code', column_name='门店编码')
    name = fields.Field(attribute='name', column_name='门店名称')
    platform = fields.Field(attribute='platform', column_name='所属销售平台')
    branch = fields.Field(attribute='branch', column_name='所属分公司')
    director = fields.Field(attribute='director', column_name='所属招商总监')
    manager_id = fields.Field(attribute='manager_id', column_name='店长ID')
    manager_name = fields.Field(attribute='manager_name', column_name='店长姓名')
    pickup_address = fields.Field(attribute='pickup_address', column_name='门店提货地址')
    manager_phone = fields.Field(attribute='manager_phone', column_name='店长手机'  # 导出时显示的中文名称
    )
    class Meta:
        model = Store
        import_id_fields = ('store_code',)
        exclude = ('id',)
        export_order = ('store_code', 'name', 'platform', 'branch', 'director', 'manager_id', 'manager_name', 'manager_phone','pickup_address',)

# --- 3. 售后登记导出配置 ---
class ReturnOrderResource(resources.ModelResource):
    # 如果需要导出关联字段的详细信息，可以使用 field__field 语法
    order_no = fields.Field(attribute='order_no', column_name='线下售后单号')
    create_time = fields.Field(attribute='create_time', column_name='提交时间')
    
    # 关联导出：导出产品名称和门店名称
    product_name = fields.Field(attribute='product__name', column_name='退货商品')
    store_name = fields.Field(attribute='store__name', column_name='退货门店')
    
    return_spec = fields.Field(attribute='return_spec', column_name='退货规格')
    return_qty = fields.Field(attribute='return_qty', column_name='退货数量')
    refund_amount = fields.Field(attribute='refund_amount', column_name='退款金额')
    refund_type = fields.Field(attribute='refund_type', column_name='退款方式')
    reason = fields.Field(attribute='reason', column_name='退货原因')
    refund_only_reason = fields.Field(attribute='refund_only_reason', column_name='仅退款原因')
    tracking_no = fields.Field(attribute='tracking_no', column_name='物流单号')
    shipping_fee = fields.Field(attribute='shipping_fee', column_name='运费')
    description = fields.Field(attribute='description', column_name='情况说明')
    remark = fields.Field(attribute='remark', column_name='备注')

    class Meta:
        model = ReturnOrder
        exclude = ('id', 'product', 'store', 'screenshot') # 排除原始ID和图片
        export_order = ('order_no', 'create_time', 'store_name', 'product_name', 'refund_type', 'refund_amount', 'reason')