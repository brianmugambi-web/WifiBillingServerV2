from django.contrib import admin
from billing.models import Feature, Plan, Session, Payment
# Register your models here.
admin.site.register(Plan)
admin.site.register(Feature)
admin.site.register(Session)
admin.site.register(Payment)
