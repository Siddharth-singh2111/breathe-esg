from django.contrib import admin
from django.urls import path
from ingestion.views import SAPUploadView, UtilityUploadView, NavanWebhookView, DashboardDataView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/upload/sap/', SAPUploadView.as_view(), name='sap-upload'),
    path('api/upload/utility/', UtilityUploadView.as_view(), name='utility-upload'),
    path('api/webhook/navan/', NavanWebhookView.as_view(), name='navan-webhook'),
    path('api/records/', DashboardDataView.as_view(), name='dashboard-data'),
]