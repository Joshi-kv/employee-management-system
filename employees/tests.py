from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from employees.models import Employee, Department
import json


class DepartmentModelTest(TestCase):
    """Test cases for Department model"""

    def setUp(self):
        self.department = Department.objects.create(
            name="Engineering",
            description="Engineering Department"
        )

    def test_department_creation(self):
        """Test department is created successfully"""
        self.assertEqual(self.department.name, "Engineering")
        self.assertEqual(self.department.description, "Engineering Department")
        self.assertIsNotNone(self.department.id)

    def test_department_str(self):
        """Test department string representation"""
        self.assertEqual(str(self.department), "Engineering")


class EmployeeModelTest(TestCase):
    """Test cases for Employee model"""

    def setUp(self):
        self.department = Department.objects.create(name="HR")
        self.employee = Employee.objects.create(
            name="John Doe",
            email="john@example.com",
            age=30,
            department=self.department
        )

    def test_employee_creation(self):
        """Test employee is created successfully"""
        self.assertEqual(self.employee.name, "John Doe")
        self.assertEqual(self.employee.email, "john@example.com")
        self.assertEqual(self.employee.age, 30)
        self.assertEqual(self.employee.department, self.department)
        self.assertIsNotNone(self.employee.id)

    def test_employee_str(self):
        """Test employee string representation"""
        self.assertEqual(str(self.employee), "John Doe - HR")


class EmployeeAPITest(APITestCase):
    """Test cases for Employee API endpoints"""

    def setUp(self):
        self.client = APIClient()
        self.department = Department.objects.create(name="IT")
        self.employee_data = {
            "name": "Jane Smith",
            "email": "jane@example.com",
            "age": 28,
            "department_name_input": "IT"
        }

    def test_create_employee_success(self):
        """Test creating an employee successfully"""
        url = reverse('employees:employee-create')
        response = self.client.post(url, self.employee_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 'success')
        self.assertEqual(response.data['records']['name'], 'Jane Smith')
        self.assertEqual(response.data['records']['email'], 'jane@example.com')
        self.assertEqual(response.data['records']['age'], 28)

    def test_create_employee_missing_name(self):
        """Test creating employee without name fails"""
        url = reverse('employees:employee-create')
        data = self.employee_data.copy()
        del data['name']
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['result'], 'failure')
        self.assertIn('name', response.data['errors'])

    def test_create_employee_invalid_email(self):
        """Test creating employee with invalid email fails"""
        url = reverse('employees:employee-create')
        data = self.employee_data.copy()
        data['email'] = 'invalid-email'
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['result'], 'failure')

    def test_create_employee_age_below_18(self):
        """Test creating employee with age below 18 fails"""
        url = reverse('employees:employee-create')
        data = self.employee_data.copy()
        data['age'] = 17
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['result'], 'failure')

    def test_create_employee_missing_department(self):
        """Test creating employee without department fails"""
        url = reverse('employees:employee-create')
        data = self.employee_data.copy()
        del data['department_name_input']
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['result'], 'failure')

    def test_list_employees_empty(self):
        """Test listing employees when none exist"""
        url = reverse('employees:employee-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 0)

    def test_list_employees(self):
        """Test listing employees"""
        # Create employees
        Employee.objects.create(
            name="Alice",
            email="alice@example.com",
            age=25,
            department=self.department
        )
        Employee.objects.create(
            name="Bob",
            email="bob@example.com",
            age=30,
            department=self.department
        )

        url = reverse('employees:employee-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)

    def test_filter_employees_by_department(self):
        """Test filtering employees by department"""
        dept_sales = Department.objects.create(name="Sales")
        Employee.objects.create(
            name="Alice",
            email="alice@example.com",
            age=25,
            department=self.department
        )
        Employee.objects.create(
            name="Bob",
            email="bob@example.com",
            age=30,
            department=dept_sales
        )

        url = reverse('employees:employee-list')
        response = self.client.get(url, {'department': 'IT'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['department_name'], 'IT')

    def test_search_employees_by_name(self):
        """Test searching employees by name"""
        Employee.objects.create(
            name="Alice Johnson",
            email="alice@example.com",
            age=25,
            department=self.department
        )
        Employee.objects.create(
            name="Bob Smith",
            email="bob@example.com",
            age=30,
            department=self.department
        )

        url = reverse('employees:employee-list')
        response = self.client.get(url, {'search': 'Alice'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['name'], 'Alice Johnson')

    def test_retrieve_employee(self):
        """Test retrieving a single employee"""
        employee = Employee.objects.create(
            name="Charlie",
            email="charlie@example.com",
            age=35,
            department=self.department
        )

        url = reverse('employees:employee-detail', kwargs={'pk': employee.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 'success')
        self.assertEqual(response.data['records']['name'], 'Charlie')

    def test_retrieve_nonexistent_employee(self):
        """Test retrieving a non-existent employee returns 404"""
        url = reverse('employees:employee-detail', kwargs={'pk': '00000000-0000-0000-0000-000000000000'})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_employee(self):
        """Test updating an employee"""
        employee = Employee.objects.create(
            name="David",
            email="david@example.com",
            age=40,
            department=self.department
        )

        url = reverse('employees:employee-update', kwargs={'pk': employee.id})
        updated_data = {
            "name": "David Updated",
            "email": "david.updated@example.com",
            "age": 41,
            "department_id": str(self.department.id)
        }
        response = self.client.put(url, updated_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 'success')
        self.assertEqual(response.data['records']['name'], 'David Updated')
        self.assertEqual(response.data['records']['age'], 41)

    def test_partial_update_employee(self):
        """Test partially updating an employee"""
        employee = Employee.objects.create(
            name="Eve",
            email="eve@example.com",
            age=28,
            department=self.department
        )

        url = reverse('employees:employee-update', kwargs={'pk': employee.id})
        updated_data = {"age": 29}
        response = self.client.patch(url, updated_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 'success')
        self.assertEqual(response.data['records']['age'], 29)
        self.assertEqual(response.data['records']['name'], 'Eve')  # Name unchanged

    def test_update_nonexistent_employee(self):
        """Test updating a non-existent employee returns 404"""
        url = reverse('employees:employee-update', kwargs={'pk': '00000000-0000-0000-0000-000000000000'})
        updated_data = {"name": "Test"}
        response = self.client.put(url, updated_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_employee(self):
        """Test deleting an employee"""
        employee = Employee.objects.create(
            name="Frank",
            email="frank@example.com",
            age=45,
            department=self.department
        )

        url = reverse('employees:employee-delete', kwargs={'pk': employee.id})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 'success')
        self.assertFalse(Employee.objects.filter(id=employee.id).exists())

    def test_delete_nonexistent_employee(self):
        """Test deleting a non-existent employee returns 404"""
        url = reverse('employees:employee-delete', kwargs={'pk': '00000000-0000-0000-0000-000000000000'})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_export_employees_json(self):
        """Test exporting employees to JSON"""
        Employee.objects.create(
            name="Grace",
            email="grace@example.com",
            age=32,
            department=self.department
        )

        # Test JSON export using direct URL construction
        url = '/api/v1/employees/export/'
        response = self.client.get(url, {'export_format': 'json'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'application/json')

    def test_export_employees_csv(self):
        """Test exporting employees to CSV"""
        Employee.objects.create(
            name="Henry",
            email="henry@example.com",
            age=28,
            department=self.department
        )

        # Test CSV export
        url = '/api/v1/employees/export/'
        response = self.client.get(url, {'export_format': 'csv'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'text/csv')
        # Check that CSV contains header row
        self.assertIn(b'ID,Name,Email,Age,Department,Created At', response.content)
        # Check that CSV contains employee data
        self.assertIn(b'Henry', response.content)
        self.assertIn(b'henry@example.com', response.content)

    def test_duplicate_email_validation(self):
        """Test that duplicate emails are not allowed"""
        Employee.objects.create(
            name="User1",
            email="duplicate@example.com",
            age=25,
            department=self.department
        )

        url = reverse('employees:employee-create')
        data = {
            "name": "User2",
            "email": "duplicate@example.com",
            "age": 30,
            "department_id": str(self.department.id)
        }
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['result'], 'failure')
