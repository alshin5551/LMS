from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid

# ✅ Custom User Model (Handling Users & Agents)
class CustomUser(AbstractUser):
    is_agent = models.BooleanField(default=False)  # ✅ Determines if the user is an agent
    is_admin = models.BooleanField(default=False)  # ✅ Distinguishes admins

    groups = models.ManyToManyField(
        "auth.Group",
        related_name="customuser_groups"  # ✅ Fix conflict
    )
    user_permissions = models.ManyToManyField(
        "auth.Permission",
        related_name="customuser_permissions"  # ✅ Fix conflict
    )

# ✅ Agent Model (Tracks Assigned Tickets)
class Agent(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    assigned_tickets = models.ManyToManyField("Ticket", blank=True, related_name="agent_assigned_tickets")  # ✅ Unique related_name

    def __str__(self):
        return self.user.username

# ✅ Ticket Status Choices
class TicketStatus(models.TextChoices):
    OPEN = "Open", "Open"
    IN_PROGRESS = "In Progress", "In Progress"
    RESOLVED = "Resolved", "Resolved"

# ✅ Ticket Model (Handles User Issues)
class Ticket(models.Model):
    ticket_id = models.CharField(max_length=10, unique=True, default=uuid.uuid4().hex[:8])  # ✅ Unique ID
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)  # ✅ Ticket creator
    assigned_agent = models.ForeignKey(Agent, on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets")  # ✅ Link directly to Agent
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    title = models.CharField(max_length=255)
    description = models.TextField()
    priority = models.CharField(max_length=20, choices=[
        ("Low", "Low"),
        ("Medium", "Medium"),
        ("High", "High"),
    ])
    category = models.CharField(max_length=50, choices=[
        ("LMS Login Access", "LMS Login Access"),
        ("Content Issue", "Content Issue"),
        ("Technical Error", "Technical Error"),
    ])
    status = models.CharField(max_length=50, choices=TicketStatus.choices, default=TicketStatus.OPEN)  # ✅ Enum-based status
    created_at = models.DateTimeField(auto_now_add=True)  # ✅ Tracks ticket creation time
    updated_at = models.DateTimeField(auto_now=True)  # ✅ Tracks last modification time
    screenshots = models.ImageField(upload_to="screenshots/", blank=True, null=True)
    recordings = models.FileField(upload_to="recordings/", blank=True, null=True)

    def __str__(self):
        return f"{self.ticket_id} - {self.title} - {self.status}"