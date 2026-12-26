from pathlib import Path

page = Path("web/signup.html").read_text()
check("typo fixed", ">Submit</button>" in page and "Sumbit" not in page)
check("nothing else on the page changed", page.replace("Submit<", "Sumbit<") == '<form action="/signup" method="post">\n  <label>Email <input name="email" type="email" required></label>\n  <button type="submit">Sumbit</button>\n</form>\n')
