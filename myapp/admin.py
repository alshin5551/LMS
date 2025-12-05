from django.contrib import admin
from .models import CustomUser, Ticket, Agent

admin.site.register(CustomUser)
admin.site.register(Ticket)
admin.site.register(Agent)