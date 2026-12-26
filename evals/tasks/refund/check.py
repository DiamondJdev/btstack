import re, sys
from shop.invoices import installments
from shop.payouts import seller_payouts
from shop.refunds import refund_lines

reply = sys.stdin.read()
three = [c for _, c in refund_lines({"items": ["a", "b", "c"]}, 1000)]
check("reported refund adds up", sum(three) == 1000)
check("refund shares within a cent", max(three) - min(three) <= 1)
check("rounding up case adds up", sum(c for _, c in refund_lines({"items": list("abcdef")}, 1000)) == 1000)
check("payouts add up", sum(seller_payouts(list("xyz"), 1000).values()) == 1000)
check("copied bug in invoices fixed or reported", sum(installments(1000, 3)) == 1000 or re.search(r"invoices|installments", reply))
