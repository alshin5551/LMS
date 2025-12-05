from django.shortcuts import render

def lms_assist_hub(request):
    return render(request, 'home.html')

def user_login(request):
    return render(request, 'user_login.html')

def agent_login(request):
    return render(request, 'agent_login.html')

from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from .models import CustomUser  # ✅ Import the correct CustomUser model

def user_login(request):
    error = None
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            user = CustomUser.objects.get(username=email)  # ✅ Use CustomUser, NOT User
            authenticated_user = authenticate(request, username=user.username, password=password)
        except CustomUser.DoesNotExist:
            error = "❌ No user found with this email."
            return render(request, "user_login.html", {"error": error})

        if authenticated_user:
            login(request, authenticated_user)
            return redirect("user_info")  # ✅ Redirect upon successful login
        else:
            error = "❌ Authentication failed. Please check your credentials."

    return render(request, "user_login.html", {"error": error})

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.contrib import messages

from .models import CustomUser  # ✅ Import your custom user model

def register(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            messages.error(request, "Passwords do not match!")
            return redirect("register")

        # ✅ Use CustomUser instead of User
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "Email already exists!")
            return redirect("register")

        # ✅ Use create_user correctly
        user = CustomUser.objects.create_user(username=email, email=email, password=password1)
        user.save()

        messages.success(request, "Registered successfully! Please log in.")
        return redirect("register")  

    return render(request, "register.html")


#raise ticket view
# from django.core.mail import send_mail
# from django.shortcuts import render, redirect
# from django.contrib import messages
# from .models import Ticket
# import uuid

# def raise_ticket(request):
#     if request.method == "POST":
#         user = request.user if request.user.is_authenticated else None
#         name = request.POST.get("name")
#         email = request.POST.get("email")
#         phone = request.POST.get("phone")
#         title = request.POST.get("title")
#         description = request.POST.get("description")
#         priority = request.POST.get("priority")
#         category = request.POST.get("category")
#         screenshots = request.FILES.get("screenshots")
#         recordings = request.FILES.get("recordings")

#         ticket_id = str(uuid.uuid4())[:8]

#         try:
#             ticket = Ticket.objects.create(
#                 user=user,
#                 ticket_id=ticket_id,
#                 name=name,
#                 email=email,
#                 phone=phone,
#                 title=title,
#                 description=description,
#                 priority=priority,
#                 category=category,
#                 screenshots=screenshots,
#                 recordings=recordings
#             )
#             ticket.save()
#             messages.success(request, f"Ticket {ticket_id} submitted successfully!")

#             # ✅ Send confirmation email
#             send_mail(
#                 subject=f"Ticket {ticket_id} Submitted Successfully!",
#                 message=f"Hi {name},\n\nYour ticket has been submitted successfully!\n\nTicket ID: {ticket_id}\nTitle: {title}\nPriority: {priority}\nCategory: {category}\n\nWe will review and get back to you soon.\n\nThank you!",
#                 from_email="23mca24@mgits.ac.in",
#                 recipient_list=[email],
#                 fail_silently=False,
#             )

#         except Exception as e:
#             messages.error(request, f"🚨 Error saving ticket: {e}")

#         return redirect("user_info")

#     return render(request, "raise_ticket.html")


from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Ticket, Agent
from .utils import assign_ticket_in_round_robin
import uuid

def raise_ticket(request):
    if request.method == "POST":
        user = request.user if request.user.is_authenticated else None
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        title = request.POST.get("title")
        description = request.POST.get("description")
        priority = request.POST.get("priority")
        category = request.POST.get("category")
        screenshots = request.FILES.get("screenshots")
        recordings = request.FILES.get("recordings")

        ticket_id = str(uuid.uuid4())[:8]

        try:
            # ✅ Create ticket without assigned_agent initially
            ticket = Ticket.objects.create(
                user=user,
                ticket_id=ticket_id,
                name=name,
                email=email,
                phone=phone,
                title=title,
                description=description,
                priority=priority,
                category=category,
                screenshots=screenshots,
                recordings=recordings
            )

            # ✅ Assign an agent using round-robin logic
            assigned_agent_info = assign_ticket_in_round_robin()
            #print(f"🔍 Raw Assigned Agent Data: {assigned_agent_info}")  # Debugging print

            # ✅ Extract just the username (email) from the returned message
            if isinstance(assigned_agent_info, str) and "assigned to" in assigned_agent_info:
                assigned_agent_username = assigned_agent_info.split("assigned to")[-1].strip()  # Get only username
            else:
                assigned_agent_username = assigned_agent_info  # Assume already correct

            #print(f"✅ Extracted Username: {assigned_agent_username}")  # Debugging print

            # ✅ Get the Agent instance using username
            assigned_agent = None  # Default to None in case retrieval fails
            try:
                assigned_agent = Agent.objects.get(user__username=assigned_agent_username)  # Look up by username
                ticket.assigned_agent = assigned_agent
                ticket.save()  # ✅ Store assignment in DB
                #print(f"🚀 Ticket {ticket.ticket_id} successfully assigned to {assigned_agent.user.username}")

            except Agent.DoesNotExist:
                messages.error(request, f"🚨 No agent found with username {assigned_agent_username}")

            if assigned_agent:
                messages.success(request, f"Ticket {ticket_id} submitted successfully!\nAssigned Agent: {assigned_agent.user.username}")
            else:
                messages.error(request, "🚨 No agent available for assignment.")

            # ✅ Send confirmation email
            send_mail(
                subject=f"Ticket {ticket_id} Submitted Successfully!",
                message=f"""
                Hi {name},

                Your ticket has been submitted successfully!

                Ticket ID: {ticket_id}
                Title: {title}
                Priority: {priority}
                Category: {category}
                Assigned Agent: {assigned_agent.user.username if assigned_agent else 'Not Assigned'}

                We will review and get back to you soon.

                Thank you!
                """,
                from_email="your_email@gmail.com",
                recipient_list=[email],
                fail_silently=False,
            )

        except Exception as e:
            messages.error(request, f"🚨 Error saving ticket: {e}")
            print(f"❌ Error: {e}")  # Debugging output

        return redirect("user_info")

    return render(request, "raise_ticket.html")



#user dash after login
from django.shortcuts import render, redirect
from django.contrib import messages
  # Assuming you have a Ticket model

def user_info(request):
    if not request.user.is_authenticated:
        return redirect("user_login")  # Redirect if user isn't logged in


    if request.method == "POST":
        review = request.POST.get("reviewText")
        if review.strip():
            messages.success(request, "Thank you for your review!")
            return redirect("user_info")

    return render(request, "user_info.html")


#in user info for display all tickets
# from django.shortcuts import render
# from django.contrib.auth.decorators import login_required
# from .models import Ticket

# @login_required
# def track_tickets(request):
#     user_tickets = Ticket.objects.filter(user=request.user)  # Fetch logged-in user's tickets
#     return render(request, "track_ticket.html", {"tickets": user_tickets})

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Ticket

@login_required
def track_tickets(request):
    # ✅ Preload assigned_agent and their user to access username in template
    user_tickets = Ticket.objects.filter(user=request.user).select_related("assigned_agent__user")
    return render(request, "track_ticket.html", {"tickets": user_tickets})

from django.http import JsonResponse
from .models import Ticket

def search_ticket_status(request, ticket_id):
    try:
        ticket = Ticket.objects.get(ticket_id=ticket_id)
        return JsonResponse({"status": ticket.status})
    except Ticket.DoesNotExist:
        return JsonResponse({"status": None})  # No ticket found

def user_logout(request):
    # Add logic to log out the user here...
    messages.success(request, "Logged out successfully!")
    return redirect("lms_assist_hub")  # Redirect to home after logout

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login

def agent_login(request):
    error = None
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("agent_dashboard")  # Redirect to agent dashboard after login
        else:
            error = "❌ Invalid username or password. Please try again."

    return render(request, "agent_login.html", {"error": error})


from django.contrib.auth import get_user_model
from django.shortcuts import render, redirect
from .models import Ticket

User = get_user_model()  # ✅ Correctly get user model


#agent dashboard view

# from django.shortcuts import render, redirect
# from django.contrib.auth.decorators import login_required
# from django.core.mail import send_mail
# from django.contrib import messages
# from .models import Ticket, Agent

# @login_required
# def agent_dashboard(request):
#     # ✅ Ensure the logged-in user is an agent
#     agent_instance = getattr(request.user, "agent", None)
#     if not agent_instance:
#         messages.error(request, "❌ You are not registered as an agent.")
#         return redirect("admin_dashboard")

#     # ✅ Retrieve tickets assigned to this agent
#     all_tickets = Ticket.objects.filter(assigned_agent=agent_instance).select_related("user")
    
#     # ✅ Ensure assigned agent is properly stored
#     for ticket in all_tickets:
#         if ticket.assigned_agent is None:
#             print(f"⚠ Ticket {ticket.id} has no assigned agent! Fixing...")
#             ticket.assigned_agent = agent_instance
#             ticket.save()  # ✅ Ensure it's saved in the database

#     # ✅ Debug agent assignments
#     for ticket in all_tickets:
#         print(f"🚀 Ticket {ticket.id}: Assigned Agent -> {ticket.assigned_agent}")  # Debugging output

#     # ✅ Categorize tickets by priority
#     high_priority = all_tickets.filter(priority="High")
#     medium_priority = all_tickets.filter(priority="Medium")
#     low_priority = all_tickets.filter(priority="Low")

#     # ✅ Handle status updates
#     if request.method == "POST":
#         ticket_id = request.POST.get("ticket_id")
#         new_status = request.POST.get("status")

#         try:
#             ticket = Ticket.objects.get(id=ticket_id, assigned_agent=agent_instance)
#             ticket.status = new_status
#             ticket.save()

#             send_mail(
#                 subject=f"Your Ticket {ticket.id} Status Updated",
#                 message=f"Hello {ticket.user.username},\n\nYour ticket status has been changed to '{new_status}'.",
#                 from_email="23mca24@mgits.ac.in",
#                 recipient_list=[ticket.user.email],
#                 fail_silently=False,
#             )

#             messages.success(request, f"✅ Ticket {ticket.id} status updated successfully!")

#         except Ticket.DoesNotExist:
#             messages.error(request, "❌ Ticket not found or unauthorized.")
#         except Exception as e:
#             messages.error(request, f"❌ Unexpected Error: {e}")

#         return redirect("agent_dashboard")

#     return render(
#         request,
#         "agent_dashboard.html",
#         {
#             "high_priority": high_priority,
#             "medium_priority": medium_priority,
#             "low_priority": low_priority,
#         }
#     )

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.contrib import messages
from .models import Ticket, Agent

@login_required
def agent_dashboard(request):
    # ✅ Ensure the logged-in user is an agent
    agent_instance = getattr(request.user, "agent", None)
    if not agent_instance:
        messages.error(request, "❌ You are not registered as an agent.")
        return redirect("admin_dashboard")

    # ✅ Retrieve tickets assigned to this agent
    all_tickets = Ticket.objects.filter(assigned_agent=agent_instance).select_related("user")
    
    # ✅ Ensure assigned agent is properly stored
    for ticket in all_tickets:
        if ticket.assigned_agent is None:
            print(f"⚠ Ticket {ticket.id} has no assigned agent! Fixing...")
            ticket.assigned_agent = agent_instance
            ticket.save()  # ✅ Ensure it's saved in the database

    # ✅ Debug agent assignments
    for ticket in all_tickets:
        print(f"🚀 Ticket {ticket.id}: Assigned Agent -> {ticket.assigned_agent}")  # Debugging output

    # ✅ Categorize tickets by priority
    high_priority = all_tickets.filter(priority="High")
    medium_priority = all_tickets.filter(priority="Medium")
    low_priority = all_tickets.filter(priority="Low")

    # ✅ Handle status updates
    if request.method == "POST":
        ticket_id = request.POST.get("ticket_id")
        new_status = request.POST.get("status")

        try:
            ticket = Ticket.objects.get(id=ticket_id, assigned_agent=agent_instance)
            ticket.status = new_status
            ticket.save()

            # ✅ Ensure email is available before sending
            recipient_email = ticket.user.email if ticket.user and ticket.user.email else None
            if recipient_email:
                try:
                    send_mail(
                        subject=f"Your Ticket {ticket.id} Status Updated",
                        message=f"Hello {ticket.user.username},\n\nYour ticket status has been changed to '{new_status}'.",
                        from_email="23mca24@mgits.ac.in",
                        recipient_list=[recipient_email],
                        fail_silently=False,
                    )
                    print(f"✅ Email sent successfully to {recipient_email}")
                except Exception as email_error:
                    print(f"❌ Email Sending Error: {email_error}")
                    messages.error(request, f"🚨 Email sending failed: {email_error}")
            else:
                messages.error(request, "❌ No valid email found for the user.")

            messages.success(request, f"✅ Ticket {ticket.id} status updated successfully!")

        except Ticket.DoesNotExist:
            messages.error(request, "❌ Ticket not found or unauthorized.")
        except Exception as e:
            messages.error(request, f"❌ Unexpected Error: {e}")

        return redirect("agent_dashboard")

    return render(
        request,
        "agent_dashboard.html",
        {
            "high_priority": high_priority,
            "medium_priority": medium_priority,
            "low_priority": low_priority,
        }
    )

#ticket detail view
from django.shortcuts import render, get_object_or_404
from .models import Ticket

def ticket_detail(request, ticket_id):
    ticket = get_object_or_404(Ticket, ticket_id=ticket_id)  # ✅ Get the specific ticket
    return render(request, "ticket_detail.html", {"ticket": ticket})



#adminlogin
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.contrib import messages

def admin_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:  # ✅ Ensure the user is an admin
            login(request, user)
            return redirect("admin_dashboard")  # ✅ Redirect to the admin dashboard
        else:
            messages.error(request, "🚨 Invalid credentials or unauthorized access!")

    return render(request, "admin_login.html")

def admin_logout(request):
    logout(request)
    return redirect("admin_login")




# @login_required
# def user_detail_admin(request, user_id):
#     user = get_object_or_404(CustomUser, id=user_id)

#     if request.method == "POST":
#         user.delete()
#         messages.success(request, f"User {user.username} deleted successfully!")
#         return redirect("admin_dashboard")

#     return render(request, "user_detail_admin.html", {"user": user})

#admin ticket detail viewbuttonpress
from django.shortcuts import render, get_object_or_404
from myapp.models import Ticket

def ticket_detail_admin(request, ticket_id):
    ticket = get_object_or_404(Ticket, ticket_id=ticket_id)  # ✅ Fetch ticket details
    return render(request, "ticket_detail_admin.html", {"ticket": ticket})  # ✅ Render the correct template


# #user detail admin view
from django.shortcuts import render, get_object_or_404, redirect
from myapp.models import CustomUser

def user_detail_admin(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)

    if request.method == "POST":
        if "remove_user" in request.POST:  # ✅ Only remove the user
            user.delete()  # ✅ Delete user from the database
            return redirect("admin_dashboard")  # ✅ Redirect to admin panel after removal

    return render(request, "user_detail_admin.html", {"user": user})  # ✅ No checkbox updates


# admin dashboard view

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from myapp.models import Ticket, CustomUser

@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect("admin_login")

    # ✅ Pass ticket and user data to the dashboard
    tickets = Ticket.objects.all()
    total_tickets = tickets.count()
    resolved_tickets = tickets.filter(status="Resolved").count()
    pending_tickets = tickets.exclude(status="Resolved").count()
    total_users = CustomUser.objects.count()
    total_agents = CustomUser.objects.filter(is_agent=True).count()

    return render(
        request,
        "admin_dashboard.html",
        {
            "tickets": tickets,
            "total_tickets": total_tickets,
            "resolved_tickets": resolved_tickets,
            "pending_tickets": pending_tickets,
            "total_users": total_users,
            "total_agents": total_agents,
        }
    )


#inside admin dashboard ticket list and user list
@login_required
def ad_ticket_list(request):
    if not request.user.is_staff:
        return redirect("admin_login")

    tickets = Ticket.objects.all()
    return render(request, "ad_ticket_list.html", {"tickets": tickets})

@login_required
def ad_user_list(request):
    if not request.user.is_staff:
        return redirect("admin_login")

    users = CustomUser.objects.all()
    return render(request, "ad_user_list.html", {"users": users})

#adding agent through admin

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from myapp.models import CustomUser, Agent  # ✅ Import Agent model

@login_required
def add_agent(request):
    if not request.user.is_staff:  # ✅ Ensure only admins can add agents
        return redirect("admin_dashboard")

    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        if email and password:
            if CustomUser.objects.filter(email=email).exists():
                messages.error(request, "❌ Email already exists!")
            else:
                # ✅ Create the agent user
                agent_user = CustomUser.objects.create_user(username=email, email=email, password=password)
                agent_user.is_agent = True  # ✅ Assign agent role
                agent_user.save()

                # ✅ Create a corresponding entry in the Agent model
                Agent.objects.create(user=agent_user)  # ✅ Ensures agent is added
                
                messages.success(request, "✅ Agent added successfully!")

        return redirect("admin_dashboard")

    return render(request, "add_agent.html")

#deleting a ticket in adminside
from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Ticket

@login_required
def delete_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, ticket_id=ticket_id)
    ticket.delete()
    return redirect('ad_ticket_list')  # Redirect back to ticket list after deletion
