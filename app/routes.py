from datetime import datetime

from flask import Blueprint, jsonify, redirect, render_template, request, url_for, flash

from . import discogs
from .models import Record, db

bp = Blueprint("main", __name__)

FORMATS = ["LP", "12\"", "10\"", "7\"", "EP", "Boxset", "Sonstiges"]
CONDITIONS = ["Mint (M)", "Near Mint (NM)", "Very Good Plus (VG+)", "Very Good (VG)", "Good (G)", "Fair/Poor"]


@bp.route("/")
def dashboard():
    owned_count = Record.query.filter_by(status="owned").count()
    wishlist_count = Record.query.filter_by(status="wishlist").count()
    recent = Record.query.filter_by(status="owned").order_by(Record.added_at.desc()).limit(8).all()
    return render_template(
        "dashboard.html",
        owned_count=owned_count,
        wishlist_count=wishlist_count,
        recent=recent,
    )


def _record_list_view(status, template):
    query = Record.query.filter_by(status=status)

    search = request.args.get("q", "").strip()
    if search:
        like = f"%{search}%"
        query = query.filter(db.or_(Record.artist.ilike(like), Record.title.ilike(like)))

    genre = request.args.get("genre", "").strip()
    if genre:
        query = query.filter(Record.genre.ilike(f"%{genre}%"))

    fmt = request.args.get("format", "").strip()
    if fmt:
        query = query.filter(Record.format.ilike(f"%{fmt}%"))

    records = query.order_by(Record.artist.asc(), Record.year.asc()).all()
    return render_template(
        template,
        records=records,
        search=search,
        genre=genre,
        fmt=fmt,
        formats=FORMATS,
    )


@bp.route("/collection")
def collection():
    return _record_list_view("owned", "collection.html")


@bp.route("/wishlist")
def wishlist():
    return _record_list_view("wishlist", "wishlist.html")


def _record_from_form(record: Record):
    record.artist = request.form.get("artist", "").strip()
    record.title = request.form.get("title", "").strip()

    year = request.form.get("year", "").strip()
    record.year = int(year) if year.isdigit() else None

    record.format = request.form.get("format", "").strip()
    record.genre = request.form.get("genre", "").strip()
    record.style = request.form.get("style", "").strip()
    record.label = request.form.get("label", "").strip()
    record.catalog_number = request.form.get("catalog_number", "").strip()
    record.cover_url = request.form.get("cover_url", "").strip()
    record.discogs_id = request.form.get("discogs_id", "").strip() or None
    record.tracklist = request.form.get("tracklist", "").strip()
    record.notes = request.form.get("notes", "").strip()
    record.condition = request.form.get("condition", "").strip()

    price = request.form.get("purchase_price", "").strip()
    record.purchase_price = float(price) if price else None

    purchase_date = request.form.get("purchase_date", "").strip()
    record.purchase_date = datetime.strptime(purchase_date, "%Y-%m-%d").date() if purchase_date else None


@bp.route("/records/add", methods=["GET", "POST"])
def add_record():
    status = request.args.get("status", "owned")
    if status not in ("owned", "wishlist"):
        status = "owned"

    if request.method == "POST":
        record = Record(status=request.form.get("status", status))
        _record_from_form(record)
        db.session.add(record)
        db.session.commit()
        flash(f'"{record.title}" wurde hinzugefügt.', "success")
        return redirect(url_for("main.collection" if record.status == "owned" else "main.wishlist"))

    return render_template(
        "record_form.html",
        record=None,
        status=status,
        formats=FORMATS,
        conditions=CONDITIONS,
        discogs_enabled=discogs.is_configured(),
    )


@bp.route("/records/<int:record_id>")
def record_detail(record_id):
    record = Record.query.get_or_404(record_id)
    return render_template("record_detail.html", record=record)


@bp.route("/records/<int:record_id>/edit", methods=["GET", "POST"])
def edit_record(record_id):
    record = Record.query.get_or_404(record_id)

    if request.method == "POST":
        _record_from_form(record)
        db.session.commit()
        flash(f'"{record.title}" wurde aktualisiert.', "success")
        return redirect(url_for("main.record_detail", record_id=record.id))

    return render_template(
        "record_form.html",
        record=record,
        status=record.status,
        formats=FORMATS,
        conditions=CONDITIONS,
        discogs_enabled=discogs.is_configured(),
    )


@bp.route("/records/<int:record_id>/delete", methods=["POST"])
def delete_record(record_id):
    record = Record.query.get_or_404(record_id)
    target = "main.collection" if record.status == "owned" else "main.wishlist"
    db.session.delete(record)
    db.session.commit()
    flash("Eintrag wurde gelöscht.", "success")
    return redirect(url_for(target))


@bp.route("/records/<int:record_id>/mark-bought", methods=["POST"])
def mark_bought(record_id):
    record = Record.query.get_or_404(record_id)
    record.status = "owned"

    price = request.form.get("purchase_price", "").strip()
    record.purchase_price = float(price) if price else None

    purchase_date = request.form.get("purchase_date", "").strip()
    record.purchase_date = (
        datetime.strptime(purchase_date, "%Y-%m-%d").date() if purchase_date else datetime.utcnow().date()
    )

    db.session.commit()
    flash(f'"{record.title}" wurde in die Sammlung verschoben.', "success")
    return redirect(url_for("main.collection"))


@bp.route("/api/discogs/search")
def api_discogs_search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"results": []})
    if not discogs.is_configured():
        return jsonify({"error": "Discogs ist nicht konfiguriert"}), 400
    try:
        results = discogs.search_releases(query)
    except Exception as exc:  # noqa: BLE001 - proxied to client for display
        return jsonify({"error": str(exc)}), 502
    return jsonify({"results": results})


@bp.route("/api/discogs/release/<discogs_id>")
def api_discogs_release(discogs_id):
    if not discogs.is_configured():
        return jsonify({"error": "Discogs ist nicht konfiguriert"}), 400
    try:
        release = discogs.get_release(discogs_id)
    except Exception as exc:  # noqa: BLE001 - proxied to client for display
        return jsonify({"error": str(exc)}), 502
    return jsonify(release)
