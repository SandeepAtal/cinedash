from django.urls import path
from . import views

urlpatterns = [
    path("", views.upload_file, name="upload-file"),
    path("upload-successful1", views.success_xxi, name="upload-successful1"),
    path("upload-successful2", views.success_cgv, name="upload-successful2"),
    path("upload-successful", views.success_cnpl, name="upload-successful"),
    path("upload-successful4", views.success_bulk, name="upload-successful4"),
    path("download-sample",views.download_sample_file,name="download-sample"),
]