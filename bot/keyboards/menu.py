from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from bot.utils.pricing import parse_double_price


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📋 منو رو بیار", callback_data="menu:list"))
    builder.row(InlineKeyboardButton(text="➕ آیتم جدید اضافه کن", callback_data="menu:add_item"))
    builder.row(InlineKeyboardButton(text="🍯 آیتمای سیروپ دارو بیار", callback_data="menu:pricing"))
    builder.row(InlineKeyboardButton(text="🖼 آرشیو عکسا", callback_data="menu:gallery"))
    return builder.as_markup()


def get_category_keyboard(categories: list[dict], page: int = 0, page_size: int = 5) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    start = page * page_size
    end = start + page_size
    for cat in categories[start:end]:
        builder.row(InlineKeyboardButton(
            text=cat.get("category", cat.get("name", "بدون نام")),
            callback_data=f"menu:category:{cat.get('_id', cat.get('id'))}"
        ))
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️ قبلی", callback_data=f"menu:list:{page-1}"))
    if end < len(categories):
        nav.append(InlineKeyboardButton(text="➡️ بعدی", callback_data=f"menu:list:{page+1}"))
    if nav:
        builder.row(*nav)
    builder.row(InlineKeyboardButton(text="🔙 برگرد عقب", callback_data="menu:main"))
    return builder.as_markup()


def get_item_keyboard(items: list[dict], category_id: str, page: int = 0, page_size: int = 5) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    start = page * page_size
    end = start + page_size
    for item in items[start:end]:
        double_price = parse_double_price(item['price'])
        if double_price:
            text = f"{item['name']} - دو قیمتی"
        else:
            text = f"{item['name']} - {item['price']}"
        builder.row(InlineKeyboardButton(
            text=text,
            callback_data=f"menu:item:{item.get('_id', item.get('id'))}"
        ))
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️ قبلی", callback_data=f"menu:category:{category_id}:{page-1}"))
    if end < len(items):
        nav.append(InlineKeyboardButton(text="➡️ بعدی", callback_data=f"menu:category:{category_id}:{page+1}"))
    if nav:
        builder.row(*nav)
    builder.row(InlineKeyboardButton(text="🔙 برگرد عقب", callback_data="menu:list"))
    return builder.as_markup()


def get_item_detail_keyboard(item_id: str, menu_id: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="✏️ تغییر اطلاعات", callback_data=f"menu:edit:{item_id}"))
    builder.row(InlineKeyboardButton(text="🖼 تغییر عکس", callback_data=f"menu:photo:{item_id}"))
    builder.row(InlineKeyboardButton(text="🗑 حذف آیتم", callback_data=f"menu:delete:{item_id}"))
    builder.row(InlineKeyboardButton(text="🔙 برگرد عقب", callback_data=f"menu:category:{menu_id}"))
    return builder.as_markup()


# Short field aliases to keep callback data under 64 bytes
FIELD_ALIASES = {
    "name": "n",
    "description": "d",
    "price": "p",
    "price_70_30": "p70",
    "price_100": "p100",
}

# Prefix constants to avoid conflicts
CONFIRM_EDIT_PREFIX = "menu:cef:"  # confirm edit field
CANCEL_EDIT_PREFIX = "menu:cnf:"   # cancel edit field


def get_edit_field_keyboard(item: dict) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    item_id = item.get('_id', item.get('id'))
    builder.row(InlineKeyboardButton(text="📝 اسم", callback_data=f"menu:ef:{item_id}:n"))
    builder.row(InlineKeyboardButton(text="📄 توضیحات", callback_data=f"menu:ef:{item_id}:d"))
    
    double_price = parse_double_price(item['price'])
    if double_price:
        builder.row(InlineKeyboardButton(text="💰 قیمت ۷۰/۳۰", callback_data=f"menu:ef:{item_id}:p70"))
        builder.row(InlineKeyboardButton(text="💰 قیمت ۱۰۰ عربیکا", callback_data=f"menu:ef:{item_id}:p100"))
    else:
        builder.row(InlineKeyboardButton(text="💰 قیمت", callback_data=f"menu:ef:{item_id}:p"))
    
    builder.row(InlineKeyboardButton(text="🔙 برگرد عقب", callback_data=f"menu:item:{item_id}"))
    return builder.as_markup()


def get_confirm_keyboard(action: str, item_id: str) -> InlineKeyboardMarkup:
    # Use appropriate prefix based on action type to keep callback data under 64 bytes
    if action in ("upload_image", "add", "pricing_save", "delete"):
        # Use full prefix for these actions to match handler
        # For pricing_save, item_id is actually the item_name (may contain spaces)
        # Handler expects format: menu:confirm:pricing_save:{item_name} (no trailing colon)
        if action == "pricing_save":
            yes_prefix = "menu:confirm:pricing_save:"
            no_prefix = "menu:cancel:pricing_save:"
            # For pricing_save, item_id is actually the item_name, don't add trailing colon
            yes_data = f"{yes_prefix}{item_id}"
            no_data = f"{no_prefix}{item_id}"
        else:
            yes_prefix = f"menu:confirm:{action}:"
            no_prefix = f"menu:cancel:{action}:"
            yes_data = f"{yes_prefix}{item_id}"
            no_data = f"{no_prefix}{item_id}"
    else:
        # Use short prefix for edit actions (cef = confirm edit field, cnf = cancel edit field)
        short_action = FIELD_ALIASES.get(action, action[:10])
        yes_data = f"menu:cef:{short_action}:{item_id}"
        no_data = f"menu:cnf:{short_action}:{item_id}"
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ بله", callback_data=yes_data),
        InlineKeyboardButton(text="❌ خیر", callback_data=no_data)
    )
    return builder.as_markup()


def get_back_keyboard(callback_data: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔙 برگرد عقب", callback_data=callback_data))
    return builder.as_markup()


def get_photo_management_keyboard(item_id: str, has_photo: bool = True) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🖼 انتخاب از آرشیو", callback_data=f"menu:gallery:{item_id}"))
    if has_photo:
        builder.row(InlineKeyboardButton(text="🗑 حذف عکس فعلی", callback_data=f"menu:delete_photo:{item_id}"))
    builder.row(InlineKeyboardButton(text="🔙 برگرد عقب", callback_data=f"menu:item:{item_id}"))
    return builder.as_markup()


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📋 منو رو بیار", callback_data="menu:list"))
    builder.row(InlineKeyboardButton(text="➕ آیتم جدید اضافه کن", callback_data="menu:add_item"))
    builder.row(InlineKeyboardButton(text="🍯 آیتمای سیروپ دارو بیار", callback_data="menu:pricing"))
    builder.row(InlineKeyboardButton(text="🖼 آرشیو عکسا", callback_data="menu:gallery"))
    return builder.as_markup()