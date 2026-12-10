from django.urls import path

from . import views

app_name = "equipment"

urlpatterns = [
    path("<int:pk>/history/", views.equipment_history, name="history"),
    path("loans/<int:pk>/return/", views.loan_return, name="loan_return"),
    path("", views.equipment_list, name="list"),
    path("new/", views.equipment_create, name="create"),
    path("<int:pk>/edit/", views.equipment_update, name="update"),
    path("<int:pk>/delete/", views.equipment_delete, name="delete"),
    path("<int:pk>/lend/", views.equipment_lend, name="lend"),
    path("<int:pk>/return/", views.equipment_return, name="return"),
    path("my/", views.my_loans, name="my_loans"),
]
