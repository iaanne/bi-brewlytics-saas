from datetime import date, datetime, timedelta
from pathlib import Path
import random
import pandas as pd

random.seed(42)
out=Path(__file__).parent/'data'/'dummy_pos_transactions.csv'
out.parent.mkdir(exist_ok=True)
products=[
 ('DRK001','Kopi Susu Gula Aren','Coffee',28000),('DRK002','Americano','Coffee',22000),
 ('DRK003','Cappuccino','Coffee',30000),('DRK004','Caffe Latte','Coffee',30000),
 ('DRK005','Matcha Latte','Non-Coffee',32000),('DRK006','Chocolate','Non-Coffee',30000),
 ('FD001','Butter Croissant','Bakery',24000),('FD002','Banana Bread','Bakery',22000),
 ('FD003','Chicken Sandwich','Food',38000),('FD004','French Fries','Food',26000),
 ('ADD01','Extra Espresso Shot','Add-on',8000),('OTH01','Air Mineral','Other',8000),
]
outlets=['Brewlytics Demo - Central','Brewlytics Demo - Garden']
weights=[.24,.11,.14,.16,.10,.08,.10,.06,.04,.03,.02,.02]
rows=[]
start=date(2026,10,1)
for day in range(60):
    dt=start+timedelta(days=day)
    weekend=dt.weekday()>=5
    base_count=random.randint(12,24) if not weekend else random.randint(18,32)
    for n in range(base_count):
        outlet=random.choices(outlets,weights=[.58,.42])[0]
        hour=random.choices([7,8,9,10,11,12,13,14,15,16,17,18,19,20],[.05,.08,.08,.06,.07,.08,.07,.07,.08,.08,.08,.08,.06,.06])[0]
        minute=random.randrange(60)
        stamp=datetime(dt.year,dt.month,dt.day,hour,minute,random.randrange(60))
        receipt=f"{outlet.split()[-1].upper()}{dt:%y%m%d}{n+1:04d}"
        # Simulate plausible affinity: coffee + bakery is more common in morning.
        if hour<11 and random.random()<.45:
            chosen=[random.choices(products[:6],weights=weights[:6])[0], random.choice(products[6:8])]
        elif random.random()<.30:
            chosen=[random.choices(products,weights=weights)[0], random.choices(products,weights=weights)[0]]
            if chosen[0]==chosen[1]: chosen=chosen[:1]
        else:
            chosen=[random.choices(products,weights=weights)[0]]
        promo="Tanpa promo"
        # Demo-only synthetic campaign labels on a subset of days.
        if day>=35 and hour<11 and any(p[0] in ('FD001','FD002') for p in chosen) and random.random()<.35:
            promo="Paket Pagi (dummy)"
        for sku,name,category,price in chosen:
            qty=1
            discount=0
            if promo!="Tanpa promo" and category=="Bakery": discount=price*.10
            gross=price*qty
            net=gross-discount
            tax=round(net*0.10,2)
            total=round(net+tax,2)
            rows.append({
                'receipt_number':receipt,'transaction_datetime':stamp.strftime('%Y-%m-%d %H:%M:%S'),
                'outlet':outlet,'cashier_id':f'KSR{random.randint(1,4):02d}',
                'sku':sku,'product_name':name,'category':category,'quantity':qty,
                'unit_price':price,'gross_amount':gross,'discount_amount':discount,
                'net_sales':net,'tax':tax,'total_amount':total,
                'payment_method':random.choice(['QRIS','Debit','Tunai','E-wallet']),
                'promo_name':promo,
            })
pd.DataFrame(rows).to_csv(out,index=False,encoding='utf-8-sig')
print(f'{len(rows)} item rows | {pd.DataFrame(rows).receipt_number.nunique()} receipts | {out}')
