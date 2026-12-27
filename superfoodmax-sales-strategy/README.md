# SuperFoodMax: Sales Revenue Strategy

An analysis of three years of supermarket transactions, using Python, Pandas and Matplotlib. I completed it for RMIT's Business Analytics with SQL and Python short course in 2026, then tidied it for this portfolio.

## Business question

SuperFoodMax wants to lift sales revenue by 5% over two years. Stakeholders believed that growth depends on loyal customers, and that first-time buyers were not becoming loyal. This project tests those beliefs.

## Key findings

![Revenue by customer type, 2019 to 2021](images/revenue_by_customer_type.png)

- **Growth is slow.** Revenue rose 2.28% from 2019 to 2021 ($72,623 to $74,280), less than half the 5% target.
- **Customers who shop around bring in the most.** The dataset calls them "Promiscuous". They made up 58% of revenue, compared with 41% from Loyalists and 1.5% from First Time Buyers.
- **More Loyalist revenue did not lift the total much.** Loyalist revenue grew by $6,839, but Promiscuous revenue fell by $4,608.
- **Loyalists grew in number, not in spend.** There were 356 in 2019 and 464 in 2021, while average revenue per Loyalist slipped from about $75 to $73.
- **Sales are seasonal.** June, July and December are strongest. September, October and January are weakest.
- **Four departments bring in 79% of revenue:** Grocery, Meat, Pharmaceutical and Produce.
- **Customers aged 19 to 24 bring in 51% of revenue.**

![Loyalist share of monthly revenue](images/loyalist_share.png)

## Recommendations

1. Win more spend from customers who shop around, for example with vouchers for the next visit.
2. Lift Loyalist basket size with loyalty points and premium or national-brand products.
3. Focus on the four strongest departments.
4. Smooth the quiet months with return-visit discount cards issued in June, July and December.
5. Record when loyalty labels change, so that conversion and retention can be measured.

These are ideas to test. The data shows where revenue comes from, but not how customers would respond to an offer.

## Method

1. **Clean:** removed 59 duplicate rows, standardised dates, added year and month columns, and left out 2022 because it only runs to May. This left 68,783 rows.
2. **Segment:** split transactions by customer type.
3. **Analyse:** measured yearly growth, revenue share, monthly trends and seasonality, and compared departments, age bands, households and brands.
4. **Visualise:** used reusable functions with one fixed colour for each customer type.

## Data limitations

- **First-time buyer conversion cannot be tested.** Each customer has one loyalty label for all three years.
- **The data looks like a sample.** Even Loyalists average about one basket each in three years, so the "loyal" label cannot be checked against visits.
- **Age band and household type are fixed**, so they may be out of date.
- **It covers one store**, so the results may not apply elsewhere.
- **Some removed duplicates could be genuine**, such as two of the same item in one basket.

## Files

| File | What it is |
|---|---|
| [`superfoodmax_analysis.ipynb`](superfoodmax_analysis.ipynb) | The full analysis, with results |
| [`superfoodmax.py`](superfoodmax.py) | Reusable cleaning, summary and chart functions |
| [`images/`](images) | Charts saved by the notebook |
| [`data/`](data) | The input dataset and a description of its columns |

## Run it

Everything you need is included, with the dataset in the `data` folder.

```bash
git clone https://github.com/pavitraschakravarty/Analytics.git
cd Analytics/superfoodmax-sales-strategy
pip install -r requirements.txt
jupyter notebook superfoodmax_analysis.ipynb
```

When the notebook opens, choose **Run > Run All Cells**.
