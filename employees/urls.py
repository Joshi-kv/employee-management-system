from django.urls import path
from employees.v1.views.employee import EmployeeViewSet
from employees.v1.views.department import DepartmentViewSet

app_name = 'employees'

urlpatterns = [
    # Employee endpoints with explicit action-based paths
    # Note: More specific paths (create, export) must come before generic paths (list, detail)
    path('employees/create/', EmployeeViewSet.as_view({'post': 'post'}), name='employee-create'),
    path('employees/export/', EmployeeViewSet.as_view({'get': 'export_employees'}), name='employee-export'),
    path('employees/', EmployeeViewSet.as_view({'get': 'list'}), name='employee-list'),
    path('employees/<uuid:pk>/', EmployeeViewSet.as_view({'get': 'retrieve'}), name='employee-detail'),
    path('employees/<uuid:pk>/update/', EmployeeViewSet.as_view({'put': 'put', 'patch': 'patch'}), name='employee-update'),
    path('employees/<uuid:pk>/delete/', EmployeeViewSet.as_view({'delete': 'delete'}), name='employee-delete'),

    # Department endpoints with explicit action-based paths
    path('departments/create/', DepartmentViewSet.as_view({'post': 'create'}), name='department-create'),
    path('departments/', DepartmentViewSet.as_view({'get': 'list'}), name='department-list'),
    path('departments/<uuid:pk>/', DepartmentViewSet.as_view({'get': 'retrieve'}), name='department-detail'),
    path('departments/<uuid:pk>/update/', DepartmentViewSet.as_view({'put': 'update', 'patch': 'partial_update'}), name='department-update'),
    path('departments/<uuid:pk>/delete/', DepartmentViewSet.as_view({'delete': 'destroy'}), name='department-delete'),
]

