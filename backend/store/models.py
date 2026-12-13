from decimal import Decimal
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings

class User(AbstractUser):
    USER_TYPES = (("reader", "Reader"), ("seller", "Seller"))
    user_type = models.CharField(max_length=10, choices=USER_TYPES, default="reader")

class Book(models.Model):
    CATEGORIES = [(x, x) for x in ["Fiction", "Non-Fiction", "Children", "Comics", "Academic"]]
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=160)
    category = models.CharField(max_length=40, choices=CATEGORIES, default="Fiction")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    imageUrl = models.URLField(blank=True)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.0)
    total_reviews = models.PositiveIntegerField(default=0)
    availability = models.CharField(max_length=20, default="In Stock")
    description = models.TextField(blank=True)
    is_signed = models.BooleanField(default=False)
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="books")
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart")
    updated_at = models.DateTimeField(auto_now=True)

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    class Meta:
        unique_together = ("cart", "book")

class Order(models.Model):
    STATUSES = [(x, x.title()) for x in ["placed", "shipped", "delivered", "cancelled"]]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    payment_method = models.CharField(max_length=20, default="COD")
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=12)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField(max_length=20, choices=STATUSES, default="placed")
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    book = models.ForeignKey(Book, on_delete=models.SET_NULL, null=True, blank=True)
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="sold_items")
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=160)
    image_url = models.URLField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=Order.STATUSES, default="placed")
