from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.index, name="index"),
    path("orders/", views.orders, name="orders"),
    path("orders/<int:pk>/status/", views.order_set_status, name="order_set_status"),
    path("customers/", views.customers, name="customers"),
    path("reports/", views.reports, name="reports"),
    path("reports/export/", views.export_csv, name="export_csv"),
]
