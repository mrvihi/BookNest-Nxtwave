from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Book, Cart, CartItem, Order, OrderItem
User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "user_type"]
    def create(self, validated_data):
        user = User(username=validated_data["username"], email=validated_data.get("email", ""),
                    user_type=validated_data.get("user_type", "reader"))
        user.set_password(validated_data["password"])
        user.save()
        return user

class BookSerializer(serializers.ModelSerializer):
    seller_name = serializers.CharField(source="seller.username", read_only=True)
    class Meta:
        model = Book
        fields = ["id", "title", "author", "category", "price", "imageUrl", "rating",
                  "total_reviews", "availability", "description", "is_signed", "seller", "seller_name"]
        read_only_fields = ["seller", "rating", "total_reviews"]

class CartItemSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source="book.title", read_only=True)
    book_author = serializers.CharField(source="book.author", read_only=True)
    book_price = serializers.DecimalField(source="book.price", max_digits=10, decimal_places=2, read_only=True)
    imageUrl = serializers.CharField(source="book.imageUrl", read_only=True)
    line_total = serializers.SerializerMethodField()
    class Meta:
        model = CartItem
        fields = ["id", "book", "book_title", "book_author", "book_price", "imageUrl", "quantity", "line_total"]
    def get_line_total(self, obj): return str(obj.book.price * obj.quantity)

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ["id", "book", "seller", "title", "author", "image_url", "price", "quantity", "status"]

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    class Meta:
        model = Order
        fields = ["id", "payment_method", "full_name", "phone", "address", "city", "state",
                  "pincode", "total", "status", "is_paid", "created_at", "items"]
