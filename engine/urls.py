from django.urls import path, include
from . import views

app_name = "engine"

urlpatterns = [
    path("", views.module_list, name="module_list"),  # GET /module/
    path("install/<slug:slug>/", views.install_module, name="install_module"),
    path("upgrade/<slug:slug>/", views.upgrade_module, name="upgrade_module"),
    path("uninstall/<slug:slug>/", views.uninstall_module, name="uninstall_module"),
    path("products/", include("product_module.urls", namespace="product_module")),
]
