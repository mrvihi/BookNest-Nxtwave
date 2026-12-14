
from decimal import Decimal

from django.db import transaction
from django.db.models import Sum, Count
from django.shortcuts import get_object_or_404

from rest_framework import generics, filters
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny

from django_filters.rest_framework import DjangoFilterBackend

from .models import User, Book, Cart, CartItem, Order, OrderItem
from .serializers import (
    RegisterSerializer,
    BookSerializer,
    CartItemSerializer,
    OrderSerializer,
)
from .permissions import IsSeller


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "id": request.user.id,
            "username": request.user.username,
            "email": request.user.email,
            "user_type": request.user.user_type
        })


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Stateless access tokens expire naturally; client removes stored tokens.
        return Response(
            {"message": "Logged out successfully."},
            status=205
        )


# BOOK LIST API
class BookListView(generics.ListAPIView):
    serializer_class = BookSerializer
    permission_classes = [AllowAny]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter
    ]

    filterset_fields = ["category", "author", "availability"]
    search_fields = ["title", "author"]
    ordering_fields = ["price", "rating", "title"]

    def get_queryset(self):
        qs = Book.objects.select_related("seller").all().order_by("id")

        signed = self.request.query_params.get("is_signed")

        if signed == "true":
            if not self.request.user.is_authenticated:
                return qs.none()

            qs = qs.filter(is_signed=True)

        elif signed == "false":
            qs = qs.filter(is_signed=False)

        # Public listing includes all books by default.

        rating = self.request.query_params.get("rating")

        if rating:
            try:
                qs = qs.filter(rating__gte=float(rating))
            except ValueError:
                pass

        return qs


class BookDetailView(generics.RetrieveAPIView):
    queryset = Book.objects.select_related("seller").all()
    serializer_class = BookSerializer
    permission_classes = [AllowAny]

    def retrieve(self, request, *args, **kwargs):
        book = self.get_object()

        if book.is_signed and not request.user.is_authenticated:
            return Response(
                {"detail": "Please log in to view this signed copy."},
                status=401
            )

        return Response(self.get_serializer(book).data)


# SELLER BOOK APIs
class SellerBookListCreateView(generics.ListCreateAPIView):
    serializer_class = BookSerializer
    permission_classes = [IsAuthenticated, IsSeller]

    def get_queryset(self):
        return Book.objects.filter(
            seller=self.request.user
        ).order_by("-id")

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)


class SellerBookDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BookSerializer
    permission_classes = [IsAuthenticated, IsSeller]

    def get_queryset(self):
        return Book.objects.filter(seller=self.request.user)


# CART APIs
class CartView(APIView):
    permission_classes = [IsAuthenticated]

    def get_cart(self, user):
        return Cart.objects.get_or_create(user=user)[0]

    def get(self, request):
        cart = self.get_cart(request.user)

        items = CartItem.objects.filter(
            cart=cart
        ).select_related("book")

        data = CartItemSerializer(items, many=True).data

        total = sum(
            (x.book.price * x.quantity for x in items),
            Decimal("0.00")
        )

        return Response({
            "items": data,
            "total_items": sum(x.quantity for x in items),
            "total_price": str(total)
        })

    def post(self, request):
        book = get_object_or_404(
            Book,
            pk=request.data.get("book")
        )

        if book.availability != "In Stock":
            return Response(
                {"detail": "Book is out of stock."},
                status=400
            )

        cart = self.get_cart(request.user)

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            book=book
        )

        quantity = max(
            1,
            int(request.data.get("quantity", 1))
        )

        if not created:
            item.quantity += quantity
        else:
            item.quantity = quantity

        item.save()

        return self.get(request)


class CartItemView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        item = get_object_or_404(
            CartItem,
            pk=pk,
            cart__user=request.user
        )

        try:
            qty = int(request.data.get("quantity", 1))
        except (TypeError, ValueError):
            return Response(
                {"detail": "Quantity must be a number."},
                status=400
            )

        if qty < 1 or qty > 99:
            return Response(
                {"detail": "Quantity must be between 1 and 99."},
                status=400
            )

        item.quantity = qty
        item.save()

        return Response(CartItemSerializer(item).data)

    def delete(self, request, pk):
        item = get_object_or_404(
            CartItem,
            pk=pk,
            cart__user=request.user
        )

        item.delete()

        return Response(status=204)


# CHECKOUT API
class CheckoutView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        cart = Cart.objects.filter(
            user=request.user
        ).first()

        items = list(
            CartItem.objects.filter(
                cart=cart
            ).select_related("book", "book__seller")
        ) if cart else []

        if not items:
            return Response(
                {"detail": "Your cart is empty."},
                status=400
            )

        address = request.data.get("address", {})

        required = [
            "full_name",
            "phone",
            "address",
            "city",
            "state",
            "pincode"
        ]

        missing = [
            x for x in required
            if not address.get(x)
        ]

        if missing:
            return Response(
                {
                    "detail": "Missing address fields: "
                    + ", ".join(missing)
                },
                status=400
            )

        order = Order.objects.create(
            user=request.user,
            payment_method=request.data.get(
                "payment_method",
                "COD"
            ),
            **{k: address[k] for k in required}
        )

        total = Decimal("0.00")

        for ci in items:
            line = ci.book.price * ci.quantity
            total += line

            OrderItem.objects.create(
                order=order,
                book=ci.book,
                seller=ci.book.seller,
                title=ci.book.title,
                author=ci.book.author,
                image_url=ci.book.imageUrl,
                price=ci.book.price,
                quantity=ci.quantity
            )

        order.total = total
        order.save(update_fields=["total"])

        CartItem.objects.filter(cart=cart).delete()

        return Response(
            OrderSerializer(order).data,
            status=201
        )


# ORDER APIs
class MyOrdersView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related(
            "items"
        ).order_by("-created_at")


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related("items")


class CancelOrderView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        order = get_object_or_404(
            Order,
            pk=pk,
            user=request.user
        )

        if order.status != "placed":
            return Response(
                {"detail": "Only placed orders can be cancelled."},
                status=400
            )

        order.status = "cancelled"
        order.items.update(status="cancelled")
        order.save()

        return Response(OrderSerializer(order).data)


# SELLER ORDER APIs
class SellerOrdersView(generics.ListAPIView):
    permission_classes = [IsAuthenticated, IsSeller]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(
            items__seller=self.request.user
        ).distinct().prefetch_related(
            "items"
        ).order_by("-created_at")


class SellerItemStatusView(APIView):
    permission_classes = [IsAuthenticated, IsSeller]

    def patch(self, request, pk):
        item = get_object_or_404(
            OrderItem,
            pk=pk,
            seller=self.request.user
        )

        next_status = request.data.get("status")

        if next_status not in [
            "shipped",
            "delivered",
            "cancelled"
        ]:
            return Response(
                {"detail": "Invalid status."},
                status=400
            )

        item.status = next_status
        item.save()

        order = item.order

        statuses = list(
            order.items.values_list("status", flat=True)
        )

        if statuses and all(
            s == "delivered" for s in statuses
        ):
            order.status = "delivered"
            order.is_paid = (
                order.payment_method != "COD"
            )

        elif "shipped" in statuses:
            order.status = "shipped"

        elif all(
            s == "cancelled" for s in statuses
        ):
            order.status = "cancelled"

        else:
            order.status = "placed"

        order.save()

        return Response({
            "message": "Order item updated.",
            "status": item.status,
            "order_status": order.status
        })


# SELLER DASHBOARD API
class SellerDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsSeller]

    def get(self, request):
        items = OrderItem.objects.filter(
            seller=request.user
        )

        return Response({
            "total_books": Book.objects.filter(
                seller=request.user
            ).count(),

            "total_orders": Order.objects.filter(
                items__seller=request.user
            ).distinct().count(),

            "total_units_sold": items.aggregate(
                v=Sum("quantity")
            )["v"] or 0,

            "total_sales": str(
                sum(
                    (
                        i.price * i.quantity
                        for i in items.exclude(status="cancelled")
                    ),
                    Decimal("0.00")
                )
            ),

            "pending_items": items.filter(
                status__in=["placed", "shipped"]
            ).count(),

            "top_books": list(
                items.values("title")
                .annotate(units=Sum("quantity"))
                .order_by("-units")[:5]
            ),

            "items_by_status": list(
                items.values("status")
                .annotate(count=Count("id"))
            )
        })
