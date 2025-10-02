"""
Department ViewSet for managing department records
Implements CRUD operations with explicit HTTP method handlers
"""

from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db import transaction
from django.utils.translation import gettext_lazy as _
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from employees.models import Department
from employees.v1.serializers.department import (
    DepartmentSerializer,
    DepartmentListSerializer,
    DepartmentUpdateSerializer
)


class DepartmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing department records with CRUD operations
    Handles department creation, retrieval, updates, deletion, and listing functionality
    """
    queryset = Department.objects.all()

    def get_serializer_class(self):
        """
        Return appropriate serializer class based on the current action
        Uses dictionary mapping for efficient serializer selection
        """
        group_serializer = {
            'create': DepartmentSerializer,
            'list': DepartmentListSerializer,
            'retrieve': DepartmentSerializer,
            'update': DepartmentUpdateSerializer,
            'partial_update': DepartmentUpdateSerializer,
        }
        if self.action in group_serializer.keys():
            return group_serializer[self.action]

    def list(self, request):
        """
        Handle GET requests to list all departments with pagination
        Returns paginated list of departments with optional search and filtering
        
        Query Parameters:
        - page: Page number for pagination (default: 1)
        - page_size: Number of items per page (default: 10)
        - search: Search term to filter departments by name
        """
        
        try:
            # Get all departments
            queryset = Department.objects.all()
            
            # Apply search filter if provided
            search_query = request.query_params.get('search', None)
            if search_query:
                queryset = queryset.filter(name__icontains=search_query)
            
            # Get pagination parameters
            page_number = request.query_params.get('page', 1)
            page_size = request.query_params.get('page_size', 10)
            
            # Create paginator
            paginator = Paginator(queryset, page_size)
            
            try:
                page_obj = paginator.page(page_number)
            except PageNotAnInteger:
                page_obj = paginator.page(1)
            except EmptyPage:
                page_obj = paginator.page(paginator.num_pages)
            
            # Serialize the data
            serializer = self.get_serializer(page_obj.object_list, many=True)
            
            # Build response with pagination info
            return Response({
                'result': 'success',
                'response': serializer.data,
                'count': paginator.count,
                'has_next': page_obj.has_next(),
                'has_previous': page_obj.has_previous(),
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'result': 'failure',
                'message': _('Failed to retrieve departments.'),
                'errors': {'detail': str(e)}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def retrieve(self, request, pk=None):
        """
        Handle GET requests to retrieve a specific department
        Returns detailed information about a single department
        """

        try:
            department = Department.objects.get(pk=pk)
        except Department.DoesNotExist:
            return Response({
                'result': 'failure',
                'message': _('Department not found.'),
                'errors': {'detail': _('Department with this ID does not exist.')}
            }, status=status.HTTP_404_NOT_FOUND)
        serializer = self.get_serializer(department)
        
        return Response({
            'result': 'success',
            'message': _('Department retrieved successfully.'),
            'records': serializer.data
        }, status=status.HTTP_200_OK)

    def create(self, request):
        """
        Handle POST requests to create a new department
        Validates input data and creates department record
        """

        try:
            with transaction.atomic():
                serializer = self.get_serializer(data=request.data)

                if not serializer.is_valid():
                    # Flatten errors to single messages
                    errors = {}
                    for field, error_list in serializer.errors.items():
                        if isinstance(error_list, list) and len(error_list) > 0:
                            errors[field] = error_list[0]
                        else:
                            errors[field] = str(error_list)

                    return Response({
                        'result': 'failure',
                        'errors': errors,
                        'message': _('Failed to create department.')
                    }, status=status.HTTP_400_BAD_REQUEST)

                # Save the department
                serializer.save()

                return Response({
                    'result': 'success',
                    'message': _('Department created successfully.'),
                    'records': serializer.data
                }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({
                'result': 'failure',
                'message': _('An error occurred while creating the department.'),
                'errors': {'detail': str(e)}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def update(self, request, pk=None):
        """
        Handle PUT requests for full department updates
        Requires all department fields to be provided in the request
        """

        try:
            department = Department.objects.get(pk=pk)
        except Department.DoesNotExist:
            return Response({
                'result': 'failure',
                'message': _('Department not found.'),
                'errors': {'detail': _('Department with this ID does not exist.')}
            }, status=status.HTTP_404_NOT_FOUND)

        try:
            with transaction.atomic():
                serializer = self.get_serializer(department, data=request.data, partial=False)

                if not serializer.is_valid():
                    # Flatten errors to single messages
                    errors = {}
                    for field, error_list in serializer.errors.items():
                        if isinstance(error_list, list) and len(error_list) > 0:
                            errors[field] = error_list[0]
                        else:
                            errors[field] = str(error_list)

                    return Response({
                        'result': 'failure',
                        'errors': errors,
                        'message': _('Failed to update department.')
                    }, status=status.HTTP_400_BAD_REQUEST)

                # Save the updated department
                serializer.save()

                return Response({
                    'result': 'success',
                    'message': _('Department updated successfully.'),
                    'records': serializer.data
                }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                'result': 'failure',
                'message': _('An error occurred while updating the department.'),
                'errors': {'detail': str(e)}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def partial_update(self, request, pk=None):
        """
        Handle PATCH requests for partial department updates
        Only provided fields will be updated, others remain unchanged
        """

        try:
            department = Department.objects.get(pk=pk)
        except Department.DoesNotExist:
            return Response({
                'result': 'failure',
                'message': _('Department not found.'),
                'errors': {'detail': _('Department with this ID does not exist.')}
            }, status=status.HTTP_404_NOT_FOUND)

        try:
            with transaction.atomic():
                serializer = self.get_serializer(department, data=request.data, partial=True)

                if not serializer.is_valid():
                    # Flatten errors to single messages
                    errors = {}
                    for field, error_list in serializer.errors.items():
                        if isinstance(error_list, list) and len(error_list) > 0:
                            errors[field] = error_list[0]
                        else:
                            errors[field] = str(error_list)

                    return Response({
                        'result': 'failure',
                        'errors': errors,
                        'message': _('Failed to update department.')
                    }, status=status.HTTP_400_BAD_REQUEST)

                # Save the updated department
                serializer.save()

                return Response({
                    'result': 'success',
                    'message': _('Department updated successfully.'),
                    'records': serializer.data
                }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                'result': 'failure',
                'message': _('An error occurred while updating the department.'),
                'errors': {'detail': str(e)}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def destroy(self, request, pk=None):
        """
        Handle DELETE requests to remove a department
        Permanently deletes the department record from the database
        Note: This will also delete all employees in this department due to CASCADE
        """
        try:
            department = Department.objects.get(pk=pk)
        except Department.DoesNotExist:
            return Response({
                'result': 'failure',
                'message': _('Department not found.'),
                'errors': {'detail': _('Department with this ID does not exist.')}
            }, status=status.HTTP_404_NOT_FOUND)

        try:
            with transaction.atomic():
                department_name = department.name
                employee_count = department.employees.count()

                # Delete the department (will cascade to employees)
                department.delete()

                message = _('Department "{}" deleted successfully.').format(department_name)

                return Response({
                    'result': 'success',
                    'message': message
                }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                'result': 'failure',
                'message': _('An error occurred while deleting the department.'),
                'errors': {'detail': str(e)}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

