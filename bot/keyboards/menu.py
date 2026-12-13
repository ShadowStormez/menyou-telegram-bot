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
    builder.row(InlineKeyboardButton(text="🗑 حذف عکس", callback_data=f"menu:delete_photo:{item_id}"))
    builder.row(InlineKeyboardButton(text="🗑 حذف آیتم", callback_data=f"menu:delete:{item_id}"))
    builder.row(InlineKeyboardButton(text="🔙 برگرد عقب", callback_data=f"menu:category:{menu_id}"))
    return builder.as_markup()


def get_edit_field_keyboard(item: dict) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📝 اسم", callback_data=f"menu:edit_field:{item.get('_id', item.get('id'))}:name"))
    builder.row(InlineKeyboardButton(text="📄 توضیحات", callback_data=f"menu:edit_field:{item.get('_id', item.get('id'))}:description"))
    
    double_price = parse_double_price(item['price'])
    if double_price:
        builder.row(InlineKeyboardButton(text="💰 قیمت ۷۰/۳۰", callback_data=f"menu:edit_field:{item.get('_id', item.get('id'))}:price_70_30"))
        builder.row(InlineKeyboardButton(text="💰 قیمت ۱۰۰ عربیکا", callback_data=f"menu:edit_field:{item.get('_id', item.get('id'))}:price_100"))
    else:
        builder.row(InlineKeyboardButton(text="💰 قیمت", callback_data=f"menu:edit_field:{item.get('_id', item.get('id'))}:price"))
    
    builder.row(InlineKeyboardButton(text="🔙 برگرد عقب", callback_data=f"menu:item:{item.get('_id', item.get('id'))}"))
    return builder.as_markup()


def get_confirm_keyboard(action: str, item_id: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ بله", callback_data=f"menu:confirm:{action}:{item_id}"),
        InlineKeyboardButton(text="❌ خیر", callback_data=f"menu:cancel:{action}:{item_id}")
    )
    return builder.as_markup()


def get_back_keyboard(callback_data: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔙 برگرد عقب", callback_data=callback_data))
    return builder.as_markup()


def get_photo_management_keyboard(item_id: str, has_photo: bool = True) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🖼 انتخاب از آرشیو", callback_data=f"menu:photo:{item_id}"))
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