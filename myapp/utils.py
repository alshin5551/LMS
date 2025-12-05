from myapp.models import Ticket, Agent

def assign_ticket_in_round_robin():
    agents = Agent.objects.all().order_by("id")  # ✅ Fetch all agents
    last_ticket = Ticket.objects.filter(assigned_agent__isnull=False).order_by("-created_at").first()

    if last_ticket:
        last_agent = last_ticket.assigned_agent
        next_agent_index = (list(agents).index(last_agent) + 1) % len(agents)  # ✅ Get next agent cyclically
    else:
        next_agent_index = 0  # ✅ Assign first agent if no previous ticket exists

    next_agent = agents[next_agent_index]
    
    # ✅ Assign an unassigned ticket
    ticket = Ticket.objects.filter(assigned_agent__isnull=True).first()
    if ticket:
        ticket.assigned_agent = next_agent
        ticket.save()
        return f"Ticket {ticket.ticket_id} assigned to {next_agent.user.username}"
    
    return "No unassigned tickets available"