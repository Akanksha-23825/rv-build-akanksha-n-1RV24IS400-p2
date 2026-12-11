# Assumptions

1. SF3005 (R1, ₹2,100 twice, same time): a double entry. Count once and flag it.
2. SF3009 (R5, ₹299 at 12:56 and 19:00): money was taken twice. Count both and flag the extra ₹299.
3. SF3022 (assigned to R3, recorded by R1): R1 may have delivered it and collected on R3's behalf. Count ₹1,250 for R1; R3 shows ₹299 short. Flag for both. The amount differs from the ₹299 expected and needs checking.
4. SF3022 amount "1,250" is read as 1250.
5. SF3007 (R3 +799, R4 -200): the -200 is a refund on this parcel, so only ₹599 was collected. R3 shows ₹200 short; nothing is deducted from R4's other parcels. Finance should confirm.
6. SF3999 (R3, ₹650, not in expected file): unverified. Show separately, outside R3's totals.
7. SF3023 (R4) and SF3024 (R5), no record: may not be delivered yet. Show as pending and leave them out of the difference.
8. SF3100 (R2, ₹0, no record): flag for checking.
9. UPI (e.g. SF3001) and cash (e.g. SF3002) are shown in separate columns; both count as collected.
10. Difference = collected - expected, so negative means short (e.g. SF3003 is -100).