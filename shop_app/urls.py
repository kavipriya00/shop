# from django.urls import path
# from shop_app import views
# urlpatterns=[
#     path('',views.home),
#     path('buyer_login/',views.buyer_login, name='buyer_login'),
#     path('seller_login/',views.seller_login,name='seller_login'),
# ]


from django.urls import path
from shop_app import views

urlpatterns = [
    # Home
    path('', views.home, name='home'),

    # Seller Auth
    path('seller/login/', views.seller_login, name='seller_login'),
    path('seller/register/', views.seller_register, name='seller_register'),
    path('seller/logout/', views.seller_logout, name='seller_logout'),

    # Seller Dashboard & Products
    path('seller/dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path('seller/product/add/', views.seller_add_product, name='seller_add_product'),
    path('seller/product/edit/<int:pk>/', views.seller_edit_product, name='seller_edit_product'),
    path('seller/product/delete/<int:pk>/', views.seller_delete_product, name='seller_delete_product'),
    path('seller/orders/', views.seller_orders, name='seller_orders'),
    path('seller/orders/update/<int:order_id>/', views.seller_update_order_status, name='seller_update_order_status'),

    # Buyer Auth
    path('buyer/login/', views.buyer_login, name='buyer_login'),
    path('buyer/register/', views.buyer_register, name='buyer_register'),
    path('buyer/logout/', views.buyer_logout, name='buyer_logout'),

    # Buyer Shopping
    path('buyer/dashboard/', views.buyer_dashboard, name='buyer_dashboard'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),

    # Cart
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:pk>/', views.update_cart, name='update_cart'),

    # Orders
    path('checkout/', views.checkout, name='checkout'),
    path('buyer/orders/', views.buyer_orders, name='buyer_orders'),
    path('buyer/orders/<int:pk>/', views.order_detail, name='order_detail'),
]