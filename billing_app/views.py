from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.utils.timezone import now
from .models import Product, Invoice
from .forms import ProductForm
import json

# Replaces your StorePOS main window
def pos_dashboard(request):
    products = Product.objects.all()
    # For now, we just load the page with products. 
    # Cart logic will be handled via session or frontend JavaScript.
    return render(request, 'billing_app/pos.html', {'products': products})

# Replaces your inventory_window function
def inventory_list(request):
    products = Product.objects.all() # ORM: Read
    return render(request, 'billing_app/inventory.html', {'products': products})

# Replaces your add_product_inventory function
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save() # ORM: Create
            return redirect('inventory_list')
    else:
        form = ProductForm() # GET request shows empty form
    
    return render(request, 'billing_app/add_product.html', {'form': form})

# ... (Keep your existing pos_dashboard, inventory_list, add_product views here) ...

# --- NEW: Update Product ---
def update_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect('inventory_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'billing_app/update_product.html', {'form': form})

# --- NEW: Delete Product ---
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        return redirect('inventory_list')
    return render(request, 'billing_app/delete_confirm.html', {'product': product})

# --- NEW: Day Report ---
def day_report(request):
    today = now().date()
    # Find all invoices from today
    todays_invoices = Invoice.objects.filter(date__date=today)
    
    total_sales = sum(invoice.total_amount for invoice in todays_invoices)
    total_bills = todays_invoices.count()

    context = {
        'total_sales': total_sales,
        'total_bills': total_bills,
        'invoices': todays_invoices,
        'date': today
    }
    return render(request, 'billing_app/day_report.html', context)

# --- NEW: Process Checkout API ---
def process_checkout(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            bill_data = data.get('bill_data', {})
            total_amount = data.get('total_amount', 0)

            # 1. Create the Invoice
            invoice = Invoice.objects.create(
                total_amount=total_amount,
                payment_method='Cash' # Defaulting to Cash for now
            )

            # 2. Reduce Stock in the Database
            for pid, item in bill_data.items():
                product = Product.objects.get(id=pid)
                if product.qty >= item['qty']:
                    product.qty -= item['qty']
                    product.save()

            return JsonResponse({'status': 'success', 'invoice_id': invoice.id})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'invalid request'})