import csv
import numpy as np

with open("../Week 4/supply_chain_standardised.csv", newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

print(f"Loaded {len(rows)} total rows.")


# TASK 1: Build Arrays

total_cost = np.array([float(r["total_cost"]) for r in rows])
quantity = np.array([int(float(r["quantity"])) for r in rows])
unit_price = np.array([float(r["unit_price"]) for r in rows])
lead_time_days = np.array([int(float(r["lead_time_days"])) for r in rows])
supplier_name = np.array([r["supplier_name"] for r in rows])

delivered_rows = [
    r for r in rows
    if r["actual_delivery_days"].strip() != ""
    and r["delivery_status"] not in {"Cancelled", "In-Transit", "Pending"}
]

actual_days = np.array([int(float(r["actual_delivery_days"])) for r in delivered_rows])
del_lead_time = np.array([int(float(r["lead_time_days"])) for r in delivered_rows])
del_supplier = np.array([r["supplier_name"] for r in delivered_rows])
del_on_time = np.array([r["on_time"] for r in delivered_rows])

arrays_to_check = {
    "total_cost": total_cost,
    "quantity": quantity,
    "unit_price": unit_price,
    "lead_time_days": lead_time_days,
    "supplier_name": supplier_name,
    "actual_days (delivered)": actual_days,
    "del_lead_time": del_lead_time,
    "del_supplier": del_supplier,
    "del_on_time": del_on_time
}

for name, arr in arrays_to_check.items():
    print(f"{name:25} | shape: {str(arr.shape):10} | dtype: {str(arr.dtype):8} | first 5: {arr[:5]}")

# TASK 2: Vectorised Calculations

# 1. Quantity * Unit Price vs Total Cost
expected_cost = quantity * unit_price
cost_diffs = np.abs(expected_cost - total_cost) > 1
print(f"Rows differing from quantity * unit_price by > 1: {cost_diffs.sum()}")

# 2. Spend and order extremes
print(f"Total spend: ${total_cost.sum():,.2f}")
print(f"Average order value: ${total_cost.mean():,.2f}")
print(f"Smallest order: ${total_cost.min():,.2f}")
print(f"Largest order: ${total_cost.max():,.2f}")

# 3. Range of promised lead times
lead_time_range = lead_time_days.max() - lead_time_days.min()
print(f"Lead time range: {lead_time_range} days (min: {lead_time_days.min()}, max: {lead_time_days.max()})")

# 4. Delivery delays (delivered orders only)
delay = actual_days - del_lead_time
late_orders = (delay > 0).sum()
print(f"Average delay: {delay.mean():.2f} days")
print(f"Number of late orders (delay > 0): {late_orders}")

# 5. Add 5% shipping charge
cost_with_shipping = total_cost * 1.05
print(f"First 3 orders with 5% shipping: {np.round(cost_with_shipping[:3], 2)}")

# TASK 3: Summary Statistics

def print_summary_stats(name, arr):
    mean_val = np.mean(arr)
    median_val = np.median(arr)
    std_val = np.std(arr)
    min_val = np.min(arr)
    max_val = np.max(arr)
    q25, q75 = np.percentile(arr, [25, 75])
    
    print(f"--- {name} ---")
    print(f"  Mean:   {mean_val:,.2f} | Median: {median_val:,.2f} | Std: {std_val:,.2f}")
    print(f"  Min:    {min_val:,.2f} | Max:    {max_val:,.2f}")
    print(f"  25th %: {q25:,.2f} | 75th %: {q75:,.2f}\n")

print_summary_stats("total_cost", total_cost)
print_summary_stats("quantity", quantity)
print_summary_stats("lead_time_days", lead_time_days)
print_summary_stats("actual_delivery_days", actual_days)

ratio = np.mean(total_cost) / np.median(total_cost)
print(f"Mean cost is {ratio:.2f}x bigger than median cost.")

# TASK 4: Compare Suppliers with boolean masks

suppliers = ["SupplierA", "SupplierB", "SupplierC", "SupplierD", "SupplierE"]

print(f"{'Supplier':<12} | {'Orders':>6} | {'Avg Cost ($)':>14} | {'Avg Delay (d)':>13} | {'On-Time Rate':>12}")
print("-" * 68)

for sup in suppliers:
    # Mask for all orders
    mask_all = (supplier_name == sup)
    order_count = mask_all.sum()
    avg_cost = total_cost[mask_all].mean()
    
    # Mask for delivered orders
    mask_del = (del_supplier == sup)
    avg_delay = delay[mask_del].mean()
    on_time_rate = (del_on_time[mask_del] == "Yes").mean() * 100
    
    print(f"{sup:<12} | {order_count:>6} | {avg_cost:>14,.2f} | {avg_delay:>13.2f} | {on_time_rate:>11.1f}%")


# TASK 5: Find Outliers with the IQR Rule

def iqr_outliers(name, arr):
    q1, q3 = np.percentile(arr, [25, 75])
    iqr = q3 - q1
    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr
    
    low_outliers = (arr < lower_fence).sum()
    high_outliers = (arr > upper_fence).sum()
    
    print(f"=== IQR Outliers: {name} ===")
    print(f"  Q1: {q1:,.2f} | Q3: {q3:,.2f} | IQR: {iqr:,.2f}")
    print(f"  Lower fence: {lower_fence:,.2f} | Upper fence: {upper_fence:,.2f}")
    print(f"  Low outliers: {low_outliers} | High outliers: {high_outliers}\n")

iqr_outliers("total_cost", total_cost)
iqr_outliers("actual_days", actual_days)

# Inspect the 5 largest orders (cost, quantity, unit_price, supplier)
top5_idx = np.argsort(total_cost)[-5:][::-1]
print("Top 5 largest orders by total_cost:")
for idx in top5_idx:
    print(f"  Order {rows[idx]['order_id']} | Cost: ${total_cost[idx]:,.2f} | Qty: {quantity[idx]} | Unit Price: ${unit_price[idx]:,.2f} | Supplier: {supplier_name[idx]}")

# Extra Challenges

# Challenge 1: Correlation
corr_qty = np.corrcoef(quantity, total_cost)[0, 1]
corr_price = np.corrcoef(unit_price, total_cost)[0, 1]
print(f"Correlation with total_cost -> quantity: {corr_qty:.3f}, unit_price: {corr_price:.3f}")

# Challenge 2: Spend bands
n = len(total_cost)
b1 = (total_cost < 10000).sum()
b2 = ((total_cost >= 10000) & (total_cost <= 50000)).sum()
b3 = ((total_cost > 50000) & (total_cost <= 100000)).sum()
b4 = (total_cost > 100000).sum()
print(f"\nOrder Bands: <10k: {b1} ({b1/n:.1%}), 10k-50k: {b2} ({b2/n:.1%}), 50k-100k: {b3} ({b3/n:.1%}), >100k: {b4} ({b4/n:.1%})")

# Challenge 3: > 2 Standard Deviations above mean
std_upper = total_cost.mean() + 2 * total_cost.std()
std_outliers = (total_cost > std_upper).sum()
print(f"\nOutliers > 2 std above mean (${std_upper:,.2f}): {std_outliers}")
