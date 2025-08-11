from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import Product
from .forms import ProductForm


# --- Role check helpers ---
def is_manager(user):
    return user.is_authenticated and user.groups.filter(name__iexact="manager").exists()


def is_user(user):
    return user.is_authenticated and user.groups.filter(name__iexact="user").exists()


def is_user_or_manager(user):
    return is_manager(user) or is_user(user)


# --- Views ---
def product_list(request):
    products = Product.objects.all()
    role = "Public"
    if is_manager(request.user):
        role = "Manager"
    elif is_user(request.user):
        role = "User"
    return render(
        request, "product_module/list.html", {"products": products, "role": role}
    )


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    user = request.user

    is_manager = (
        user.is_authenticated and user.groups.filter(name__iexact="manager").exists()
    )
    is_user = user.is_authenticated and user.groups.filter(name__iexact="user").exists()
    is_user_or_manager = is_manager or is_user

    return render(
        request,
        "product_module/detail.html",
        {
            "product": product,
            "is_manager": is_manager,
            "is_user_or_manager": is_user_or_manager,
        },
    )


@user_passes_test(is_user_or_manager)
def product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("product_module:product_list")
    else:
        form = ProductForm()

    return render(request, "product_module/form.html", {"form": form, "action": "Add"})


@user_passes_test(is_user_or_manager)
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)

    role = "User"
    if is_manager(request.user):
        role = "Manager"

    if request.method == "POST":
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Product "{product.name}" updated successfully!')
            return redirect("product_module:product_list")
    else:
        form = ProductForm(instance=product)

    return render(
        request,
        "product_module/form.html",
        {
            "form": form,
            "action": "Update",
            "product": product,
            "role": role,
        },
    )


@user_passes_test(is_manager)
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        product_name = product.name
        product.delete()

        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse(
                {
                    "success": True,
                    "redirect_url": reverse("product_module:product_list"),
                    "message": f'Product "{product_name}" deleted!',
                    "message_tags": "warning",
                }
            )

        messages.add_message(
            request,
            messages.WARNING,
            f'Product "{product_name}" deleted!',
            extra_tags="warning",
        )
        return redirect("product_module:product_list")

    return JsonResponse({"success": False, "error": "Invalid request"}, status=400)
