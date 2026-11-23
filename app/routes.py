from flask import Blueprint, abort, current_app, render_template, request

from .domain import DECISIONS, FIELDS, SECTIONS
from .engine import infer
from .examples import EXAMPLES
from .presentation import build_result
from .validation import validate_form

main = Blueprint("main", __name__)


@main.route("/", methods=["GET", "POST"])
def index():
    values = {}
    errors = {}
    result = None
    if request.method == "POST":
        values = request.form.to_dict()
        facts, errors = validate_form(values)
        if not errors:
            result = build_result(infer(facts, current_app.config["RULES"]))
    elif request.args.get("example"):
        example = EXAMPLES.get(request.args["example"])
        if example is None:
            abort(404)
        values = example["values"].copy()
    return render_template(
        "index.html", fields=FIELDS, sections=SECTIONS, values=values,
        errors=errors, result=result, decisions=DECISIONS, examples=EXAMPLES,
    ), 422 if errors else 200


@main.get("/knowledge")
def knowledge():
    return render_template("knowledge.html", rules=current_app.config["RULES"])


@main.get("/about")
def about():
    return render_template("about.html")
