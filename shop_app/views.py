# from django.shortcuts import render,redirect

# def home(request):
#     if request.method=='POST':
#         role=request.POST.get('role')

#         if role=='buyer':
#             return redirect("buyer_login")
#         elif role=='seller':
#             return redirect("seller_login")
        
#     return  render(request,'home.html')

# def buyer_login(request):
#     return render(request, 'buyer_login.html')


# def seller_login(request):
#     return render(request, 'seller_login.html')

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from .models import SellerProfile, BuyerProfile, Product, Cart, CartItem, Order, OrderItem, Category
from .forms import SellerRegistrationForm, BuyerRegistrationForm, LoginForm, ProductForm, CheckoutForm


# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────

def get_seller(request):
    try:
        return SellerProfile.objects.get(user=request.user)
    except SellerProfile.DoesNotExist:
        return None


def get_buyer(request):
    try:
        return BuyerProfile.objects.get(user=request.user)
    except BuyerProfile.DoesNotExist:
        return None


# ─────────────────────────────────────────────
#  HOME
# ─────────────────────────────────────────────

def home(request):
    if request.method == 'POST':
        role = request.POST.get('role')
        if role == 'buyer':
            return redirect('buyer_login')
        elif role == 'seller':
            return redirect('seller_login')
        elif role == 'admin':
            return redirect('/admin/')
    return render(request, 'home.html')


# ─────────────────────────────────────────────
#  SELLER AUTH
# ─────────────────────────────────────────────

def seller_login(request):
    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user:
                seller = get_object_or_404(SellerProfile, user=user)
                login(request, user)
                messages.success(request, f"Welcome back, {seller.shop_name}!")
                return redirect('seller_dashboard')
            else:
                messages.error(request, "Invalid credentials.")
    return render(request, 'seller_login.html', {'form': form})


def seller_register(request):
    form = SellerRegistrationForm()
    if request.method == 'POST':
        form = SellerRegistrationForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
            )
            SellerProfile.objects.create(
                user=user,
                shop_name=form.cleaned_data['shop_name'],
                phone=form.cleaned_data.get('phone', ''),
            )
            messages.success(request, "Seller account created! Please log in.")
            return redirect('seller_login')
    return render(request, 'seller_register.html', {'form': form})


def seller_logout(request):
    logout(request)
    return redirect('home')


# ─────────────────────────────────────────────
#  SELLER DASHBOARD & PRODUCTS
# ─────────────────────────────────────────────

def seller_dashboard(request):
    if not request.user.is_authenticated:
        return redirect('seller_login')
    seller = get_seller(request)
    if not seller:
        messages.error(request, "You are not registered as a seller.")
        return redirect('home')

    products = Product.objects.filter(seller=seller).order_by('-created_at')
    orders = OrderItem.objects.filter(product__seller=seller).select_related('order', 'product').order_by('-order__created_at')

    context = {
        'seller': seller,
        'products': products,
        'total_products': products.count(),
        'total_orders': orders.count(),
        'recent_orders': orders[:10],
    }
    return render(request, 'seller_dashboard.html', context)


def seller_add_product(request):
    if not request.user.is_authenticated:
        return redirect('seller_login')
    seller = get_seller(request)
    if not seller:
        return redirect('home')

    form = ProductForm()
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = seller
            product.save()
            messages.success(request, f"'{product.name}' added successfully!")
            return redirect('seller_dashboard')
    return render(request, 'seller_add_product.html', {'form': form, 'seller': seller})


def seller_edit_product(request, pk):
    if not request.user.is_authenticated:
        return redirect('seller_login')
    seller = get_seller(request)
    product = get_object_or_404(Product, pk=pk, seller=seller)

    form = ProductForm(instance=product)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f"'{product.name}' updated successfully!")
            return redirect('seller_dashboard')
    return render(request, 'seller_edit_product.html', {'form': form, 'product': product, 'seller': seller})


def seller_delete_product(request, pk):
    if not request.user.is_authenticated:
        return redirect('seller_login')
    seller = get_seller(request)
    product = get_object_or_404(Product, pk=pk, seller=seller)
    if request.method == 'POST':
        product.delete()
        messages.success(request, "Product deleted.")
        return redirect('seller_dashboard')
    return render(request, 'seller_delete_product.html', {'product': product})


def seller_orders(request):
    if not request.user.is_authenticated:
        return redirect('seller_login')
    seller = get_seller(request)
    orders = OrderItem.objects.filter(product__seller=seller).select_related('order', 'product', 'order__buyer__user').order_by('-order__created_at')
    return render(request, 'seller_orders.html', {'orders': orders, 'seller': seller})


def seller_update_order_status(request, order_id):
    if not request.user.is_authenticated:
        return redirect('seller_login')
    seller = get_seller(request)
    order = get_object_or_404(Order, pk=order_id)
    # Verify at least one item in this order belongs to this seller
    if not order.items.filter(product__seller=seller).exists():
        messages.error(request, "Unauthorized.")
        return redirect('seller_orders')
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, f"Order #{order.id} status updated to {new_status}.")
    return redirect('seller_orders')


# ─────────────────────────────────────────────
#  BUYER AUTH
# ─────────────────────────────────────────────

def buyer_login(request):
    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user:
                buyer = get_object_or_404(BuyerProfile, user=user)
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                return redirect('buyer_dashboard')
            else:
                messages.error(request, "Invalid credentials.")
    return render(request, 'buyer_login.html', {'form': form})


def buyer_register(request):
    form = BuyerRegistrationForm()
    if request.method == 'POST':
        form = BuyerRegistrationForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
            )
            BuyerProfile.objects.create(
                user=user,
                phone=form.cleaned_data.get('phone', ''),
            )
            messages.success(request, "Account created! Please log in.")
            return redirect('buyer_login')
    return render(request, 'buyer_register.html', {'form': form})


def buyer_logout(request):
    logout(request)
    return redirect('home')


# ─────────────────────────────────────────────
#  BUYER DASHBOARD & SHOPPING
# ─────────────────────────────────────────────

def buyer_dashboard(request):
    if not request.user.is_authenticated:
        return redirect('buyer_login')
    buyer = get_buyer(request)
    if not buyer:
        messages.error(request, "You are not registered as a buyer.")
        return redirect('home')

    query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')
    categories = Category.objects.all()

    products = Product.objects.filter(is_available=True, stock__gt=0)
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category_id:
        products = products.filter(category_id=category_id)

    min_price = request.GET.get('min_price')
    if min_price:
        products = products.filter(price__gte=min_price)

    max_price = request.GET.get('max_price')
    if max_price:
        products = products.filter(price__lte=max_price)

    # Cart item count
    cart_count = 0
    try:
        cart = Cart.objects.get(buyer=buyer)
        cart_count = cart.items.count()
    except Cart.DoesNotExist:
        pass

    context = {
        'buyer': buyer,
        'products': products,
        'categories': categories,
        'query': query,
        'selected_category': category_id,
        'cart_count': cart_count,
        'min_price':min_price,
        'max_price':max_price,
    }
    return render(request, 'buyer_dashboard.html', context)


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, is_available=True)
    return render(request, 'product_detail.html', {'product': product})


# ─────────────────────────────────────────────
#  CART
# ─────────────────────────────────────────────

def view_cart(request):
    if not request.user.is_authenticated:
        return redirect('buyer_login')
    buyer = get_buyer(request)
    cart, _ = Cart.objects.get_or_create(buyer=buyer)
    return render(request, 'cart.html', {'cart': cart, 'buyer': buyer})


def add_to_cart(request, pk):
    if not request.user.is_authenticated:
        return redirect('buyer_login')
    buyer = get_buyer(request)
    product = get_object_or_404(Product, pk=pk, is_available=True)
    cart, _ = Cart.objects.get_or_create(buyer=buyer)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        if item.quantity < product.stock:
            item.quantity += 1
            item.save()
            messages.success(request, f"Updated quantity for '{product.name}'.")
        else:
            messages.warning(request, "Not enough stock available.")
    else:
        messages.success(request, f"'{product.name}' added to cart!")
    return redirect('view_cart')


def remove_from_cart(request, pk):
    if not request.user.is_authenticated:
        return redirect('buyer_login')
    buyer = get_buyer(request)
    cart = get_object_or_404(Cart, buyer=buyer)
    item = get_object_or_404(CartItem, pk=pk, cart=cart)
    item.delete()
    messages.success(request, "Item removed from cart.")
    return redirect('view_cart')


def update_cart(request, pk):
    if not request.user.is_authenticated:
        return redirect('buyer_login')
    buyer = get_buyer(request)
    cart = get_object_or_404(Cart, buyer=buyer)
    item = get_object_or_404(CartItem, pk=pk, cart=cart)
    qty = int(request.POST.get('quantity', 1))
    if qty < 1:
        item.delete()
    elif qty <= item.product.stock:
        item.quantity = qty
        item.save()
    else:
        messages.warning(request, "Not enough stock.")
    return redirect('view_cart')


# ─────────────────────────────────────────────
#  CHECKOUT & ORDERS
# ─────────────────────────────────────────────

def checkout(request):
    if not request.user.is_authenticated:
        return redirect('buyer_login')
    buyer = get_buyer(request)
    cart = get_object_or_404(Cart, buyer=buyer)
    if not cart.items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect('view_cart')

    form = CheckoutForm()
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                buyer=buyer,
                total_amount=cart.get_total(),
                shipping_address=form.cleaned_data['shipping_address'],
            )
            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price_at_purchase=item.product.price,
                )
                # Reduce stock
                item.product.stock -= item.quantity
                if item.product.stock <= 0:
                    item.product.is_available = False
                item.product.save()
            cart.items.all().delete()
            messages.success(request, f"Order #{order.id} placed successfully!")
            return redirect('buyer_orders')

    return render(request, 'checkout.html', {'form': form, 'cart': cart, 'buyer': buyer})


def buyer_orders(request):
    if not request.user.is_authenticated:
        return redirect('buyer_login')
    buyer = get_buyer(request)
    orders = Order.objects.filter(buyer=buyer).order_by('-created_at')
    return render(request, 'buyer_orders.html', {'orders': orders, 'buyer': buyer})


def order_detail(request, pk):
    if not request.user.is_authenticated:
        return redirect('buyer_login')
    buyer = get_buyer(request)
    order = get_object_or_404(Order, pk=pk, buyer=buyer)
    return render(request, 'order_detail.html', {'order': order, 'buyer': buyer})

