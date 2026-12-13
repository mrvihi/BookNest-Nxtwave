from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Book, Cart, CartItem, Order, OrderItem
admin.site.register(User, UserAdmin)
admin.site.register(Book)
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Order)
admin.site.register(OrderItem)
