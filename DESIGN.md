# Crumb & Co. design guide

The customer page at / and the read-only example at /owner-preview use the same layout and styles. Run the app as described in the README. Use Customer and Owner preview to switch views. On the left is the fresh menu. On the right is the same demo after buying two brownie boxes.

![Customer menu and owner preview on 390 pixel phones](docs/preview.webp)

The owner preview is a local design example. It has no sign-in and displays simulated data. Remove or protect it and the shop's sales footer before hosting. Wilson owns the future authenticated dashboard at /owner. The preview's bottom links jump between sections on the same page.

## Build your first page

A template is an HTML file with spaces for Python to fill. The base template supplies the shared header, page width and stylesheet. A macro is a small reusable piece of HTML, like a function that draws a price or badge.

Create a template in your folder from [the team guide](ARCHITECTURE.md). For example, Wilson could use this in templates/reports/dashboard.html with stats from summary(db).

```html
{% extends 'base.html' %}
{% from 'ui.html' import metric, money, badge %}
{% block title %}Sales{% endblock %}
{% block content %}
  <h1>Sales</h1>
  <div class="metrics">
    {{ metric('Paid orders', stats.orders) }}
    {{ metric('Sales', money(stats.sales)) }}
  </div>
{% endblock %}
```

Use the normal page layout by default. Only use owner=True with a bottom navigation block, as shown in owner_preview.html. The flag chooses the layout. It grants no permissions.

| Need | Use | Example |
|---|---|---|
| Price in cents | money(cents) | 1200 displays as S$12.00 |
| Stock label | stock(p) | Zero shows Sold out. Positive stock up to low_at shows Only 2 left for a count of two. |
| Order status | badge(label, tone) | Use good, low or empty. Always give the status in words. |
| Product illustration | art(p) | The six initial IDs map to one local watercolor sheet. Set photo to a file path relative to static for a replacement. |
| Summary number | metric(label, value) | Paid orders and sales |
| White panel | class="card" | Checkout receipt or settings form |
| Side by side | class="row" | Label and value |
| Primary action | button | Confirm payment |
| Secondary action | button class="secondary" | Edit order |
| Result after an action | class="notice" role="status" | Order confirmed |

## Shared rules

- Nafiz coordinates base.html, ui.html and static/style.css. Reuse the existing components before adding more. The shared design values at the top of style.css control all pages.
- Cream #FAF5ED surrounds white cards. Espresso #36231B is the main text. Terracotta #93452D marks primary actions. Georgia headings and system controls work offline.
- Give every input a label. Keep keyboard focus visible. Buttons should be at least 44 pixels tall. Use text with status colours.
- Keep feature-specific CSS under a class such as .checkout-review. Avoid changing every button or heading for a single page.
- Check narrow phones and desktop. Try a sold-out product, a long label and no orders. Test with the keyboard. Confirm a demo order appears after refreshing the preview.
- The illustrations are fictional. Use the owner's supplied allergen details. Never infer ingredients from an image.
