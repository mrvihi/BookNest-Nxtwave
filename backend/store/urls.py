from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (RegisterView, MeView, LogoutView, BookListView, BookDetailView, SellerBookListCreateView,
 SellerBookDetailView, CartView, CartItemView, CheckoutView, MyOrdersView, OrderDetailView,
 CancelOrderView, SellerOrdersView, SellerItemStatusView, SellerDashboardView)
urlpatterns = [
 path("auth/register/", RegisterView.as_view()),
 path("auth/login/", TokenObtainPairView.as_view()),
 path("auth/refresh/", TokenRefreshView.as_view()),
 path("auth/me/", MeView.as_view()),
 path("auth/logout/", LogoutView.as_view()),
 path("books/", BookListView.as_view()),
 path("books/<int:pk>/", BookDetailView.as_view()),
 path("cart/", CartView.as_view()),
 path("cart/items/<int:pk>/", CartItemView.as_view()),
 path("checkout/", CheckoutView.as_view()),
 path("orders/", MyOrdersView.as_view()),
 path("orders/<int:pk>/", OrderDetailView.as_view()),
 path("orders/<int:pk>/cancel/", CancelOrderView.as_view()),
 path("seller/books/", SellerBookListCreateView.as_view()),
 path("seller/books/<int:pk>/", SellerBookDetailView.as_view()),
 path("seller/orders/", SellerOrdersView.as_view()),
 path("seller/items/<int:pk>/status/", SellerItemStatusView.as_view()),
 path("seller/dashboard/", SellerDashboardView.as_view()),
]
