from django.db import models
from django.core.validators import EmailValidator, MinValueValidator
from django.utils.translation import gettext_lazy as _
import uuid


class Department(models.Model):
    """
    Department model to store department information
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True, help_text=_("Department name"))
    description = models.TextField(blank=True, null=True, help_text=_("Department description"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'departments'
        ordering = ['name']
        verbose_name = _('Department')
        verbose_name_plural = _('Departments')

    def __str__(self):
        return self.name


class Employee(models.Model):
    """
    Employee model to store employee information
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, help_text=_("Employee name"))
    email = models.EmailField(
        max_length=254,
        validators=[EmailValidator(message=_('Enter a valid email address.'))],
        help_text=_("Employee email address")
    )
    age = models.IntegerField(
        validators=[MinValueValidator(18, message=_('Age must be at least 18.'))],
        help_text=_("Employee age")
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='employees',
        help_text=_("Employee department")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'employees'
        ordering = ['-created_at']
        verbose_name = _('Employee')
        verbose_name_plural = _('Employees')
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['department']),
            models.Index(fields=['name']),
        ]

    def __str__(self):
        return f"{self.name} - {self.department.name}"
