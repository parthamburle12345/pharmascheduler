from collections import defaultdict
from django.utils import timezone
from upload.models import Order, Composition
from .models import Schedule, ScheduleEntry


def generate_schedule(order_ids):
    """
    Generate a production schedule from selected orders.

    Groups orders by product, sums quantities, calculates ingredient
    requirements from composition data, and creates a sequenced schedule.

    Returns:
        tuple: (schedule, material_requirements)
            - schedule: the created Schedule object
            - material_requirements: dict of {ingredient_name: total_quantity}
    """
    orders = Order.objects.filter(order_id__in=order_ids, is_scheduled=False).select_related('product')

    if not orders.exists():
        raise ValueError("No unscheduled orders found for the selected IDs.")

    # Group orders by product and sum quantities
    product_orders = defaultdict(lambda: {'quantity': 0, 'orders': []})
    for order in orders:
        key = order.product_id
        product_orders[key]['quantity'] += order.quantity
        product_orders[key]['orders'].append(order)
        product_orders[key]['product'] = order.product

    # Create the schedule
    timestamp = timezone.now().strftime('%Y-%m-%d %H:%M')
    schedule = Schedule.objects.create(
        name=f"Schedule {timestamp}"
    )

    # Create schedule entries ordered by product name
    sorted_products = sorted(product_orders.items(), key=lambda x: x[1]['product'].product_name)

    for seq, (product_id, data) in enumerate(sorted_products, start=1):
        for order in data['orders']:
            ScheduleEntry.objects.create(
                schedule=schedule,
                order=order,
                product=data['product'],
                quantity=data['quantity'],
                sequence_number=seq,
            )
            # Mark order as scheduled
            order.is_scheduled = True
            order.save()

    # Calculate material requirements
    material_requirements = defaultdict(float)
    for product_id, data in product_orders.items():
        compositions = Composition.objects.filter(product_id=product_id).select_related('ingredient')
        for comp in compositions:
            material_requirements[comp.ingredient.ingredient_name] += comp.quantity * data['quantity']

    return schedule, dict(material_requirements)
