from django.http import JsonResponse
from django.contrib.admin.views.decorators import staff_member_required
from .models import Product, Store

@staff_member_required
def get_item_info(request):
    item_type = request.GET.get('type')
    item_id = request.GET.get('id')

    data = {}
    
    if item_type == 'product' and item_id:
        try:
            p = Product.objects.get(id=item_id)
            
            # --- 关键修复在这里 ---
            # 必须先定义 img_src 变量，给个空字符串作为默认值
            img_src = '' 
            
            # 然后再判断有没有图片
            if p.image:
                img_src = p.image.url
            elif p.image_url:
                img_src = p.image_url
            
            data = {
                'success': True,
                'name': p.name,
                'platform': p.platform,
                'product_id': p.product_id,
                'spec': p.spec,
                'price': str(p.price),
                'factory_code': p.factory_code,
                'product_code': p.product_code,
                'contact': p.return_contact,
                'phone': p.return_phone,
                'address': p.return_address,
                'standard': p.after_sales_standard,
                'img': img_src  # 现在这里就不会报错了，因为上面肯定定义过了
            }
        except Product.DoesNotExist:
            data = {'success': False}

    elif item_type == 'store' and item_id:
        try:
            s = Store.objects.get(id=item_id)
            data = {
                'success': True,
                'platform': s.platform,
                'store_code': s.store_code,
                'name': s.name,
                'manager_id': s.manager_id,
                'manager_name': s.manager_name,
                'pickup_address': s.pickup_address
            }
        except Store.DoesNotExist:
            data = {'success': False}

    return JsonResponse(data)