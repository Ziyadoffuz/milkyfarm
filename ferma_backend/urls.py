from django.contrib import admin
from django.urls import path, include, re_path
from rest_framework.authtoken import views as authtoken_views

from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

schema_view = get_schema_view(
    openapi.Info(
        title="MilkyFarm API",
        default_version='v1',
        description="MilkyFarm backend API hujjatlari",
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/get-token/', authtoken_views.obtain_auth_token),
    # Yangi versiyalash:
    path('api/v1/', include(('chorva.urls', 'chorva'), namespace='v1')),

    # Moslik uchun eski yo‘lni ham vaqtincha ochib turamiz:
    path('api/', include(('chorva.urls', 'chorva'), namespace='legacy')),
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]
