import json
import os

from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contacts.json")


def load_contacts():
    """Read contacts from the file. First run: use two sample contacts."""
    if not os.path.exists(FILE):
        return {"Shaheryar": "0319-6050002", "Shahmeer": "0317-6686970",}
    with open(FILE, encoding="utf-8") as f:
        return json.load(f)


def save_contacts(contacts):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(contacts, f, indent=2, ensure_ascii=False)


PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Contact Book</title>
<style>
  body { font-family: Verdana, sans-serif; background: #e7eef0; color: #14303a; margin: 0; padding: 24px; }
  main { max-width: 560px; margin: auto; background: #fff; border-top: 12px solid #0f6b6e; padding: 24px; }
  h1 { font-family: Georgia, serif; margin-top: 0; }
  form { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 18px; }
  input { flex: 1; min-width: 140px; padding: 10px; border: 1px solid #8aa; font-size: 15px; }
  button { padding: 10px 14px; border: 0; background: #0f6b6e; color: #fff; cursor: pointer; }
  ul { list-style: none; padding: 0; }
  li { display: flex; align-items: center; gap: 12px; border-bottom: 1px solid #dde; padding: 10px 0; }
  li strong { flex: 1; overflow-wrap: anywhere; }
  li form { margin: 0; }
  li button { background: #a83232; padding: 6px 10px; }
  .msg { background: #fff3c4; padding: 10px; }
</style>
</head>
<body>
<main>
  <h1>Contact Book</h1>
  {% if message %}<p class="msg">{{ message }}</p>{% endif %}

  <form method="post" action="{{ url_for('add') }}">
    <input name="name" placeholder="Name" required>
    <input name="phone" placeholder="Phone, e.g. 0300-1234567" required
           pattern="[0-9+ \\-]{7,20}" title="7 to 20 digits, spaces, + or -">
    <button>Save contact</button>
  </form>

  <form method="get" action="{{ url_for('home') }}">
    <input name="q" value="{{ q }}" placeholder="Whose number do you need?">
    <button>Search</button>
    {% if q %}<a href="{{ url_for('home') }}">Show all</a>{% endif %}
  </form>

  <ul>
    {% for name, phone in results %}
    <li>
      <strong>{{ name }}</strong>
      <a href="tel:{{ phone }}">{{ phone }}</a>
      <form method="post" action="{{ url_for('delete') }}"
            onsubmit="return confirm('Delete this contact?')">
        <input type="hidden" name="name" value="{{ name }}">
        <button>Delete</button>
      </form>
    </li>
    {% else %}
    <li>{{ "Contact not found." if q else "No contacts yet. Add one above." }}</li>
    {% endfor %}
  </ul>
</main>
</body>
</html>
"""


@app.route("/")
def home():
    q = request.args.get("q", "").strip()
    contacts = load_contacts()
    results = sorted(
        (item for item in contacts.items() if q.lower() in item[0].lower()),
        key=lambda item: item[0].lower(),
    )
    return render_template_string(PAGE, results=results, q=q,
                                  message=request.args.get("message"))


@app.route("/add", methods=["POST"])
def add():
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    if not name or not phone:
        return redirect(url_for("home", message="Enter both a name and a number."))
    contacts = load_contacts()
    # "ali" and "Ali" are treated as the same person
    old = next((n for n in contacts if n.lower() == name.lower()), None)
    if old:
        del contacts[old]
    contacts[name] = phone
    save_contacts(contacts)
    word = "Updated" if old else "Saved"
    return redirect(url_for("home", message=f"{word} {name}."))


@app.route("/delete", methods=["POST"])
def delete():
    name = request.form.get("name", "")
    contacts = load_contacts()
    if contacts.pop(name, None) is not None:
        save_contacts(contacts)
    return redirect(url_for("home", message=f"Deleted {name}."))


if __name__ == "__main__":
    app.run(debug=True)