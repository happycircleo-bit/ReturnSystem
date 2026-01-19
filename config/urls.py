from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from core.views import get_item_info  # <--- 引入 View

urlpatterns = [
    path('admin/', admin.site.urls),path('api/get-info/', get_item_info, name='get_item_info'), # <--- 新增API路径
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# 这一段是为了让上传的图片在浏览器里能直接访问到
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)