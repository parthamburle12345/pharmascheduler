from collections import defaultdict
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from upload.models import Order, Composition
from .models import Schedule, ScheduleEntry
from .scheduler import generate_schedule


@login_required
def current_schedule(request):
    """Main schedule page: shows pending orders and past schedules."""
    pending_orders = Order.objects.filter(is_scheduled=False).select_related('product').order_by('-created_at')
    past_schedules = Schedule.objects.all()[:10]

    return render(request, 'current.html', {
        'pending_orders': pending_orders,
        'past_schedules': past_schedules,
    })


@login_required
def generate_schedule_view(request):
    """POST endpoint to generate a schedule from selected orders."""
    if request.method == 'POST':
        order_ids = request.POST.getlist('order_ids')

        if not order_ids:
            messages.error(request, 'Please select at least one order.')
            return redirect('current')

        try:
            schedule, _ = generate_schedule(order_ids)
            messages.success(request, f'Schedule "{schedule.name}" generated successfully!')
            return redirect('schedule_detail', schedule_id=schedule.schedule_id)
        except ValueError as e:
            messages.error(request, str(e))
            return redirect('current')
        except Exception as e:
            messages.error(request, f'Error generating schedule: {str(e)}')
            return redirect('current')

    return redirect('current')


@login_required
def schedule_detail(request, schedule_id):
    """Show a specific schedule with production plan and material requirements."""
    schedule = get_object_or_404(Schedule, schedule_id=schedule_id)
    entries = schedule.entries.select_related('product', 'order').order_by('sequence_number')

    # Deduplicate entries for display: group by product
    production_plan = {}
    for entry in entries:
        pid = entry.product_id
        if pid not in production_plan:
            production_plan[pid] = {
                'sequence': entry.sequence_number,
                'product_name': entry.product.product_name,
                'quantity': entry.quantity,
            }

    # Calculate material requirements
    material_requirements = defaultdict(float)
    for pid, data in production_plan.items():
        compositions = Composition.objects.filter(product_id=pid).select_related('ingredient')
        for comp in compositions:
            material_requirements[comp.ingredient.ingredient_name] += comp.quantity * data['quantity']

    return render(request, 'schedule_detail.html', {
        'schedule': schedule,
        'production_plan': sorted(production_plan.values(), key=lambda x: x['sequence']),
        'material_requirements': sorted(material_requirements.items()),
    })


@login_required
def delete_schedule(request, schedule_id):
    """Delete a schedule and mark its orders as unscheduled."""
    schedule = get_object_or_404(Schedule, schedule_id=schedule_id)
    if request.method == 'POST':
        # Mark orders as unscheduled again
        for entry in schedule.entries.all():
            entry.order.is_scheduled = False
            entry.order.save()
        schedule.delete()
        messages.success(request, 'Schedule deleted successfully.')
    return redirect('current')
