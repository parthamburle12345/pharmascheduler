from django.db import models
from upload.models import Product, Order


class Schedule(models.Model):
    schedule_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} (#{self.schedule_id})"

    class Meta:
        db_table = "schedules"
        ordering = ['-created_at']


class ScheduleEntry(models.Model):
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='entries')
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    sequence_number = models.PositiveIntegerField()

    def __str__(self):
        return f"#{self.sequence_number}: {self.product.product_name} x {self.quantity}"

    class Meta:
        db_table = "schedule_entries"
        ordering = ['sequence_number']
