# Run with: python manage.py shell < part4_practice.py
# Note: Task 4.2 grants a real 10% raise each time this script runs.
import django.db
from django.db.models import F, Q
from core.models import Course, Employee

print("=== Task 4.1: Q objects ===")
# Query 1: employees in IT department OR earning > $70,000
query_or = Employee.objects.filter(
    Q(department__code="IT") | Q(salary__gt=70000)
)
print("OR Query Results:", list(query_or))
print("SQL:", query_or.query)

# Query 2: employees named "John" AND NOT in HR department
query_not = Employee.objects.filter(
    Q(first_name__icontains="John") & ~Q(department__code="HR")
)
print("AND NOT Query Results:", list(query_not))

print("\n=== Task 4.2: F expressions ===")
# 10% salary increase directly inside the DB engine (atomic)
Employee.objects.filter(department__code="IT").update(salary=F('salary') * 1.10)
for emp in Employee.objects.filter(department__code="IT"):
    print(f"{emp.first_name} New Salary: {emp.salary}")

print("\n=== Task 4.3: N+1 problem (unoptimized) ===")
django.db.reset_queries()
employees = Employee.objects.all()
for emp in employees:
    print(f"Employee: {emp.first_name}, Department: {emp.department.name}")
print(f"Total Queries Executed (Unoptimized): {len(django.db.connection.queries)}")

print("\n--- Solution 1: select_related() ---")
django.db.reset_queries()
optimized_employees = Employee.objects.select_related('department').all()
for emp in optimized_employees:
    print(f"Employee: {emp.first_name}, Department: {emp.department.name}")
print(f"Total Queries with select_related: {len(django.db.connection.queries)}")

print("\n--- Solution 2: prefetch_related() ---")
django.db.reset_queries()
courses = Course.objects.prefetch_related('attendees').all()
for course in courses:
    attendee_names = [emp.first_name for emp in course.attendees.all()]
    print(f"Course: {course.code}, Attendees: {', '.join(attendee_names)}")
print(f"Total Queries with prefetch_related: {len(django.db.connection.queries)}")
