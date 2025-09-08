from rest_framework import viewsets, permissions, renderers, serializers
from rest_framework.response import Response
from django.shortcuts import redirect, render
from rest_framework import serializers
from django.shortcuts import get_object_or_404
from .permissions import IsAdminOrReadOnly, IsOwnerOrAdmin, IsSelfOrAdmin

from .models import (
    User, Address, Category, Product,
    Order, OrderItem, Payment,
    Cart, CartItem, Review
)
from .serializers import (
    UserSerializer, AddressSerializer, CategorySerializer, ProductSerializer,
    OrderSerializer, OrderItemSerializer, PaymentSerializer,
    CartSerializer, CartItemSerializer, ReviewSerializer
)


# ------------------------
# Base Jinja2-enabled ViewSet
# ------------------------
class BaseJinjaViewSet(viewsets.ModelViewSet):
    """
    Base ViewSet with:
    - JSON + HTML rendering
    - Default permissions
    - Automatic list rendering to template
    """
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    renderer_classes = [renderers.JSONRenderer, renderers.TemplateHTMLRenderer]
    template_name = None  # Each child must set this

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)

        if request.accepted_renderer.format == 'html':
            if not self.template_name:
                raise NotImplementedError(
                    "template_name is required for HTML rendering")
            context_name = self.get_queryset().model.__name__.lower() + 's'
            return Response({context_name: serializer.data},
                            template_name=self.template_name)
        return Response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)

        if request.accepted_renderer.format == 'html':
            # example: order → order_detail.html
            model_name = self.get_queryset().model.__name__.lower()
            return Response(
                {model_name: serializer.data},
                template_name=f"{model_name}_detail.html"
            )
        return Response(serializer.data)


# ------------------------
# ViewSets
# ------------------------


class UserViewSet(BaseJinjaViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    template_name = 'users_list.html'
    permission_classes = [permissions.IsAuthenticated, IsSelfOrAdmin]
    # permission_classes = [permissions.IsAdminUser]
    # permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        # Admins can see all users
        # if self.request.user.is_staff:
        #     return User.objects.all()
        # Normal users can only see themselves
        # return User.objects.filter(id=self.request.user.id)
        return User.objects.all()  # Allow listing all users for demo purposes

    def perform_create(self, serializer):
        # user_data = self.request.data.get("new_user")
        # if user_data:
        #     user = User.objects.create(**user_data)
        #     serializer.save(user=user)
        # else:
        #     serializer.save(user=self.request.user)
        serializer.save()  # Allow creating users without auth for demo purposes

    def create(self, request, *args, **kwargs):
        # Use serializer directly
        serializer = self.get_serializer(data=request.POST)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return redirect(request.path)  # redirect back to list


class AddressViewSet(BaseJinjaViewSet):
    queryset = Address.objects.all()
    serializer_class = AddressSerializer
    template_name = 'addresses_list.html'
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return redirect(request.path)


class CategoryViewSet(BaseJinjaViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    template_name = 'categories_list.html'
    permission_classes = [IsAdminOrReadOnly]

    def create(self, request, *args, **kwargs):
        """
        Handle POST from HTML form or API JSON.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        # If HTML, redirect to list page so it reloads with the new item
        if request.accepted_renderer.format == 'html':
            return redirect(request.path)

        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def perform_create(self, serializer):
        serializer.save()


class ProductViewSet(BaseJinjaViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    template_name = 'products_list.html'
    permission_classes = [IsAdminOrReadOnly]

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)

        if request.accepted_renderer.format == 'html':
            return Response({'products': serializer.data}, template_name='products_list.html')
        return Response(serializer.data)


class OrderViewSet(BaseJinjaViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    template_name = 'orders_list.html'
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def perform_create(self, serializer):
        item = serializer.save()
        item.order.save()  # triggers auto-total calculation

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)

        if request.accepted_renderer.format == 'html':
            return Response({'order': serializer.data}, template_name='order_detail.html')
        return Response(serializer.data)


class OrderItemViewSet(BaseJinjaViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer
    template_name = 'order_items_list.html'
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]


class PaymentViewSet(BaseJinjaViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    template_name = 'payments_list.html'
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]


class CartViewSet(BaseJinjaViewSet):
    queryset = Cart.objects.all()
    serializer_class = CartSerializer
    template_name = 'carts_list.html'
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def perform_create(self, serializer):
        user_id = self.request.data.get("user_id")
        user = get_object_or_404(User, pk=user_id)  # Ensure user exists

        if Cart.objects.filter(user=user).exists():
            raise serializers.ValidationError("This user already has a cart.")

        serializer.save(user=user)


class CartItemViewSet(BaseJinjaViewSet):
    queryset = CartItem.objects.all()
    serializer_class = CartItemSerializer
    template_name = 'cart_items_list.html'
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def perform_create(self, serializer):
        cart = serializer.validated_data["cart"]
        product = serializer.validated_data["product"]
        quantity = serializer.validated_data.get("quantity", 1)

        existing_item = CartItem.objects.filter(
            cart=cart, product=product).first()
        if existing_item:
            existing_item.quantity += quantity
            existing_item.save()
            return existing_item  # Skip creating new
        serializer.save()


class ReviewViewSet(BaseJinjaViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    template_name = 'reviews_list.html'
    permission_classes = [
        permissions.IsAuthenticatedOrReadOnly, IsOwnerOrAdmin]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
