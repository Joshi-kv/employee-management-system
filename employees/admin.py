from django.contrib import admin
from employees.models import Employee, Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'description', 'created_at', 'updated_at']
    search_fields = ['name', 'description']
    list_filter = ['created_at']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'email', 'age', 'department', 'created_at', 'updated_at']
    search_fields = ['name', 'email', 'department__name']
    list_filter = ['department', 'created_at', 'age']
    readonly_fields = ['id', 'created_at', 'updated_at']
    list_select_related = ['department']
