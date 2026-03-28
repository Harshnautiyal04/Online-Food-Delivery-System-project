from django.shortcuts import render, redirect
from django.contrib.auth.models import User as AuthUser
from .models import Order, OrderItem, MenuItem, Restaurant
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def home(request):
    return render(request, 'index.html')


def users_list(request):
    users = AuthUser.objects.all().order_by('-date_joined')
    return render(request, 'users.html', {'users': users})


def login_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            messages.error(request, "Invalid credentials")
            return redirect('login')
    return render(request, 'login.html')


def signup_view(request):
    if request.method == "POST":
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        if AuthUser.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('signup')

        user = AuthUser.objects.create_user(username=username, email=email, password=password)
        user.save()
        messages.success(request, "Account created successfully! Please login.")
        return redirect('login')

    return render(request, 'signup.html')


@login_required
def place_order(request):
    foods = MenuItem.objects.select_related('restaurant').all()

    if request.method == 'POST':
        food_id = request.POST.get('food')
        quantity = int(request.POST.get('quantity'))

        food = MenuItem.objects.get(item_id=food_id)
        total = food.price * quantity

        order = Order.objects.create(
            user=request.user,
            restaurant=food.restaurant,
            total_amount=total,
            status='Order Placed'
        )

        OrderItem.objects.create(
            order=order,
            item=food,
            quantity=quantity
        )

        messages.success(request, "Order placed successfully!")
        return redirect('order')

    return render(request, 'order.html', {'foods': foods})


@login_required
def restaurant_page(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        address = request.POST.get('address')
        Restaurant.objects.create(name=name, address=address)
        messages.success(request, f'Restaurant "{name}" added successfully!')
        return redirect('restaurant')

    restaurants = Restaurant.objects.all()
    return render(request, 'restaurant.html', {'restaurants': restaurants})


@login_required
def food_page(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')
        restaurant_id = request.POST.get('restaurant')
        restaurant = Restaurant.objects.get(restaurant_id=restaurant_id)
        MenuItem.objects.create(name=name, price=price, restaurant=restaurant)
        messages.success(request, f'Food item "{name}" added successfully!')
        return redirect('food')

    restaurants = Restaurant.objects.all()
    food_items = MenuItem.objects.select_related('restaurant').all()
    return render(request, 'food.html', {'restaurants': restaurants, 'food_items': food_items})


@login_required
def admin_dashboard(request):
    restaurants_count = Restaurant.objects.count()
    food_count = MenuItem.objects.count()
    orders_count = Order.objects.count()
    users_count = AuthUser.objects.count()
    recent_orders = Order.objects.all().order_by('-order_id')[:10]

    context = {
        'restaurants_count': restaurants_count,
        'food_count': food_count,
        'orders_count': orders_count,
        'users_count': users_count,
        'recent_orders': recent_orders,
    }
    return render(request, 'admin.html', context)


def logout_view(request):
    logout(request)
    return redirect('login')