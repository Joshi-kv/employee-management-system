import csv
import json
from rest_framework import viewsets, status
from rest_framework.response import Response
from django.http import HttpResponse, Http404
from django.utils.translation import gettext_lazy as _
from django.db.models import Q
from django.db import transaction
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from employees.models import Employee
from employees.v1.serializers.employee import (
    EmployeeSerializer,
    EmployeeListSerializer,
    EmployeeUpdateSerializer
)


class EmployeeViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing employee records with CRUD operations
    Handles employee creation, retrieval, updates, deletion, and export functionality
    """
    queryset = Employee.objects.select_related('department').all()

    def get_serializer_class(self):
        """
        Return appropriate serializer class based on the current action
        Uses dictionary mapping for efficient serializer selection
        """
        group_serializer = {
            'post': EmployeeSerializer,
            'list': EmployeeListSerializer,
            'retrieve': EmployeeSerializer,
            'put': EmployeeUpdateSerializer,
            'patch': EmployeeUpdateSerializer,
            'export_employees': EmployeeListSerializer,
        }
        if self.action in group_serializer.keys():
            return group_serializer[self.action]
        return EmployeeSerializer

    def get_queryset(self):
        """
        Filter queryset based on query parameters
        """
        queryset = Employee.objects.select_related('department').all()
        
        # Filter by department name
        department = self.request.query_params.get('department', None)
        if department:
            queryset = queryset.filter(department__name__iexact=department)
        
        # Search by name
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | 
                Q(email__icontains=search)
            )
        
        return queryset

    def list(self, request):
        """
        Handle GET requests to list all employees with pagination
        Returns paginated list of employees with optional filtering and search
        """

        try:
            queryset = self.get_queryset()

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
            
            serializer = self.get_serializer(page_obj, many=True, context={'request': request})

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
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

    def retrieve(self, request, pk=None):
        """
        Handle GET requests to retrieve a specific employee
        Returns detailed information about a single employee
        """
        try:
            employee = Employee.objects.select_related('department').get(pk=pk)
            serializer = self.get_serializer(employee, context={'request': request})
            return Response({
                'result': 'success',
                'message': _('Employee retrieved successfully.'),
                'records': serializer.data
            }, status=status.HTTP_200_OK)
        except Employee.DoesNotExist:
            return Response({
                'result': 'failure',
                'message': _('Employee not found.')
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'result': 'failure',
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

    def post(self, request):
        """
        Handle POST requests to create a new employee
        Validates input data and creates employee record with associated department
        """
        response = {}
        status_code = status.HTTP_201_CREATED

        try:
            # Wrap database operations in a transaction for data integrity
            with transaction.atomic():
                serializer = self.get_serializer(data=request.data, context={'request': request})
                if serializer.is_valid():
                    serializer.save()
                    response['result'], response['message'], response['records'] = 'success', _('Employee created successfully.'), serializer.data
                else:
                    # Flatten error messages to single strings for better readability
                    response['result'], response['errors'], status_code = 'failure', {key: serializer.errors[key][0] if isinstance(serializer.errors[key], list) else serializer.errors[key] for key in serializer.errors.keys()}, status.HTTP_400_BAD_REQUEST
                    response['message'] = _('Failed to create employee.')
        except Exception as e:
            response['result'], response['message'] = 'failure', str(e)
            status_code = status.HTTP_400_BAD_REQUEST

        return Response(response, status=status_code)

    def put(self, request, pk=None):
        """
        Handle PUT requests for full employee updates
        Requires all employee fields to be provided in the request
        """
        response = {}
        status_code = status.HTTP_200_OK

        if not pk:
            response['result'], response['message'] = 'failure', _('Employee ID is required.')
            return Response(response, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Wrap database operations in a transaction for data integrity
            with transaction.atomic():
                try:
                    employee = Employee.objects.select_related('department').get(pk=pk)
                except Employee.DoesNotExist:
                    response['result'], response['message'] = 'failure', _('Employee not found.')
                    return Response(response, status=status.HTTP_404_NOT_FOUND)

                serializer = self.get_serializer(employee, data=request.data, partial=False, context={'request': request})

                if serializer.is_valid():
                    employee = serializer.save()
                    # Return full employee details in response
                    self.action = 'retrieve'
                    response_serializer_class = self.get_serializer_class()
                    response_serializer = response_serializer_class(employee, context={'request': request})
                    response['result'], response['message'], response['records'] = 'success', _('Employee updated successfully.'), response_serializer.data
                else:
                    # Flatten error messages to single strings for better readability
                    response['result'], response['errors'], status_code = 'failure', {key: serializer.errors[key][0] if isinstance(serializer.errors[key], list) else serializer.errors[key] for key in serializer.errors.keys()}, status.HTTP_400_BAD_REQUEST
                    response['message'] = _('Failed to update employee.')
        except Exception as e:
            response['result'], response['message'] = 'failure', str(e)
            status_code = status.HTTP_400_BAD_REQUEST

        return Response(response, status=status_code)

    def patch(self, request, pk=None):
        """
        Handle PATCH requests for partial employee updates
        Only provided fields will be updated, others remain unchanged
        """
        self.action = 'patch'
        response = {}
        status_code = status.HTTP_200_OK

        if not pk:
            response['result'], response['message'] = 'failure', _('Employee ID is required.')
            return Response(response, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Wrap database operations in a transaction for data integrity
            with transaction.atomic():
                try:
                    employee = Employee.objects.select_related('department').get(pk=pk)
                except Employee.DoesNotExist:
                    response['result'], response['message'] = 'failure', _('Employee not found.')
                    return Response(response, status=status.HTTP_404_NOT_FOUND)

                serializer = self.get_serializer(employee, data=request.data, partial=True, context={'request': request})

                if serializer.is_valid():
                    employee = serializer.save()
                    # Return full employee details in response
                    self.action = 'retrieve'
                    response_serializer_class = self.get_serializer_class()
                    response_serializer = response_serializer_class(employee, context={'request': request})
                    response['result'], response['message'], response['records'] = 'success', _('Employee updated successfully.'), response_serializer.data
                else:
                    # Flatten error messages to single strings for better readability
                    response['result'], response['errors'], status_code = 'failure', {key: serializer.errors[key][0] if isinstance(serializer.errors[key], list) else serializer.errors[key] for key in serializer.errors.keys()}, status.HTTP_400_BAD_REQUEST
                    response['message'] = _('Failed to update employee.')
        except Exception as e:
            response['result'], response['message'] = 'failure', str(e)
            status_code = status.HTTP_400_BAD_REQUEST

        return Response(response, status=status_code)

    def delete(self, request, pk=None):
        """
        Handle DELETE requests to remove an employee
        Permanently deletes the employee record from the database
        """
        response = {}
        status_code = status.HTTP_200_OK

        if not pk:
            response['result'], response['message'] = 'failure', _('Employee ID is required.')
            return Response(response, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Wrap database operations in a transaction for data integrity
            with transaction.atomic():
                try:
                    employee = Employee.objects.get(pk=pk)
                    employee_name = employee.name
                    employee.delete()
                    response['result'], response['message'] = 'success', _(f'Employee "{employee_name}" deleted successfully.')
                except Employee.DoesNotExist:
                    response['result'], response['message'] = 'failure', _('Employee not found.')
                    status_code = status.HTTP_404_NOT_FOUND
        except Exception as e:
            response['result'], response['message'] = 'failure', str(e)
            status_code = status.HTTP_400_BAD_REQUEST

        return Response(response, status=status_code)

    def export_employees(self, request):
        """
        Export employees to CSV or JSON format
        GET /employees/export?export_format=csv
        GET /employees/export?export_format=json
        """
        self.request = request
        # Use query_params if available (DRF), otherwise use GET (Django)
        query_params = getattr(request, 'query_params', request.GET)
        export_format = query_params.get('export_format', 'json').lower()
        queryset = self.get_queryset()

        if export_format == 'csv':
            # Create CSV response
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename="employees.csv"'

            writer = csv.writer(response)
            writer.writerow(['ID', 'Name', 'Email', 'Age', 'Department', 'Created At'])

            for employee in queryset:
                writer.writerow([
                    str(employee.id),
                    employee.name,
                    employee.email,
                    employee.age,
                    employee.department.name,
                    employee.created_at.strftime('%Y-%m-%d %H:%M:%S')
                ])

            return response
        
        elif export_format == 'json':
            # Create JSON response
            self.action = 'export_employees'
            serializer_class = self.get_serializer_class()
            serializer = serializer_class(queryset, many=True)
            response = HttpResponse(
                json.dumps(serializer.data, indent=2),
                content_type='application/json'
            )
            response['Content-Disposition'] = 'attachment; filename="employees.json"'
            return response
        
        else:
            return Response({
                'result': 'failure',
                'message': _('Invalid export_format. Use "csv" or "json".')
            }, status=status.HTTP_400_BAD_REQUEST)
