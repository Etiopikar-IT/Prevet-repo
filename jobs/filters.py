import django_filters

from .models import Job


class JobFilter(django_filters.FilterSet):

    # Text / location
    location = django_filters.CharFilter(
        field_name="location",
        lookup_expr="icontains",
    )

    company = django_filters.NumberFilter(
        field_name="company_id",
    )

    company_name = django_filters.CharFilter(
        field_name="company__company_name",
        lookup_expr="icontains",
    )

    employment_type = django_filters.CharFilter(
        field_name="employment_type",
    )

    status = django_filters.CharFilter(
        field_name="status",
    )

    salary_currency = django_filters.CharFilter(
        field_name="salary_currency",
        lookup_expr="iexact",
    )

    # Salary filters
    min_salary = django_filters.NumberFilter(
        field_name="salary_min",
        lookup_expr="gte",
    )

    max_salary = django_filters.NumberFilter(
        field_name="salary_max",
        lookup_expr="lte",
    )

    # Deadline filters
    deadline_before = django_filters.DateFilter(
        field_name="application_deadline",
        lookup_expr="lte",
    )

    deadline_after = django_filters.DateFilter(
        field_name="application_deadline",
        lookup_expr="gte",
    )

    # Created date filters
    created_after = django_filters.DateTimeFilter(
        field_name="created_at",
        lookup_expr="gte",
    )

    created_before = django_filters.DateTimeFilter(
        field_name="created_at",
        lookup_expr="lte",
    )

    class Meta:
        model = Job

        fields = [
            "location",
            "company",
            "company_name",
            "employment_type",
            "status",
            "salary_currency",
            "min_salary",
            "max_salary",
            "deadline_before",
            "deadline_after",
            "created_after",
            "created_before",
        ]