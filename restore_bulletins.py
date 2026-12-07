# One-off fix for ClimWeb 1.3.0 sites that had Bulletin Studio installed.
# Run with:  python manage.py shell < restore_bulletins.py
#
# - switches leftover bulletin pages to ProductItemPage (fixes the 500 in the admin)
# - restores products, date and valid_until from the page revisions
# - maps free-text product types to real ProductItemType ids
# - republishes pages that were live
# Bulletin Studio's own table is only read. Safe to run more than once.
import json

from django.contrib.contenttypes.models import ContentType
from django.db import connection, transaction
from django.utils.dateparse import parse_date
from wagtail.models import Page, Revision

from climweb.pages.products.models import ProductItemPage

new_ct = ContentType.objects.get_for_model(ProductItemPage)
old_ct = ContentType.objects.filter(app_label="bulletin_studio", model="bulletinpage").first()

if "bulletin_studio_bulletinpage" in connection.introspection.table_names():
    with connection.cursor() as cursor:
        cursor.execute("SELECT productitempage_ptr_id, is_template FROM bulletin_studio_bulletinpage ORDER BY productitempage_ptr_id")
        bulletin_rows = cursor.fetchall()
else:
    bulletin_rows = []
print(f"{len(bulletin_rows)} bulletin page(s) found")


def match_type(value, item_types):
    value = str(value or "").strip()
    for pk, name in item_types:
        if value == str(pk):
            return pk
    for pk, name in item_types:
        if value and value.lower() in (name.lower(), name.split(" - ", 1)[-1].lower()):
            return pk
    for pk, name in item_types:
        if "bulletin" in name.lower():
            return pk
    return item_types[0][0] if item_types else None


def revision_products(page):
    revisions = [page.live_revision] if page.live_revision else []
    revisions += list(page.revisions.order_by("-created_at", "-id"))
    for revision in revisions:
        products = (revision.content or {}).get("products")
        if isinstance(products, str):
            products = json.loads(products or "[]")
        if products:
            return products
    return []


changed_count = 0
for page_id, is_template in bulletin_rows:
    try:
        with transaction.atomic():
            # 1. content type: page and revisions
            if old_ct:
                Page.objects.filter(pk=page_id, content_type=old_ct).update(content_type=new_ct)
                Revision.objects.filter(object_id=str(page_id), content_type=old_ct).update(content_type=new_ct)

            page = ProductItemPage.objects.filter(pk=page_id).first()
            if page is None:
                print(f"  skipped {page_id}: no product item row")
                continue

            if is_template:
                if page.live:
                    page.unpublish(log_action=True)
                    print(f"  unpublished template {page_id} '{page.title}'")
                continue

            raw = [dict(block) for block in page.products.raw_data]
            how = []

            # 2. products and dates from the revisions
            if not raw:
                raw = revision_products(page)
                if not raw:
                    print(f"  skipped {page_id} '{page.title}': no products in any revision")
                    continue
                source = page.live_revision or page.get_latest_revision()
                content = source.content if source else {}
                if content.get("date"):
                    page.date = parse_date(str(content["date"]))
                if "valid_until" in content:
                    page.valid_until = parse_date(str(content["valid_until"])) if content["valid_until"] else None
                how.append("restored products")

            # 3. free-text product types -> ProductItemType ids
            parent = page.get_parent().specific
            item_types = parent.product.product_item_types if getattr(parent, "product", None) else []
            for block in raw:
                value = block.get("value") or {}
                if "product_type" in value:
                    pk = match_type(value["product_type"], item_types)
                    if pk is None:
                        raise ValueError("its product has no product item types")
                    if str(value["product_type"]) != str(pk):
                        print(f"    product type '{value['product_type']}' -> {pk}")
                        value["product_type"] = str(pk)
                        if "fixed product types" not in how:
                            how.append("fixed product types")

            if not how:
                continue

            # 4. save, and republish if it was live
            page.products = raw
            page.save(clean=False, update_fields=["products", "date", "valid_until"])
            revision = page.save_revision(clean=False, log_action=True)
            if page.live:
                revision.publish()
            changed_count += 1
            print(f"  {page_id} '{page.title}': {', '.join(how)}")
    except Exception as error:
        print(f"  FAILED {page_id}: {error!r} (nothing changed for this page)")

print(f"Done: {changed_count} page(s) updated")
