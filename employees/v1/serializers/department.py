"""
Department Serializers for handling department data validation and serialization
Implements explicit field definitions with detailed error messages
"""

from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from employees.models import Department


class DepartmentSerializer(serializers.Serializer):
    """
    Serializer for Department model with full details
    Used for create and retrieve operations
    """
    id = serializers.UUIDField(
        required=False,
        read_only=True,
        error_messages={
            'invalid': _('Please enter a valid department ID')
        }
    )
    
    name = serializers.CharField(
        max_length=100,
        required=True,
        error_messages={
            'required': _('Please enter department name'),
            'blank': _('Department name cannot be blank'),
            'max_length': _('Department name cannot exceed 100 characters')
        }
    )
    
    description = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
        error_messages={
            'invalid': _('Please enter a valid description')
        }
    )
    
    created_at = serializers.DateTimeField(
        required=False,
        read_only=True
    )
    
    updated_at = serializers.DateTimeField(
        required=False,
        read_only=True
    )

    def validate_name(self, value):
        """
        Validate department name for uniqueness
        """
        if not value or not value.strip():
            raise serializers.ValidationError(_('Please enter department name'))
        
        # Check for uniqueness
        department_id = self.instance.id if self.instance else None
        
        # Check if department with this name already exists (excluding current instance for updates)
        existing_dept = Department.objects.filter(name__iexact=value.strip())
        if department_id:
            existing_dept = existing_dept.exclude(id=department_id)
        
        if existing_dept.exists():
            raise serializers.ValidationError(_('Department with this name already exists'))
        
        return value.strip()

    def validate(self, data):
        """
        Centralized validation for all fields
        Ensures data integrity and business rules
        """
        errors = {}
        
        # Validate name if provided
        if 'name' in data:
            name = data.get('name', '').strip()
            if not name:
                errors['name'] = _('Please enter department name')
            elif len(name) > 100:
                errors['name'] = _('Department name cannot exceed 100 characters')
        
        # If there are validation errors, raise them
        if errors:
            raise serializers.ValidationError(errors)
        
        return data

    def create(self, validated_data):
        """
        Create and return a new Department instance
        """
        return Department.objects.create(**validated_data)

    def update(self, instance, validated_data):
        """
        Update and return an existing Department instance
        """
        instance.name = validated_data.get('name', instance.name)
        instance.description = validated_data.get('description', instance.description)
        instance.save()
        return instance


class DepartmentListSerializer(serializers.Serializer):
    """
    Serializer for listing departments
    Returns minimal information for list views
    """
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=100)
    description = serializers.CharField(allow_blank=True, allow_null=True)
    employee_count = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(read_only=True)

    def get_employee_count(self, obj):
        """
        Get the count of employees in this department
        """
        return obj.employees.count()


class DepartmentUpdateSerializer(serializers.Serializer):
    """
    Serializer for updating departments
    Allows partial updates with validation
    """
    name = serializers.CharField(
        max_length=100,
        required=False,
        error_messages={
            'blank': _('Department name cannot be blank'),
            'max_length': _('Department name cannot exceed 100 characters')
        }
    )
    
    description = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
        error_messages={
            'invalid': _('Please enter a valid description')
        }
    )

    def validate_name(self, value):
        """
        Validate department name for uniqueness during update
        """
        if not value or not value.strip():
            raise serializers.ValidationError(_('Please enter department name'))
        
        # Check for uniqueness (excluding current instance)
        department_id = self.instance.id if self.instance else None
        
        existing_dept = Department.objects.filter(name__iexact=value.strip())
        if department_id:
            existing_dept = existing_dept.exclude(id=department_id)
        
        if existing_dept.exists():
            raise serializers.ValidationError(_('Department with this name already exists'))
        
        return value.strip()

    def validate(self, data):
        """
        Centralized validation for update operations
        """
        errors = {}
        
        # Validate name if provided
        if 'name' in data:
            name = data.get('name', '').strip()
            if not name:
                errors['name'] = _('Please enter department name')
            elif len(name) > 100:
                errors['name'] = _('Department name cannot exceed 100 characters')
        
        # If there are validation errors, raise them
        if errors:
            raise serializers.ValidationError(errors)
        
        return data

    def update(self, instance, validated_data):
        """
        Update and return an existing Department instance
        """
        instance.name = validated_data.get('name', instance.name)
        instance.description = validated_data.get('description', instance.description)
        instance.save()
        return instance

