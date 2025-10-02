from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from django.core.validators import EmailValidator
from django.db.models import Q
from employees.models import Employee, Department


def field_length(fieldname):
    """
    Helper function to get max_length of a model field
    """
    field = next(field for field in Employee._meta.fields if field.name == fieldname)
    return field.max_length


class EmployeeSerializer(serializers.Serializer):
    """
    Serializer for Employee model with full details and explicit field definitions
    """
    uid = serializers.UUIDField(
        required=False,
        error_messages={
            'invalid': _('Please enter a valid employee ID')
        }
    )
    name = serializers.CharField(
        required=False,
        allow_blank=False,
        max_length=field_length("name"),
        error_messages={
            'required': _('Please enter employee name'),
            'blank': _('Please enter employee name'),
            'max_length': _('Employee name cannot exceed 200 characters')
        }
    )
    email = serializers.EmailField(
        required=False,
        allow_blank=False,
        max_length=field_length("email"),
        error_messages={
            'required': _('Please enter email address'),
            'blank': _('Please enter email address'),
            'invalid': _('Please enter a valid email address'),
            'max_length': _('Email address cannot exceed 254 characters')
        }
    )
    age = serializers.IntegerField(
        required=False,
        error_messages={
            'required': _('Please enter age'),
            'invalid': _('Please enter a valid age')
        }
    )
    department = serializers.PrimaryKeyRelatedField(
        required=False,
        queryset=Department.objects.all(),
        error_messages={
            'required': _('Please choose a department'),
            'null': _('Please choose a department'),
            'does_not_exist': _('Please choose a valid department')
        }
    )
    department_name_input = serializers.CharField(
        required=False,
        allow_blank=False,
        max_length=100,
        error_messages={
            'required': _('Please enter department name'),
            'blank': _('Please enter department name'),
            'max_length': _('Department name cannot exceed 100 characters')
        }
    )

    def validate(self, attrs):
        """
        Validate employee data for create and update operations
        """
        errors = {}
        request = self.context.get('request')
        uid = attrs.get('uid', None)

        # Check if this is an update operation
        if uid or self.instance:
            # Update validation
            employee_data = Employee.objects.filter(id=uid if uid else self.instance.id)
            if not employee_data.exists() and uid:
                errors['uid'] = _('Employee with this ID does not exist')
            self.context['employee_data'] = employee_data
        else:
            # Create validation - all required fields must be present
            if not attrs.get('name'):
                errors['name'] = _('Please enter employee name')

            if not attrs.get('email'):
                errors['email'] = _('Please enter email address')
            else:
                # Validate email format
                email_validator = EmailValidator(message=_('Please enter a valid email address'))
                try:
                    email_validator(attrs.get('email'))
                except Exception:
                    errors['email'] = _('Please enter a valid email address')

            if not attrs.get('age'):
                errors['age'] = _('Please enter age')

            # Department validation for creation
            if not attrs.get('department') and not attrs.get('department_name_input'):
                errors['department'] = _('Please choose a department or enter department name')

        # Age validation (for both create and update)
        age = attrs.get('age')
        if age is not None:
            if age < 18:
                errors['age'] = _('Age must be at least 18 years')
            elif age > 100:
                errors['age'] = _('Age cannot exceed 100 years')

        # Email uniqueness validation
        email = attrs.get('email')
        if email:
            email_query = Employee.objects.filter(email=email)
            if self.instance:
                email_query = email_query.exclude(id=self.instance.id)
            if email_query.exists():
                errors['email'] = _('An employee with this email address already exists')

        # Department validation - cannot provide both
        if attrs.get('department') and attrs.get('department_name_input'):
            errors['department'] = _('Please provide either department ID or department name, not both')

        # Store department data in context for create/update methods
        department = attrs.get('department')
        department_name_input = attrs.get('department_name_input')

        if department:
            self.context['department_obj'] = department
        elif department_name_input:
            # Get or create department by name
            dept, created = Department.objects.get_or_create(
                name=department_name_input.strip()
            )
            self.context['department_obj'] = dept

        if errors:
            raise serializers.ValidationError(errors)

        return super().validate(attrs)

    def create(self, validated_data):
        """
        Create new employee instance
        """
        # Remove fields that are not part of the model
        validated_data.pop('uid', None)
        validated_data.pop('department_name_input', None)

        # Get department from context (set in validate method)
        department = self.context.get('department_obj')
        if department:
            validated_data['department'] = department

        employee = Employee.objects.create(**validated_data)
        return employee

    def update(self, instance, validated_data):
        """
        Update employee with department handling
        """
        # Remove fields that are not part of the model
        validated_data.pop('uid', None)
        validated_data.pop('department_name_input', None)

        # Get department from context if provided
        department = self.context.get('department_obj')
        if department:
            instance.department = department

        # Update other fields
        if 'name' in validated_data:
            instance.name = validated_data['name']
        if 'email' in validated_data:
            instance.email = validated_data['email']
        if 'age' in validated_data:
            instance.age = validated_data['age']

        instance.save()
        return instance


class EmployeeListSerializer(serializers.ModelSerializer):
    """
    Serializer for employee list view with minimal fields
    """
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = Employee
        fields = ['id', 'name', 'email', 'age', 'department_name', 'created_at']
        read_only_fields = ['id', 'created_at']


class EmployeeUpdateSerializer(serializers.Serializer):
    """
    Serializer for employee update operations (PUT/PATCH)
    """
    uid = serializers.UUIDField(
        required=False,
        error_messages={
            'invalid': _('Please enter a valid employee ID')
        }
    )
    name = serializers.CharField(
        required=False,
        allow_blank=False,
        max_length=field_length("name"),
        error_messages={
            'blank': _('Please enter employee name'),
            'max_length': _('Employee name cannot exceed 200 characters')
        }
    )
    email = serializers.EmailField(
        required=False,
        allow_blank=False,
        max_length=field_length("email"),
        error_messages={
            'blank': _('Please enter email address'),
            'invalid': _('Please enter a valid email address'),
            'max_length': _('Email address cannot exceed 254 characters')
        }
    )
    age = serializers.IntegerField(
        required=False,
        error_messages={
            'invalid': _('Please enter a valid age')
        }
    )
    department = serializers.PrimaryKeyRelatedField(
        required=False,
        queryset=Department.objects.all(),
        error_messages={
            'null': _('Please choose a department'),
            'does_not_exist': _('Please choose a valid department')
        }
    )
    department_name_input = serializers.CharField(
        required=False,
        allow_blank=False,
        max_length=100,
        error_messages={
            'blank': _('Please enter department name'),
            'max_length': _('Department name cannot exceed 100 characters')
        }
    )

    def validate(self, attrs):
        """
        Validate employee data for update operations
        """
        errors = {}

        # Age validation
        age = attrs.get('age')
        if age is not None:
            if age < 18:
                errors['age'] = _('Age must be at least 18 years')
            elif age > 100:
                errors['age'] = _('Age cannot exceed 100 years')

        # Email uniqueness validation
        email = attrs.get('email')
        if email:
            email_query = Employee.objects.filter(email=email)
            if self.instance:
                email_query = email_query.exclude(id=self.instance.id)
            if email_query.exists():
                errors['email'] = _('An employee with this email address already exists')

        # Department validation - cannot provide both
        if attrs.get('department') and attrs.get('department_name_input'):
            errors['department'] = _('Please provide either department ID or department name, not both')

        # Store department data in context
        department = attrs.get('department')
        department_name_input = attrs.get('department_name_input')

        if department:
            self.context['department_obj'] = department
        elif department_name_input:
            dept, created = Department.objects.get_or_create(
                name=department_name_input.strip()
            )
            self.context['department_obj'] = dept

        if errors:
            raise serializers.ValidationError(errors)

        return super().validate(attrs)

    def update(self, instance, validated_data):
        """
        Update employee with department handling
        """
        # Remove fields that are not part of the model
        validated_data.pop('uid', None)
        validated_data.pop('department_name_input', None)

        # Get department from context if provided
        department = self.context.get('department_obj')
        if department:
            instance.department = department

        # Update other fields
        if 'name' in validated_data:
            instance.name = validated_data['name']
        if 'email' in validated_data:
            instance.email = validated_data['email']
        if 'age' in validated_data:
            instance.age = validated_data['age']

        instance.save()
        return instance
